"""Measure the southeastern R13 outer marine corridor on the corrected native coast, through the candidate slope."""
import argparse
import json
import os
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from cearoi_native_geom_v1 import NativeTransform

HERE=Path(__file__).resolve().parent
EV=HERE.parent
NATIVE='v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz'
TRANSFORM='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'

def frame(store):
    meta=load_json(store/'restart/fjords/r13-2/revised-grid.json')
    with np.load(store/meta['products']['shelf']) as f:
        across,along=f['across_m'],f['along_m']
        fine=f['bed_m'][:,-1].copy()
        axis=f['axis'];height=f['bed_m'];water=f['stage_m']
        end=np.array([along[-1],float(np.median(across[axis[:,-1]]))])
        js=np.where(along>=along[-1]-4000)[0]
        c=np.array([np.median(across[axis[:,j]]) for j in js])
        slope=float(np.polyfit(along[js]-end[0],c-end[1],1)[0])
    tangent=np.array([1.,slope])/np.hypot(1,slope)
    lateral=np.array([-tangent[1],tangent[0]])
    return meta,across,fine,end,tangent,lateral
def wet_at(data,store,station,across):
    meta,_,_,origin,t,d=frame(store)
    nat=(origin+station[...,None]*t+across[...,None]*d)@np.linalg.inv(meta['native_to_along_across_m'])+meta['face_native_yx']
    p=np.floor(nat+.5).astype(np.int32);y,x=p.transpose(2,0,1)
    assert y.min()>=0 and x.min()>=0 and y.max()<7572 and x.max()<8192,(y.min(),y.max(),x.min(),x.max())
    with np.load(data/NATIVE) as z:
        cls=z['cls'][y,x]
        lake=z['lake_id'][y,x]
    wet=(cls<=1)&(lake==0)
    for i in (1,2):
        info=load_json(store/f'restart/fjords/r13-{i}/revised-grid.json')
        with np.load(store/info['products']['native']) as z:
            lo=z['origin_yx'];mask=z['wet'];yy=y-lo[0];xx=x-lo[1]
            take=(yy>=0)&(xx>=0)&(yy<mask.shape[0])&(xx<mask.shape[1])
            wet[take]=mask[yy[take],xx[take]]
    return wet,nat
def main(out):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    tr=NativeTransform.from_json(data/TRANSFORM)
    # Candidate distances are survey limits. None is a preexisting shelf-break control.
    chain=np.arange(-10000,350001,500)
    width=np.arange(-80000,80001,500)
    s,b=np.meshgrid(chain,width)
    wet,native=wet_at(data,store,s,b)
    clear=distance_transform_edt(np.pad(wet,1,constant_values=False))[1:-1,1:-1]*500-250
    diag=[]
    for km in (0,20,40,60,80,100,120,150,175,186,200,210,230,250,275,300):
        j=int(np.argmin(abs(chain-km*1000)));mid=len(width)//2
        lat,lon=tr.latlon(*native[mid,j]);z=np.flatnonzero(wet[:,j])
        diag.append(dict(ahead_km=km,wet=bool(wet[mid,j]),bank_clearance_m=float(clear[mid,j]),
                         cross_wet_sample_fraction=float(len(z)/len(width)),lat=float(lat),lon=float(lon)))
    grid=out/'GEOGRAPHY.npz';np.savez_compressed(grid,chain_m=chain,cross_m=width,wet=wet,clearance_m=clear)
    (out/'SURVEY.json').write_text(json.dumps(dict(status='PASS',registry=declared.record()['registry_sha256'],stations=diag,
             installed_face_km=24,geographic_boundaries={'xmin':float(native[...,1].min()),'xmax':float(native[...,1].max()),
             'ymin':float(native[...,0].min()),'ymax':float(native[...,0].max())},survey=file_identity(grid)),indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
