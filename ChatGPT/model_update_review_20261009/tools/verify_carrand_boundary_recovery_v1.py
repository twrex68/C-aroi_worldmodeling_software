"""Bounded byte and journal replay after a controller exited at an idle boundary."""
import ast
import json
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from world_model.checkpoint import CheckpointStore

def worker(report,profile):
    cfg=load_json(profile)
    for value in cfg['inputs'].values():bound(value)
    plan=load_json(bound(cfg['inputs']['plan']));catalogue=load_json(bound(cfg['inputs']['preservation']))
    incident=load_json(bound(cfg['inputs']['interruption']))
    assert catalogue['passed'] and not catalogue['failures']
    assert incident['controller_absent'] and incident['no_live_numerical_python_worker'] and not incident['unfinished_numerical_job']
    for value in [*catalogue['assets'],*catalogue['original_inputs']]:bound(value)
    for value in plan['sources']:
        p=bound(value)
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
    forensic=load_json(bound(cfg['inputs']['old_forensics']))
    for row in forensic['zero_filled_files']:
        raw=bound(row['identity']).read_bytes();assert raw and not any(raw)
    assert not list((ROOT/forensic['unpublished_work_directory']).iterdir())
    original=load_json(bound(plan['supersedes']))
    expected=original['large_blocks'];expected[0].update(parent_stem='carrand_fit_region_121_segment_144_v1',first_step=145)
    assert plan['large_blocks']==expected and plan['policy']==original['policy']
    old=(ROOT/'ChatGPT/model_update_review_20261009/tools/run_carrand_continuation_chain_v2.py').read_bytes()
    new=(ROOT/'ChatGPT/model_update_review_20261009/tools/run_carrand_continuation_chain_v3.py').read_bytes()
    assert new==old.replace(b'carrand_continuation_chain_v2',b'carrand_continuation_chain_v3').replace(b'carrand_continuation_plan_v2',b'carrand_continuation_plan_v3').replace(b'carrand_reboot_recovery_v1',b'carrand_boundary_recovery_v1')
    rows=[]
    for item in plan['retained_states']:
        receipt=load_json(bound(item['receipt']));control=load_json(bound(item['control']))
        assert receipt['passed'] and not receipt['changed'] and receipt['accounting']['active_processes']==0
        assert receipt['result']['control']==item['control'] and control['passed'] and all(control['checks'].values())
        cp=bound(control['commit']);blob=bound(control['checkpoint'])
        journal=CheckpointStore(cp.parent,control['journal_signature'],max_blob_bytes=126*1048576,max_entries=256)
        commits=journal.recover();last=commits[-1]
        assert cp.parent/last['blob']['path']==blob and last['state']['done']==item['done']
        with np.load(blob,allow_pickle=False) as f:
            state=f['z64'];done=int(f['done']);sig=str(f['sig']);history=f['hist'];records=json.loads(str(f['records']));stopped=int(f['stopped'])
        assert state.dtype==np.float64 and np.isfinite(state).all()
        assert done==item['done']==control['completed_steps'] and sig==control['journal_signature']
        assert len(history)==len(records)==done and stopped==-1
        rows.append(dict(region=item['region'],done=done,total=item['total'],checkpoint=control['checkpoint'],commit=control['commit'],journal_entries=len(commits),passed=True))
        del state,history,records
    small=load_json(bound(cfg['inputs']['completed_small']));assert small['passed'] and all(small['checks'].values())
    for block in plan['large_blocks']:
        stem=block['stem_pattern']%block['first_step']
        for path in ('ChatGPT/world_model/profiles/'+stem+'.json','ChatGPT/world_model/profiles/'+stem+'_dependencies.json','ChatGPT/world_model/evidence/'+stem+'.json','ChatGPT/world_model/evidence/'+stem+'.work'):
            assert not (ROOT/path).exists(),path
    checks=dict(all_saved_assets_exact=True,source_closure_exact=True,four_exact_resume_states=len(rows)==4,
        unchanged_large_schedules=True,controller_only_paths_changed=True,complete_small_regions_excluded=plan['remaining_small_regions']==[],
        expected_remaining_jobs=plan['remaining_jobs']==sum(r['total']-r['done'] for r in rows)==1566,
        old_forensic_bytes_retained=True,fresh_next_outputs=True,completed_small_proof_retained=True)
    dest=report.parent/'CARRAND_BOUNDARY_RECOVERY_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),ready_to_continue=all(checks.values()),checks=checks,inputs=cfg['inputs'],states=rows,
        asset_count=len(catalogue['assets']),original_inputs=len(catalogue['original_inputs']),preserved_bytes=catalogue['summary']['bytes'],
        scope='Exact byte, source and journal revalidation. Old controller exited at a recorded idle boundary; cause is unknown. No completed numerical work was repeated, no recipe changed. Host stability is not established.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
