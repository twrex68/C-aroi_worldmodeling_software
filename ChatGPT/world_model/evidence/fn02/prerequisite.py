"""Qualify wall custody at an internal control before one native candidate."""
import json
from pathlib import Path
import time

import numpy as np

from world_model.evidence.fn02.wall import apply
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.terrain_history import NativeLandscape


def main(a):
    assert declared.record()['declaration']['no_world_region']
    started = time.monotonic()
    inputs = json.loads((Path(__file__).parent/'INPUTS.json').read_bytes())
    for name, identity in inputs['sources'].items():
        path = Path(name) if Path(name).is_absolute() else a.root/name
        assert file_identity(path) == identity, name
    y, x = np.mgrid[:33, :33]
    bed = .15*y*50.+800.*np.clip((x-8.)/6., 0., 1.)
    fixed = np.zeros(bed.shape, bool)
    fixed[[0, -1], :] = fixed[:, [0, -1]] = True
    external = fixed.copy()
    fixed[16, 12] = True
    fixed[8, 1:-1] = True  # Deliberately intercept runout at internal controls.
    model = NativeLandscape(bed, .5, spacing_m=50., fixed=fixed, outlets=external, flow_partition='mfd')
    initial = model.solid_volume_m3()
    result = apply(model, 1., seed=2021, critical_nodes=[16*33+8])
    assert result['events'] > 0
    assert model.pending_solid_m3[8, 8] > 1., 'Internal control did not exercise significant runout custody'
    assert abs(model.solid_volume_m3()+model.ledger.export_m3-initial) <= abs(initial)*2.e-10
    np.testing.assert_array_equal(model.surface_m[fixed], (bed+.5)[fixed])
    model.save(a.out/'WALL-RESTART.npz')
    resumed = NativeLandscape.load(a.out/'WALL-RESTART.npz')
    for name in ('bedrock_m', 'cover_m', 'pending_solid_m3', 'water_storage_m3', 'water_stage_m'):
        np.testing.assert_array_equal(getattr(model, name), getattr(resumed, name))
    # A real supplied-water step must carry the stopped sediment through its
    # fixed receiving cell without depositing on that protected height.
    options = dict(erodibility=0., runoff_m_per_year=1., settling_velocity_m_per_year=0.)
    model.evolve(1., **options)
    resumed.evolve(1., **options)
    np.testing.assert_array_equal(model.surface_m, resumed.surface_m)
    np.testing.assert_array_equal(model.pending_solid_m3, resumed.pending_solid_m3)
    assert vars(model.ledger) == vars(resumed.ledger)
    model.check()
    write(a.out/'CHECKS.json', dict(all_required_checks_passed=True,
        internal_control_pending_exercised=True, wall=result,
        restart_and_next_transport_exact=True, fixed_heights_exact=True,
        elapsed_seconds=time.monotonic()-started, uc_is_informational_by_author=True))


if __name__ == '__main__':
    dispatch(main)
