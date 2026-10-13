"""Assemble a saved fit-region source and its ring without inventing ownership."""
import numpy as np
from carrand_bounded_job_v1 import load_json
from launch_carrand_scoped_worker_v4 import bound
from inspect_carrand_driver_preparation_v3 import KEYS
from carrand_driver_water_priority_v1 import apply


def context(cfg):
    source=load_json(bound(cfg['inputs']['regional_source']))
    plan=load_json(bound(cfg['inputs']['plan']))
    assert source['passed'] and plan['passed'] and source['initial_region']==plan['initial_region']
    b=source['native_bbox']; cb=plan['proposed_context_bbox']; tile=plan['native_bbox']
    shape=(cb[1]-cb[0],cb[3]-cb[2]); source_slice=(slice(b[0]-cb[0],b[1]-cb[0]),slice(b[2]-cb[2],b[3]-cb[2]))
    core=(slice(tile[0]-cb[0],tile[1]-cb[0]),slice(tile[2]-cb[2],tile[3]-cb[2]))
    with np.load(bound(source['payload']),allow_pickle=False) as f:
        fields={k:np.empty(shape,f[k].dtype) for k in KEYS}
        for k in KEYS:fields[k][source_slice]=f[k]
        for k in ('saved_own','fixed','wet','island'):
            fields[k]=np.zeros(shape,bool);fields[k][source_slice]=f[k]
    seen=np.zeros(shape,bool);seen[source_slice]=True;records=[]
    for pair in cfg['parts']:
        r=load_json(bound(pair['receipt'])); doc=load_json(bound(pair['control']))
        assert r['passed'] and r['accounting']['active_processes']==0 and r['result']['control']==pair['control'] and doc['passed']
        assert doc['inputs']['plan']==cfg['inputs']['plan']
        for row in doc['tiles']:
            bb=row['bbox'];sl=(slice(bb[0]-cb[0],bb[1]-cb[0]),slice(bb[2]-cb[2],bb[3]-cb[2]))
            assert not seen[sl].any();seen[sl]=True
            with np.load(bound(row['payload']),allow_pickle=False) as f:
                assert list(f['native_bbox'])==bb
                for k in fields:
                    if k=='saved_own':continue
                    key={'fixed':'saral_design_fixed','wet':'carrand_selected_water','island':'carrand_island_active'}.get(k,k)
                    fields[k][sl]=f[key]
            records.append(row)
    assert seen.all() and sum(r['cells'] for r in records)==plan['missing_context_cells']
    routing=apply(fields['cls'],fields['protect'],fields['outlets'],fields['wet'],fields['island'])
    fields.update(effective_water=routing['water'],driver_outlets=routing['outlets'],driver_protect=routing['protect'])
    return fields,cb,core,records
