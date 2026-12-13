"""One bounded two-hook regression, protected-toe and checkpoint verification."""
from copy import deepcopy
import json
from pathlib import Path
import atexit
import faulthandler
import sys
import time

# Record startup before scientific imports; the owner may terminate us anywhere.
TRACE_OUT = Path(sys.argv[sys.argv.index('--out')+1])
TRACE_OUT.mkdir(parents=True, exist_ok=True)
STARTED = time.monotonic()


def phase(name):
    with (TRACE_OUT/'PHASES.jsonl').open('a', encoding='utf-8') as handle:
        handle.write(json.dumps(dict(phase=name, elapsed_seconds=time.monotonic()-STARTED))+'\n')


STACK = (TRACE_OUT/'STACKS.txt').open('w', encoding='utf-8')
faulthandler.dump_traceback_later(10., repeat=True, file=STACK)


def close_trace():
    faulthandler.cancel_dump_traceback_later()
    STACK.close()


atexit.register(close_trace)
phase('Before numpy import')

import numpy as np
phase('Before scipy import')
from scipy import ndimage

phase('Before checkpoint/history imports')
from world_model.evidence.fr02.checkpoints import publish, read
phase('Before wrapper/controller imports')
from world_model.evidence.fn02.wall import apply as original
from world_model.evidence.rp03.wall import apply
from world_model.evidence.rp03.adaptive import advance
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.terrain_history import NativeLandscape
phase('Scientific imports complete')


def same(a, b):
    for name in ('bedrock_m', 'cover_m', 'pending_solid_m3', 'water_storage_m3',
                 'water_stage_m', 'hydraulic_receiver', 'fixed_surface_m'):
        np.testing.assert_array_equal(getattr(a, name), getattr(b, name), err_msg=name)
    assert vars(a.ledger) == vars(b.ledger)
    assert vars(a.water_ledger) == vars(b.water_ledger)
    assert a.time_years == b.time_years


