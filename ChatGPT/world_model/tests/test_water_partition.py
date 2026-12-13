"""Independent water volumes at the dry-MFD / finite-storage interface."""
import sys
import importlib.util
from pathlib import Path
import subprocess
import unittest

import numpy as np

from world_model.terrain_basins import fill_spill
from world_model.evidence.rp02.exchange import interval_exchange, ExchangeMismatch


def two_basins():
    z = np.full((7, 7), 9.)
    z[0, 3], z[1, 3], z[2, 2], z[2, 3], z[2, 4], z[3, 3] = 0., 5., 0., 4., 0., 6.
    out = np.zeros(z.shape, bool)
    out[0, 3] = True
    added = np.zeros(z.shape)
    added[3, 3] = 2.
    return z, out, added


class WaterPartitionTests(unittest.TestCase):
    def solve(self, z, out, added, previous=None, **kwargs):
        before = z.copy()
        result = fill_spill(z, out, added, spacing_m=1., storage_m3=previous,
                            flow_partition='mfd', **kwargs)
        np.testing.assert_array_equal(z, before)
        self.assertIsNotNone(result.exchange)
        np.testing.assert_allclose(result.exchange['basin_residual_m3'], 0., atol=1.e-10)
        self.assertAlmostEqual(result.exported_m3,
                               float(result.exchange['port_export_m3'].sum()), places=10)
        old = 0. if previous is None else previous.sum()
        self.assertAlmostEqual(result.storage_m3.sum()+result.exported_m3,
                               np.broadcast_to(added, z.shape).sum()+old, places=9)
        return result

    def test_partial_storage_then_only_excess_overflows(self):
        z = np.full((5, 5), 9.)
        z[0, 2], z[1, 2], z[2, 2] = 0., 5., 0.
        out = np.zeros(z.shape, bool)
        out[0, 2] = True
        added = np.zeros(z.shape)
        added[2, 2] = 2.
        first = self.solve(z, out, added)
        self.assertEqual(first.storage_m3.sum(), 2.)
        self.assertEqual(first.exported_m3, 0.)
        added[2, 2] = 5.
        second = self.solve(z, out, added, first.storage_m3)
        self.assertEqual(second.storage_m3.sum(), 5.)
        self.assertAlmostEqual(second.exported_m3, 2.)

    def test_explicit_divergent_spill_ports(self):
        z = np.full((5, 7), 9.)
        z[2, 1:6] = [2., 2., 0., 2., 2.]
        out = np.zeros(z.shape, bool)
        out[2, 1] = out[2, 5] = True
        added = np.zeros(z.shape)
        added[2, 3] = 12.
        water = self.solve(z, out, added, spill_ports=[(16, 15, .25), (18, 19, .75)])
        self.assertEqual(water.exchange['port_export_m3'][2, 1], 2.5)
        self.assertEqual(water.exchange['port_export_m3'][2, 5], 7.5)

    def test_dry_plane_keeps_three_downhill_branches(self):
        y, x = np.mgrid[:5, :5]
        z = (x+y).astype(float)
        out = np.zeros(z.shape, bool)
        out[0, :] = out[:, 0] = True
        added = np.zeros(z.shape)
        added[3, 3] = 10.
        water = self.solve(z, out, added)
        fractions = water.exchange['dry_fractions'][18]
        self.assertEqual(np.count_nonzero(fractions), 3)
        self.assertAlmostEqual(fractions.sum(), 1.)
        self.assertAlmostEqual(water.exported_m3, 10.)

    def test_previous_failure_reproduces_and_corrected_basins_each_receive_one(self):
        z, out, added = two_basins()
        original = fill_spill(z, out, added, spacing_m=1.)
        with self.assertRaisesRegex(ExchangeMismatch, 'deficit='):
            interval_exchange(z, out, added, np.zeros(z.shape), original)
        water = self.solve(z, out, added)
        # Reflection symmetry independently requires equal contributions.
        self.assertAlmostEqual(water.storage_m3[2, 2], 1.)
        self.assertAlmostEqual(water.storage_m3[2, 4], 1.)
        self.assertEqual(water.exported_m3, 0.)
        # The final-head readback happens to agree on this symmetric case.
        # It is not the authoritative interval-discharge calculator.
        interval_exchange(z, out, added, np.zeros(z.shape), water)

    def test_upstream_spill_reenters_mfd_and_partly_fills_two_lower_basins(self):
        z = np.full((9, 11), 10.)
        z[4, 4:7] = [4., 6., 5.]
        z[3, 1:4] = z[5, 1:4] = [0., 5., 0.]
        out = np.zeros(z.shape, bool)
        out[3, 1] = out[5, 1] = True
        added = np.zeros(z.shape)
        added[4, 6] = 2.
        water = self.solve(z, out, added)
        self.assertAlmostEqual(water.storage_m3[4, 6], 1.)
        self.assertAlmostEqual(water.storage_m3[3, 3], .5)
        self.assertAlmostEqual(water.storage_m3[5, 3], .5)
        self.assertAlmostEqual(water.exchange['dry_throughflow_m3'][4, 4], 1.)
        self.assertEqual(water.exported_m3, 0.)
        self.assertGreater(len(water.spills), 1)

    def test_invalid_spill_weights_raise(self):
        z = np.full((5, 7), 9.)
        z[2, 1:6] = [2., 2., 0., 2., 2.]
        out = np.zeros(z.shape, bool)
        out[2, 1] = out[2, 5] = True
        added = np.zeros(z.shape)
        added[2, 3] = 12.
        with self.assertRaisesRegex(ValueError, 'sum to one'):
            self.solve(z, out, added, spill_ports=[(16, 15, .3), (18, 19, .3)])

    def test_no_supply_or_previous_storage_creates_no_flux(self):
        z, out, added = two_basins()
        water = self.solve(z, out, added*0.)
        self.assertEqual(water.storage_m3.sum(), 0.)
        self.assertEqual(water.exchange['dry_throughflow_m3'].sum(), 0.)

    def test_old_water_in_newly_open_catchment_has_a_represented_export(self):
        y, x = np.mgrid[:5, :5]
        z = (x+y).astype(float)
        out = np.zeros(z.shape, bool)
        out[0, :] = out[:, 0] = True
        retained = np.zeros(z.shape)
        retained[3, 3] = 10.
        water = self.solve(z, out, 0., retained)
        self.assertAlmostEqual(water.exported_m3, 10.)
        self.assertEqual(water.storage_m3.sum(), 0.)
        self.assertAlmostEqual(water.exchange['dry_throughflow_m3'][3, 3], 10.)


