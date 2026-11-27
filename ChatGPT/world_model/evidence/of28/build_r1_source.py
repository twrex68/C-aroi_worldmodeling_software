"""Construct revised planform and a connected underwater valley through each marked R13 crossing."""
import argparse
import heapq
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import traceback

import numpy as np
from scipy import ndimage as nd
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
FR=HERE.parent/'fr28'
sys.path.insert(0,str(FR))
from locate import NATIVE, signed, water_image
PITCH=50
POLICY=HERE.parent/'rg28/EXTERNAL_RETENTION.json'
def save(p,d):
    p.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def coastline(y,x,cls,source,s0,revised,s1,bounds):
    y0,x0,im0=s0
    natural=nd.map_coordinates(im0,[y-y0,x-x0],order=1,mode='nearest')
    py,px=(y-s1['native_yx_at_image_origin'][0])/s1['native_yx_per_pixel'][0],(x-s1['native_yx_at_image_origin'][1])/s1['native_yx_per_pixel'][1]
    mapped=nd.map_coordinates(revised,[py,px],order=1,mode='nearest')*np.mean(s1['native_yx_per_pixel'])
    ylo,xlo,yhi,xhi=bounds
    dist=np.maximum.reduce((ylo-y,y-yhi,xlo-x,x-xhi,np.zeros_like(y)))
    influence=np.clip(1-dist/8.,0,1)
    ii,jj=np.floor(y+.5).astype(int),np.floor(x+.5).astype(int)
    # Exact legacy water outside the marked source window; use a short shoreline-only tie at its edge.
    return np.where(influence==0,cls[ii,jj]<=1,(influence*mapped+(1-influence)*natural)>0)

