"""Verify every missing-ring export identity, geometry and readable array schema."""
import gc
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    plan=load_json(bound(cfg['inputs']['plan']));rows=[];checks={};schema=None;size=0
    expected={t['id']:t for t in plan['tiles']};seen=set()
    for part in cfg['parts']:
        receipt=load_json(bound(part['receipt']));d=load_json(bound(part['control']))
        assert receipt['passed'] and receipt['accounting']['active_processes']==0 and receipt['result']['control']==part['control']
        assert d['passed'] and all(d['checks'].values()) and d['inputs']['plan']==cfg['inputs']['plan']
        assert [t['id'] for t in d['tiles']]==[t['id'] for t in plan['parts'][d['part']-1]['tiles']]
        for t in d['tiles']:
            assert t['id'] not in seen;seen.add(t['id']);e=expected[t['id']]
            for k in ('bbox','cells','initial_region'):assert t[k]==e[k]
            b=t['bbox'];shape=(b[1]-b[0],b[3]-b[2]);p=bound(t['payload']);size+=p.stat().st_size
            with np.load(p,allow_pickle=False) as f:
                current={k:f[k].dtype.str for k in f.files}
                if schema is None:schema=current
                assert current==schema
                for k in f.files:
                    v=f[k];assert not v.dtype.hasobject
                    if k=='native_bbox':assert v.tolist()==b
                    else:assert v.shape==shape,(t['id'],k,v.shape)
                assert np.isfinite(f['z_start']).all()
                assert (f['z_start']>=f['carrand_minimum_land_height_m']-.002).all()
            rows.append(t);checks[t['id']+'_identity_geometry_schema']=True;gc.collect()
    assert seen==set(expected) and len(rows)==296 and sum(t['cells'] for t in rows)==4915560
    dest=report.parent/'CARRAND_GROWTH_PREPARATION_EXPORTS_COMPLETE_v1.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],parts=cfg['parts'],tiles=rows,array_schema=schema,counts=dict(parts=len(cfg['parts']),tiles=len(rows),cells=sum(t['cells'] for t in rows),fields=len(schema),payload_bytes=size),source_context_assembled=False,independent_physical_equations_replayed=False,post_saddle_context_applied=False,full_driver_prepared=False,new_erosion_admitted=False,scope='All planned missing-ring source exports retained, hashed and readable with exact plan geometry and consistent field schema. Original physical controls passed in each exporter. Full independent source-equation/overlap checks and expanded-context saddle carry remain before native preparation.'))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
