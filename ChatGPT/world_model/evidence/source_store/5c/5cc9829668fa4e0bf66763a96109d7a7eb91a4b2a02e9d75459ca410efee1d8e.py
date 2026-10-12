"""Enforced resource direction, exact checkpoint null path and fresh recovery."""
import copy
import ctypes as ct
import hashlib
from pathlib import Path
import sys
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v3 import validate_policy, bound
import saral_driver_growth_state_v2 as old
import saral_driver_growth_state_v3 as new
from world_model.windows_job import kernel, SIZE_T


def witness(engine):
    yy, xx = np.mgrid[:24, :26]
    z = (200 + 3*yy + 5*np.abs(xx-13) + .1*yy*xx).astype(np.float32)
    held = np.zeros(z.shape, bool); held[0] = held[-1] = True; held[:, 0] = held[:, -1] = True
    out = held.copy(); geom = engine.geom_from_affine(np.eye(2), 1., 1., np.zeros(z.shape))
    return (engine, z, geom, held, out, .00125, .3, np.full(z.shape, .0006), 8., ~held)


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values(): bound(ref)
    policy_path, _ = validate_policy(cfg); policy = load_json(policy_path); checks = {}
    api = kernel(); affinity, system = SIZE_T(), SIZE_T()
    assert api.GetProcessAffinityMask(api.GetCurrentProcess(), ct.byref(affinity), ct.byref(system))
    checks['four_cpu_affinity_slots_enforced'] = affinity.value.bit_count() == 4
    checks['decimal_12gb_ceiling'] = policy['limits']['memory_bytes'] == 12_000_000_000
    checks['original_output_deadline_attempts_retained'] = (policy['limits']['output_bytes'], policy['limits']['wall_seconds'], policy['limits']['max_attempts']) == (134217728, 120, 1)
    for name, edit in [('wrong_scope', lambda c: c['execution'].update(scope_id='whole-world')),
                       ('unknown_phase', lambda c: c['execution'].update(phase='rollout')),
                       ('premature_growth', lambda c: c['execution'].update(phase='growth'))]:
        bad = copy.deepcopy(cfg); edit(bad)
        try: validate_policy(bad)
        except ValueError: checks[name+'_rejected'] = True
        else: checks[name+'_rejected'] = False
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_erosion_v7 as engine
    args = witness(engine)
    if 'recovery_control' not in cfg:
        a, ar = old.grow(*args, report.parent/'legacy.npz', 'resource-proof', 2, 100000., True, chunk_steps=1)
        b, br = new.grow(*args, report.parent/'default.npz', 'resource-proof', 2, 100000., True, chunk_steps=1)
        checks['default_delegates_to_original_signature'] = ar['exact_state']['signature'] == br['exact_state']['signature']
        checks['default_exact_original_terrain'] = np.array_equal(a, b)
        c, cr = new.grow(*args, report.parent/'extended_reference.npz', 'resource-proof', 2, 100000., True, chunk_steps=1, checkpoint_max_blob_bytes=126*1048576)
        checks['extended_limit_exact_original_terrain'] = np.array_equal(a, c)
        paused = report.parent/'interrupted.npz'
        try: new.grow(*args, paused, 'resource-proof', 2, 100000., True, chunk_steps=1, pause_after_steps=1, checkpoint_max_blob_bytes=126*1048576)
        except SystemExit as exc: checks['deliberate_interruption_after_durable_step'] = exc.code == 86
        else: checks['deliberate_interruption_after_durable_step'] = False
        signature = cr['exact_state']['signature']; journal = new._store(paused, signature, 126*1048576)
        checks['one_published_step_before_fresh_process'] = [r['state']['done'] for r in journal.recover()] == [1]
        # Actual uncompressible state above the former 8 MiB blob bound.
        rng = np.random.default_rng(120004); large = rng.standard_normal((1024, 1200)); pits = np.zeros(large.shape, bool)
        bigsig = hashlib.sha256(b'carrand-explicit-checkpoint-budget-v1').hexdigest(); bigpath = report.parent/'large_checkpoint.npz'
        new._save(bigpath, large, pits, [1.], [{'step': 1}], bigsig, 1, None, {}, 126*1048576)
        commit = new._store(bigpath, bigsig, 126*1048576).recover()[0]
        checks['saved_checkpoint_exceeds_old_blob_limit'] = commit['blob']['bytes'] > 8*1048576
        try: old._store(bigpath, bigsig).recover()
        except ValueError: checks['old_blob_limit_still_enforced'] = True
        else: checks['old_blob_limit_still_enforced'] = False
        saved = report.parent/'CHECKPOINT_REFERENCE_v1.npz'
        with saved.open('xb') as f: np.savez_compressed(f, z=a)
        state = dict(reference=dict(path=saved.relative_to(ROOT).as_posix(), **file_identity(saved)),
                     interrupted_path=paused.relative_to(ROOT).as_posix(), signature=signature,
                     large_path=bigpath.relative_to(ROOT).as_posix(), large_signature=bigsig,
                     large_blob_bytes=commit['blob']['bytes'])
        fresh = False
    else:
        prior = load_json(bound(cfg['recovery_control'])); assert prior['passed']; state = prior['checkpoint_state']
        prior_receipt = load_json(bound(cfg['recovery_receipt'])); assert prior_receipt['passed'] and prior_receipt['accounting']['active_processes'] == 0
        # Copy the immutable committed journal to a fresh continuation root; retain the interrupted attempt.
        import shutil
        source = (ROOT/state['interrupted_path']).with_suffix('.journal'); continuation = report.parent/'continued.npz'
        shutil.copytree(source, continuation.with_suffix('.journal'))
        z, rec = new.grow(*args, continuation, 'resource-proof', 2, 100000., True, chunk_steps=1, checkpoint_max_blob_bytes=126*1048576)
        with np.load(bound(state['reference']), allow_pickle=False) as f: expected = f['z']
        checks['fresh_process_exact_recovery'] = np.array_equal(z, expected) and rec['exact_state']['resumed']
        checks['fresh_process_signature_exact'] = rec['exact_state']['signature'] == state['signature']
        checks['fresh_process_contiguous_steps'] = rec['exact_state']['done'] == 2 and rec['exact_state']['commits'] == 2
        original = new._store(ROOT/state['interrupted_path'], state['signature'], 126*1048576).recover()
        checks['interrupted_attempt_unchanged'] = [r['state']['done'] for r in original] == [1]
        store = new._store(ROOT/state['large_path'], state['large_signature'], 126*1048576); last = store.recover()[-1]
        with np.load(store.root/last['blob']['path'], allow_pickle=False) as f:
            checks['large_blob_fresh_process_bit_exact'] = np.array_equal(f['z64'], np.random.default_rng(120004).standard_normal((1024,1200)))
        fresh = True
    checks = {k: bool(v) for k, v in checks.items()}; assert all(checks.values()), checks
    dest = report.parent/'CARRAND_RESOURCE_CEILING_v1.json'
    write_new_json(dest, dict(passed=True, checks=checks, inputs=cfg['inputs'], execution=cfg['execution'], checkpoint_state=state,
                             exact_recovery_verified=fresh, cpu_affinity_mask=int(affinity.value), full_growth_step_verified=False,
                             scope='Resource enforcement and actual-engine tiny checkpoint witnesses only. Full northern driver preparation and growth still required; no synthetic terrain adopted. The 126 MiB blob ceiling reserves 2 MiB within each job output limit; it does not guarantee a full evolved checkpoint will compress to fit.'))
    write_new_json(report, dict(passed=True, control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
