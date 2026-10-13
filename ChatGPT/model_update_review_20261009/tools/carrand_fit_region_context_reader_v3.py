"""Assemble original context then apply the exact verified held-saddle fields."""
import numpy as np
from carrand_bounded_job_v1 import load_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_fit_region_land_context_v1 import context as original_context


def context(cfg):
    fields,box,core,records=original_context(cfg)
    doc=load_json(bound(cfg['inputs']['saddle_application']))
    verified=load_json(bound(cfg['inputs']['saddle_verified']))
    assert doc['passed'] and verified['passed'] and verified['saddle_application_verified']
    assert verified['inputs']['saddle_application']==cfg['inputs']['saddle_application']
    assert doc['inputs']['regional_source']==cfg['inputs']['regional_source']
    b=doc['native_bbox'];sl=(slice(b[0]-box[0],b[1]-box[0]),slice(b[2]-box[2],b[3]-box[2]))
    assert box[0]<=b[0]<b[1]<=box[1] and box[2]<=b[2]<b[3]<=box[3]
    dom=~fields['driver_protect']&(fields['u_shape']>0)&(np.isin(fields['cls'],(4,5,6,11))|fields['lem_extra'])
    with np.load(bound(doc['payload']),allow_pickle=False) as f:
        for target,key in dict(z_start='zs',ceiling='ceil',u_shape='u',k_mult='km',d_mult='dmf',acc_crit_km2='accf',family='fam',driver_protect='prot',driver_outlets='outl',saved_own='post_saddle_selected').items():
            value=f[key]
            # Ceilings become float64 in the original saddle block. Do not
            # silently round them into the pre-saddle source's float32 field.
            if fields[target].dtype!=value.dtype:fields[target]=fields[target].astype(value.dtype)
            fields[target][sl]=value
        dom[sl]=f['dom']
        for key in ('ps_rel','ps_crest','ps_spur','ps_wapp','ps_uzone'):
            value=f[key];fields[key]=np.full(dom.shape,1 if key=='ps_wapp' else 0,dtype=value.dtype);fields[key][sl]=value
    fields['post_saddle_domain']=dom
    assert np.array_equal(dom,((~fields['driver_protect']&(fields['u_shape']>0)&(np.isin(fields['cls'],(4,5,6,11))|fields['lem_extra']))|fields['ps_rel'])&~fields['ps_crest']&~fields['ps_spur'])
    assert not (fields['saved_own']&~dom).any()
    return fields,box,core,records
