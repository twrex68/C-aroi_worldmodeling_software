"""Focused independent stock, contact, restart and native-domain checks."""
import contextlib
import importlib
import io
import json
import unittest

import numpy as np

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared, epoch
from world_model.safe_io import file_identity
from world_model.terrain_structure import construct, FAMILIES


def main(a):
    assert declared.record()['declaration']['no_world_region']
    stream = io.StringIO()
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName('world_model.tests.'+name)
        for name in ('test_terrain_history', 'test_terrain_lateral', 'test_terrain_basins'))
    with contextlib.redirect_stdout(stream), contextlib.redirect_stderr(stream):
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    (a.out/'TESTS.txt').write_text(stream.getvalue(), encoding='utf-8')
    if not result.wasSuccessful() or result.skipped:
        raise AssertionError('Native history focused checks failed; see TESTS.txt')
    checks = []
    for family in FAMILIES:
        y, x = np.mgrid[0:129, 0:161]*50.
        first = construct(family, x+8000., y+9000.)
        second = construct(family, x[17:100, 23:140]+8000., y[17:100, 23:140]+9000.)
        for key in ('bedrock', 'soil', 'displacement', 'strata_datum', 'strength', 'uplift_rate', 'cap_contact'):
            np.testing.assert_array_equal(first[key][17:100, 23:140], second[key])
        # Absolute physical structure, not a crop-renormalized template.
        rotated = construct(family, y+8000., -x+21000.)
        assert np.isfinite(rotated['bedrock']).all()
        assert not np.array_equal(rotated['bedrock'], first['bedrock'])
        checks.append(dict(family=family, overlap_exact=True, orientation_independent_coordinates=True))
    bridge = epoch.bridge()
    assert bridge['current_registry_sha256'] == file_identity(a.root/'ChatGPT/world_model/obligations/REGISTRY.json')['sha256']
    (a.out/'PROOF.json').write_text(json.dumps(dict(passed=True, tests=result.testsRun,
        skipped=0, structure=checks, epoch_current=True, terrain_acceptance=False), indent=2)+'\n')


if __name__ == '__main__':
    dispatch(main)
