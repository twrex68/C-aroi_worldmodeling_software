"""One bounded feedback step through existing hydrology and erosion producers.

The first integration accepts a complete square-metric land window. It checks
that incoming runoff is reproducible from climate and the parent terrain, feeds
it into erosion v8, reroutes the resulting bed, and invalidates dependent products.
It does not invent new climate on changed terrain or authorize real production.
Checkpoint publication and Windows ownership reuse the established primitives.
"""
from contextlib import contextmanager
import hashlib
import io
import os
from pathlib import Path
import platform

import numpy as np
import numba
import cearoi_erosion_v8 as erosion
import cearoi_hydro_v3 as hydro
from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import ContractError, exact_keys, identifier
from .safe_io import array_headers, file_identity, load_json, resolve_asset

CODE_PATHS = tuple('v3_new_world/modeling/scripts/' + name + '.py' for name in (
    'cearoi_erosion_v4', 'cearoi_erosion_v6', 'cearoi_erosion_v7', 'cearoi_erosion_v8',
    'cearoi_hydro_v3', 'c1_s12_medium_chain_v63')) + tuple(
    'ChatGPT/world_model/' + name + '.py' for name in (
        'refinement_feedback', 'checkpoint', 'completion', 'contracts', 'safe_io', 'windows_job'))
MAX_CELLS = 65536


def require(test, message):
    if not test:
        raise ContractError(message)


@contextmanager
def _writer_lock(path):
    if os.name == 'nt':
        from .windows_job import ExclusiveRunLock
        with ExclusiveRunLock(path):
            yield
    else:
        import fcntl
        with Path(path).open('a+b') as stream:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            try:
                yield
            finally:
                fcntl.flock(stream, fcntl.LOCK_UN)


def _arrays(root, spec):
    exact_keys(spec, {'path', 'sha256', 'bytes'}, 'input')
    path = resolve_asset(root, spec['path'])
    require(file_identity(path) == {k: spec[k] for k in ('sha256', 'bytes')}, 'Input identity differs')
    array_headers(path, max_payload_bytes=64 * 1024**2)
    with np.load(path, allow_pickle=False) as saved:
        return {key: saved[key] for key in saved.files}


def _finite(value, shape, name, *, nonnegative=False):
    a = np.asarray(value)
    require(a.shape == shape and a.dtype.kind in 'fi' and np.isfinite(a).all(), name + ' shape/finite values')
    if nonnegative:
        require(bool((a >= 0).all()), name + ' must be nonnegative')
    return np.ascontiguousarray(a, np.float64)


def control_identity(protect, outlets, connections):
    return hashlib.sha256(canonical_bytes(dict(authored_fixed=protect.tolist(),
        outlets=outlets.tolist(), required_connections=connections))).hexdigest()


