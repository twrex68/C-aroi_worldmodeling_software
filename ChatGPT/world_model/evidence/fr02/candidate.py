"""Prepared checkpointed replay; do not execute without the new run release."""
import gc
import json
from pathlib import Path
import subprocess
import sys
import time
from dataclasses import asdict

import numpy as np

from world_model.evidence.wa33.common import dispatch, write
from world_model.evidence.cw02.test import connections, require
from world_model.evidence.ce02.test import course_controls, focus_field
from world_model.evidence.cf02.pins import exact_fixed_pair
from world_model.evidence.fn02.wall import apply as wall_step
from world_model.obligations import declared
from world_model.terrain_history import NativeLandscape
from world_model import terrain_inherited as inherited, terrain_structure as structure


def hydraulic_witnesses(model):
    """Two current finite-water paths, not a replacement bed-slope requirement."""
    receiver = model.hydraulic_receiver
    head = np.maximum(model.surface_m, np.where(np.isfinite(model.water_stage_m),
                                               model.water_stage_m, model.surface_m)).ravel()
    rows = []
    for xx, yy in ((32900., 18100.), (32900., 23700.)):
        row, col = (int(round((v+3200.)/50.)) for v in (yy, xx))
        node = row*model.shape[1]+col
        count, rise = 0, 0.
        while int(receiver[node]) != node and not model.outlets.ravel()[node]:
            target = int(receiver[node])
            rise = max(rise, float(head[target]-head[node]))
            node = target
            count += 1
            assert count < model.surface_m.size, 'Fresh hydraulic path cycles'
        terminal = divmod(node, model.shape[1])
        rows.append(dict(start_xy_m=[xx, yy], terminal_row_col=list(terminal),
            links=count, maximum_head_rise_m=rise,
            reaches_west_receiver=bool(model.outlets.ravel()[node] and terminal[1] == 0 and rise <= 1.e-8)))
    return rows


