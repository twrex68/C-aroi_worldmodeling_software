"""Assemble preserved numerical source context without regenerating any fields."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json
from launch_carrand_scoped_worker_v3 import bound
from inspect_carrand_driver_preparation_v3 import assemble
from carrand_driver_water_priority_v1 import apply


def context(config):
    src=load_json(bound(config['inputs']['source']));plan=load_json(bound(config['inputs']['plan']));b=src['native_bbox'];cb=plan['native_bbox']
    core=(slice(b[0]-cb[0],b[1]-cb[0]),slice(b[2]-cb[2],b[3]-cb[2]));shape=(cb[1]-cb[0],cb[3]-cb[2])
    a=assemble(src);fields={}
    for k in list(a):
        v=a.pop(k);fields[k]=np.zeros(shape,v.dtype) if k in ('saved_own','fixed','wet','island') else np.empty(shape,v.dtype);fields[k][core]=v
    seen=np.zeros(shape,bool);seen[core]=True;records=[]
    for pair in config['parts']:
        receipt=load_json(bound(pair['receipt']));doc=load_json(bound(pair['control']));assert receipt['passed'] and receipt['accounting']['active_processes']==0 and doc['passed']
        for row in doc['tiles']:
            box=row['bbox'];sl=(slice(box[0]-cb[0],box[1]-cb[0]),slice(box[2]-cb[2],box[3]-cb[2]));assert not seen[sl].any();seen[sl]=True
            with np.load(bound(row['payload']),allow_pickle=False) as f:
                assert list(f['native_bbox'])==box
                for k,v in fields.items():
                    if k=='saved_own':continue
                    key={'fixed':'saral_design_fixed','wet':'carrand_selected_water','island':'carrand_island_active'}.get(k,k)
                    v[sl]=f[key]
            records.append(row)
    assert seen.all()
    effective=apply(fields['cls'],fields['protect'],fields['outlets'],fields['wet'],fields['island'])
    fields.update(effective_water=effective['water'],driver_outlets=effective['outlets'],driver_protect=effective['protect'])
    return fields,cb,core,records
