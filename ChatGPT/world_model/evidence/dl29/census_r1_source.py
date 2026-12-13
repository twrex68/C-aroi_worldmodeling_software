"""Find contiguous reviewed ordinary-plain coast on the three previously unbuilt shoreline bearings."""
import argparse
from collections import Counter
import math
import os
from pathlib import Path
import traceback

import numpy as np
from scipy import ndimage
import cearoi_metric_v1 as planet
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_district_window import INPUTS
from world_model.lp_level_plain_bindings import AcceptedPlains, MASKS
from world_model.lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
import json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
WHOLE=[0,0,7572,8192]
DIRECTIONS={'N':(-1,0),'S':(1,0),'W':(0,-1),'E':(0,1)}
CENSUS_SHA='c026983756b5932b7b5f69d9124385b4f8151075df1763418e2482de743c677e'
POLICY=EV/'rg28/EXTERNAL_RETENTION.json'

def save(path,doc):
    path.write_text(json.dumps(doc,allow_nan=False,indent=2)+'\n',encoding='utf-8')

def run(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=root)
    store=Path(load_json(POLICY)['destination'])
    part=root/INPUTS['partition'][0]
    checked_sha(part,INPUTS['partition'][1]);checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    tr=NativeTransform.from_json(root/TRANSFORM)
    with np.load(part) as src:
        cls=src['cls'];lid=src['lake_id']
    water=(cls==0)&(lid==0)
    active=load_json(store/'restart/fjords/s13/network-d120.json')
    # Honour the corrected D120 shore while retaining the distinction between ocean and inland water.
    for p in active['native_patch_sources']:
        path=store/p['source'];checked_sha(path,p['source_sha256'])
        with np.load(path) as patch:
            y,x=patch['origin_yx'];wet=patch['wet'];h,w=wet.shape
            area=water[y:y+h,x:x+w]
            area[patch['changed']]=wet[patch['changed']]
    comp,_=ndimage.label(water);anchor=(2336,7136)
    assert comp[anchor]>0
    marine=comp==comp[anchor]
    del water,comp
    fields=AcceptedPlains();mpath=EV.parent/MASKS[0]
    checked_sha(mpath,MASKS[1])
    with np.load(mpath) as f:
        masks=dict(zip(map(tuple,f['block_yx']),f['cells'],strict=True))
    previous=EV/'co28/plan_r1/out/TILES.json'
    checked_sha(previous,CENSUS_SHA)
    p=load_json(previous)
    boxes=[row['box'] for row in p['existing']]+[row['native_bbox'] for row in p['tiles']]
    for file in sorted((store/'restart/coastal-batches').glob('coastal-catchments-*.json')):
        if file.stem.endswith('-checks'):continue
        boxes.extend(r['native_bbox'] for r in load_json(file))
    boxes.append(load_json(EV/'ba28/plan_r2/out/FRAME.json')['box'])
    boxes.append([2348,7123,2358,7132])
    boxes.extend(r['native_bbox'] for r in load_json(EV/'fb28/export_r1/out/PUBLISHED.json')['spatial_units'])
    # The northern fjord packet is under active construction. Leave its complete native latitude band
    # and a 100-row buffer for the long shore joins and the 15 km-wide excavations.
    limits=load_json(EV/'fj28/build_r3/out/BUILD.json')['feature_native_bounds']
    south_limit=math.ceil(limits[2])+100
    boxes.append([0,0,south_limit,cls.shape[1]])
    occupied=np.zeros(cls.shape,bool)
    for a,b,c,d in boxes:occupied[a:c,b:d]=True
    old_count=len(boxes)
    rows=[];faces_seen=Counter();chosen=Counter()
    for key,spec in sorted(fields.blocks.items()):
        top,left,bottom,right=spec['bbox_yx']
        land=masks[key]==1
        window=np.s_[top:bottom,left:right]
        assert land.shape==cls[window].shape
        assert np.all(cls[window][land]==12) and not np.any(lid[window][land])
        lat0,lon0=tr.latlon(top-.5,left-.5)
        lat1,lon1=tr.latlon(top+.5,left+.5)
        south=tr.latlon(bottom-.5,left-.5)[0]
        latitude=max(south,min(lat0,0.))
        sy=abs(lat1-lat0)*planet.KM_PER_DEG
        sx=abs(lon1-lon0)*planet.KM_PER_DEG*math.cos(math.radians(latitude))
        sub_y,sub_x=math.ceil(sy/.05),math.ceil(sx/.05)
        for shore,(v,u) in DIRECTIONS.items():
            if min(top+v,left+u)<0 or bottom+v>cls.shape[0] or right+u>cls.shape[1]:continue
            contact=land & marine[top+v:bottom+v,left+u:right+u]
            faces_seen[shore]+=int(contact.sum())
            if not contact.any():continue
            normal_km=sy if v else sx
            tangential_km=sx if v else sy
            # Long runs first within each width prevent one-cell corners from consuming a complete frontage.
            for km in (9.,6.,4.5):
                depth=max(1,int(km/normal_km))
                candidates={}
                for yr,xr in zip(*np.nonzero(contact)):
                    y,x=int(yr),int(xr)
                    rr=y-v*np.arange(depth)
                    cc=x-u*np.arange(depth)
                    if rr.min()<0 or cc.min()<0 or rr.max()>=land.shape[0] or cc.max()>=land.shape[1]:continue
                    if not np.all(land[rr,cc]) or occupied[top+rr,left+cc].any() or occupied[top+y+v,left+x+u]:continue
                    fixed=(top+y if v else left+x); t=left+x if v else top+y
                    candidates.setdefault(fixed,[]).append(t)
                for axis,values in candidates.items():
                    values=sorted(values)
                    for group in np.split(values,np.flatnonzero(np.diff(values)>1)+1):
                        if len(group)*tangential_km<4.5:continue
                        lo,hi=int(group[0]),int(group[-1])+1
                        ends=[axis,axis-(depth-1)*(v or u),axis+(v or u)]
                        allnorm=[min(ends),max(ends)+1]
                        box=[allnorm[0],lo,allnorm[1],hi] if v else [lo,allnorm[0],hi,allnorm[1]]
                        a,b,c,d=box
                        if occupied[a:c,b:d].any():continue
                        if not (top<=a and left<=b and c<=bottom and d<=right):continue
                        shape=[(depth*sub_y+1),(hi-lo)*sub_x] if v else [(hi-lo)*sub_y,(depth*sub_x+1)]
                        if min(shape)<80:continue
                        assert np.all(marine[axis+v,lo:hi] if v else marine[lo:hi,axis+u])
                        occupied[a:c,b:d]=True
                        ident=f'front-{shore}-{axis}-{lo}-{hi}'
                        rows.append(dict(id=ident,block=spec['id'],district=spec['district'],shore=shore,
                            normal_native=axis,tangent_start=lo,tangent_stop=hi,depth_native=depth,
                            subdivision_yx=[sub_y,sub_x],native_bbox=box,shape=shape))
                        chosen[shore]+=1
    assert len({r['id'] for r in rows})==len(rows)
    save(out/'TILES.json',dict(tiles=rows,by_shore=chosen,source_faces=faces_seen,
        original_protected_windows=old_count,northern_reservation_native_row=south_limit,prior_coasts_sha256=CENSUS_SHA,
        current_reg_sha256=declared.record()['registry_sha256'],current_coast_sha256=file_identity(store/'restart/fjords/s13/network-d120.json')['sha256'],
        accepted_source=MASKS[1],native_partition_sha256=INPUTS['partition'][1],marine_anchor=list(anchor),
        marine_component_cells=int(marine.sum()),total_sample_positions=sum(math.prod(r['shape']) for r in rows)))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path)
    args,_=p.parse_known_args();args.out.mkdir(exist_ok=True,parents=True)
    try:run(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
