"""Original global saddle casts and neutral fields on proven disjoint contexts."""
import numpy as np
from carrand_bounded_job_v1 import load_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_small_region_context_v1 import context as source_context


CASTS=dict(z_start=np.float32,u_shape=np.float32,k_mult=np.float32,d_mult=np.float32,
           acc_crit_km2=np.float32,ceiling=np.float64)


def context(cfg):
    fields,box,core,records=source_context(cfg)
    held=load_json(bound(cfg['inputs']['held_passes']))
    assert held['passed'] and held['components']
    overlap=lambda b:b[0]<box[1] and b[1]>box[0] and b[2]<box[3] and b[3]>box[2]
    assert not any(overlap(r['padded_bbox']) for r in held['components'])
    args=load_json(bound(cfg['inputs']['inherited_args']))['sheets']['lp']['driver']['args']
    assert '--pass-saddles' in args
    driver=bound(cfg['inputs']['driver']).read_text(encoding='utf-8')
    assert 'u = np.array(u, np.float32); km = np.array(km, np.float32); dmf = np.array(dmf, np.float32)' in driver
    assert 'accf = np.array(accf, np.float32); fam = np.array(fam); zs = np.array(zs, np.float32)' in driver
    assert 'prot = np.array(prot); ceil = np.array(ceil, np.float64); outl = np.array(outl)' in driver
    assert 'ps_rel = np.zeros((H, W), bool); ps_crest = np.zeros((H, W), bool); ps_wapp = np.ones((H, W)); ps_spur = np.zeros((H, W), bool)' in driver
    # Global pass shaping exists elsewhere on the sheet. Its whole-array casts
    # apply here too, while the verified disjoint effect bounds prove these
    # fields stay at their original neutral values on this entire context.
    for key,dtype in CASTS.items():fields[key]=fields[key].astype(dtype)
    for key in ('ps_rel','ps_crest','ps_spur','ps_uzone'):
        fields[key]=np.zeros(fields['cls'].shape,bool)
    fields['ps_wapp']=np.ones(fields['cls'].shape,np.float64)
    assert not (fields['saved_own']&~fields['post_saddle_domain']).any()
    return fields,box,core,records
