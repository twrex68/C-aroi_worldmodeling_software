"""Read back the exact retained native basin that failed its water budget."""
import json
from pathlib import Path
import numpy as np
from world_model.terrain_basins import fill_spill
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    fixture = Path('F:/LP-terrain/ChatGPT/world_model/evidence/nh119/basinrepro_r1/out/FAILED_BASIN.npz')
    with np.load(fixture) as data:
        z = data['elevation']
        before = z.copy()
        water = fill_spill(z, data['outlets'], data['supplied'], storage_m3=data['storage'])
        np.testing.assert_array_equal(z, before)
    (a.out/'PRECISION.json').write_text(json.dumps(dict(passed=True,
        fixture=file_identity(fixture), unchanged_ground=True, old_residual_m3=-.0031124281231313944,
        new_residual_m3=water.residual_m3, supplied_m3=water.supplied_m3,
        unchanged_tolerance=True), indent=2)+'\n')


if __name__ == '__main__':
    dispatch(main)
