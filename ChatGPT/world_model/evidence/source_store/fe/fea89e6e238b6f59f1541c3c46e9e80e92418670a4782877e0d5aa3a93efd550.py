"""Compare actual whole-region checkpointed and uninterrupted erosion states."""
import json
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    docs=[load_json(bound(cfg['inputs'][key])) for key in ('checkpointed','uninterrupted')]
    left,right=docs
    assert all(d['passed'] and d['raw_growth_complete'] and d['completed_steps']==300 for d in docs)
    checks=dict(same_region=left['initial_region']==right['initial_region'],
        same_algorithm=left['algorithm_signature']==right['algorithm_signature'],
        independent_chunk_policies=left['chunk_steps']==50 and right['chunk_steps']==300,
        all_native_floors_retained=left['native_floor_cells']==right['native_floor_cells']==4,
        expected_checkpoint_counts=len(left['checkpoints'])==6 and len(right['checkpoints'])==1)
    for key in left['inputs']:
        if key!='provenance_dependencies':checks['same_input_'+key]=left['inputs'][key]==right['inputs'][key]
    with np.load(bound(left['final_checkpoint']),allow_pickle=False) as a,np.load(bound(right['final_checkpoint']),allow_pickle=False) as b:
        for key in ('z64','initial_pits','hist','done','stopped'):
            checks['exact_'+key]=np.array_equal(a[key],b[key])
        ar=json.loads(str(a['records']));br=json.loads(str(b['records']))
        strip=lambda r:{k:v for k,v in r.items() if k!='seconds'}
        checks['every_step_ledger_exact_excluding_elapsed_seconds']=[strip(r) for r in ar]==[strip(r) for r in br]
        max_diff=float(np.max(np.abs(a['z64']-b['z64'])))
        keys=sorted(set().union(*(r.keys() for r in ar)))
    dest=report.parent/'CARRAND_SMALL_GROWTH_EQUIVALENCE_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],initial_region=left['initial_region'],
        model_cells=left['model_cells'],completed_steps=300,maximum_float64_difference_m=max_diff,step_record_keys=keys,
        checkpointed=cfg['inputs']['checkpointed'],uninterrupted=cfg['inputs']['uninterrupted'],
        exact_whole_schedule_equivalence=all(checks.values()),terrain_complete=False,
        scope='Two fresh actual300-step runs on the entire floor-bearing Region66: six50-step checkpoints versus one uninterrupted300-step engine call. Final float64 terrain, original pits, crest history and every numerical ledger field compared; only elapsed seconds excluded. Not a proof of later whole-group fits.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
