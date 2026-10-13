"""Prove the new fine helpers retain every old nonempty Region 12 operand."""
import copy
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from build_carrand_fit_region_fine_start_v2 import worker as start_worker
from verify_carrand_fit_region_return_rounding_v2 import worker as rounding_worker


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    prior_start=load_json(bound(cfg['inputs']['prior_fine_start']));prior_rounding=load_json(bound(cfg['inputs']['prior_rounding']))
    assert prior_start['passed'] and prior_rounding['passed'] and prior_start['native_floor_cells']>0
    first=report.parent/'start_result.json';start_worker(first,profile)
    new_start=load_json(bound(load_json(first)['control']));assert new_start['passed']
    cfg2=copy.deepcopy(cfg);cfg2['inputs']['fine_start']=load_json(first)['control']
    config=report.parent/'rounding_profile.json';write_new_json(config,cfg2)
    second=report.parent/'rounding_result.json';rounding_worker(second,config)
    new_rounding=load_json(bound(load_json(second)['control']));assert new_rounding['passed']
    checks={}
    for label,old,new in (('start',prior_start,new_start),('rounding',prior_rounding,new_rounding)):
        with np.load(bound(old['payload']),allow_pickle=False) as a,np.load(bound(new['payload']),allow_pickle=False) as b:
            checks[label+'_same_fields']=set(a.files)==set(b.files)
            for key in a.files:checks[label+'_exact_'+key]=a[key].dtype==b[key].dtype and np.array_equal(a[key],b[key],equal_nan=True)
    checks['same_full_geometry_fingerprints']=new_start['geometry']==prior_start['geometry']
    checks['same_original_return_operator']=new_rounding['operator']==prior_rounding['operator']
    checks['nonempty_floor_counts_exact']=new_start['native_floor_cells']==prior_start['native_floor_cells'] and new_start['model_floor_cells']==prior_start['model_floor_cells']
    dest=report.parent/'CARRAND_FINE_HELPERS_COMPATIBILITY_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],
        outputs=dict(start=load_json(first)['control'],rounding=load_json(second)['control']),
        payloads=dict(start=new_start['payload'],rounding=new_rounding['payload']),native_floor_cells=new_start['native_floor_cells'],model_floor_cells=new_start['model_floor_cells'],
        scope='Full existing Region 12 fine-start and return-rounding proof replayed with the new helpers. Every saved array/dtype and every geometry fingerprint agrees exactly; Region 12 growth inputs and checkpoint identities are unchanged.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
