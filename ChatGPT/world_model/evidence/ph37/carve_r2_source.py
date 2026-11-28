"""Recover the closed first sector packet and regenerate its interrupted stream-control packet."""

import os
from pathlib import Path
import tempfile
from zipfile import ZipFile

import numpy as np

from world_model.evidence.ht35.landform import fine_fields
from world_model.evidence.ph37.carve import erode_shape, load_controls, SECTORS
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    previous=load_json(HERE/'carve_r1_owner.result.json')
    assert previous['state']=='DISK_LIMIT' and previous['accounting']['active_processes']==0
    original=HERE/'carve_r1/w/tmp4gytz8hf/sector.npz'
    identity=file_identity(original)
    assert identity['sha256']=='41a712827831e089f8c63a0fcdbde8ed51a61e01c4c4a57c735378f991e87ee1'
    assert file_identity(HERE/'carve_r1_source.py')==file_identity(HERE/'carve.py')
    with ZipFile(original) as packet:assert packet.testzip() is None
    fields,key=load_controls(store)
    box=fields['bbox'];dry=fields['dry'];end=fields['terminal'];step=fields['step_km'];bg=fields['background']
    declared.require_inside('lp',box.tolist(),root=root)
    h,w=map(int,fields['subdivision']);p=np.argwhere(dry|end)+box[:2];sea=end[tuple((p-box[:2]).T)]
    stop=np.linspace(0,len(p),SECTORS+1).astype(int)[1]
    compare=np.unique(np.r_[0,1,4,stop//8,stop//4,stop//2,stop*3//4,stop-1])
    with np.load(original) as packet:
        np.testing.assert_array_equal(packet['indices'],np.arange(stop))
        np.testing.assert_array_equal(packet['coords'],p[:stop])
        height=packet['height']
    assert height.shape==(stop,h,w) and np.isfinite(height).all()
    origin=float(fields['terminal_ground']);assert height.min()>=origin
    row,col=np.indices(dry.shape)+box[:2,None,None]
    receiver=p[sea][0]
    coast=np.minimum(fields['coast_km'],np.hypot((row-receiver[0])*step[0],(col-receiver[1])*step[1]))
    void=np.zeros(dry.shape,float)
    z,_,summary,net=fine_fields(p,sea,fields['hill_share'],void,void,bg,coast,step,box,h,w,compare,chart_datum=origin)
    z+=origin
    erode_shape(z,p,compare,fields,net,origin,(h,w))
    np.testing.assert_array_equal(z,height[compare])
    name=f'restart/hill-country/19-58-and-19-59-{key}/pregrade-1.npz'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder);curves=tmp/'valleys.npz'
        np.savez_compressed(curves,start_yx_km=net[0],end_yx_km=net[1],start_bed_m=net[2],end_bed_m=net[3],
                            start_area_age_development_width_depth=net[4],end_area_age_development_width_depth=net[5])
        files={name:(original,identity),f'drainage/hill-country/19-58-and-19-59-{key}/curved-tributaries.npz':(curves,file_identity(curves))}
        receipt=publish(store,f'lp-d111-paired-hills-{key}-sector-1',files,
                        dict(terrain='LP-E025 D-111 / LP-1 R102 rocky outskirts',part=0,parts=SECTORS),policy,tmp)
    write(args.out/'CARVED.json',dict(status='PASS',source_key=key,index=0,restart=name,identity=identity,
          release=receipt,range_m=[float(height.min()),float(height.max())],curved_streams=summary,
          recovered_exact_arrays=len(compare)*h*w,original_owner=previous['state']))


if __name__=='__main__':
    dispatch(main)
