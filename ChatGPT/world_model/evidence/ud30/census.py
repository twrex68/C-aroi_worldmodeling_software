"""Bind the P9 hill-valley to current native terrain, real summit support and its east shore."""
import argparse
import json
import os
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_metric_v1 import plains_height_m
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_district_window import INPUTS, grid_window, RF
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from world_model.lp_isthmus_valley import BOX, fin_rise
from world_model.lp_mega_rivers import native_window, REFERENCE
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
sys.path.insert(0,str(EV/'ro28'))
from region import source_summits, sphere, km, RANGES, ROUGH

def save(path, data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def cli(fn):
    import traceback
    p=argparse.ArgumentParser()
    for name in ('root','work','out'):
        p.add_argument('--'+name,required=True,type=Path)
    v=p.parse_args()
    v.out.mkdir(exist_ok=True,parents=True)
    try:
        fn(v.work,v.out)
    except Exception:
        (v.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise

def bind(work,out,whole_hills=False):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    commit=EV/'pi27/build_r3/out/0f/journal/commit-000001.json'
    state=load_json(commit); provenance=state['state']
    asset=commit.parent/state['blob']['path']
    checked_sha(asset,state['blob']['sha256'])
    with np.load(asset) as z:
        route=z['raw_route_yx']; valid=np.isfinite(z['surface_m']) & ~z['original_ocean']
        assert not (valid&(z['range_mask']|z['r124_interior'])).any()
        basin=z['source_basin']
    assert list(route[0])==[6577,3406] and list(route[-1])==[6550,3453]
    extent=route
    if whole_hills:
        extent=np.vstack((np.argwhere(valid)+BOX[:2],route))
    bbox=[*(extent.min(axis=0)-(1 if whole_hills else 6)).tolist(),
          *(extent.max(axis=0)+(2 if whole_hills else 7)).tolist()]
    a,b,c,d=bbox; ya,xa=BOX[:2]
    cut=np.s_[a-ya:c-ya,b-xa:d-xa]
    valid=valid[cut].copy();basin=basin[cut].copy()
    mask,_=AcceptedPlains().window(bbox)
    valid &= ~mask['accepted_level_plain']
    river, _=native_window(HERE.parents[3],REFERENCE,bbox)
    guide=river['mega_river_guide']
    valid&=~ndimage.binary_dilation(guide,iterations=1)
    plans=load_json(EV/'co28/plan_r1/out/TILES.json')
    boxes=[r['box'] for r in plans['existing']]+[r['native_bbox'] for r in plans['tiles']]
    boxes.extend(r['native_bbox'] for r in load_json(EV/'dl29/census_r1/out/TILES.json')['tiles'])
    possible=[box for box in boxes if box[0]<c and a<box[2] and box[1]<d and b<box[3]]
    for u,v,w,x in possible:valid[max(a,u)-a:min(c,w)-a,max(b,v)-b:min(d,x)-b]=False
    assert valid[tuple((route[:-1]-[a,b]).T)].all(),'Conflicting native route ownership'
    tr=NativeTransform.from_json(root/TRANSFORM);checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    dy,dx=tr.mean_step_km(float(tr.latlon((a+c)/2,(b+d)/2)[0]));step=np.array([dy,dx])
    margin=np.ceil(280/step).astype(int);wide=[int(a-margin[0]),int(b-margin[1]),int(c+margin[0]),int(d+margin[1])]
    widecut=np.s_[margin[0]:margin[0]+c-a,margin[1]:margin[1]+d-b]
    yy,xx=np.indices((wide[2]-wide[0],wide[3]-wide[1]));yy+=wide[0];xx+=wide[1]
    part=root/INPUTS['partition'][0]; checked_sha(part,INPUTS['partition'][1])
    for rel,digest in [(RANGES,provenance['sources'][RANGES]),(ROUGH,provenance['sources'][ROUGH]),
            (RF+'authored_lone_classes_v1.json','81aaa28eed237c44dbbf6b961d5eb0f7573a9a7104d37ca77c01e804731e50d7'),
            (RF+'lone_tier_thresholds_v1.json','c9a90b73fd0702b1b36681df0ee4615ca1ba53106c44d0ce75b43715a4fd4e01'),
            (RF+'ranges_20260918_v3/lp_ranges.json','34ed60e44641c060e727b2e0df86dc0b1f9748df0ec6feb153860f892440c79f')]:
        checked_sha(root/rel,digest)
    cls=grid_window(part,'cls',wide);lake=grid_window(part,'lake_id',wide)
    ranges=grid_window(root/RANGES,'range_id',wide)
    region=grid_window(root/ROUGH,'region_id',wide)
    ocean=(cls==0)&(lake==0)
    labels,_=ndimage.label(ocean)
    label=labels[tuple(route[-1]-wide[:2])];assert label>0
    marine=labels==label
    dry=(cls>=4)&(lake==0);faces=[]
    for v,u in ((0,1),(0,-1),(1,0),(-1,0)):
        rr,cc=np.where(marine[1:-1,1:-1]&dry[1+v:cls.shape[0]-1+v,1+u:cls.shape[1]-1+u])
        faces.extend(zip(wide[0]+1+rr+v/2,wide[1]+1+cc+u/2))
    faces=np.array(faces)
    coast=km(cKDTree(sphere(tr,*faces.T)).query(sphere(tr,yy,xx))[0])
    base=plains_height_m(coast)*np.clip(coast/90,0,1)
    with np.load(root/RANGES,allow_pickle=False) as z:
        labeled,_=ndimage.label(z['lone_mnt']|z['amb_mnt'],structure=np.ones((3,3)))
    counts=np.bincount(labeled.ravel())
    local=labeled[wide[0]:wide[2],wide[1]:wide[3]].copy();del labeled
    lead,_=source_summits(root,tr,wide,local,counts,cls,base,ranges,(dy,dx))
    supp=((cls==5)|(cls==6))&np.isfinite(lead)
    weights=ndimage.gaussian_filter(supp.astype(float),60/step,mode='constant')
    env=ndimage.gaussian_filter(np.where(supp,np.maximum(0,lead-base),0),60/step,mode='constant')/np.maximum(weights,1e-30)
    # Original P9 carver supplies the membership and fin direction. Rescale its
    # targets with the freshly rebuilt height envelope, retaining the actual membership.
    with np.load(asset) as z:
        membership=z['membership'][cut]
    earth=tr.latlon(yy[widecut],xx[widecut])[0]
    env=env[widecut]*membership*(1-np.clip(.15*(earth-55)/29.9,0,.15))
    stored=out/'CONTROLS.npz'
    np.savez_compressed(stored,route=route,valid=valid,source=basin,water=marine[widecut],
        expected_plain_m=base[widecut],envelope_m=env,membership=membership,
        cls=cls[widecut],range_id=ranges[widecut],near_ocean_km=coast[widecut])
    assert (cls[widecut][valid]==12).all() and not ranges[widecut][valid].any()
    save(out/'GEOGRAPHY.json',dict(native_bbox=bbox,spacing_km=step.tolist(),axis=provenance['range_axis_yx'],
        route_sha=file_identity(asset),regional_inputs=provenance['sources'],regional_support_bbox=wide,
        source_core_components=int(np.unique(local[cls==5]).size),source_hill_cells=int((cls==6).sum()),
        head_coast_distance_km=float(coast[tuple(route[0]-wide[:2])]),
        source_design_plain_m=float(base[tuple(route[0]-wide[:2])]),envelope_min_max_m=[float(env[valid].min()),float(env[valid].max())],
        shore_yx=route[-1].tolist(),source_yx=route[0].tolist(),native_eligible=int(valid.sum()),
        excluded_plain_cells=int(mask['accepted_level_plain'].sum()),overlapping_earlier_rectangles=possible,
        marked_river_cells=int(guide.sum()),marked_river_fields=list(river),controls=file_identity(stored),
        eligible_original_source_cells=int((valid&basin).sum()),registry=declared.record()['registry_sha256']))

if __name__=='__main__':cli(bind)
