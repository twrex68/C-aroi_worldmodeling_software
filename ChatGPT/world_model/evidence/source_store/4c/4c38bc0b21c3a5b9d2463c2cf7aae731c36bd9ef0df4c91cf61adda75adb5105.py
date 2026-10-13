"""Fresh-process full-grid recovery through the actual state adapter's resume boundary.

Probe the exact state/arguments at entry to the next erosion call. This does not
claim a second erosion step or an uninterrupted full-size continuation comparison.
The small active-floor uninterrupted/resumed proof remains a separate prerequisite.
"""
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
from carrand_native_return_v1 import original_return
from carrand_growth_bank_checks_v1 import load_bank_mask,fixed_bank_checks


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    previous=load_json(bound(cfg['inputs']['previous_growth']))
    assert previous['passed'] and previous['full_growth_step_verified']
    # Reuse the exact saved pilot loader, stopping before any erosion dispatch.
    path=bound(cfg['inputs']['original_worker']);source=path.read_text(encoding='utf-8')
    tree=ast.parse(source);fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='worker')
    stop=next(i for i,n in enumerate(fn.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='start_time' for t in n.targets))
    namespace=dict(globals(),report=report,profile=profile)
    exec(compile(ast.Module(body=fn.body[:stop],type_ignores=[]),str(path),'exec'),namespace)
    z=namespace['z'];own=namespace['own'];floor=namespace['floor'];outlets=namespace['outlets']
    geom=namespace['geom'];params=namespace['params'];engine=namespace['engine']
    commit_path=bound(previous['commit']);blob=bound(previous['checkpoint']);commit=load_json(commit_path)
    assert commit['signature']==previous['journal_signature']
    original_identities={p:file_identity(p) for p in commit_path.parent.rglob('*') if p.is_file()}
    with np.load(blob,allow_pickle=False) as payload:
        expected=payload['z64'];hist=payload['hist'];pits=payload['initial_pits'];records=json.loads(str(payload['records']));done=int(payload['done'])
        payload_signature=str(payload['sig'])
    captured={}
    class ResumeBoundary(Exception):pass
    def probe(current,**kwargs):
        captured['state_exact']=np.array_equal(current,expected)
        captured['parameters_exact']=all(np.array_equal(kwargs['params'][key],params[key]) for key in ('K','D'))
        captured['geometry_exact']=all(np.array_equal(kwargs['geom'][key],value) for key,value in geom.items())
        captured['uplift_exact']=np.array_equal(kwargs['uplift'],params['U'])
        captured['area_threshold_exact']=np.array_equal(kwargs['acc_crit_km2'],params['acc'])
        captured['floor_exact']=np.array_equal(kwargs['bed_floor'],floor)
        captured['ownership_exact']=np.array_equal(kwargs['track_mask'],own) and np.array_equal(kwargs['protect'],~own)
        captured['outlets_exact']=np.array_equal(kwargs['outlets'],outlets)
        captured['one_step_at_original_dt']=kwargs['params']['n_steps']==1 and kwargs['params']['dt']==100000.
        captured['routing_and_fill_exact']=kwargs['routing']=='d8' and kwargs['fill_mode']=='drain'
        captured['no_denude']=kwargs['params']['denude_sigma_px']==0.
        raise ResumeBoundary()
    engine.erode=probe
    reached=False
    try:
        STATE.grow(engine,z,geom,(~own).astype(np.uint8),outlets,params['K'],params['D'],params['U'],params['acc'],own,
                   commit_path.parent.with_suffix('.npz'),previous['algorithm_signature'],namespace['total_steps'],100000.,True,
                   chunk_steps=1,pause_after_steps=done+1,checkpoint_max_blob_bytes=126*1048576,bed_floor=floor)
    except ResumeBoundary:reached=True
    checks=dict(captured,actual_resume_boundary_reached=reached,full_shape=list(expected.shape)==namespace['control']['model_shape'],
                full_precision=expected.dtype==np.float64,one_completed_step=done==1,
                full_history_retained=len(hist)==done and len(records)==done,
                original_pits_exact=np.array_equal(pits,engine.local_minima(z.astype(np.float64),False).astype(bool)&~outlets),
                original_journal_unchanged=all(file_identity(p)==identity for p,identity in original_identities.items()),
                signature_exact=payload_signature==commit['signature'],finite_state=bool(np.isfinite(expected).all()),
                held_cells_exact=np.array_equal(expected[~own],z[~own]),active_floor_preserved=bool(np.all(expected>=floor-1e-8)))
    checks.update(fixed_bank_checks(expected,z,own,outlets,namespace['bank']))
    returned,operator=original_return(expected,cfg['inputs']['driver'],tuple(namespace['control']['native_shape']))
    yy=namespace['yy'];xx=namespace['xx'];target=namespace['target']
    back=returned[yy,xx];del returned
    checks['all_native_shore_floors_preserved']=bool((back>=target).all())
    checks['inherited_schedule_unchanged']=previous['inherited_total_steps']==namespace['total_steps']
    dest=report.parent/'CARRAND_FIT_REGION_RECOVERY_VERIFIED_v3.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],
        fixed_bank_cells=int(namespace['bank'].sum()),model_cells=expected.size,completed_steps=done,checkpoint=previous['checkpoint'],commit=previous['commit'],
        journal_signature=commit['signature'],state_sha256=hashlib.sha256(memoryview(expected).cast('B')).hexdigest(),
        native_floor_margin_min_m=float(np.min(back-target)) if len(target) else None,native_floor_cells=len(target),inherited_total_steps=namespace['total_steps'],exact_recovery_verified=all(checks.values()),
        full_size_checkpoint_recovery_verified=all(checks.values()),second_full_step_completed=False,
        full_terrain_grown=False,hydrology_computed=False,
        scope='Read-only fresh-process recovery through the original signed state adapter. Every recovered state cell and next-step operand is exact at the actual erosion-call boundary. No second full step was executed by this verifier; full-size continuation comparison and remaining growth are separate.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
