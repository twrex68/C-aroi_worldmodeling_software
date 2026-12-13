"""Exact-control repair and resume of one coupled canyon; production unchanged.

REUSE CHECK: PLAN.txt records searches of current component code/dispositions,
ce02 completed restart/worker, ct02/cw02, F3 and repository prompts. Reuse NativeLandscape,
terrain_structure, terrain_lateral and the existing F3 convergence calculation.
Reuse ce02's helper functions and original renderer. A separate scoped
resume driver preserves the failed ce02 worker and its execution identities.
"""
import gc
import json
from pathlib import Path
import subprocess
import sys
import time


import numpy as np



from world_model.evidence.wa33.common import dispatch
from world_model.evidence.cw02.test import connections, require
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.terrain_history import NativeLandscape
from world_model.terrain_lateral import retreat
from world_model import terrain_inherited as inherited
from world_model import terrain_structure as structure


from world_model.evidence.ce02.test import focus_field, resize, course_controls, native_diagnostics
from world_model.evidence.cf02.pins import exact_fixed_pair, regression_checks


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
    pin_regression = regression_checks()
    (a.out/'RECONSTRUCTION-TESTS.json').write_text(json.dumps(pin_regression, indent=2)+'\n', encoding='utf-8')
    for name, identity in freeze['resume_inputs'].items():
        require(a.root/name, identity)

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
    checks = dict(prior_component_witnesses_reused=3, reconstruction_preflight_passed=True,
                  baseline_exact=True, baseline_max_error_m=0.)
    baseline_connections = connections(legacy['bedrock']+legacy['soil'])
    assert all(r['reaches_west_receiver'] for r in baseline_connections), 'Baseline receiving check failed'
    (a.out/'CHECKS.json').write_text(json.dumps(checks, indent=2)+'\n', encoding='utf-8')
    del x, y
    resume_path = a.root/'ChatGPT/world_model/evidence/ce02/test_r1/out/STAGE-200m.npz'
    previous = NativeLandscape.load(resume_path)
    assert previous.spacing_m == 200. and previous.shape == (193, 193)
    assert previous.time_years == 60000. and previous.ledger.episodes == 24
    axis = np.arange(193)*200.-3200.
    x, y = np.meshgrid(axis, axis)
    previous_raw = structure.construct('canyon_mesa', x, y, seed=17)
    expected_fixed, expected_outlets, expected_z = course_controls(x, y, legacy, previous_raw, 200.)
    for name, expected in (('fixed', expected_fixed), ('outlets', expected_outlets),
                           ('datum_m', previous_raw['strata_datum']),
                           ('strength', previous_raw['strength']), ('cap_contact_m', previous_raw['cap_contact'])):
        np.testing.assert_array_equal(getattr(previous, name), expected)
    np.testing.assert_array_equal(previous.surface_m[expected_fixed], expected_z[expected_fixed])
    previous.check()
    (a.out/'RESUME-CHECK.json').write_text(json.dumps(dict(
        restart_identity=file_identity(resume_path), spacing_m=200, shape=[193, 193],
        prior_updates=24, controls_exact=True, materials_and_geometry_exact=True,
        stage_200_rerun=False), indent=2)+'\n', encoding='utf-8')
    prior_stages = json.loads((a.root/'ChatGPT/world_model/evidence/ce02/test_r1/out/STAGES.json').read_bytes())
    stages = prior_stages['stages'].copy()
    assert len(stages) == 1 and stages[0]['spacing_m'] == 200. and stages[0]['updates'] == 24
    transfers = prior_stages['transfers'].copy()
    del x, y, expected_fixed, expected_outlets, expected_z
    progress('Verified 200 m restart loaded; no coarse-stage updates repeated')
    for pitch, count, duration in ((100., 24, 1500.), (50., 24, 500.)):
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
        pin_adjustment = exact_fixed_pair(bed, cover, fixed, fixed_z, pitch)
        params = raw['parameters']
        model = NativeLandscape(bed, cover, spacing_m=pitch, datum_m=raw['strata_datum'],
            displacement_m=displacement, strength=raw['strength'], fixed=fixed, outlets=outlets,
            layer_spacing_m=params['layer_spacing_m'], cap_thickness_m=22.,
            cap_strength=params['cap_strength'], cap_contact_m=raw['cap_contact'])
        model.water_storage_m3 = water
        model.water_ledger.supplied_m3 = float(water.sum())
        model.pending_solid_m3 = pending
        model.initial_solid_m3 = model.solid_volume_m3()
        # Validate the actual model representation before any update, not just
        # the arithmetic helper. The exact target never changes.
        np.testing.assert_array_equal(model.surface_m[fixed], fixed_z[fixed])
        model.check()
        if transfer is not None:
            transfer.update(reconstructed_solid_m3=model.initial_solid_m3,
                reconstructed_water_m3=float(water.sum()),
                solid_reconstruction_difference_m3=model.initial_solid_m3-transfer['prior_solid_m3'],
                water_reconstruction_difference_m3=float(water.sum())-transfer['prior_water_m3'],
                fixed_surface_adjustment_sum_m=float((fixed_z-before_pins)[fixed].sum()),
                exact_pin_reconstruction=pin_adjustment)
            transfers.append(transfer)
            (a.out/'TRANSFERS.json').write_text(json.dumps(transfers, indent=2)+'\n', encoding='utf-8')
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
    checks.update(final_native_spacing_m=50, coupled_updates=72, new_updates=48,
                  verified_prior_updates=24, coarse_stage_rerun=False, stage_checks=True,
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
    subprocess.run([freeze['gis_python'], '-B', str(a.root/'ChatGPT/world_model/evidence/ce02/render.py'),
                    '--root', str(a.root), '--work', str(a.work), '--out', str(a.out)], check=True)
    for group in ('sources', 'rulings'):
        for name, identity in freeze[group].items():
            require(a.root/name, identity)
    for name, identity in freeze['resume_inputs'].items():
        require(a.root/name, identity)
    for field in ('approval', 'reference_view'):
        require(Path('F:/LP-terrain')/catalog[field]['path'], catalog[field]['identity'])
    report.update(status='BOUNDED_TEST_COMPLETE_VISUAL_REVIEW_REQUIRED',
                  elapsed_worker_seconds=time.monotonic()-started, rulings_and_f3_unchanged=True)
    (a.out/'TEST.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    progress('Stopped after one progressive candidate; no further variant authorized')


if __name__ == '__main__':
    dispatch(main)