def execute(profile_path, root, out, *, resume=False, on_phase=None):
    """Save one immutable, resumable generation; no old input or result is replaced."""
    root = Path(root).resolve(strict=True)
    requested_out = Path(out).absolute()
    out = requested_out.resolve()
    require(requested_out == out and out.is_relative_to(root) and out != root,
            'Output must be an unlinked dedicated path within the project')
    profile = load_json(Path(profile_path))
    exact_keys(profile, {'schema', 'world_id', 'generation_id', 'parent_generation_id',
        'production_authorized', 'inputs', 'code', 'grid', 'lineage', 'hydrology_parameters',
        'erosion_parameters', 'reference_runoff_mm', 'required_connections', 'seed'}, 'feedback profile')
    require(profile['schema'] == 'terrain-feedback-slice-v1' and profile['production_authorized'] is False,
            'Only diagnostic feedback slice profiles are supported')
    for name in ('world_id', 'generation_id', 'parent_generation_id'):
        identifier(profile[name], name)
    require(profile['generation_id'] != profile['parent_generation_id'], 'New generation ID required')
    require(type(profile['seed']) is int, 'Explicit integer seed required')
    require(set(profile['code']) == set(CODE_PATHS), 'Complete declared feedback code closure required')
    for name, digest in profile['code'].items():
        require(file_identity(resolve_asset(root, name))['sha256'] == digest, 'Code identity differs: ' + name)
    exact_keys(profile['inputs'], {'terrain', 'climate', 'hydrology'}, 'inputs')
    exact_keys(profile['lineage'], {'climate_terrain_sha256', 'hydrology_terrain_sha256',
        'hydrology_climate_sha256', 'authored_controls_sha256'}, 'lineage')
    lineage, inputs = profile['lineage'], profile['inputs']
    require(lineage['climate_terrain_sha256'] == inputs['terrain']['sha256']
        and lineage['hydrology_terrain_sha256'] == inputs['terrain']['sha256']
        and lineage['hydrology_climate_sha256'] == inputs['climate']['sha256'], 'Stale feedback lineage')
    controls_hash = lineage['authored_controls_sha256']
    require(isinstance(controls_hash, str) and len(controls_hash) == 64
            and all(c in '0123456789abcdef' for c in controls_hash), 'Authored control identity required')
    grid = exact_keys(profile['grid'], {'spacing_m', 'shape', 'crs', 'origin_xy',
        'height_datum', 'climate_effective_spacing_m'}, 'grid')
    require(type(grid['spacing_m']) is int and 0 < grid['spacing_m'] <= 50, 'Retained land spacing must be at most 50 m')
    shape = tuple(grid['shape'])
    require(len(shape) == 2 and all(type(n) is int and n >= 3 for n in shape)
            and shape[0]*shape[1] <= MAX_CELLS, 'Bounded rectangular window required')
    require(isinstance(grid['crs'], str) and grid['crs'] and isinstance(grid['height_datum'], str)
            and grid['height_datum'] and len(grid['origin_xy']) == 2
            and all(np.isfinite(x) for x in grid['origin_xy']), 'Explicit georeferencing and datum required')
    require(np.isfinite(grid['climate_effective_spacing_m']) and grid['climate_effective_spacing_m'] > 0,
            'Declare climate support separately from terrain spacing')
    terrain, climate, water = (_arrays(root, inputs[k]) for k in ('terrain', 'climate', 'hydrology'))
    exact_keys(terrain, {'height_m', 'authored_fixed', 'outlets'}, 'terrain arrays')
    z = terrain['height_m']
    require(z.dtype == np.float32, 'Retained float32 terrain required for exact protected-cell custody')
    _finite(z, shape, 'terrain')
    for name in ('authored_fixed', 'outlets'):
        require(terrain[name].shape == shape and terrain[name].dtype == bool, name + ' boolean mask required')
    protect, outlets = terrain['authored_fixed'], terrain['outlets']
    require(bool(outlets.any()) and bool(protect[outlets].all()), 'Explicit protected receiving outlets required')
    edge = np.zeros(shape, bool); edge[[0, -1], :] = True; edge[:, [0, -1]] = True
    require(not bool((outlets & ~edge).any()), 'This slice supports boundary outlets only')
    exact_keys(climate, {'precip_mm_phase', 'temperature_c', 'toa_w_m2', 'precip_mm_360d'}, 'climate arrays')
    n = z.size
    p = _finite(climate['precip_mm_phase'], (n, 16), 'precipitation', nonnegative=True)
    t = _finite(climate['temperature_c'], (n, 16), 'temperature')
    ra = _finite(climate['toa_w_m2'], (n, 16), 'TOA radiation', nonnegative=True)
    annual = _finite(climate['precip_mm_360d'], (n,), '360-day precipitation', nonnegative=True)
    hp = exact_keys(profile['hydrology_parameters'], {'n_years', 'phase_d', 'tau_gl_d', 'alpha'}, 'hydrology parameters')
    require(type(hp['n_years']) is int and 1 <= hp['n_years'] <= 100
            and all(np.isfinite(hp[k]) and hp[k] > 0 for k in ('phase_d', 'tau_gl_d', 'alpha')), 'Invalid hydrology parameters')
    exact_keys(water, {'runoff_mm_phase'}, 'hydrology arrays')
    runoff = _finite(water['runoff_mm_phase'], (n, 16), 'runoff', nonnegative=True)
    expected = hydro.bucket(p, t, ra, annual, z.ravel().astype(float), np.zeros(n, bool), **hp)[0]
    require(np.allclose(runoff, expected, rtol=1e-12, atol=1e-9), 'Hydrology does not reproduce from pinned terrain and climate')
    ep = exact_keys(profile['erosion_parameters'], set(erosion.DEFAULT_PARAMS), 'explicit erosion parameters')
    require(type(ep['n_steps']) is int and 1 <= ep['n_steps'] <= 20, 'Bounded erosion steps required')
    require(all(np.isscalar(v) and np.isfinite(v) and v >= 0 for v in ep.values()), 'Finite nonnegative erosion parameters required')
    require(ep['dt'] > 0 and ep['Sc'] > 0 and ep['eps'] > 0 and ep['m_exp'] > 0
            and ep['denude_sigma_px'] == 0, 'Positive physics scales; no uncalibrated pixel smoothing')
    ref = profile['reference_runoff_mm']
    require(type(ref) in (int, float) and np.isfinite(ref) and ref > 0, 'Positive same-period reference runoff required')
    connections = profile['required_connections']
    require(isinstance(connections, list) and all(isinstance(pair, list) and len(pair) == 2
        and all(type(i) is int and 0 <= i < n for i in pair) for pair in connections), 'Explicit valid required connections')
    require(controls_hash == control_identity(protect, outlets, connections), 'Authored controls differ')
    require(erosion.derive_diff_substeps(ep['D'], ep['Sc'], ep['dt'], grid['spacing_m']/1000.) <= 256,
            'Diffusion exceeds bounded slice substeps')
    dependencies = dict(profile=profile, environment=dict(python=platform.python_version(), numpy=np.__version__, numba=numba.__version__))
    signature = hashlib.sha256(canonical_bytes(dependencies)).hexdigest()
    # A dedicated output root must not contain any input, even when resume is requested.
    require(all(not resolve_asset(root, spec['path']).is_relative_to(out) for spec in inputs.values()), 'Output overlaps inputs')
    out.mkdir(parents=True, exist_ok=True)
    require(not out.is_symlink(), 'Output link refused')
    with _writer_lock(out / 'feedback.lock'):
        store = CheckpointStore(out / 'journal', signature, max_blob_bytes=64*1024**2, max_entries=1)
        saved = store.recover()
        if saved:
            require(resume, 'Generation already exists; explicit resume required')
            return saved[0]
        require(resume or not list((out / 'journal').iterdir()), 'Interrupted generation requires explicit resume')
        spacing = grid['spacing_m'] / 1000.
        geom = {k: np.full(shape, v) for k, v in dict(gyy=spacing, gxy=0., gyx=0., gxx=spacing, area_km2=spacing**2).items()}
        evolved, report = erosion.erode(z, geom=geom, protect=protect, outlets=outlets, params=ep,
            routing='dinf', required_connections=connections, runoff_mm=runoff.sum(axis=1).reshape(shape), reference_runoff_mm=ref)
        require(np.array_equal(evolved[protect], z[protect]), 'Authored terrain changed')
        require(np.isfinite(evolved).all() and report['bed_connectivity']['new_interior_pits_final'] == 0,
                'Nonfinite terrain or new interior pits')
        route = erosion.dinf_receivers(evolved.astype(float).ravel(), outlets.ravel(),
            *(geom[k].astype(np.float32).ravel() for k in ('gyy', 'gxy', 'gyx', 'gxx')),
            *shape, False, erosion._F_CDY, erosion._F_CDX, erosion._F_DDY, erosion._F_DDX)
        for recv, weight in zip(route[:2], route[2:4]):
            active = (recv >= 0) & (weight > 0)
            require(bool((evolved.ravel()[active] > evolved.ravel()[recv[active]]).all()), 'Raw flow has an uphill branch')
        changed = not np.array_equal(z, evolved)
        # Timing is evidence in the owner report, not deterministic output identity.
        report = {k:v for k,v in report.items() if not k.startswith('seconds')}
        for step in report['steps']:
            step.pop('seconds', None)
        state = dict(schema='terrain-feedback-result-v1', dependencies=dependencies,
            generation_id=profile['generation_id'], parent_generation_id=profile['parent_generation_id'],
            terrain_changed=changed, production_authorized=False, calibrated=False,
            climate_current=not changed, hydrology_current=not changed,
            required_recomputation=['climate', 'hydrology', 'joins', 'district_morphology', 'gis_export'] if changed else [],
            cycle_complete=False, erosion=report, raw_routing_role='geometry only; not refreshed climate or discharge')
        payload = io.BytesIO()
        np.savez(payload, height_m=evolved, authored_fixed=protect, outlets=outlets,
                 receiver1=route[0].reshape(shape), receiver2=route[1].reshape(shape),
                 weight1=route[2].reshape(shape), weight2=route[3].reshape(shape))
        return store.commit(payload.getvalue(), state, on_phase=on_phase)
