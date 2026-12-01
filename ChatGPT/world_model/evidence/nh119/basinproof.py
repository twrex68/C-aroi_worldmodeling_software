"""Finite water/sediment regressions and a full native structural domain."""
import io
import json
import time
import unittest

import numpy as np

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.terrain_basins import fill_spill, settle_sediment
from world_model.terrain_structure import construct


def main(a):
    assert declared.record()['declaration']['no_world_region']
    stream = io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_terrain_basins')
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    (a.out/'TESTS.txt').write_text(stream.getvalue())
    if not result.wasSuccessful() or result.skipped:
        raise AssertionError('Finite basin regression failed')
    y, x = np.mgrid[0:641, 0:641]*50.
    body = construct('canyon_mesa', x, y)
    z = body['bedrock']+body['soil']
    before = z.copy()
    outlets = np.zeros(z.shape, bool)
    outlets[[0, -1]] = outlets[:, [0, -1]] = True
    started = time.perf_counter()
    water = fill_spill(z, outlets, np.full(z.shape, 2000.*2500.))
    seconds = time.perf_counter()-started
    np.testing.assert_array_equal(z, before)
    solids = np.full(z.shape, 2.5)
    deposit, pending = settle_sediment(water, z, solids)
    np.testing.assert_allclose(deposit.sum()+pending.sum(), solids.sum(), rtol=1.e-11)
    (a.out/'BASIN_PROOF.json').write_text(json.dumps(dict(passed=True, tests=result.testsRun,
        full_domain_shape=list(z.shape), full_domain_seconds=seconds,
        water_balance_m3=water.residual_m3, wet_cells=int(np.isfinite(water.stage_m).sum()),
        ground_unchanged=True, maximum_local_deposit_m=float(deposit.max()/(.7*2500.)),
        no_terrain_acceptance=True), indent=2)+'\n')


if __name__ == '__main__':
    dispatch(main)
