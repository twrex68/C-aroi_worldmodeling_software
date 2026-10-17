"""Verify floor-bearing full schedules against independent uninterrupted execution."""
import json
import numpy as np
from carrand_bounded_job_v1 import load_json,file_identity,write_new_json,ROOT
from launch_carrand_scoped_worker_v5 import bound

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    left,right=(load_json(bound(cfg['inputs'][k])) for k in ('checkpointed','uninterrupted'))
    region=left['initial_region'];assert region in (165,213)
    total=600 if region==165 else 300
    checks=dict(both_full_schedules=all(c['passed'] and c['raw_growth_complete'] and c['completed_steps']==total for c in (left,right)),
        same_region=right['initial_region']==region,same_full_grid=left['model_shape']==right['model_shape'] and left['model_cells']==right['model_cells'],
        same_algorithm=left['algorithm_signature']==right['algorithm_signature'],
        floor_bearing=left['active_floor_path'] and right['active_floor_path'] and left['native_floor_cells']==right['native_floor_cells']>0,
        independent_uninterrupted_run=right['chunk_steps']==total and len(right['checkpoints'])==1)
    for k in ('engine','driver','fine_grid','fine_start','native_geometry','original_worker'):
        checks['same_input_'+k]=left['inputs'][k]==right['inputs'][k]
    seen=[];node=left;expected=total
    while 'previous_growth' in node['inputs']:
        assert node['passed'] and node['completed_steps']==expected and node['algorithm_signature']==left['algorithm_signature']
        for item in reversed(node['checkpoints']):
            assert item['step']==expected
            cp=load_json(bound(item['commit']));blob=bound(item['checkpoint'])
            assert cp['blob']['sha256']==item['checkpoint']['sha256'] and cp['state']['done']==expected
            seen.append(expected);expected-=1
        node=load_json(bound(node['inputs']['previous_growth']))
    checks['all_segmented_steps_retained']=expected==1 and node['passed'] and node['completed_steps']==1 and node['algorithm_signature']==left['algorithm_signature'] and seen==list(range(total,1,-1))
    bound(node['checkpoint']);bound(node['commit'])
    with np.load(bound(left['checkpoint']),allow_pickle=False) as a,np.load(bound(right['final_checkpoint']),allow_pickle=False) as b:
        for k in ('z64','initial_pits','hist','done','stopped'):checks['exact_'+k]=np.array_equal(a[k],b[k])
        ar=json.loads(str(a['records']));br=json.loads(str(b['records']))
        strip=lambda r:{k:v for k,v in r.items() if k!='seconds'}
        checks['all_numerical_ledgers_exact']=[strip(r) for r in ar]==[strip(r) for r in br]
        checks['every_step_present']=len(ar)==len(br)==total and [r['step'] for r in ar]==list(range(1,total+1))
        maximum=float(np.max(np.abs(a['z64']-b['z64'])))
    dest=report.parent/'CARRAND_LOCAL_EQUIVALENCE_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],initial_region=region,completed_steps=total,
        maximum_float64_difference_m=maximum,exact_whole_schedule_equivalence=all(checks.values()),terrain_complete=False,
        scope='Complete localized floor-bearing region: preserved one-step journals across fresh processes versus one uninterrupted full-schedule engine call. Numerical state/history/ledgers exact, elapsed seconds excluded. Whole terrain and hydrology remain unfinished.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
