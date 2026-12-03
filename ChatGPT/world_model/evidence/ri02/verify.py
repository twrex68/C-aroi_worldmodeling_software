"""Finite-water/erosion integration prerequisites, one owned job."""
import io
import json
from pathlib import Path
import time
import unittest

from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.tests.test_coupled_water_history import compare_original_history


def main(a):
    assert declared.record()['declaration']['no_world_region']
    started = time.monotonic()
    frozen = json.loads((Path(__file__).parent/'INPUTS.json').read_bytes())
    for name, identity in frozen['sources'].items():
        assert file_identity(a.root/name) == identity, name
    baseline_steps = compare_original_history(a.work)
    log = io.StringIO()
    names = ('world_model.tests.test_coupled_water_history',
             'world_model.tests.test_water_partition',
             'world_model.tests.test_terrain_basins',
             'world_model.tests.test_terrain_history')
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in names)
    result = unittest.TextTestRunner(stream=log, verbosity=2, failfast=True).run(suite)
    (a.out/'TESTS.txt').write_text(log.getvalue(), encoding='utf-8')
    write(a.out/'CHECKS.json', dict(default_evolution_steps_bit_exact=baseline_steps,
        tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
        skipped=len(result.skipped), all_required_checks_passed=result.wasSuccessful(),
        elapsed_seconds=time.monotonic()-started))
    assert result.wasSuccessful(), 'Required coupling check failed; stop'
    for name, identity in frozen['sources'].items():
        assert file_identity(a.root/name) == identity, name


if __name__ == '__main__':
    dispatch(main)
