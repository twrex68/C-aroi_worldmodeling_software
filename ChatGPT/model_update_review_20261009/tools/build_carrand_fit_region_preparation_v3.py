"""Save the original D47 preparation on a complete registered dependency tile."""
import hashlib
import io
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_fit_region_native_preparation_v3 import prepare


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values(): bound(ref)
    env, src, core, meta, code = prepare(cfg)
    plan = load_json(bound(cfg['inputs']['plan'])); part = cfg['part']; assert part in (1, 2)
    primary_keys = ('zs', 'u', 'km', 'dmf', 'accf', 'ceil')
    if part == 2:
        prior = load_json(bound(cfg['inputs']['primary']))
        assert prior['passed'] and prior['part'] == 1
        assert prior['inputs']['plan'] == cfg['inputs']['plan']
        with np.load(bound(prior['payload']), allow_pickle=False) as f:
            for k in primary_keys:
                meta['checks']['primary_replay_exact_'+k] = np.array_equal(f[k], env[k][core])
    keys = primary_keys if part == 1 else ('zs_fit', 'upl_tr', 'phc_hills', 'phc_bgp', 'hh_excl', 'rk_aff', 'lab_l0','ps_rel','ps_crest','ps_spur','ps_wapp','ps_uzone')
    out = {k: np.ascontiguousarray(env[k][core]) for k in keys if env[k] is not None}
    if part == 2:
        out.update(driver_outlets=src['driver_outlets'][core],
                   driver_protect=(src['driver_protect'] | src['fixed'])[core], owned=src['saved_own'][core],post_saddle_domain=src['post_saddle_domain'][core])
    if part == 2:
        out.update({k: src[k][core] for k in ('saral_native_bank_active','saral_native_valley_active','saral_native_land_target_m','saral_native_inner_bank','carrand_reference_m')})
    out = {k: np.ascontiguousarray(v) for k, v in out.items()}
    hashes = {k: dict(shape=list(v.shape), dtype=v.dtype.str, sha256=hashlib.sha256(memoryview(v).cast('B')).hexdigest()) for k, v in out.items()}
    out['native_bbox'] = np.array(plan['native_bbox'])
    b = io.BytesIO(); np.savez_compressed(b, **out); size = b.tell()
    meta['checks']['output_below_ceiling'] = size < 124*1048576
    path = report.parent/f'CARRAND_FIT_REGION_PREPARATION_PART_{part}_v3.npz'
    payload = None
    if meta['checks']['output_below_ceiling']:
        with path.open('xb') as f: f.write(b.getbuffer())
        payload = dict(path=path.relative_to(ROOT).as_posix(), **file_identity(path))
    codepath = report.parent/'D47_FIT_REGION_PREPARATION_ADAPTED_v2.py'
    with codepath.open('x', encoding='utf-8') as f: f.write(code)
    dest = report.parent/'CARRAND_FIT_REGION_PREPARATION_v3.json'
    write_new_json(dest, dict(passed=all(meta['checks'].values()), part=part, inputs=cfg['inputs'],
                   noises=cfg['noises'], parts=cfg['parts'], **meta, fields=hashes, payload=payload,
                   compressed_bytes=size, native_bbox=plan['native_bbox'], initial_region=plan['initial_region'],
                   adapted_source=dict(path=codepath.relative_to(ROOT).as_posix(), **file_identity(codepath)),
                   full_driver_prepared=False, terrain_grown=False, whole_fits_complete=False,
                   scope='Original D47 pre-growth arithmetic on certified regional support, using original global operands. Both immutable halves and independent validation are required before preparation acceptance. No resampling or erosion; source ceilings remain for their inherited post-growth fitting stage.'))
    write_new_json(report, dict(passed=all(meta['checks'].values()), control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
