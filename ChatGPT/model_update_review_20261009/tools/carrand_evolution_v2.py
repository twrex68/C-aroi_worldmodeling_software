"""Bounded integration of the actual v7 erosion loop with exact saved state.

Only fixed-step, drain-mode, zero-denudation runs are supported. The original
engine remains unchanged. Its float64 end-of-step state is captured through
its existing callback before its float32 delivery conversion. No randomness
or solver warm-start state exists between these complete erosion steps.
"""
from pathlib import Path
import hashlib
import io
import json
import os
import sys

import numpy as np
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, file_identity, load_json, write_new_json
from world_model.checkpoint import CheckpointStore
from world_model.completion import canonical_bytes

SCRIPTS = ROOT / 'v3_new_world/modeling/scripts'
sys.path.insert(0, str(SCRIPTS))


def identity(path):
    return dict(path=path.relative_to(ROOT).as_posix(), **file_identity(path))


def read_bound(row):
    path = ROOT / row['path']
    if file_identity(path) != {k: row[k] for k in ('sha256', 'bytes')}:
        raise ValueError('Changed dependency: ' + row['path'])
    return path


def encode_state(z64, initial_pits, diagnostics):
    if z64.dtype != np.float64 or not np.isfinite(z64).all():
        raise ValueError('Checkpoint needs finite float64 evolving terrain')
    stream = io.BytesIO()
    np.savez_compressed(stream, z64=z64, initial_pits=initial_pits,
                        diagnostics=np.array(json.dumps(diagnostics, sort_keys=True)))
    return stream.getvalue()


def decode_state(raw):
    with np.load(io.BytesIO(raw), allow_pickle=False) as a:
        if set(a.files) != {'z64', 'initial_pits', 'diagnostics'}:
            raise ValueError('Unsupported evolving-state payload')
        z, pits = a['z64'], a['initial_pits']
        diagnostics = json.loads(str(a['diagnostics']))
    if z.dtype != np.float64 or pits.dtype != bool or z.shape != pits.shape or not np.isfinite(z).all():
        raise ValueError('Invalid evolving terrain state')
    return z, pits, diagnostics


def evolve(engine, z64, initial_pits, diagnostics, args, steps):
    """Run the unchanged engine, retaining its exact final internal state."""
    if args.get('fill_mode') != 'drain' or args['params'].get('denude_sigma_px', 0) != 0:
        raise ValueError('Recovery supports drain mode without terminal denudation only')
    if any(k in args for k in ('stop', 'required_connections', 'wrap_x')):
        raise ValueError('Unsupported evolving-state option')
    if steps <= 0:
        raise ValueError('Positive bounded step count required')
    saved = {}
    initial_count = len(diagnostics)
    callbacks = []

    def capture(step, terrain, record):
        # Diagnostics always use the original run's pits, including after resume.
        now = engine.local_minima(terrain, False).astype(bool) & ~args['outlets']
        callbacks.append(dict(record, step=initial_count + step,
                              new_interior_pits=int(np.count_nonzero(now & ~initial_pits))))
        if step == steps:
            saved['z64'] = terrain.copy()
        return False

    delivered, report = engine.erode(z64, **dict(args, params=dict(args['params'], n_steps=steps)), stop=capture)
    if 'z64' not in saved or len(callbacks) != steps or len(report['steps']) != steps:
        raise ValueError('Incomplete numerical step sequence')
    for step, crest in zip(report['steps'], callbacks):
        row = {k: v for k, v in step.items() if k not in ('seconds', 'new_interior_pits')}
        row.update(crest)
        diagnostics.append(row)
    if not np.array_equal(delivered, saved['z64'].astype(np.float32)):
        raise ValueError('Unexpected engine delivery conversion')
    return saved['z64'], diagnostics, report


def fixture(cfg, win):
    import cearoi_s12_sheet_geom_v2 as geometry
    original_path = read_bound(win['source_payload'])
    with np.load(original_path, allow_pickle=False) as a:
        original = {k: a[k] for k in a.files}
    base = load_json(read_bound(cfg['inputs']['source_proof']))
    folder = (ROOT / cfg['inputs']['source_proof']['path']).parent
    journal = CheckpointStore(folder / 'checkpoints', base['checkpoint_signature'], max_blob_bytes=1024*1024, max_entries=8)
    entries = journal.recover()
    entry = next(e for e in entries if e['state']['window'] == win['id'])
    with np.load(io.BytesIO((folder / 'checkpoints' / entry['blob']['path']).read_bytes()), allow_pickle=False) as a:
        fields = {k: a[k] for k in a.files}
    ya, yb, xa, xb = win['bbox']
    geom = geometry.sheet_geom('lp', 7572, 8192).geom_grid(np.arange(ya, yb, dtype=float), np.arange(xa, xb, dtype=float))
    # Exactly the driver domain predicate, plus the held native window boundary.
    own = ~fields['protect'] & (fields['u_shape'] > 0) & (np.isin(original['cls'], (4,5,6,11)) | fields['lem_extra'])
    own[0, :] = own[-1, :] = own[:, 0] = own[:, -1] = False
    out = fields['outlets'].copy()
    out[0, :] = out[-1, :] = out[:, 0] = out[:, -1] = True
    out &= ~own | np.isin(original['cls'], (0,1,2))
    prm = cfg['numerics']
    args = dict(geom=geom, protect=(~own).astype(np.uint8), outlets=out,
                params=dict(K=prm['K'] * fields['k_mult'].astype(float),
                            D=prm['D'] * fields['d_mult'].astype(float),
                            dt=prm['dt_years'], denude_sigma_px=0.0),
                uplift=prm['uplift_m_per_year'] * np.where(own, fields['u_shape'], 0).astype(float),
                acc_crit_km2=fields['acc_crit_km2'].astype(float), track_mask=own,
                fill_mode='drain', routing=prm['routing'])
    import carrand_source_support_v2 as carry
    pack=carry.load_pack(ROOT/win['support_manifest']['path'],start_shape:=fields['z_start'].shape,(ya,xa))
    args['bed_floor']=pack['minimum_land_height_m'].astype(float)
    return fields, original, own, args


