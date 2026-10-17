"""Native full-grid25+25 continuation versus independent50-step execution."""
import json
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    left,right,parent=(load_json(bound(cfg['inputs'][k])) for k in ('continued','reference','parent'))
    assert all(c['passed'] and c['full_growth_step_verified'] for c in (left,right,parent))
    checks=dict(native_same_full_grid=all(c['initial_region']==195 and c['model_shape']==[2569,1974] and c['model_cells']==5071206 for c in (left,right,parent)),
        same_algorithm=left['algorithm_signature']==right['algorithm_signature']==parent['algorithm_signature'],
        expected_prefixes=left['completed_steps']==right['completed_steps']==50 and parent['completed_steps']==25,
        independent_chunk_policies=left['chunk_steps']==parent['chunk_steps']==25 and right['chunk_steps']==50,
        inherited600_retained=all(c['inherited_total_steps']==600 for c in (left,right,parent)),
        exact_parent_link=left['inputs']['previous_growth']==cfg['inputs']['parent'],
        parent_signature_preserved=left['journal_signature']==parent['journal_signature'],
        no_resampling_or_filter=all(c['return_operator'].get('branch')=='native' and c['return_operator'].get('resampling') is False and c['return_operator'].get('filter') is False for c in (left,right,parent)))
    for k in ('native_inputs','native_trunk_proof','engine','driver'):checks['same_input_'+k]=left['inputs'][k]==right['inputs'][k]==parent['inputs'][k]
    with np.load(bound(left['checkpoint']),allow_pickle=False) as a,np.load(bound(right['checkpoint']),allow_pickle=False) as b,np.load(bound(parent['checkpoint']),allow_pickle=False) as p:
        for k in ('z64','initial_pits','hist','done','stopped'):checks['exact_'+k]=np.array_equal(a[k],b[k])
        ar=json.loads(str(a['records']));br=json.loads(str(b['records']));pr=json.loads(str(p['records']))
        strip=lambda r:{k:v for k,v in r.items() if k!='seconds'}
        checks['every_numerical_ledger_exact']=[strip(r) for r in ar]==[strip(r) for r in br]
        checks['every50_step_present']=len(ar)==len(br)==50 and [r['step'] for r in ar]==list(range(1,51))
        checks['parent_history_retained']=np.array_equal(a['hist'][:25],p['hist']) and ar[:25]==pr
        checks['native_float32_delivery_exact']=np.array_equal(a['z64'].astype(np.float32),b['z64'].astype(np.float32))
        maximum=float(np.max(np.abs(a['z64']-b['z64'])))
    dest=report.parent/'CARRAND_NATIVE195_PREFIX_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],initial_region=195,model_cells=5071206,compared_steps=50,inherited_total_steps=600,
        maximum_float64_difference_m=maximum,exact_native_prefix_equivalence=all(checks.values()),remaining_steps=550,full_schedule_complete=False,terrain_complete=False,
        scope='Actual entire native grid,25-step checkpoint followed by25 resumed steps versus one independent50-step engine call. Exact numerical state, histories and ledgers, excluding elapsed seconds. This proves the50-step continuation prefix, not the remaining550 steps or whole terrain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