def find_path(wet,cost,start,ends):
    """Min-cost connected course with diagonals allowed only across two wet side neighbours."""
    h,w=wet.shape
    score=np.full(wet.shape,np.inf)
    previous=np.full(wet.shape,-1,int)
    score[start]=0.
    todo=[(0.,*start)]
    while todo:
        d,y,x=heapq.heappop(todo)
        if d!=score[y,x]:
            continue
        if ends[y,x]:
            path=[(y,x)]
            while (y,x)!=start:
                y,x=divmod(previous[y,x],w)
                path.append((y,x))
            return np.asarray(path[::-1])
        for dy,dx in ((1,0),(0,1),(-1,0),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            ny,nx=y+dy,x+dx
            if not (0<=ny<h and 0<=nx<w and wet[ny,nx]):
                continue
            if dy and dx and not (wet[y,nx] and wet[ny,x]):
                continue
            alt=d+(.5*cost[y,x]+.5*cost[ny,nx])*(2**.5 if dy and dx else 1.)
            if alt<score[ny,nx]:
                score[ny,nx]=alt
                previous[ny,nx]=y*w+x
                heapq.heappush(todo,(alt,ny,nx))
    raise ValueError('No wet course from the registered sill to its specified terminal')

def make(i,reg,cls,lakes,revised,root,work):
    m=reg['mouths'][i-1]
    face=np.array(m['native_face'])
    old=reg['circled']; new=reg['revised']
    box=np.array(m['circle_bounds_yxyx']).reshape(2,2)*old['native_yx_per_pixel']+old['native_yx_at_image_origin']
    bounds=box.ravel()
    y0,x0=np.floor(face-[130,200]).astype(int)
    local=(y0,x0,signed(cls[y0:y0+261,x0:x0+401]<=1))
    src=root/f'restart/fjords/r13-{i}/grid.json'
    meta=load_json(src)
    affine=np.array(meta['native_to_along_across_m'])
    np.testing.assert_array_equal(face,meta['explicit_face_position_yx'])
    width=meta['provenance']['width_km']*1000
    end=int(meta['provenance']['review_strip_length_km']*1000)
    aa=np.arange(-18000,18001,PITCH)
    ll=np.arange(-14000,end+1,PITCH)
    along,across=np.meshgrid(ll,aa)
    loc=np.stack((along,across),axis=-1)@np.linalg.inv(affine)+face
    y,x=loc.transpose(2,0,1)
    iy,ix=np.floor(y+.5).astype(int),np.floor(x+.5).astype(int)
    cl=cls[iy,ix]
    wet=coastline(y,x,cls,old,local,revised,new,bounds)
    assert not np.any(wet & (lakes[iy,ix]!=0))
    # Outside rows are padded as water for shore-distance measurement; only mapped dry land is a bank.
    shore=nd.distance_transform_edt(np.pad(wet,3,constant_values=True))[3:-3,3:-3]*PITCH-PITCH/2
    coarse=(slice(None,None,5),slice(None,None,5))
    cw=wet[coarse]; cc=cl[coarse]; ca=along[coarse]; cr=across[coarse]
    sill=tuple(np.argwhere((ca==0)&(cr==0))[0])
    assert cw[sill],('registered sill on dry land',i)
    cost=1+2.5*np.exp(-shore[coarse]/1300)+.15*(cr/(width*.5))**2
    offshore=(ca==end)&(cc==0)
    inland=(ca<=-6000)&(cc==1)
    p0=find_path(cw,cost,sill,inland)
    p1=find_path(cw,cost,sill,offshore)
    spine=np.vstack((p0[:0:-1],p1))
    pos=spine*5
    # Rasterize every fine-grid step of the recovered centre route.
    line=np.zeros(wet.shape,bool)
    for a,b in zip(pos,pos[1:]):
        cells=np.rint(np.linspace(a,b,6)).astype(int)
        line[tuple(cells.T)]=True
    assert np.all(wet[line])
    lateral=nd.distance_transform_edt(~line)*PITCH
    throat=(lateral<width*.5)&wet
    # Limit submarine scope to the connected bed between the mapped inland arm and open shelf.
    seed=np.zeros_like(wet);seed[tuple(pos[len(p0)-1])]=True
    owned=nd.binary_propagation(seed,mask=throat)
    assert owned[line].all()
    # Assign the datum and floor at the exact mouth. Offshore a gentle 1 m/km fall is a construction
    # parameter for this inner shelf reach. The inshore grade uses the registered 5 m per 8–15 km rule.
    floor=-170.-np.where(along<0,along*.0005,along*.001)
    flank=np.clip((lateral/(width*.5)-.40)/.60,0,1)
    shoulder=20.*flank**2*(3.-2.*flank)
    section=(floor+shoulder)*np.clip(shore/100.,0,1)
    bed=np.where(owned,section,np.nan).astype('float32')
    stage=np.where(wet,0.,np.nan).astype('float32')
    fr,fc=pos[len(p0)-1]
    assert bed[fr,fc]==-170 and stage[fr,fc]==0,(bed[fr,fc],shore[fr,fc])
    native_lo=np.floor(box[0]-9).astype(int);native_hi=np.ceil(box[1]+10).astype(int)
    yy,xx=np.mgrid[native_lo[0]:native_hi[0],native_lo[1]:native_hi[1]]
    patch=coastline(yy,xx,cls,old,local,revised,new,bounds)
    before=cls[yy,xx]<=1
    assert not (patch & (lakes[yy,xx]!=0)).any()
    roles=dict(native=f'drainage_controls/fjords/r13-{i}/revised-shore.npz',mouth=f'water/fjords/r13-{i}/revised-mouth-50m.npz',
               shelf=f'terrain/fjords/r13-{i}/offshore-valley-250m.npz',restart=f'restart/fjords/r13-{i}/revised-grid.json')
    paths={role:work/Path(name).name for role,name in roles.items()}
    np.savez_compressed(paths['native'],origin_yx=native_lo,source_class=cls[yy,xx],wet=patch,changed=(patch!=before))
    mr=(aa>=-12000)&(aa<=12000);mc=(ll>=-12000)&(ll<=12000)
    def tile(dest,rs,cs):
        ix=np.ix_(rs,cs)
        np.savez_compressed(dest,along_m=ll[cs],across_m=aa[rs],wet=wet[ix],bed_m=bed[ix],stage_m=stage[ix],
            native_class=cl[ix],has_valley_bed=owned[ix],axis=line[ix],shore_distance_m=shore[ix].astype('float32'))
    tile(paths['mouth'],np.flatnonzero(mr),np.flatnonzero(mc))
    tile(paths['shelf'],np.arange(0,len(aa),5),np.arange(0,len(ll),5))
    desc=dict(body=i,face_native_yx=face.tolist(),face_bed_m=-170.,marine_stage_m=0.,
        native_to_along_across_m=affine.tolist(),native_revised_window_yxyx=[*native_lo.tolist(),*native_hi.tolist()],
        circled_region_native_yxyx=bounds.tolist(),shore_source_sha256=new['sha256'],shore_registration=reg['revised'],
        original_geo_reference_sha256=file_identity(src)['sha256'],registry_sha256=declared.record()['registry_sha256'],
        supersedes=f'water/fjords/r13-{i}/mouth-controls-250m.npz',products=roles,
        native_blocker_cells_cleared=int((patch & ~before).sum()),native_shore_cells_restored=int((~patch & before).sum()),
        mouth_50m_bed_samples=int(owned[np.ix_(mr,mc)].sum()),shelf_250m_bed_samples=int(owned[coarse].sum()),
        inner_shelf_reach_km=end/1000,lowest_offshore_axis_bed_m=float(np.nanmin(bed[line])),
        engineering=dict(inland_fall_m_per_km=.5,inner_shelf_fall_m_per_km=1.,outer_shoulder_relief_m=20.,
            valley_reference_width_m=width,bank_transition_m=100.,map_edge_tie_native_samples=8),
        axes='Sample centres. Native row/column = [along_m, across_m] @ inverse(native_to_along_across_m) + face_native_yx.',
        footprint='Wet boundary follows the revised map at the circled sites. Fine and shelf beds are finite only on the connected valley swath. Beyond the tile the shelf join remains open.')
    save(paths['restart'],desc)
    return paths,desc

def main(work,out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,4750,1950,8120],root=data)
    reg=load_json(FR/'locate_r1/out/REGISTRATION.json')
    assert file_identity(FR/'REVISED.png')['sha256']==reg['revised']['sha256']
    revised=signed(water_image(FR/'REVISED.png')[0])
    with np.load(data/NATIVE) as z:
        cls,lake=z['cls'],z['lake_id']
    policy=load_json(POLICY); root=Path(policy['destination'])
    work.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    results=[]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        ready=[]
        for i in (1,2):
            folder=Path(tmp)/str(i);folder.mkdir()
            ready.append(make(i,reg,cls,lake,revised,root,folder))
        for paths,d in ready:
            files={d['products'][k]:(p,file_identity(p)) for k,p in paths.items()}
            summary={k:d[k] for k in ('body','face_bed_m','marine_stage_m','inner_shelf_reach_km','native_blocker_cells_cleared','native_shore_cells_restored','products','supersedes')}
            rec=publish(root,f"r13-revised-shore-and-trough-{d['body']}",files,summary,policy,work)
            results.append(dict(**d,release={k:rec[k] for k in ('manifest','sha256')}))
    save(out/'BUILD.json',dict(status='PASS',mouths=results))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'): p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args()
    try:
        main(args.work,args.out)
    except Exception:
        args.out.mkdir(exist_ok=True,parents=True)
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