def main(a):
    assert declared.record()['declaration']['no_world_region']
    started = time.monotonic()
    frozen = json.loads((Path(__file__).parent/'CANDIDATE-INPUTS.json').read_bytes())
    for group in ('sources', 'rulings'):
        for name, identity in frozen[group].items():
            path = Path(name) if Path(name).is_absolute() else a.root/name
            require(path, identity)
    prior = json.loads((a.root/'ChatGPT/world_model/evidence/fn02/preflight_r1/out/CHECKS.json').read_bytes())
    assert prior['all_required_checks_passed']
    catalog = json.loads((a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json').read_bytes())
    for key in ('approval', 'reference_view'):
        require(Path('F:/LP-terrain')/catalog[key]['path'], catalog[key]['identity'])

    def progress(phase, step=0):
        write(a.out/'PROGRESS.json', dict(phase=phase, completed_updates=step,
            prescribed_updates=24, elapsed_seconds=time.monotonic()-started))

    progress('Reproduce frozen baseline; initialize structural rock at native 50 m')
    axis = np.arange(769)*50.-3200.
    x, y = np.meshgrid(axis, axis)
    legacy = inherited.construct('canyon_mesa', x, y, seed=17)
    baseline = (legacy['bedrock']+legacy['soil'])[64:-64, 64:-64].copy()
    saved = a.root/'ChatGPT/world_model/evidence/cr02/readback_r4/out/saved-canyon'
    build = json.loads((saved/'BUILD.json').read_bytes())
    require(saved/'terrain.npz', build['terrain'])
    with np.load(saved/'terrain.npz', allow_pickle=False) as data:
        np.testing.assert_array_equal(baseline, data['initial'])
    baseline_routes = connections(legacy['bedrock']+legacy['soil'])
    assert all(r['reaches_west_receiver'] for r in baseline_routes)
    raw = structure.construct('canyon_mesa', x, y, seed=17)
    fixed, outlets, target = course_controls(x, y, legacy, raw, 50.)
    bed, soil = raw['bedrock'].copy(), raw['soil'].copy()
    pins = exact_fixed_pair(bed, soil, fixed, target, 50.)
    params = raw['parameters']
    model = NativeLandscape(bed, soil, spacing_m=50., datum_m=raw['strata_datum'],
        displacement_m=raw['displacement'], strength=raw['strength'], fixed=fixed, outlets=outlets,
        layer_spacing_m=params['layer_spacing_m'], cap_thickness_m=22.,
        cap_strength=params['cap_strength'], cap_contact_m=raw['cap_contact'], flow_partition='mfd')
    np.testing.assert_array_equal(model.surface_m[fixed], target[fixed])
    model.check()
    write(a.out/'INITIAL-CHECKS.json', dict(baseline_exact=True, fixed_samples=int(fixed.sum()),
        exact_pins=pins, native_spacing_m=50., full_shape=[769,769], crop_shape=[641,641],
        seed=17, coarse_stages=0, geometry_noise_added=False, development_years=108000.))
    del legacy, x, y, bed, soil
    gc.collect()
    # Save the valid initial state, then atomically replace this same file after
    # EVERY completed erosion + wall + hydraulic-refresh update.
    latest = a.out/'LATEST-COMPLETE-50m.npz'
    model.save(latest)
    steps = []
    rng = np.random.default_rng(17)
    for step in range(24):
        assert time.monotonic()-started < frozen['evolution_ceiling_seconds'], 'Evolution allocation reached; reserve export time, no expansion'
        focus = focus_field(model.surface_m, 50.)
        erosion_started = time.monotonic()
        model.evolve(4500., uplift_m_per_year=raw['uplift_rate']*.25,
            erodibility=params['erodibility']*(.19+.65*focus),
            diffusivity=params['diffusivity'], weathering_m_per_year=params['weathering'],
            settling_velocity_m_per_year=params['settling_velocity'], runoff_m_per_year=1.,
            threshold_cells=16.)
        erosion_seconds = time.monotonic()-erosion_started
        wall_started = time.monotonic()
        wall = wall_step(model, 4500., seed=int(rng.integers(0, 2**31-1)))
        np.testing.assert_array_equal(model.surface_m[fixed], target[fixed])
        residual = model.check()
        wall_seconds = time.monotonic()-wall_started
        gc.collect()  # Release detached Landlab grid cycles before checkpoint I/O.
        checkpoint_started = time.monotonic()
        staging = a.out/'CHECKPOINT-WRITING.npz'
        model.save(staging)
        staging.replace(latest)  # Preserve the preceding checkpoint if writing fails.
        checkpoint_seconds = time.monotonic()-checkpoint_started
        steps.append(dict(update=step+1, time_years=model.time_years,
                          solid_residual_m3=residual, wall=wall,
                          erosion_seconds=erosion_seconds, wall_seconds=wall_seconds,
                          checkpoint_seconds=checkpoint_seconds))
        write(a.out/'STEPS.json', steps)
        progress('Native 50 m erosion, connected failure and hydraulic refresh', step+1)
    progress('Save and verify native restart', 24)
    model.save(a.out/'NATIVE-50m-RESTART.npz')
    resumed = NativeLandscape.load(a.out/'NATIVE-50m-RESTART.npz')
    for name in ('bedrock_m','cover_m','water_storage_m3','water_stage_m','pending_solid_m3'):
        np.testing.assert_array_equal(getattr(model, name), getattr(resumed, name))
    del resumed
    routes = hydraulic_witnesses(model)
    routes_pass = all(r['reaches_west_receiver'] for r in routes)
    write(a.out/'CONNECTIONS.json', dict(baseline=baseline_routes, candidate=routes,
        current_hydraulics=True, all_mfd_branches_qualified=False))
    candidate = model.surface_m[64:-64, 64:-64].copy()
    np.savez_compressed(a.out/'SURFACES.npz', baseline=baseline, candidate=candidate)
    checks = dict(baseline_exact=True, controls_exact=True, restart_exact=True,
        native_spacing_m=50., native_updates=24, coarse_stages=0,
        current_principal_connections=routes_pass, all_required_checks_passed=routes_pass,
        surface_change_m=[float((candidate-baseline).min()),float((candidate-baseline).max())],
        wall_events=sum(r['wall']['events'] for r in steps),
        ledger=asdict(model.ledger), water_ledger=asdict(model.water_ledger),
        uc_informational_by_author=True, accepted=False, production_enabled=False)
    write(a.out/'CHECKS.json', checks)
    del model, raw, candidate, baseline, focus
    gc.collect()
    progress('Render one native comparison using unchanged approved F3 display', 24)
    subprocess.run([frozen['gis_python'], '-B', str(a.root/'ChatGPT/world_model/evidence/fn02/render.py'),
                    '--root', str(a.root), '--work', str(a.work), '--out', str(a.out)], check=True)
    for group in ('sources', 'rulings'):
        for name, identity in frozen[group].items():
            path = Path(name) if Path(name).is_absolute() else a.root/name
            require(path, identity)
    write(a.out/'COMPLETE.json', dict(status='COMPLETE_REVIEW_REQUIRED' if routes_pass else 'REJECTED_ROUTE_CHECK',
        elapsed_seconds=time.monotonic()-started, accepted=False, production_enabled=False,
        required_checks_passed=routes_pass, native_32km_comparison='FULL-COMPARISON.png'))
    assert routes_pass, 'Fresh principal hydraulic connection check failed; no further terrain run'


if __name__ == '__main__':
    dispatch(main)
