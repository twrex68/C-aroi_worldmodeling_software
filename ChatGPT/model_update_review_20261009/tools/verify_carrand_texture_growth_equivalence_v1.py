"""Compare all actual600-step checkpointed and uninterrupted numerical states."""
import json
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    left,right=(load_json(bound(cfg['inputs'][k])) for k in ('checkpointed','uninterrupted'))
    assert all(d['passed'] and d['raw_growth_complete'] and d['completed_steps']==600 for d in (left,right))
    batch=load_json(bound(cfg['inputs']['resampling_batch']));largest=max(batch['regions'],key=lambda r:r['model_cells'])
    checks=dict(same_largest_region=left['initial_region']==right['initial_region']==largest['initial_region']==77,
        full_actual_model=left['model_cells']==right['model_cells']==largest['model_cells']==41160,
        same_algorithm=left['algorithm_signature']==right['algorithm_signature'],
        independent_chunk_policies=left['chunk_steps']==50 and right['chunk_steps']==600,
        empty_floor_subset_explicit=left['native_floor_cells']==right['native_floor_cells']==0,
        expected_checkpoint_counts=len(left['checkpoints'])==12 and len(right['checkpoints'])==1)
    for key in left['inputs']:
        if key!='provenance_dependencies':checks['same_input_'+key]=left['inputs'][key]==right['inputs'][key]
    with np.load(bound(left['final_checkpoint']),allow_pickle=False) as a,np.load(bound(right['final_checkpoint']),allow_pickle=False) as b:
        for key in ('z64','initial_pits','hist','done','stopped'):checks['exact_'+key]=np.array_equal(a[key],b[key])
        ar=json.loads(str(a['records']));br=json.loads(str(b['records']))
        strip=lambda r:{k:v for k,v in r.items() if k!='seconds'}
        checks['every_step_ledger_exact_excluding_elapsed_seconds']=[strip(r) for r in ar]==[strip(r) for r in br]
        checks['every600_step_present']=len(ar)==len(br)==600 and [r['step'] for r in ar]==list(range(1,601))
        maximum=float(np.max(np.abs(a['z64']-b['z64'])))
    dest=report.parent/'CARRAND_TEXTURE_GROWTH_EQUIVALENCE_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],initial_region=77,model_cells=41160,
        completed_steps=600,maximum_float64_difference_m=maximum,exact_whole_schedule_equivalence=all(checks.values()),
        terrain_complete=False,scope='Two independent actual600-step runs over the largest additional-region working grid: twelve50-step checkpoints versus one600-step engine call. Float64 terrain, initial pits, history and every numerical step-ledger field must match exactly. No floor-bearing sample is claimed for this empty-floor subset.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