def main(a):
    phase('Before input identity checks')
    assert declared.record()['declaration']['no_world_region']
    manifest = Path(__file__).with_name('BOUNDARY-INPUTS.json')
    inputs = json.loads(manifest.read_bytes())

    def unchanged():
        for name, identity in inputs.items():
            path = Path(name) if Path(name).is_absolute() else a.root/name
            assert file_identity(path) == identity, name

    unchanged()
    phase('Input identities passed; before 33-square grid setup')
    # Existing 33-square published-material manufactured case, same duration,
    # forced editable node and random stream. False new mask must be inert.
    y, x = np.mgrid[:33, :33]
    bed = .15*y*50.+800.*np.clip((x-8.)/6., 0., 1.)
    external = np.zeros(bed.shape, bool)
    external[[0, -1], :] = external[:, [0, -1]] = True
    fixed = external.copy()
    fixed[16,12] = True
    fixed[8,1:-1] = True
    baseline = NativeLandscape(bed, .5, fixed=fixed, outlets=external, flow_partition='mfd')
    repaired = deepcopy(baseline)
    phase('Before original component call')
    old = original(baseline, 1., seed=2021, critical_nodes=[16*33+8])
    phase('Original returned; before false-mask component call')
    new = apply(repaired, 1., seed=2021, critical_nodes=[16*33+8], allow_interior_toes=False)
    phase('False-mask returned; before exact comparison')
    same(baseline, repaired)
    assert old == new and old['events'] > 0
    write(a.out/'PROGRESS.json', dict(phase='False-mask regression passed'))
    phase('False-mask regression passed; before protected-toe grid setup')

    # Only the elevated patch is steep; every surrounding low receiver is a
    # protected interior toe. No prescribed critical nodes bypass eligibility.
    y, x = np.mgrid[:9, :9]
    bed = 5.*x+2.5*y
    bed[3:6,3:6] += 400.
    external = np.zeros(bed.shape, bool)
    external[[0,-1],:] = external[:,[0,-1]] = True
    fixed = external.copy()
    fixed[2:7,[2,6]] = True
    fixed[[2,6],2:7] = True
    fixed[4,4] = True  # Also protect material upstream of an initiating toe.
    model = NativeLandscape(bed, .5, fixed=fixed, outlets=external, flow_partition='mfd')
    denied = deepcopy(model)
    before = model.solid_volume_m3()
    phase('Before protected-toe excluded component call')
    excluded = apply(denied, 1.e9, seed=2021, allow_interior_toes=False)
    phase('Excluded returned; before zero-event assertion')
    assert excluded['events'] == 0, 'Fixture did not isolate protected critical receivers'
    phase('Before permitted protected-toe component call')
    event = apply(model, 1.e9, seed=2021)
    phase('Permitted returned; before connected failure/stock checks')
    assert event['events'] > 0 and not event['forced']
    removed = model.bedrock_m < bed-1.e-8
    _, count = ndimage.label(removed, structure=np.ones((3,3), bool))
    assert removed.sum() > 1 and count == 1, 'Editable failure was not connected'
    np.testing.assert_array_equal(model.surface_m[fixed], (bed+.5)[fixed])
    held = float(model.pending_solid_m3[fixed & ~external].sum())
    assert held > 1., 'No significant retained stock at protected interior toes'
    assert abs(model.solid_volume_m3()+model.ledger.export_m3-before) <= abs(before)*2.e-10
    model.check()
    write(a.out/'PROGRESS.json', dict(phase='Protected-toe failure and custody passed'))
    phase('Protected-toe checks passed; before rolling publication')

    # Reuse unchanged verified rolling publication, including RNG/driver state.
    rng = np.random.default_rng(2021)
    checkpoint = a.out/'LATEST-COMPLETE.npz'
    receipt = publish(model, checkpoint, completed_updates=1,
        rng_state=rng.bit_generator.state, inputs_identity=file_identity(manifest))
    resumed, record = read(checkpoint)
    same(model, resumed)
    assert record['wall_rng_state'] == rng.bit_generator.state
    phase('First checkpoint passed; before native transport')
    options = dict(erodibility=0., runoff_m_per_year=1., settling_velocity_m_per_year=0.)
    transported, stats = advance(model, 1., **options)
    phase('Native transport returned; before recovered transport')
    recovered, _ = advance(resumed, 1., **options)
    phase('Recovered transport returned; before transport/checkpoint checks')
    same(transported, recovered)
    assert transported.pending_solid_m3[fixed & ~external].sum() < held*1.e-10
    assert transported.ledger.export_m3 > model.ledger.export_m3+held*.9
    np.testing.assert_array_equal(transported.surface_m[fixed], (bed+.5)[fixed])
    transported.check()
    second = publish(transported, checkpoint, completed_updates=2,
        rng_state=rng.bit_generator.state, inputs_identity=file_identity(manifest))
    final, driver = read(checkpoint)
    same(transported, final)
    assert driver['completed_updates'] == 2
    unchanged()
    phase('All assertions passed; before final check receipt')
    write(a.out/'CHECKS.json', dict(all_required_checks_passed=True,
        false_mask_exact_against_installed_component=True,
        stochastic_fixed_toe_eligible=True, no_prescribed_critical_node=True,
        excluded_events=excluded['events'], permitted=event,
        connected_changed_cells=int(removed.sum()), connected_components=int(count),
        protected_upstream_and_toe_heights_exact=True,
        retained_interior_solid_m3=held, retained_stock_carried_and_exported=True,
        restart_and_next_transport_exact=True, unchanged_checkpoint_helper=True,
        rolling_receipts=[receipt,second], adaptive=stats,
        material_settings_benchmark_only=True, LP_production_or_visual_acceptance=False))
    phase('Final check receipt written')


if __name__ == '__main__':
    dispatch(main)