def compare_original_default(work):
    """Executed inside the owner; compare all original return fields bitwise."""
    text = subprocess.run(['git', 'show', '62c2c410b:ChatGPT/world_model/terrain_basins.py'],
                          check=True, capture_output=True).stdout
    path = Path(work)/'pre_repair_basins.py'
    path.write_bytes(text)
    spec = importlib.util.spec_from_file_location('world_model._pre_repair_basins', path)
    original = importlib.util.module_from_spec(spec)
    sys.modules[original.__name__] = original
    spec.loader.exec_module(original)
    cases = [two_basins()]
    z, out, added = two_basins()
    cases.extend([(z, out, added*0.), (z, out, added*30.)])
    from world_model.tests.test_terrain_basins import bowl
    z, out = bowl()
    for amount in (0., .5, 200.):
        supplied = np.zeros(z.shape)
        supplied[3, 3] = amount
        cases.append((z, out, supplied))
    for z, out, supplied in cases:
        old = original.fill_spill(z, out, supplied, spacing_m=1.)
        new = fill_spill(z, out, supplied, spacing_m=1.)
        for name in original.BasinWater.__dataclass_fields__:
            a, b = getattr(old, name), getattr(new, name)
            if isinstance(a, np.ndarray):
                np.testing.assert_array_equal(a, b, strict=True)
            else:
                assert a == b, name
        assert new.exchange is None
    return len(cases)
