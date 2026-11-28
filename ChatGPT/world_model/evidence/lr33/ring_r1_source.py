"""Build complete named-lake ring controls against the approved signed footprints and four stages."""
import argparse
import json
import os
import traceback
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.ro28.region import sphere,km
from world_model.lake_plain_ring import plain_ring
from world_model.lp_district_window import INPUTS,grid_window
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
ROOT=HERE.parents[3]


def body_grid(ref,payload,pad):
    y0,x0=ref['origin_yx']
    h,w=ref['shape']
    shape=(h+2*pad,w+2*pad)
    body=np.zeros(shape,bool)
    body[payload['cell_y']+pad,payload['cell_x']+pad]=True
    assert int(body.sum())==ref['cells']
    return body,np.array([y0-pad,x0-pad,y0+h+pad,x0+w+pad])


def face_centres(body,origin):
    result=[]
    a=body[1:-1,1:-1]
    for dy,dx in [(1,0),(0,1),(-1,0),(0,-1)]:
        other=body[1+dy:body.shape[0]-1+dy,1+dx:body.shape[1]-1+dx]
        yy,xx=np.where(a & ~other)
        result.append(np.column_stack((yy+1+dy/2,xx+1+dx/2))+origin)
    return np.vstack(result)


def main(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    sources=load_json(EV/'bn26/probe_r2/out/GEOMETRY.json')['source_records']
    accepted=load_json(EV.parent/'profiles/carrand_named_lake_beds_approval_v1.json')
    stage=load_json(EV/'hv27/current_r1/out/CURRENT_READBACK.json')['lakes']
    tr=NativeTransform.from_json(root/TRANSFORM)
    assert file_identity(root/TRANSFORM)['sha256']==sources['registration']['sha256']
    partition=root/INPUTS['partition'][0]
    assert file_identity(partition)['sha256']==INPUTS['partition'][1]
    rows=[]
    roster=[]
    for lake in accepted['accepted_lakes']:
        name=lake['lake']
        ref=sources[name]
        src=root/ref['path']
        assert file_identity(src)['sha256']==ref['sha256']==lake['payload']['sha256']
        with np.load(src,allow_pickle=False) as z:
            body,box=body_grid(ref,z,28)
            reduced,smaller=body_grid(ref,z,16)
        cls=grid_window(partition,'cls',box)
        ids=grid_window(partition,'lake_id',box)
        plain=(cls==12)&(ids==0)
        ring=plain_ring(body,plain,12)
        np.testing.assert_equal(ring[12:-12,12:-12],plain_ring(reduced,plain[12:-12,12:-12],12))
        yy,xx=np.where(ring)
        pos=np.column_stack((yy,xx))+box[:2]
        faces=face_centres(body,box[:2])
        shore_tree=cKDTree(sphere(tr,*faces.T))
        chord=shore_tree.query(sphere(tr,*pos.T))[0]
        d=km(chord)
        assert np.all(d>0)
        lat,_=tr.latlon(*pos.T)
        area=tr.cell_area_km2(lat)
        z=float(stage[name]['shoreline_m'])
        mean=float(stage[name]['plain_mean_m'])
        assert abs(mean-z-35.)<1e-9
        # The regional response rises from the fixed shore and levels inland.
        # Its length is set by the physical area-weighted extent of this lake's ring.
        length=float(np.average(d,weights=area))
        g=-np.expm1(-d/length)
        amplitude=(mean-z)/np.average(g,weights=area)
        height=z+amplitude*g
        assert abs(np.average(height,weights=area)-mean)<1e-9
        rows.append(pos)
        np.savez_compressed(out/(name+'.npz'),native_yx=pos.astype(np.int32),area_km2=area,shore_distance_km=d,
                            regional_height_m=height,faces=faces)
        roster.append(dict(lake=name,area_km2=float(area.sum()),native_positions=len(pos),stage_m=z,
                  ring_mean_m=mean,length_km=length,amplitude_m=amplitude,shore_faces=len(faces),
                  ring_width_native=12,bed_identity=lake['payload'],regional=file_identity(out/(name+'.npz'))))
    keys=np.concatenate(rows)
    unique,counts=np.unique(keys,axis=0,return_counts=True)
    report=dict(status='PASS',registry=declared.record()['registry_sha256'],lakes=roster,
                ring_positions=len(keys),distinct_positions=len(unique),overlap_positions=int((counts>1).sum()),
                use='Regional response for the surrounding plain only. The full 50 m area-weighted ring mean remains a production check. Specific morphology, named features and water controls govern their own cells.')
    (out/'RINGS.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
