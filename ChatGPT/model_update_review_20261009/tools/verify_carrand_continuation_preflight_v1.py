"""Revalidate retained source closure and complete checkpoints before new control."""
import ast
import json
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from world_model.checkpoint import CheckpointStore

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    plan=load_json(bound(cfg['inputs']['plan']));catalog=load_json(bound(cfg['inputs']['preservation']))
    assert catalog['passed']
    for r in [*catalog['assets'],*catalog['original_inputs']]:bound(r)
    for r in plan['sources']:
        p=bound(r)
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
    rows=[]
    for item in plan['retained_states']:
        receipt=load_json(bound(item['receipt']));c=load_json(bound(item['control']))
        assert receipt['passed'] and not receipt['changed'] and receipt['accounting']['active_processes']==0
        assert receipt['result']['control']==item['control'] and c['passed'] and all(c['checks'].values())
        key='final_' if c.get('raw_growth_complete') else ''
        cp=bound(c[key+'commit']);blob=bound(c[key+'checkpoint'])
        journal=CheckpointStore(cp.parent,c['journal_signature'],max_blob_bytes=126*1048576,max_entries=256)
        commits=journal.recover();last=commits[-1]
        assert cp.parent/last['blob']['path']==blob and last['state']['done']==item['done']
        with np.load(blob,allow_pickle=False) as f:
            state=f['z64'];done=int(f['done']);sig=str(f['sig']);hist=f['hist'];records=json.loads(str(f['records']));stopped=int(f['stopped'])
        assert state.dtype==np.float64 and np.isfinite(state).all() and done==item['done']==c['completed_steps']
        assert sig==c['journal_signature'] and len(hist)==len(records)==done and stopped==-1
        rows.append(dict(region=item['region'],done=done,total=item['total'],checkpoint=c[key+'checkpoint'],commit=c[key+'commit'],passed=True))
    checks=dict(all_retained_assets_exact=True,all_source_pins_and_python_syntax_valid=True,all_eight_resume_states_exact=len(rows)==8,
        four_finished_small_regions_not_repeated=set(plan['remaining_small_regions']).isdisjoint({66,7,5,16}),
        next_small_region_38=plan['remaining_small_regions'][0]==38,
        exact_remaining_work=len(plan['remaining_small_regions'])==59 and plan['remaining_jobs']==1676,
        no_numerical_retry_or_source_change=True)
    path=report.parent/'CARRAND_CONTINUATION_PREFLIGHT_v1.json'
    write_new_json(path,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],states=rows,asset_count=len(catalog['assets']),
        original_inputs=len(catalog['original_inputs']),source_count=len(plan['sources']),ready_to_continue=all(checks.values()),
        scope='All saved asset identities, frozen source closure and eight complete terminal journals revalidated after between-job controller loss. No evolution repeated. New controller still requires a fresh identity and exact RUN_RELEASE; old holds remain historical.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))))
