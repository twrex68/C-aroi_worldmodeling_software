"""One coupled manufactured canyon; no production generator modification.

REUSE CHECK: PLAN.txt records searches of current component code/dispositions,
ct02/cw02, F3 and repository prompts. Compose unchanged NativeLandscape,
terrain_structure, terrain_lateral and the existing F3 convergence calculation.
Reuse cw02's input/control witnesses and original renderer. A separate scoped
driver is needed because ct02's prescribed experiment is immutable history.
"""
import gc
import json
from pathlib import Path
import subprocess
import sys
import time
import unittest

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from world_model.evidence.wa33.common import dispatch
from world_model.evidence.cw02.test import connections, require
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.terrain_history import NativeLandscape
from world_model.terrain_lateral import retreat
from world_model import terrain_inherited as inherited
from world_model import terrain_structure as structure


def focus_field(z, pitch):
    """F3 recut's cross-slope focus, with its lengths in physical metres."""
    smooth = ndimage.gaussian_filter(z, 180./pitch, mode='nearest')
    gy, gx = np.gradient(smooth, pitch)
    slope = np.maximum(.015, np.hypot(gx, gy))
    tx, ty = -gy/slope, gx/slope
    gxy, gxx = np.gradient(gx, pitch)
    gyy, gyx = np.gradient(gy, pitch)
    sag = (tx*tx*gxx+tx*ty*(gxy+gyx)+ty*ty*gyy)*200.**2
    q = np.clip((sag+1.)/8., 0., 1.)
    return ndimage.gaussian_filter(q*q*(3.-2.*q), 105./pitch)


def resize(field, shape):
    result = ndimage.zoom(field, shape[0]/field.shape[0], order=1, prefilter=False)
    assert result.shape == shape
    return result


def course_controls(x, y, full_legacy, raw, pitch):
    if pitch == 50.:
        mask = full_legacy['principal_corridor_mask'].copy()
        fixed_z = full_legacy['bedrock']+full_legacy['soil']
    else:
        mask = np.zeros(x.shape, bool)
        floor = np.full(x.shape, np.inf)
        points = np.column_stack((x.ravel(), y.ravel()))
        for control in inherited.COURSES['canyon_mesa']:
            curve, chain = inherited._sample_course(control)
            distance, nearest = cKDTree(curve).query(points, workers=1)
            use = distance.reshape(x.shape) <= .76*np.sqrt(2.)*pitch
            mask |= use
            levels = (130.+.002*chain[nearest]).reshape(x.shape)
            floor[use] = np.minimum(floor[use], levels[use])
        fixed_z = np.minimum(raw['bedrock'], floor)+raw['soil']
    stride = int(round(pitch/50.))
    legacy_z = (full_legacy['bedrock']+full_legacy['soil'])[::stride, ::stride]
    collar = np.zeros(x.shape, bool)
    cells = 3 if pitch == 50. else 1
    collar[:cells, :] = collar[-cells:, :] = True
    collar[:, :cells] = collar[:, -cells:] = True
    fixed_z = np.where(collar, legacy_z, fixed_z)
    fixed = mask|collar
    outlets = np.zeros(x.shape, bool)
    outlets[[0, -1], :] = True
    outlets[:, [0, -1]] = True
    return fixed, outlets, fixed_z


def native_diagnostics(model):
    receivers, fractions, _, order, area, _ = model.route()
    primary = receivers[np.arange(model.surface_m.size), fractions.argmax(axis=1)]
    terminals = np.arange(len(primary), dtype=np.int32)
    for node in order:
        target = primary[node]
        if target >= 0:
            terminals[node] = terminals[target]
    return dict(area_m2=area.reshape(model.shape),
                terminal_id=terminals.reshape(model.shape),
                convergence=focus_field(model.surface_m, model.spacing_m))


