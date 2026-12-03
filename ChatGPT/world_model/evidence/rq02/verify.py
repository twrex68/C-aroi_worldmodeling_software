"""One bounded routing-only repair verification, no terrain evolution."""
import io
import json
from pathlib import Path
import time
import unittest

import numpy as np

from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.tests.test_water_partition import compare_original_default, two_basins
from world_model.terrain_basins import fill_spill


def main(a):
    assert declared.record()['declaration']['no_world_region']
    started = time.monotonic()
    frozen = json.loads((Path(__file__).parent/'INPUTS.json').read_bytes())
    for name, identity in frozen['sources'].items():
        assert file_identity(a.root/name) == identity, name
    default_cases = compare_original_default(a.work)
    log = io.StringIO()
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in (
        'world_model.tests.test_water_partition',
        'world_model.tests.test_terrain_basins',
        'world_model.tests.test_terrain_history'))
    result = unittest.TextTestRunner(stream=log, verbosity=2, failfast=True).run(suite)
    (a.out/'TESTS.txt').write_text(log.getvalue(), encoding='utf-8')
    write(a.out/'CHECKS.json', dict(default_baseline_cases_bit_exact=default_cases,
        tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
        skipped=len(result.skipped), all_required_checks_passed=result.wasSuccessful(),
        elapsed_seconds=time.monotonic()-started, production_released=False))
    assert result.wasSuccessful(), 'Required routing or affected regression failed; stop'
    z, out, supplied = two_basins()
    water = fill_spill(z, out, supplied, spacing_m=1., flow_partition='mfd')
    write(a.out/'SHARED-SLOPE.json', dict(
        left_stored_m3=float(water.storage_m3[2, 2]),
        right_stored_m3=float(water.storage_m3[2, 4]),
        exported_m3=water.exported_m3,
        maximum_basin_residual_m3=float(np.max(np.abs(water.exchange['basin_residual_m3']))),
        interval_graph_basis=water.exchange['routing_basis']))
    for name, identity in frozen['sources'].items():
        assert file_identity(a.root/name) == identity, name


if __name__ == '__main__':
    dispatch(main)
