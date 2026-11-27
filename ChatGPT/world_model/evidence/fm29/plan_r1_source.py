"""Inspect source-marked fjord roots and signed shore faces in the active LP geography."""
import argparse
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import re
import sys
import traceback

import numpy as np
from scipy import ndimage
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from cearoi_native_geom_v1 import NativeTransform

HERE=Path(__file__).resolve().parent
MODEL=HERE.parents[1]
FJ=HERE.parent/'fj28'
sys.path.insert(0,str(FJ))
from build import FRAME, POLICY, save
from binding import read_verified

def inputs():
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path(load_json(POLICY)['destination'])
    index_file='restart/fjords/s13/network-production-v3.json'
    index=load_json(store/index_file)
    assert file_identity(store/index_file)==load_json(store/'releases/lp-fjord-network-production-v3.json')['files'][index_file]
    assert index['active_registry_sha256']==declared.record()['registry_sha256']
    base=load_json(store/index['geometry_index'])
    ledger=load_json(MODEL/'obligations/records/out/LEDGER.json')['inputs']['partition']
    assert ledger['sha256']==base['partition_sha256']
    with np.load(read_verified(data,ledger)) as z:
        cls,lake=z['cls'],z['lake_id']
    wet=cls<=1
    coast=load_json(store/index['shoreline_index'])
    for block in coast['native_patch_sources']:
        p=store/block['source']
        assert file_identity(p)['sha256']==block['source_sha256']
        with np.load(p) as z:
            y,x=z['origin_yx'];h,w=z['wet'].shape
            wet[y:y+h,x:x+w]=z['wet']
    p=store/index['active_coast_faces']
    assert file_identity(p)['sha256']==coast['active_coast_sha256']
    with np.load(p) as z:
        donor=z['dry_yx'].astype(int);receiver=z['wet_yx'].astype(int)
    labels,_=ndimage.label(wet)
    exterior=np.unique(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1]])
    connected=np.isin(labels,exterior[exterior!=0]);del labels
    is_open=connected[tuple(receiver.T)]
    return data,store,index,base,cls,lake,connected,donor[is_open],receiver[is_open],NativeTransform.from_json(data/FRAME)

def nearest(pt,dry,wet,sy,sx):
    # A native shore consists of finite faces between registered wet and dry cells.
    mids=(dry+wet)*.5
    tangent=np.abs((dry-wet)[:,::-1])
    offset=np.clip(pt-mids,-.5,.5)*tangent
    exact=mids+offset
    dist=np.linalg.norm((pt-exact)*[sy,sx],axis=1)
    k=int(np.argmin(dist))
    return dict(distance_km=float(dist[k]),crossing_native_yx=exact[k].tolist(),
                dry_yx=dry[k].tolist(),marine_yx=wet[k].tolist())

def run(out):
    data,store,index,base,cls,lakes,openwater,dry,wet,tf=inputs()
    p=store/index['receiving_datum']
    assert file_identity(p)==index['active_files'][index['receiving_datum']]
    with np.load(p) as z:
        stages=z['receiving_stage_m'];root=z['root_index']
    root_ids=set(np.unique(root).tolist())
    result=[];groups=Counter()
    for chunk in base['chunks']:
        first=chunk['first'];entries=range(first,first+chunk['count'])
        if not root_ids.intersection(entries):continue
        path=store/f'drainage/fjords/s13/chunks/{first:06d}'
        with gzip.open(path/'attributes.json.gz','rt') as fp:rows=json.load(fp)
        with np.load(path/'geometry.npz') as z:lines=z['native_yx'];starts=z['feature_offsets']
        for j,row in enumerate(rows):
            idx=first+j
            if idx not in root_ids:continue
            line=lines[starts[j]:starts[j+1]]
            pt=line[0];pix=np.floor(pt+.5).astype(int)
            is_sea=stages[idx]==0 or np.isnan(stages[idx])
            if not is_sea or openwater[tuple(pix)]:continue
            sy,sx=tf.step_km(tf.latlon(*pt)[0])
            rec=nearest(pt,dry,wet,sy,sx);tip=nearest(line[-1],dry,wet,sy,sx)
            zone='open_stage' if np.isnan(stages[idx]) else '0m_signed'
            groups[zone]+=1
            depth=row['r136_2c']
            result.append(dict(feature_index=idx,id=row['id'],status=zone,source_xy_class=int(cls[tuple(pix)]),
                first_native_yx=pt.tolist(),last_native_yx=line[-1].tolist(),polyline=line.tolist(),
                coast=rec,last_to_coast=tip,source_metadata=row,family_members=int((root==idx).sum())))
    save(out/'ROOTS.json',dict(status='MEASURED',groups=dict(groups),roots=result))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path)
    args,_=p.parse_known_args();args.out.mkdir(exist_ok=True,parents=True)
    try:run(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
