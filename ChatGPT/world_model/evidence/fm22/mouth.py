"""R117 natural-width replay with a common R116 grading halo on the two lower-mouth fixtures."""
from pathlib import Path
import sys
import numpy as np
from scipy import ndimage
import l3_fjord_mouth_v1 as mouths
import l3_fjord_extension_v1 as extensions
import cearoi_s12_sheet_geom_v3 as geom
import cearoi_metric_v1 as metric
import cearoi_world_stitch_lib_v1 as tiles

D=Path(__file__).resolve().parent
E=D.parent
ROOT=D.parents[3]
RF=ROOT/'v3_new_world/modeling/intermediates/rf1'
sys.path.insert(0,str(E/'nj21'))
from join import inventoried,output,read,save


def checked(p,sha):
    assert tiles.sha256(p)==sha, str(p)
    return p


def sources():
    records=inventoried(E/'mp22','map_r6/out/CONTACT.json')['sources']
    return {k:checked(ROOT/records[k]['path'],records[k]['sha256']) for k in ('parent','partition')}


def width_at_crossing(f,o,body,sy,sx):
    # R117 extension v1 measures the two banks in 0.1 km increments at 11 stations.
    scale=np.array([sy,sx])
    v=(o-f)*scale
    u=v/np.linalg.norm(v)
    normal=np.array([-u[1],u[0]])
    spans=[]
    for inward in np.arange(.5,3.01,.25):
        center=f-u*inward/scale
        if not body[tuple(np.rint(center).astype(int))]:
            continue
        span=0.
        for direction in (-1,1):
            t=0.
            while t<60.:
                pos=np.rint(center+direction*normal*(t+.1)/scale).astype(int)
                if np.any(pos<0) or np.any(pos>=body.shape) or not body[tuple(pos)]:
                    break
                t+=.1
            span+=t
        spans.append(round(span,2))
    return spans


def build(out, body=1):
    src=sources()
    parent=np.load(src['parent'],mmap_mode='r')
    with np.load(src['partition']) as z:
        cls,land,lake=z['cls'],z['land_final'].astype(bool),z['lake_id']
    regions=checked(RF/'fjord_regions_20260926_v2_lp/lp_fjord_regions.npz',
        '30fff628f468cd5ae196837f565319ce4e646bd3301f83b45b31a2d90cfd573e')
    with np.load(regions) as z:
        region=z['region']
    rec=next(v for v in inventoried(E/'mb22','check_r4/out/MOUTHS.json')['results'] if v['contains_section']==(body==1))
    cross=rec['crossing']
    f,o=np.array(cross['fjord_cell']),np.array(cross['ocean_cell'])
    center=(f+o)//2
    frame=geom.sheet_geom('lp',*cls.shape)
    sy,sx=frame.step_at(*f)
    # All rays stay well inside this halo, including the sixty-kilometre search ceiling.
    origin=center-np.ceil(80/np.array([sy,sx])).astype(int)
    extent=2*(center-origin)+1
    sl=tuple(slice(a,a+n) for a,n in zip(origin,extent))
    labels,_=ndimage.label(cls[sl]==1,structure=mouths.S8)
    selected=labels==labels[tuple(f-origin)]
    spans=width_at_crossing(f-origin,o-origin,selected,sy,sx)
    plate={1:[6.4,7.,7.5,9.1,9.7,11.3,11.8,12.3,13.9,14.5,15.1],
           2:[4.2,7.8,8.3,8.7,11.6,12.1,13.7,14.3,14.8,16.4,17.]}
    assert spans==plate[body]
    width=float(np.median(spans))
    c=dict(fjord_cell=f-origin,ocean_cell=o-origin)
    ch,_=mouths.build_channel(c,width,land[sl],sy,sx,*extent)
    g=ndimage.binary_dilation((lake[sl]>0)|np.isin(cls[sl],(2,3)),mouths.S8,iterations=mouths.LAKE_GUARD)
    assert not np.any(ch&(g|np.isin(cls[sl],mouths.LOCKED)))
    pixels=np.column_stack(np.where(ch))+origin
    sy,sx=frame.step_at(*np.median(pixels,axis=0))
    pad=np.ceil(mouths.PROFILE_RADIUS_KM/np.array([sy,sx])).astype(int)
    lo=np.maximum(pixels.min(axis=0)-pad,0)
    hi=np.minimum(pixels.max(axis=0)+1+pad,cls.shape)
    area=tuple(slice(a,b) for a,b in zip(lo,hi))
    channel=np.zeros(hi-lo,bool)
    channel[tuple((pixels-lo).T)]=True
    cc=cls[area]
    base=np.array(parent[area])
    oldwet=(cc<=1)&~land[area]
    dry=(cc>=4)&(lake[area]==0)
    graded,prof=mouths.grade_mouth('lp',f'LP-R13-FJ{body}-MOUTH',base,channel,oldwet,dry&~channel,cc,
        region[area],sy,sx,(0,cc.shape[0],0,cc.shape[1]),lambda _:None,width)
    graded[channel]=0.
    protected=np.isin(cc,[2,3,*mouths.LOCKED])|(lake[area]>0)
    assert np.array_equal(base[protected],graded[protected])
    stage=np.where(oldwet|channel,0.,np.nan).astype(np.float32)
    bed=np.where(channel,-extensions.R13_MOUTH_DEPTH_DEFAULT_M,np.nan).astype(np.float32)
    records={}
    for n in (48,96):
        corner=center-n//2
        r,c=corner-lo
        assert r>=0 and c>=0 and r+n<=cc.shape[0] and c+n<=cc.shape[1]
        window=np.s_[r:r+n,c:c+n]
        def payload(enabled):
            return dict(origin_yx=corner,terrain_m=(graded if enabled else base)[window],
                native_class=cc[window],marine_stage_m=(stage if enabled else np.where(oldwet,0.,np.nan).astype('f4'))[window],
                new_channel=(channel if enabled else np.zeros_like(channel))[window],
                mouth_floor_m=(bed if enabled else np.full_like(bed,np.nan))[window],
                protected=protected[window])
        for setting in ('off','on'):
            file=out/f'mouth_{n}_{setting}.npz'
            np.savez_compressed(file,**payload(setting=='on'))
        records[n]=dict(on=f'mouth_{n}_on.npz',off=f'mouth_{n}_off.npz')
    save(out/'GRADE.json',dict(width_km=width,width_stations_km=spans,channel_cells=len(pixels),
        sill_m=-extensions.R13_SILL_M,grade=prof,fixtures=records,crossing=cross,
        profile_origin_yx=lo.tolist(),profile_shape_yx=list(cc.shape),mouth_cell_step_km=[float(sy),float(sx)]))


if __name__=='__main__':
    build(output())
