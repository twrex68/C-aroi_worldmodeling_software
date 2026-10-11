"""Extract read-only registered native topology for approved estuary queries."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from carrand_falls_terrain_reader_v1 import FallsTerrain
import inspect_carrand_source_support_v1 as crops
PROFILE=PKG/'profiles/carrand_estuary_native_support_v1.json'
def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    approval=load_json(ROOT/p['inputs']['approval']['path']);assert approval['approved']
    assert file_identity(ROOT/approval['payload']['path'])['sha256']==approval['payload']['sha256']
    with np.load(ROOT/approval['payload']['path'],allow_pickle=False) as z:e=z['east_km'];n=z['north_km']
    f=FallsTerrain(ROOT/p['inputs']['falls_terrain']['path']);ee,nn=np.meshgrid(e,n);y,x=f._native(ee,nn)
    b=[int(np.floor(y.min()))-3,int(np.ceil(y.max()))+4,int(np.floor(x.min()))-3,int(np.ceil(x.max()))+4]
    cls=crops.member_crops(ROOT/p['inputs']['partition']['path'],'cls',[b])[0]
    lake=crops.member_crops(ROOT/p['inputs']['partition']['path'],'lake_id',[b])[0]
    native=np.isin(cls,[0,1,2])|(lake>0);before=native.copy()
    outlet=load_json(ROOT/p['inputs']['outlet']['path']);oy,ox=outlet['patch']['native_origin_yx']
    with np.load(ROOT/p['inputs']['patch']['path'],allow_pickle=False) as q:patch=q['wet_after']
    ya,yb=max(b[0],oy),min(b[1],oy+patch.shape[0]);xa,xb=max(b[2],ox),min(b[3],ox+patch.shape[1])
    if ya<yb and xa<xb:native[ya-b[0]:yb-b[0],xa-b[2]:xb-b[2]]=patch[ya-oy:yb-oy,xa-ox:xb-ox]
    payload=report.parent/'CARRAND_ESTUARY_NATIVE_SUPPORT_v1.npz'
    with payload.open('xb') as out:np.savez_compressed(out,native_bbox=np.array(b,np.int32),native_wet=native,cls=cls,lake_id=lake)
    control=dict(schema='carrand-estuary-native-support-v1',passed=True,inputs=p['inputs'],payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),native_bbox=b,shape=list(native.shape),changed_by_approved_open_channel_patch=int(np.count_nonzero(native!=before)),scope='Native topology only, including the author-approved open-channel patch. No new coastline or water-level claim; fine island masks must retain precedence.')
    write_new_json(report.parent/'CARRAND_ESTUARY_NATIVE_SUPPORT_v1.json',control);write_new_json(report,control)
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(crops.__file__),Path(__file__).with_name('carrand_falls_terrain_reader_v1.py'))))
