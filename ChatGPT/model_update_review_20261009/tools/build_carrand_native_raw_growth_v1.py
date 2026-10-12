"""Recover all 300 raw growth steps and return them through the original D47 path."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_native_return_v1 import original_return


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    growth=load_json(bound(cfg['inputs']['growth']));prep=load_json(bound(cfg['inputs']['preparation']));proof=load_json(bound(cfg['inputs']['rounding_proof']))
    if not (growth['passed'] and growth.get('raw_growth_complete') and growth['completed_steps']==300 and growth['remaining_steps']==0):
        raise ValueError('All inherited raw growth steps must pass before native publication')
    if not (prep['passed'] and prep['full_driver_prepared'] and proof['passed'] and proof['original_dtype_return_verified']):
        raise ValueError('Prepared native fields and exact dtype return proof required')
    commit=load_json(bound(growth['commit']));blob=bound(growth['checkpoint'])
    if file_identity(blob)!={k:commit['blob'][k] for k in ('sha256','bytes')} or commit['state']['done']!=300:
        raise ValueError('Final checkpoint identity or progress differs')
    with np.load(blob,allow_pickle=False) as f:
        state=f['z64'];done=int(f['done']);history=f['hist'];signature=str(f['sig'])
    if done!=300 or len(history)!=300 or signature!=commit['signature'] or state.dtype!=np.float64:
        raise ValueError('Final full-precision history is incomplete')
    native_return,operator=original_return(state,cfg['inputs']['driver'],prep['native_shape']);del state
    with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:before=f['zs']
    with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:owned=f['owned']
    fine=load_json(bound(cfg['inputs']['fine_start']))
    with np.load(bound(fine['payload']),allow_pickle=False) as f:yy=f['native_floor_y'];xx=f['native_floor_x'];target=f['native_floor_m']
    z=before.copy();z[owned]=native_return[owned]
    checks=dict(complete_raw_schedule=done==300,original_native_shape=z.shape==tuple(prep['native_shape']),
        original_native_dtype=z.dtype==np.float32,owned_count_exact=int(owned.sum())==2383909,
        all_held_cells_bit_exact=np.array_equal(z[~owned],before[~owned]),all_owned_cells_use_original_return=np.array_equal(z[owned],native_return[owned]),
        all_native_shore_floors_survive_complete_return=bool((z[yy,xx]>=target).all()),finite_native_state=bool(np.isfinite(z).all()))
    payload=report.parent/'CARRAND_NATIVE_RAW_GROWTH_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,z=z,returned_tile=native_return,packed_owned=np.packbits(owned,axis=1,bitorder='little'),native_bbox=np.asarray(prep['native_bbox']),crest_history=history)
    dest=report.parent/'CARRAND_NATIVE_RAW_GROWTH_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],operator=operator,
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),native_bbox=prep['native_bbox'],native_shape=list(z.shape),
        model_steps=done,owned_cells=int(owned.sum()),native_floor_margin_min_m=float(np.min(z[yy,xx].astype(np.float64)-target)),
        original_full_precision_checkpoint=growth['checkpoint'],raw_growth_complete=True,native_return_complete=all(checks.values()),
        whole_fits_complete=False,terrain_complete=False,hydrology_computed=False,
        scope='Original D47 float32 engine delivery, float64 Gaussian and native float32 interpolation, followed by owned-cell assembly. Held water, islands and background retain prepared heights. This is raw native growth awaiting whole-component fits and later stages.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
