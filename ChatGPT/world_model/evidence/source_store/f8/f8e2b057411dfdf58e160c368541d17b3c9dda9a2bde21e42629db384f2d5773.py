"""Independent native return and disjointness check against all51 resampled contexts."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    candidate=load_json(bound(cfg['inputs']['candidate']));growth=load_json(bound(cfg['inputs']['growth']));native=load_json(bound(cfg['inputs']['native_inputs']))
    assert candidate['passed'] and candidate['raw_native_return_complete'] and growth['raw_growth_complete'] and growth['completed_steps']==600
    assert candidate['inputs']['growth']==cfg['inputs']['growth'] and candidate['inputs']['native_inputs']==cfg['inputs']['native_inputs']
    prep=load_json(bound(candidate['preparation']));source=load_json(bound(candidate['source']));box=prep['native_bbox'];sb=source['native_bbox']
    assert sb[0]<=box[0]<box[1]<=sb[1] and sb[2]<=box[2]<box[3]<=sb[3]
    sl=(slice(box[0]-sb[0],box[1]-sb[0]),slice(box[2]-sb[2],box[3]-sb[2]))
    with np.load(bound(source['payload']),allow_pickle=False) as f:
        target=f['z_start'][sl].astype(np.float32);water=f['wet'][sl];island=f['island'][sl];bank=f['saral_native_inner_bank'][sl]
        bank_target=f['saral_native_land_target_m'][sl];floor=f['carrand_minimum_land_height_m'][sl]
    fixed=water|island|bank
    with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:start=f['zs']
    with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:own=f['owned'];protect=f['driver_protect'];outlets=f['driver_outlets']
    with np.load(bound(growth['checkpoint']),allow_pickle=False) as f:
        state=f['z64'];assert state.dtype==np.float64 and int(f['done'])==600 and int(f['stopped'])==-1
    expected=state.astype(np.float32);restored=np.where(fixed,target,expected).astype(np.float32);assembled=np.where(own,restored,start).astype(np.float32)
    with np.load(bound(candidate['payload']),allow_pickle=False) as f:
        raw=f['engine_native_m'];saved_tile=f['tile_native_m'];saved=f['assembled_native_m'];ids=f['native_owned_index'];savedbox=f['native_bbox']
        savedown=np.unpackbits(f['packed_owned'],axis=1,count=own.shape[1],bitorder='little').astype(bool)
    y,x=np.nonzero(own);expected_ids=(y+box[0])*8192+x+box[2]
    previous=load_json(bound(cfg['inputs']['previous_returns']));proof=load_json(bound(cfg['inputs']['previous_returns_verified']))
    assert previous['passed'] and proof['raw_native_returns_verified'] and proof['inputs']['candidate']==cfg['inputs']['previous_returns']
    prior=[]
    for row in previous['regions']:
        with np.load(bound(row['payload']),allow_pickle=False) as f:prior.append(f['native_owned_index'])
    prior=np.concatenate(prior);union=np.concatenate((prior,ids))
    checks=dict(full_native_delivery_exact=np.array_equal(raw,expected),full_fixed_restore_exact=np.array_equal(saved_tile,restored),full_ownership_merge_exact=np.array_equal(saved,assembled),
        native_float32=all(a.dtype==np.float32 for a in (raw,saved_tile,saved)),native_shape_exact=state.shape==saved.shape==own.shape==(2569,1974),native_box_exact=np.array_equal(savedbox,box),
        ownership_exact=np.array_equal(savedown,own) and np.array_equal(ids,expected_ids),owned_count=len(ids)==1047515,
        held_start_exact=np.array_equal(saved[~own],start[~own]),fixed_unchanged=np.array_equal(saved[fixed],target[fixed]),
        no_fixed_or_protected_owned=not bool((own&(fixed|protect)).any()),bank_height_exact=np.array_equal(saved[bank],bank_target[bank].astype(np.float32)),
        banks_protected_nonoutlets=bool(protect[bank].all()) and not bool(outlets[bank].any()),no_native_movable_floor=not bool((own&np.isfinite(floor)).any()),
        all_values_finite=all(bool(np.isfinite(a).all()) for a in (raw,saved_tile,saved)),all52_context_counts=len(previous['regions'])==51 and len(prior)==330219 and len(union)==1377734,
        all52_owned_cells_disjoint=len(np.unique(union))==len(union))
    dest=report.parent/'CARRAND_NATIVE195_RETURN_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],native_owned_cells=len(ids),all52_context_owned_cells=len(union),
        raw_native_return_verified=all(checks.values()),all52_context_raw_returns_verified=all(checks.values()),whole_fits_complete=False,terrain_complete=False,
        scope='Direct full-grid engine cast, source-based fixed restoration and native ownership merge; no producer/helper/filter call. Exact saved arrays and disjointness against51 independently verified context returns. This completes raw context returns, not principal targets, whole fitting or hydrology.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
