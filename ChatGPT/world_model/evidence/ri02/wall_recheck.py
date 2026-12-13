"""One published-material wall prerequisite, no LP or full terrain candidate."""
import json
from pathlib import Path
import time

import numpy as np
from scipy import ndimage

from world_model.evidence.wa33.common import dispatch, write
from world_model.evidence.ri02.wall_reference import connected_failure, adaptive_uc_check
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    started = time.monotonic()
    frozen = json.loads((Path(__file__).parent/'WALL-REPAIR-INPUTS.json').read_bytes())
    for name, identity in frozen['sources'].items():
        path = Path(name) if Path(name).is_absolute() else a.root/name
        assert file_identity(path) == identity, name
    y, x = np.mgrid[:33, :33]
    bed = .15*y*50.+800.*np.clip((x-8.)/6., 0., 1.)
    soil = np.ones(bed.shape)*.5
    fixed = np.zeros(bed.shape, bool)
    fixed[[0, -1], :] = fixed[:, [0, -1]] = True
    external = fixed.copy()
    fixed[16, 12] = True
    initial = float(np.sum(bed+.7*soil)*2500.)
    result = connected_failure(bed, soil, fixed, external, critical_node=16*33+8)
    np.testing.assert_array_equal((result['bed']+result['soil'])[fixed], (bed+soil)[fixed])
    assert np.isfinite(result['bed']).all() and np.isfinite(result['soil']).all()
    assert result['soil'].min() >= 0. and result['suspended'] == 0.
    removed = result['erosion'] > 1.e-8
    components, count = ndimage.label(removed, structure=np.ones((3,3), bool))
    assert removed.sum() > 1 and count == 1, 'Failure did not propagate as one connected body'
    final = float(np.sum(result['bed']+.7*result['soil'])*2500.
                  +result['pending_solid_m3'].sum()+result['exported_solid_m3'])
    assert abs(final-initial) < max(1.e-5, abs(initial)*2.e-10), 'Solid custody does not close'
    summary = dict(connected_failure_passed=True, forced_event=True,
        forced_event_does_not_test_probability_or_calibrate_cohesion=True,
        changed_cells=int(removed.sum()), connected_components=int(count),
        material_residual_m3=final-initial, fixed_internal_and_external_heights_exact=True,
        pending_solid_m3=float(result['pending_solid_m3'].sum()),
        exported_solid_m3=result['exported_solid_m3'],
        component_leaving_solid_m3=result['component_leaving_solid_m3'],
        all_required_checks_passed=False)
    write(a.out/'CHECKS.json', summary)
    summary['adaptive_uc'] = adaptive_uc_check()
    summary.update(all_required_checks_passed=True, elapsed_seconds=time.monotonic()-started)
    write(a.out/'CHECKS.json', summary)


if __name__ == '__main__':
    dispatch(main)