def main(a):
    started = time.monotonic()
    assert declared.record()['declaration']['no_world_region']
    round_dir = Path(__file__).parent
    freeze = json.loads((round_dir/'INPUTS.json').read_bytes())
    for group in ('sources', 'rulings'):
        for name, identity in freeze[group].items():
            require(a.root/name, identity)
    catalog = json.loads((a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json').read_bytes())
    for field in ('approval', 'reference_view'):
        require(Path('F:/LP-terrain')/catalog[field]['path'], catalog[field]['identity'])
    from world_model.tests.test_terrain_history import NativeHistoryTests
    suite = unittest.TestSuite(NativeHistoryTests(name) for name in (
        'test_material_moves_with_uplift', 'test_source_stock_balance_at_two_extents',
        'test_failed_material_is_not_discarded'))
    with (a.out/'COMPONENT-TESTS.txt').open('w', encoding='utf-8') as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    assert result.wasSuccessful(), 'Existing component witness failed; terrain stopped'

    def progress(phase):
        (a.out/'PROGRESS.json').write_text(json.dumps(dict(phase=phase, elapsed_seconds=time.monotonic()-started))+'\n', encoding='utf-8')

    progress('Reproduce default baseline before new candidate')
    axis = np.arange(769)*50.-3200.
    x, y = np.meshgrid(axis, axis)
    legacy = inherited.construct('canyon_mesa', x, y, seed=17)
    baseline = (legacy['bedrock']+legacy['soil'])[64:-64, 64:-64].copy()
    saved = a.root/'ChatGPT/world_model/evidence/cr02/readback_r4/out/saved-canyon'
    require(saved/'BUILD.json', freeze['saved_build'])
    build = json.loads((saved/'BUILD.json').read_bytes())
    require(saved/'terrain.npz', build['terrain'])
    with np.load(saved/'terrain.npz', allow_pickle=False) as data:
        np.testing.assert_array_equal(baseline, data['initial'])
    checks = dict(component_witnesses=3, baseline_exact=True, baseline_max_error_m=0.)
    baseline_connections = connections(legacy['bedrock']+legacy['soil'])
    assert all(r['reaches_west_receiver'] for r in baseline_connections), 'Baseline receiving check failed'
    (a.out/'CHECKS.json').write_text(json.dumps(checks, indent=2)+'\n', encoding='utf-8')
    del x, y
    previous = previous_raw = None
    stages = []
    transfers = []
    for pitch, count, duration in ((200., 24, 2500.), (100., 24, 1500.), (50., 24, 500.)):
        progress('Start coupled stage at '+str(pitch)+' m')
        assert time.monotonic()-started < 480., 'Internal numerical budget reached; no expansion'
        axis = np.arange(round(38400./pitch)+1)*pitch-3200.
        x, y = np.meshgrid(axis, axis)
        raw = structure.construct('canyon_mesa', x, y, seed=17)
        fixed, outlets, fixed_z = course_controls(x, y, legacy, raw, pitch)
        bed = raw['bedrock'].copy()
        cover = raw['soil'].copy()
        displacement = raw['displacement'].copy()
        water = np.zeros(x.shape)
        pending = np.zeros(x.shape)
        transfer = None
        if previous is not None:
            bed += resize(previous.bedrock_m-previous_raw['bedrock'], x.shape)
            displacement += resize(previous.displacement_m-previous_raw['displacement'], x.shape)
            cover = resize(previous.cover_m, x.shape)
            water = resize(previous.water_storage_m3/previous.spacing_m**2, x.shape)*pitch**2
            pending = resize(previous.pending_solid_m3/previous.spacing_m**2, x.shape)*pitch**2
            transfer = dict(from_spacing_m=previous.spacing_m, to_spacing_m=pitch,
                prior_solid_m3=previous.solid_volume_m3(), prior_water_m3=float(previous.water_storage_m3.sum()),
                unspent_bank_geometric_credit_reset_m3=float(sum(previous.bank_credit.values())),
                method='Linear reconstruction of bed change/uplift/cover/stock densities; not conservative continuous history')
        before_pins = bed+cover
        bed[fixed] = fixed_z[fixed]-cover[fixed]
        params = raw['parameters']
        model = NativeLandscape(bed, cover, spacing_m=pitch, datum_m=raw['strata_datum'],
            displacement_m=displacement, strength=raw['strength'], fixed=fixed, outlets=outlets,
            layer_spacing_m=params['layer_spacing_m'], cap_thickness_m=22.,
            cap_strength=params['cap_strength'], cap_contact_m=raw['cap_contact'])
        model.water_storage_m3 = water
        model.water_ledger.supplied_m3 = float(water.sum())
        model.pending_solid_m3 = pending
        model.initial_solid_m3 = model.solid_volume_m3()
        if transfer is not None:
            transfer.update(reconstructed_solid_m3=model.initial_solid_m3,
                reconstructed_water_m3=float(water.sum()),
                solid_reconstruction_difference_m3=model.initial_solid_m3-transfer['prior_solid_m3'],
                water_reconstruction_difference_m3=float(water.sum())-transfer['prior_water_m3'],
                fixed_surface_adjustment_sum_m=float((fixed_z-before_pins)[fixed].sum()))
            transfers.append(transfer)
        del previous, previous_raw, bed, cover, displacement, water, pending, before_pins
        gc.collect()
        initial_stage = model.surface_m.copy()
        initial_graph = model.route()[0].copy()
        events = 0
        for step in range(count):
            assert time.monotonic()-started < 480., 'Internal numerical budget reached; no expansion'
            focus = focus_field(model.surface_m, pitch)
            model.evolve(duration, uplift_m_per_year=raw['uplift_rate']*.25,
                erodibility=params['erodibility']*(.19+.65*focus),
                diffusivity=params['diffusivity'], weathering_m_per_year=params['weathering'],
                settling_velocity_m_per_year=params['settling_velocity'], runoff_m_per_year=1.,
                threshold_cells=40000./pitch**2, critical_slope=params['critical_slope'],
                failure_rate_per_year=.00012)
            events += retreat(model, duration, lateral_k=1.e-5)
            residual = model.check()
            np.testing.assert_array_equal(model.surface_m[fixed], fixed_z[fixed])
            if step%4 == 3:
                progress('Coupled '+str(pitch)+' m: '+str(step+1)+'/'+str(count))
        model.save(a.out/('STAGE-'+str(int(pitch))+'m.npz'))
        restored = NativeLandscape.load(a.out/('STAGE-'+str(int(pitch))+'m.npz'))
        for name in ('bedrock_m', 'cover_m', 'displacement_m', 'water_storage_m3', 'pending_solid_m3'):
            np.testing.assert_array_equal(getattr(restored, name), getattr(model, name))
        del restored
        graph = model.route()[0]
        stage = dict(spacing_m=pitch, shape=list(model.shape), updates=count,
            development_years=model.time_years, solid_residual_m3=residual,
            bank_events=events, ledger=__import__('dataclasses').asdict(model.ledger),
            water_ledger=__import__('dataclasses').asdict(model.water_ledger),
            changed_receiver_nodes=int(np.count_nonzero(np.any(initial_graph != graph, axis=1))),
            surface_change_m=[float((model.surface_m-initial_stage).min()), float((model.surface_m-initial_stage).max())],
            fixed_cells=int(fixed.sum()), restart_readback_exact=True)
        stages.append(stage)
        (a.out/'STAGES.json').write_text(json.dumps(dict(stages=stages, transfers=transfers), indent=2)+'\n', encoding='utf-8')
        previous, previous_raw = model, raw
        del graph, initial_graph, initial_stage, focus, model, raw, x, y
        gc.collect()

    model = previous
    assert model.spacing_m == 50. and model.shape == (769, 769)
    candidate = model.surface_m[64:-64, 64:-64].copy()
    routes = dict(baseline=baseline_connections, candidate=connections(model.surface_m))
    (a.out/'CONNECTIONS.json').write_text(json.dumps(routes, indent=2)+'\n', encoding='utf-8')
    assert all(r['reaches_west_receiver'] for rows in routes.values() for r in rows), 'Principal receiver check failed'
    diagnostics = native_diagnostics(model)
    np.savez_compressed(a.out/'DRAINAGE.npz', **{k:v[64:-64, 64:-64] for k,v in diagnostics.items()})
    np.savez_compressed(a.out/'SURFACES.npz', baseline=baseline, candidate=candidate)
    checks.update(final_native_spacing_m=50, coupled_updates=72, stage_checks=True,
                  restart_readback_exact=True, principal_floors_and_collar_exact=True,
                  principal_receiving_connections=True, added_height_noise=False,
                  final_geometry_smoothing=False)
    (a.out/'CHECKS.json').write_text(json.dumps(checks, indent=2)+'\n', encoding='utf-8')
    report = dict(status='NUMERICAL_CHECKS_COMPLETE_VISUAL_REVIEW_PENDING', checks=checks,
                  stages=stages, transfers=transfers, inputs=freeze,
                  numerical_python=sys.executable, accepted=False, production_propagation=False,
                  limitation='Uncalibrated manufactured multiscale reconstruction, not continuous geological history')
    (a.out/'TEST.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    del model, previous, previous_raw, legacy, diagnostics, baseline, candidate
    gc.collect()
    progress('Independent GIS readback, full-window rendering and original F3 pixels')
    subprocess.run([freeze['gis_python'], '-B', str(round_dir/'render.py'),
                    '--root', str(a.root), '--work', str(a.work), '--out', str(a.out)], check=True)
    for group in ('sources', 'rulings'):
        for name, identity in freeze[group].items():
            require(a.root/name, identity)
    for field in ('approval', 'reference_view'):
        require(Path('F:/LP-terrain')/catalog[field]['path'], catalog[field]['identity'])
    report.update(status='BOUNDED_TEST_COMPLETE_VISUAL_REVIEW_REQUIRED',
                  elapsed_worker_seconds=time.monotonic()-started, rulings_and_f3_unchanged=True)
    (a.out/'TEST.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    progress('Stopped after one progressive candidate; no further variant authorized')


if __name__ == '__main__':
    dispatch(main)