def worker(report, profile):
    cfg = load_json(profile)
    for row in cfg['inputs'].values(): read_bound(row)
    # Import only in the owned bounded worker. No Python/JIT fallback is permitted.
    sys.path.insert(0,str(ROOT/'ChatGPT/model_update_review_20261009/terrain_candidates_v3'))
    import cearoi_erosion_v8_carrand as engine
    import importlib.metadata
    proof = load_json(read_bound(cfg['inputs']['source_proof']))
    phase = cfg['phase']
    rows = []
    for win in proof['windows']:
        if phase != 'reference' and win['id'] != cfg['recovery_window']:
            continue
        fields, original, own, args = fixture(cfg, win)
        start = fields['z_start'].astype(np.float64)
        initial_pits = engine.local_minima(start, False).astype(bool) & ~args['outlets']
        signature = hashlib.sha256(canonical_bytes(dict(inputs=cfg['inputs'], numerics=cfg['numerics'], window=win['id'], bbox=win['bbox']))).hexdigest()
        journal = CheckpointStore(report.parent / win['id'], signature, max_blob_bytes=1024*1024, max_entries=8)
        diagnostics = []
        if phase == 'reference':
            final, diagnostics, run = evolve(engine, start, initial_pits, diagnostics, args, cfg['numerics']['steps'])
        elif phase == 'interrupt':
            final, diagnostics, run = evolve(engine, start, initial_pits, diagnostics, args, cfg['interrupt_after_steps'])
        elif phase == 'resume':
            interrupted = load_json(read_bound(cfg['interrupted_receipt']))
            if interrupted['exit_code'] != 86 or interrupted['accounting']['active_processes'] != 0 or interrupted['reason'] or interrupted['changed']:
                raise ValueError('No verified planned interruption to resume')
            source = (ROOT / cfg['interrupted_receipt']['path']).with_suffix('.work') / win['id']
            previous = CheckpointStore(source, signature, max_blob_bytes=1024*1024, max_entries=8).recover()
            if len(previous) != 1 or previous[0]['state']['done'] != cfg['interrupt_after_steps']:
                raise ValueError('Unexpected interruption boundary')
            prior = previous[-1]
            z64, initial_saved, diagnostics = decode_state((source / prior['blob']['path']).read_bytes())
            if not np.array_equal(initial_saved, initial_pits) or len(diagnostics) != prior['state']['done']:
                raise ValueError('Original diagnostic baseline/state differs')
            final, diagnostics, run = evolve(engine, z64, initial_pits, diagnostics, args, cfg['numerics']['steps'] - prior['state']['done'])
        else:
            raise ValueError('Unknown phase')
        entry = journal.commit(encode_state(final, initial_pits, diagnostics), dict(schema='carrand-evolving-state-v1',
            window=win['id'], bbox=win['bbox'], done=len(diagnostics), total=cfg['numerics']['steps'],
            dtype='float64', routing=cfg['numerics']['routing'], random_state=None, stop_controller='fixed steps',
            source_state='historical-v20-field-with-v3-source-carry', solver_scope='native erosion kernel; no full Stage C/D, resampling or post-fit'))
        wet = fields['carrand_selected_water']
        row = dict(id=win['id'], bbox=win['bbox'], signature=signature, checkpoint=entry,
                   evolving_cells=int(own.sum()), changed_cells=int(np.count_nonzero(final != start)),
                   max_change_m=float(np.max(np.abs(final - start))),
                   water_cells=int(wet.sum()), water_exact=bool(np.array_equal(final[wet], start[wet])),
                   held_exact=bool(np.array_equal(final[~own], start[~own])),
                   finite=bool(np.isfinite(final).all()), compiled=run['compiled'],
                   diagnostics=diagnostics)
        rows.append(row)
    result = dict(passed=all(r['finite'] and r['held_exact'] and r['water_exact'] for r in rows), phase=phase,
                  windows=rows, inputs=cfg['inputs'], numerics=cfg['numerics'],
                  runtime={k: importlib.metadata.version(k) for k in ('numpy','scipy','numba','llvmlite')},
                  full_stage_execution=False, fresh_stage_c=False, terrain_adopted=False)
    write_new_json(report, result)
    if phase == 'interrupt':
        # Deliberate abrupt exit AFTER committed numerical state and its receipt.
        # The next phase is a separately authorized/configured explicit launch.
        os._exit(86)


def launch(entry, profile):
    cfg = load_json(profile)
    sources = [Path(__file__), *[ROOT/r['path'] for r in cfg['inputs'].values() if r['path'].endswith('.py')]]
    return bounded.run(entry, profile, lambda report: worker(report, profile), extra_sources=sources)
