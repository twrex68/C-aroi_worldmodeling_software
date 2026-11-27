"""Build shore-normal approaches on the five mapped dry banks with insufficient regional freeboard."""
import argparse
import os
from pathlib import Path

import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import gc_km
from world_model.lp_channel_stage_profiles import sample_receiver
from world_model.lp_district_window import execute_binding,SCHEMA
from world_model.lp_drawn_channel_stages import BANK_TARGETS,BANK_SHA256
from world_model.lp_production_store import publish
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from publish import POLICY,save

def main(work,out):
    root=Path(os.environ['CEAROI_ROOT'])
    box=[2349,7123,2357,7130]
    declared.require_inside('lp',box,root=root)
    assert file_identity(root/TRANSFORM)['sha256']==TRANSFORM_SHA
    tf=NativeTransform.from_json(root/TRANSFORM)
    assert file_identity(BANK_TARGETS)['sha256']==BANK_SHA256
    records=load_json(BANK_TARGETS)['affected_dry_native_cells']
    assert len(records)==5
    job=work/'bind'
    request=dict(schema=SCHEMA,operation='bind',native_bbox=box)
    state=execute_binding(request,root,job)
    assert state==execute_binding(request,root,job,resume=True)
    receipt=load_json(job/'journal/commit-000001.json')
    with np.load(job/'journal'/receipt['blob']['path']) as z:
        land=z['land']
        heights=z['northeastern_dry_bank_minimum_m']
        water=z['northeastern_drawn_drain_water_surface_m']
    assert np.isfinite(heights).sum()==5
    cells=[]
    reaches=[]
    lengths=[]
    for row in records:
        dry=np.array(row['dry_native_yx'])
        wet=np.array(row['highest_water_neighbour_yx'])
        d=tuple(dry-box[:2])
        w=tuple(wet-box[:2])
        assert np.abs(dry-wet).sum()==1 and land[d] and not land[w]
        assert heights[d]==row['native_dry_centre_target_m'] and water[w]==row['water_surface_m']
        assert abs((heights[d]-water[w])-0.5)<1e-12
        edge=(dry+wet)/2
        coords=sample_receiver(tf.latlon(*dry),tf.latlon(*edge),1.,0.)
        z=water[w]+(heights[d]-water[w])*coords[:,3]
        z[0],z[-1]=heights[d],water[w]
        assert np.all(np.diff(z)<0) and np.all(z[:-1]>water[w])
        dist=1000*gc_km(coords[:-1,1],coords[:-1,2],coords[1:,1],coords[1:,2])
        np.testing.assert_allclose(dist,np.diff(coords[:,0]),rtol=0,atol=1e-6)
        assert 0<dist[-1]<=50.000001
        reaches.append(np.column_stack([coords[:,:3],z]))
        lengths.append(len(z))
        cells.append([*dry,*wet])
    path=work/'bank-approaches-50m.npz'
    samples=np.concatenate(reaches)
    np.savez_compressed(path,dry_and_water_native_yx=cells,offsets=np.r_[0,np.cumsum(lengths)],
        chainage_m=samples[:,0],lat_deg=samples[:,1],lon_deg=samples[:,2],ground_m_above_sea=samples[:,3])
    with np.load(path) as check:
        assert np.array_equal(check['ground_m_above_sea'],samples[:,3])
    summary=dict(bank_profiles=len(records),stations=len(samples),total_profile_length_m=sum(r[-1,0] for r in reaches),
        freeboard_at_dry_centre_m=.5,scope='Five shore-normal dry profiles ending at the facing channel stage. Between-profile terrain remains for district construction.')
    files={'drainage/24-74/dry-bank-controls.json':(BANK_TARGETS,file_identity(BANK_TARGETS)),
           'terrain/24-74/bank-approaches-50m.npz':(path,file_identity(path))}
    policy=load_json(POLICY)
    result=publish(Path(policy['destination']),'24-74-dry-banks-001',files,summary,policy,work)
    save(out,dict(status='PASS',**result,**summary))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('out','work'):
        p.add_argument('--'+k,required=True,type=Path)
    args,_=p.parse_known_args()
    try:
        main(args.work,args.out)
    except Exception:
        import traceback
        args.out.mkdir(exist_ok=True,parents=True)
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
