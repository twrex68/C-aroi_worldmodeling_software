"""C-003. Connected tributary and principal canyon banks on the C-002 inherited body."""
import gc
import json
from pathlib import Path
import subprocess
import sys
import time
from copy import deepcopy
from dataclasses import asdict

import numpy as np

# Load the exact C-001 solver before the driver and checkpoint modules import it.
# The working-tree solver contains a later dry-incision experiment.
import importlib.util
import hashlib
from world_model import __name__ as package_name
solver_path = Path(__file__).parent.parent/'c00209/terrain_history.py'
assert hashlib.sha256(solver_path.read_bytes()).hexdigest() == 'a985a62dce00945c06aa43ff2a3f3641b2eee7100f26c4471bc22f9506a74800'
spec = importlib.util.spec_from_file_location(package_name+'.terrain_history', solver_path)
frozen_solver = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = frozen_solver
spec.loader.exec_module(frozen_solver)
from world_model.evidence.wa33.common import dispatch, write
from world_model.loop import loop
from junction import construct as junction_body
from world_model.evidence.cw02.test import connections, require
from world_model.evidence.ce02.test import course_controls, focus_field
from world_model.evidence.cf02.pins import exact_fixed_pair
from world_model.evidence.fn02.wall import apply as wall_step
from world_model.evidence.fr02.checkpoints import publish, read as read_checkpoint
from world_model.obligations import declared
from world_model.safe_io import file_identity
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
    checkpoint_check = json.loads((a.root/'ChatGPT/world_model/evidence/fr02/check_r1/out/CHECKS.json').read_bytes())
    assert checkpoint_check['all_required_checks_passed'], 'Checkpoint verification must pass first'
    inputs_identity = file_identity(Path(__file__).parent/'CANDIDATE-INPUTS.json')
    catalog = json.loads((a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json').read_bytes())
    for key in ('approval', 'reference_view'):
        require(Path('F:/LP-terrain')/catalog[key]['path'], catalog[key]['identity'])

    def progress(phase, step=0):
        write(a.out/'PROGRESS.json', dict(phase=phase, completed_updates=step,
            prescribed_updates=24, elapsed_seconds=time.monotonic()-started))

        record = str(a.root/'ChatGPT/world_model/loop/CANDIDATES.json')
        with loop.writer(record):
            live = loop.load(record)
            c = loop.find(live,'C-003')
            assert c['state'] == 'open' and c['parent'] == 'C-002'
            c['progress'] = min(98, int(98*step/24))
            loop.save(record,live)

    progress('Construct joined upland tributaries and main banks at native 50 m')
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
    bed, soil = junction_body(x,y,raw,legacy,fixed,a.out), legacy['soil'].copy()
    baseline=(bed+soil)[64:-64,64:-64].copy()
    # Both the course and collar already carry exactly the inherited targets.
    np.testing.assert_array_equal((bed+soil)[fixed], target[fixed])
    assert fixed.sum() == 12510
    pins = dict(protected_samples=int(fixed.sum()), exact_target_recovery=True)
    params = raw['parameters']
    model = NativeLandscape(bed, soil, spacing_m=50., datum_m=raw['strata_datum'],
        displacement_m=raw['displacement'], strength=raw['strength'], fixed=fixed, outlets=outlets,
        layer_spacing_m=params['layer_spacing_m'], cap_thickness_m=22.,
        cap_strength=params['cap_strength'], cap_contact_m=raw['cap_contact'], flow_partition='mfd')
    np.testing.assert_array_equal(model.surface_m[fixed], target[fixed])
    np.testing.assert_array_equal(model.bedrock_m, bed)
    np.testing.assert_array_equal(model.cover_m, legacy['soil'])
    np.testing.assert_array_equal(model.surface_m[64:-64,64:-64], baseline)
    np.savez_compressed(a.out/'INITIAL-FULL.npz', bedrock=model.bedrock_m, cover=model.cover_m, fixed=fixed, outlets=outlets)
    model.check()
    write(a.out/'INITIAL-CHECKS.json', dict(initialized_crop_exact=True, fixed_samples=int(fixed.sum()),
        exact_pins=pins, native_spacing_m=50., full_shape=[769,769], crop_shape=[641,641],
        seed=17, coarse_stages=0, geometry_noise_added=False, development_years=108000.))
    del legacy, x, y, bed, soil
    gc.collect()
    # Read back every physical field and driver RNG state BEFORE replacing
    # the valid rolling checkpoint. This also verifies the full initial grid
    # before the first regional evolution update begins.
    latest = a.out/'LATEST-COMPLETE-50m.npz'
    steps = []
    rng = np.random.default_rng(17)
    publish(model, latest, completed_updates=0, rng_state=deepcopy(rng.bit_generator.state),
            inputs_identity=inputs_identity)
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
        checkpoint = publish(model, latest, completed_updates=step+1,
            rng_state=deepcopy(rng.bit_generator.state), inputs_identity=inputs_identity)
        checkpoint_seconds = time.monotonic()-checkpoint_started
        steps.append(dict(update=step+1, time_years=model.time_years,
                          solid_residual_m3=residual, wall=wall,
                          erosion_seconds=erosion_seconds, wall_seconds=wall_seconds,
                          checkpoint_seconds=checkpoint_seconds, checkpoint=checkpoint))
        write(a.out/'STEPS.json', steps)
        progress('Native 50 m erosion, connected failure and hydraulic refresh', step+1)
    progress('Save and verify native restart', 24)
    resumed, checkpoint_record = read_checkpoint(latest)
    assert checkpoint_record['completed_updates'] == 24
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
        required_checks_passed=routes_pass, native_32km_comparison='FULL-COMPARISON.png',
        final_restart=latest.name, all_completed_updates_checkpointed=True))
    assert routes_pass, 'Fresh principal hydraulic connection check failed; no further terrain run'


if __name__ == '__main__':
    dispatch(main)
