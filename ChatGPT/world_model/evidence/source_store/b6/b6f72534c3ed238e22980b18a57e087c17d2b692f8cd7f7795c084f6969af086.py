"""One inherited complete-region growth step from a preserved exact journal parent."""
import ast
import hashlib
import importlib.util
import json
import sys
import time
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v4 import bound
import saral_driver_growth_state_v4 as STATE
from carrand_local_native_return_v1 import local_return
from carrand_growth_bank_checks_v1 import load_bank_mask,fixed_bank_checks
from carrand_segmented_growth_v3 import segment,ref


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    parent=load_json(bound(cfg['inputs']['previous_growth']));proof=load_json(bound(cfg['inputs']['segment_proof']))
    assert parent['passed'] and parent['full_growth_step_verified'] and proof['passed'] and proof['exact_recovery_verified']
    total_steps=parent['inherited_total_steps'];assert total_steps in (300,600)
    goal=cfg['target_step'];assert type(goal) is int and 1<=goal-parent['completed_steps']<=25 and 2<=goal<=total_steps
    path=bound(cfg['inputs']['original_worker']);source=path.read_text(encoding='utf-8');tree=ast.parse(source)
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='worker')
    stop=next(i for i,n in enumerate(fn.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='start_time' for t in n.targets))
    namespace=dict(globals(),report=report,profile=profile)
    exec(compile(ast.Module(body=fn.body[:stop],type_ignores=[]),str(path),'exec'),namespace)
    assert total_steps==namespace['total_steps'] and parent['initial_region']==namespace['region']
    z=namespace['z'];own=namespace['own'];floor=namespace['floor'];outlets=namespace['outlets'];geom=namespace['geom'];params=namespace['params'];engine=namespace['engine']
    with np.load(bound(parent['checkpoint']),allow_pickle=False) as f:
        previous_state=f['z64'];previous_hash=hashlib.sha256(memoryview(previous_state).cast('B')).hexdigest();del previous_state
        previous_hist=f['hist'];previous_records=json.loads(str(f['records']));previous_pits_hash=hashlib.sha256(memoryview(f['initial_pits']).cast('B')).hexdigest()
    resumed=[];original_erode=engine.erode
    def checked_erode(state,**kwargs):
        ok=state.dtype==np.float64 and (bool(resumed) or hashlib.sha256(memoryview(state).cast('B')).hexdigest()==previous_hash)
        if not ok:raise ValueError('Actual next erosion did not receive the exact parent state')
        resumed.append(ok);return original_erode(state,**kwargs)
    engine.erode=checked_erode
    start=time.perf_counter();paused=False
    policy=load_json(bound(cfg['execution']['policy']))
    reserve=(goal-parent['completed_steps']+3)*(9*z.size+2*1048576)
    assert reserve < policy['limits']['output_bytes'],reserve
    preflight=report.parent/'CARRAND_FIT_REGION_SEGMENT_PREFLIGHT_v1.json'
    write_new_json(preflight,dict(passed=True,output_reservation_bytes=reserve,target_step=goal,previous_growth=cfg['inputs']['previous_growth'],model_cells=z.size,
        diffusion_substeps=namespace['nsub'],parent_state_sha256=previous_hash,scope='Inputs verified; not a completed step.'))
    with segment(report.parent/(namespace['journal_stem']+'.npz'),parent['commit'],parent['checkpoint'],report.parent,policy['limits']['output_bytes'],max_entries=1+goal-parent['completed_steps']) as (store,link):
        try:
            STATE.grow(engine,z,geom,(~own).astype(np.uint8),outlets,params['K'],params['D'],params['U'],params['acc'],own,report.parent/(namespace['journal_stem']+'.npz'),
                cfg['algorithm_signature'],total_steps,100000.,True,chunk_steps=1,pause_after_steps=goal,checkpoint_max_blob_bytes=126*1048576,bed_floor=floor)
        except SystemExit as e:
            if e.code!=86:raise
            paused=True
        commits=store.recover();assert len(commits)==1+goal-parent['completed_steps']
        commit_path=store.root/('commit-%06d.json'%len(commits));commit=commits[-1];blob=store.root/commit['blob']['path']
        with np.load(blob,allow_pickle=False) as f:
            current=f['z64'];hist=f['hist'];done=int(f['done']);records=json.loads(str(f['records']));pits=f['initial_pits']
    checks=dict(all_actual_resumed_steps=resumed==[True]*(goal-parent['completed_steps']),intentional_boundary_stop=paused,expected_global_step=done==goal,
        exact_float64_checkpoint=current.dtype==np.float64 and current.shape==z.shape,finite_state=bool(np.isfinite(current).all()),
        held_model_cells_bit_exact=np.array_equal(current[~own],z[~own]),floor_enforced_inside_engine=bool(np.all(current>=floor-1e-8)),
        complete_history=len(hist)==done and len(records)==done,previous_crest_history_exact=np.array_equal(hist[:len(previous_hist)],previous_hist),
        previous_ledger_exact=records[:len(previous_records)]==previous_records,original_pit_baseline_exact=hashlib.sha256(memoryview(pits).cast('B')).hexdigest()==previous_pits_hash,
        numerical_signature_unchanged=commit['signature']==parent['journal_signature'],sediment_ledger_balanced=all(abs(r['balance_err'])<=.01 for r in records))
    volume_scale=float(np.sum(np.abs(current)*geom['area_km2']))
    diffusion_tolerance=max(1e-6,1e-12*volume_scale)
    if not namespace['empty_floor']:checks['diffusion_conservation_within_roundoff']=all(abs(r['diffusion_volume_residual_m_km2'])<=diffusion_tolerance for r in records[len(previous_records):])
    checks['original_no_floor_delegate_used_when_applicable']=not namespace['empty_floor'] or namespace['delegate_calls']==[True]*(goal-parent['completed_steps'])
    checks.update(fixed_bank_checks(current,z,own,outlets,namespace['bank']))
    returned,operator=namespace['return_native'](current,cfg['inputs']['driver'],tuple(namespace['control']['native_shape']))
    yy=namespace['yy'];xx=namespace['xx'];target=namespace['target']
    back=returned[yy,xx];del returned
    checks['all_native_shore_floors_survive_return']=bool((back>=target).all())
    saved=[]
    for index,c in enumerate(commits[1:],2):
        p=store.root/c['blob']['path']
        with np.load(p,allow_pickle=False) as f:intermediate=f['z64'];step=int(f['done'])
        native,_=namespace['return_native'](intermediate,cfg['inputs']['driver'],tuple(namespace['control']['native_shape']))
        checks['checkpoint_%03d_constraints'%step]=bool(np.isfinite(intermediate).all() and np.all(intermediate>=floor-1e-8) and np.array_equal(intermediate[~own],z[~own]) and (native[yy,xx]>=target).all())
        saved.append(dict(step=step,checkpoint=ref(p),commit=ref(store.root/('commit-%06d.json'%index))))
    dest=report.parent/'CARRAND_FIT_REGION_GROWTH_SEGMENT_v5.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],
        checkpoints=saved,preflight=ref(preflight),parent_link=ref(link),checkpoint=ref(blob),commit=ref(commit_path),algorithm_signature=cfg['algorithm_signature'],
        fixed_bank_cells=int(namespace['bank'].sum()),journal_signature=commit['signature'],model_cells=current.size,model_shape=list(current.shape),native_bbox=namespace['box'],initial_region=namespace['region'],return_operator=operator,completed_steps=done,inherited_total_steps=total_steps,remaining_steps=total_steps-done,
        native_floor_margin_min_m=float(np.min(back-target)) if len(target) else None,native_floor_cells=len(target),latest_ledger=records[-1],diffusion_residual_tolerance_m_km2=None if namespace['empty_floor'] else diffusion_tolerance,
        active_floor_path=not namespace['empty_floor'],original_no_floor_delegate_calls=len(namespace['delegate_calls']),diffusion_ledger_reported=not namespace['empty_floor'],
        step_and_checkpoint_seconds=time.perf_counter()-start,full_growth_step_verified=all(checks.values()),
        raw_growth_complete=done==total_steps and all(checks.values()),full_terrain_grown=False,hydrology_computed=False,
        scope='Up to25 actual fine-grid erosion steps recovered from the exact parent under the unchanged one-step journal signature and inherited schedule. Complete history and every journal retained. Empty floors use the original engine and do not fabricate diffusion diagnostics. Whole fits, final joins and hydrology remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
