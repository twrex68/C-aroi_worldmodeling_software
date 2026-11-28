"""Rebuild the registered plain-ring datum at the southern lake with its actual marine and mountain geography."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_metric_v1 import RADIUS_KM,plains_height_m
from cearoi_native_geom_v1 import NativeTransform
import l3_heights_v12_v1 as calibration
from world_model.evidence.wa33.common import dispatch,write
from world_model.evidence.ro28.region import RANGES,ROUGH,source_summits,sphere,km
from world_model.lp_district_window import RF,INPUTS,grid_window
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.lake_plain_ring import measure_stage
from survey import HERE

def marine_distance(tr,part,wide,yy,xx,port,extra):
    a,b,c,d=wide;box=[a-extra,b-extra,c+extra,d+extra]
    cls=grid_window(part,'cls',box);ids=grid_window(part,'lake_id',box)
    water,_=ndimage.label(np.isin(cls,[0,1])&(ids==0))
    identity=water[tuple(port-np.array(box[:2]))];assert identity>0
    ocean=water==identity;dry=(cls>=4)&(ids==0);edges=[]
    for u,v in [(-1,0),(1,0),(0,-1),(0,1)]:
        y,x=np.where(ocean[1:-1,1:-1]&dry[1+u:cls.shape[0]-1+u,1+v:cls.shape[1]-1+v])
        edges.append(np.column_stack([box[0]+1+y+u*.5,box[1]+1+x+v*.5]))
    faces=np.vstack(edges);tree=cKDTree(sphere(tr,*faces.T))
    return km(tree.query(sphere(tr,yy,xx))[0]),faces

def main(args):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    part=data/INPUTS['partition'][0]
    checked_sha(part,INPUTS['partition'][1])
    checked_sha(data/TRANSFORM,TRANSFORM_SHA)
    tr=NativeTransform.from_json(data/TRANSFORM)
    checked_sha(data/RANGES,'b0f9699de29fa4acbe51992a20bccb1acf743b8f7fb07ea2271bac5846a670eb')
    checked_sha(data/ROUGH,'e056cb2f39581ef7ebf73806836558e829b36164dddd58f8bb2baaa47196cffb')
    checked_sha(data/(RF+'authored_lone_classes_v1.json'),'81aaa28eed237c44dbbf6b961d5eb0f7573a9a7104d37ca77c01e804731e50d7')
    checked_sha(data/(RF+'lone_tier_thresholds_v1.json'),'c9a90b73fd0702b1b36681df0ee4615ca1ba53106c44d0ce75b43715a4fd4e01')
    checked_sha(data/(RF+'ranges_20260918_v3/lp_ranges.json'),'34ed60e44641c060e727b2e0df86dc0b1f9748df0ec6feb153860f892440c79f')

    js=load_json(HERE/'survey_r3/out/GEOGRAPHY.json')
    with np.load(HERE/'survey_r3/out/SOUTH.npz') as f:
        box=f['bbox'];body=f['lake'];ring=f['ring'];area=f['ring_area'];cl=f['cls'];ids=f['lake_ids'];geology=f['geology'];route=f['route']
    assert not geology[ring].any() and not geology[tuple((route-box[:2]).T)].any(), 'Painted geology requires its own source-height rule'
    a,b,c,d=box;pad=200;wide=[a-pad,b-pad,c+pad,d+pad];declared.require_inside('lp',wide,root=data)
    roi=np.s_[pad:-pad,pad:-pad];port=np.array(js['lake_ports']['sea_witness_yx'])
    yy,xx=np.indices((wide[2]-wide[0],wide[3]-wide[1]),np.int32)
    yy+=wide[0]
    xx+=wide[1]
    cls=grid_window(part,'cls',wide)
    lid=grid_window(part,'lake_id',wide)
    rid=grid_window(data/RANGES,'range_id',wide)
    rough=grid_window(data/ROUGH,'region_id',wide)
    coast,faces=marine_distance(tr,part,wide,yy,xx,port,420)
    lat,_=tr.latlon(yy,xx)
    spacing=tr.mean_step_km(float(np.median(lat)))
    # The approved Derivation 11 is independently rerun on current native marine geography.
    # Only the narrow ordinary coast is tapered to zero, protecting the separate 50 m coastal constructor.
    reg=plains_height_m(coast)*np.clip(coast/90.,0.,1.)
    with np.load(data/RANGES) as z:
        raw=z['lone_mnt']|z['amb_mnt']
    labels,_=ndimage.label(raw,structure=np.ones((3,3)))
    area_by=np.bincount(labels.ravel())
    labelwin=labels[wide[0]:wide[2],wide[1]:wide[3]].copy()
    del labels,raw
    lead,cap=source_summits(data,tr,wide,labelwin,area_by,cls,reg,rid,spacing)
    range_ink=(cls==4)&(rid>0)
    if range_ink.any():
        dist,near=ndimage.distance_transform_edt(~range_ink,sampling=spacing,return_indices=True)
        mag=np.zeros(max(cap)+1)
        for k,v in cap.items():
            mag[k]=np.clip(calibration.APPROACH_FRAC*v,calibration.APPROACH_MIN,calibration.APPROACH_MAX)
        approach=mag[rid[tuple(near)]]-calibration.APPROACH_SLOPE*dist
        reg=np.maximum(reg,approach)
    # The current painted class map is tested at the ring and at the selected route before use.
    relief=np.maximum(0,np.where(np.isfinite(lead),lead-reg,0))
    support=((cls==5)|(cls==6))&np.isfinite(lead)
    sig=60./np.asarray(spacing)
    wt=ndimage.gaussian_filter(support.astype(float),sig,truncate=4.)
    env=np.divide(ndimage.gaussian_filter(np.where(support,relief,0.),sig,truncate=4.),wt,
                  out=np.zeros_like(reg),where=wt>1.e-10)
    membership=np.clip(ndimage.distance_transform_edt(rough==6,sampling=spacing)/30.,0.,1.)
    # Center the regional ridge relief at the registered mean. Fine terrain retains a 0.45 envelope.
    hill=.25*env*membership*(1.-np.clip(.15*(lat-55)/29.9,0,.15))

    # R123/124 raise mountain-surrounded source terrain around the lake where the measured envelope requires it.
    interior=(ndimage.uniform_filter(np.isin(cls,[4,5]).astype(np.float32),33)>=.35)&(cls==12)&(lid==0)
    inside=np.argwhere(interior[roi])
    crown=np.isin(cls,[4,5])&np.isfinite(lead)
    cp=np.argwhere(crown)
    coarse=np.zeros(reg.shape)
    if len(cp) and len(inside):
        tree=cKDTree(sphere(tr,cp[:,0]+wide[0],cp[:,1]+wide[1]))
        target=sphere(tr,inside[:,0]+a,inside[:,1]+b)
        crown_heights=lead[crown]
        for start in range(0,len(inside),200):
            rows=tree.query_ball_point(target[start:start+200],2*np.sin(40./(2*RADIUS_KM)))
            for (v,w),r in zip(inside[start:start+200],rows):
                if r:
                    crest=np.percentile(crown_heights[r],90)
                    coarse[pad+v,pad+w]=np.interp(crest,[3000.,4500.],[1250.,3000.])
    ground=np.maximum(reg+hill,coarse)

    z=ground[roi].copy();dry=(cl>=4)&(ids==0);edge=ndimage.binary_dilation(body)&dry
    assert dry[ring].all()
    ar=np.ones(z.shape);ar[ring]=area
    stage=measure_stage(ring,z,ar)['lake_stage_m']
    distance=ndimage.distance_transform_edt(~body,sampling=spacing)
    taper=np.clip(1.-distance/16.,0.,1.)*dry
    for _ in range(120):
        bank=np.maximum(0.,stage+2.-z)*taper
        bank[edge]=np.maximum(0.,stage+2.-z[edge])
        adapted=z+bank
        head=measure_stage(ring,adapted,ar)
        next_stage=head['lake_stage_m']
        if abs(next_stage-stage)<1.e-9:break
        stage=next_stage
    else:raise ValueError('Southern land and shore iteration did not converge')
    assert np.min(adapted[edge])-next_stage>1.999 and next_stage>0
    r,k=np.where(ring)
    other,_=marine_distance(tr,part,wide,r+a,k+b,port,515)
    np.testing.assert_allclose(other,coast[roi][ring],rtol=0,atol=1.e-7)
    np.savez_compressed(args.out/'REGION.npz',bbox=box,regional=adapted,ring_yx=np.column_stack([r+a,k+b]),area=area,ring_z=adapted[ring],head=next_stage)
    write(args.out/'DATUM.json',dict(status='PASS',edge=js['edge'],lake=js['water_body'],measurement=head,
        applied_raised_interior_ring_cells=int(np.sum(interior[roi][ring])),minimum_bank_freeboard_m=float(np.min(adapted[edge])-next_stage),
        max_shore_fit_m=float(bank.max()),marine_faces=len(faces),coastal_distance_bounds_km=np.percentile(other,[0,100]).tolist(),
        inherited_regional_equations=file_identity(Path(__file__).resolve().parent.parent/'ro28/region.py'),
        source_ports=js['lake_ports'],packed=file_identity(args.out/'REGION.npz'),registry=declared.record()['registry_sha256']))

if __name__=='__main__':dispatch(main)
