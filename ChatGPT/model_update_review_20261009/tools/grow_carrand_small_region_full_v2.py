"""Complete an inherited small-region schedule, retaining every published checkpoint."""
import ast
import hashlib
import json
import time
import numpy as np
import grow_carrand_fit_region_step_v3 as original
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_growth_bank_checks_v1 import fixed_bank_checks
from carrand_native_return_v1 import original_return


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def load(report,profile):
    cfg=load_json(profile)
    path=bound(cfg['inputs']['original_worker'])
    assert file_identity(original.__file__)==file_identity(path)
    tree=ast.parse(path.read_text(encoding='utf-8'))
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='worker')
    stop=next(i for i,n in enumerate(node.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='start_time' for t in n.targets))
    env=dict(vars(original),report=report,profile=profile)
    exec(compile(ast.Module(body=node.body[:stop],type_ignores=[]),str(path),'exec'),env)
    return cfg,env


def worker(report,profile):
    cfg,v=load(report,profile)
    total_steps=v['total_steps'];assert total_steps in (300,600) and cfg['chunk_steps'] in (50,total_steps)
    z,own,floor,geom,params=(v[k] for k in ('z','own','floor','geom','params'))
    chunks=total_steps//cfg['chunk_steps']
    # Uncompressed checkpoint upper estimate plus large metadata/compression reserve.
    output_bound=(chunks*(9*z.size+2*1048576)+8*1048576)
    assert output_bound<240*1048576 and z.size<=900000
    pre=report.parent/'CARRAND_SMALL_GROWTH_PREFLIGHT_v2.json'
    write_new_json(pre,dict(passed=True,inputs=cfg['inputs'],initial_region=v['region'],model_cells=z.size,
        owned_cells=int(own.sum()),model_floor_cells=int(np.isfinite(floor).sum()),native_floor_cells=len(v['target']),
        steps=total_steps,chunk_steps=cfg['chunk_steps'],diffusion_substeps=v['nsub'],checkpoint_output_upper_estimate_bytes=output_bound,
        scope='Actual original fine inputs loaded and geometry hashes checked. No terrain step has run at preflight.'))
    t=time.perf_counter();path=report.parent/(v['journal_stem']+'.npz')
    delivered,state_report=v['STATE'].grow(v['engine'],z,geom,(~own).astype(np.uint8),v['outlets'],
        params['K'],params['D'],params['U'],params['acc'],own,path,cfg['algorithm_signature'],total_steps,100000.,True,
        chunk_steps=cfg['chunk_steps'],checkpoint_max_blob_bytes=126*1048576,bed_floor=floor)
    seconds=time.perf_counter()-t
    journal=path.with_suffix('.journal');checks={};saved=[];previous_hist=np.empty(0);previous_records=[];pits_hash=None
    for index,done in enumerate(range(cfg['chunk_steps'],total_steps+1,cfg['chunk_steps']),1):
        cp=journal/('commit-%06d.json'%index);commit=load_json(cp);blob=journal/commit['blob']['path']
        with np.load(blob,allow_pickle=False) as f:
            current=f['z64'];hist=f['hist'];records=json.loads(str(f['records']));pits=f['initial_pits'];actual_done=int(f['done'])
        prefix='checkpoint_%03d_'%done
        checks[prefix+'exact_step_and_float64']=actual_done==done==commit['state']['done'] and current.dtype==np.float64 and current.shape==z.shape
        checks[prefix+'finite_and_fixed']=bool(np.isfinite(current).all()) and np.array_equal(current[~own],z[~own])
        checks[prefix+'floor_preserved']=bool(np.all(current>=floor-1e-8))
        checks[prefix+'complete_history']=len(hist)==len(records)==done and [r['step'] for r in records]==list(range(1,done+1))
        checks[prefix+'history_prefix_exact']=np.array_equal(hist[:len(previous_hist)],previous_hist) and records[:len(previous_records)]==previous_records
        current_pits_hash=hashlib.sha256(memoryview(pits).cast('B')).hexdigest()
        if pits_hash is None:pits_hash=current_pits_hash
        checks[prefix+'original_pits_preserved']=current_pits_hash==pits_hash
        checks[prefix+'every_sediment_ledger_balanced']=all(abs(r['balance_err'])<=.01 for r in records)
        if not v['empty_floor']:
            tolerance=max(1e-6,1e-12*float(np.sum(np.abs(current)*geom['area_km2'])))
            checks[prefix+'every_diffusion_ledger_within_roundoff']=all(abs(r['diffusion_volume_residual_m_km2'])<=tolerance for r in records)
        returned,operator=original_return(current,cfg['inputs']['driver'],tuple(v['control']['native_shape']))
        margin=returned[v['yy'],v['xx']].astype(np.float64)-v['target']
        checks[prefix+'native_shore_floor_return']=bool((margin>=0).all())
        checks.update({prefix+k:val for k,val in fixed_bank_checks(current,z,own,v['outlets'],v['bank']).items()})
        saved.append(dict(step=done,commit=ref(cp),checkpoint=ref(blob),native_floor_margin_min_m=float(margin.min()) if len(margin) else None))
        previous_hist=hist;previous_records=records
    checks['original_no_floor_delegate_used_when_applicable']=not v['empty_floor'] or v['delegate_calls']==[True]*chunks
    checks['original_schedule_completed']=state_report['lem']['steps_run']==total_steps and state_report['lem']['stopped_at'] is None
    checks['engine_delivery_cast_exact']=np.array_equal(delivered,current.astype(np.float32))
    checks['all_checkpoints_retained']=len(list(journal.glob('commit-*.json')))==chunks
    dest=report.parent/'CARRAND_SMALL_REGION_FULL_GROWTH_v2.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(val) for k,val in checks.items()},inputs=cfg['inputs'],
        preflight=ref(pre),initial_region=v['region'],model_cells=z.size,model_shape=list(z.shape),native_bbox=v['box'],
        completed_steps=total_steps,inherited_total_steps=total_steps,chunk_steps=cfg['chunk_steps'],checkpoints=saved,
        final_checkpoint=saved[-1]['checkpoint'],final_commit=saved[-1]['commit'],algorithm_signature=cfg['algorithm_signature'],
        journal_signature=commit['signature'],active_floor_path=not v['empty_floor'],native_floor_cells=len(v['target']),
        model_floor_cells=int(np.isfinite(floor).sum()),native_floor_margin_min_m=saved[-1]['native_floor_margin_min_m'],
        original_no_floor_delegate_calls=len(v['delegate_calls']),diffusion_substeps=v['nsub'],return_operator=operator,
        growth_seconds=seconds,raw_growth_complete=all(checks.values()),full_terrain_grown=False,hydrology_computed=False,
        scope='Complete inherited300/600-step small-region schedule with exact float64 published states, all step histories and ledgers. Original fine inputs and registered geometry preserved. Native return constraints checked at every checkpoint. Whole-group fitting and later terrain stages remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
