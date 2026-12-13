"""Independent finite-volume basin and wet-floor sediment witnesses."""
import unittest

import numpy as np

from world_model.terrain_basins import fill_spill, settle_sediment, spill_potential


def bowl():
    z = np.full((7, 7), 10.)
    z[1:6, 1:6] = 3.
    z[2:5, 2:5] = 1.
    z[3, 3] = 0.
    z[0, 3] = 4.
    out = np.zeros(z.shape, bool)
    out[0] = out[-1] = True
    out[:, 0] = out[:, -1] = True
    return z, out


class TerrainBasinsTests(unittest.TestCase):
    def test_shallow_storage_at_high_datum_conserves_its_known_volume(self):
        y, x = np.indices((129, 129), dtype=float)-64.
        z = 3000.+.000001*(x*x+y*y)
        outlets = np.zeros(z.shape, bool)
        outlets[[0, -1], :] = outlets[:, [0, -1]] = True
        z[outlets] += 1.
        supplied = np.zeros(z.shape)
        supplied[64, 64] = 10000.
        result = fill_spill(z, outlets, supplied)
        self.assertAlmostEqual(result.storage_m3.sum(), 10000., places=7)
        self.assertEqual(result.exported_m3, 0.)

    def test_zero_water_does_not_create_stage_or_modify_bed(self):
        z, out = bowl()
        original = z.copy()
        result = fill_spill(z, out, 0., spacing_m=1.)
        np.testing.assert_array_equal(z, original)
        self.assertFalse(np.isfinite(result.stage_m).any())
        self.assertEqual(result.storage_m3.sum(), 0.)
        self.assertEqual(result.exported_m3, 0.)

    def test_partial_bowl_stores_known_volume(self):
        z, out = bowl()
        supplied = np.zeros(z.shape)
        supplied[3, 3] = .5
        result = fill_spill(z, out, supplied, spacing_m=1.)
        self.assertAlmostEqual(result.stage_m[3, 3], .5)
        self.assertEqual(np.count_nonzero(result.storage_m3), 1)
        self.assertAlmostEqual(result.storage_m3.sum(), .5)
        self.assertEqual(result.exported_m3, 0.)

    def test_full_bowl_spills_only_excess_and_routes_to_port(self):
        z, out = bowl()
        supplied = np.zeros(z.shape)
        supplied[3, 3] = 200.
        result = fill_spill(z, out, supplied, spacing_m=1.)
        # 1 bottom at0,8 at1,16 at3. Lowest represented sill is4.
        expected = 4.+8.*3.+16.*1.
        self.assertAlmostEqual(result.storage_m3.sum(), expected)
        self.assertAlmostEqual(result.exported_m3, 200.-expected)
        seen = set()
        node = 3*z.shape[1]+3
        while not out.ravel()[node]:
            self.assertNotIn(node, seen)
            seen.add(node)
            node = int(result.receiver[node])
        self.assertGreater(len(result.spills), 0)

    def test_potential_is_separate_from_finite_water_stage(self):
        z, out = bowl()
        potential, receiver, order = spill_potential(z, out)
        self.assertEqual(potential[3, 3], 4.)
        self.assertEqual(len(np.unique(order)), z.size)
        rank = np.empty(z.size, int)
        rank[order] = np.arange(z.size)
        for node, parent in enumerate(receiver):
            self.assertTrue(node == parent or rank[parent] < rank[node])
        np.testing.assert_array_equal(z, bowl()[0])

    def test_restart_water_volume_is_conserved(self):
        z, out = bowl()
        supplied = np.zeros(z.shape)
        supplied[3, 3] = 10.
        first = fill_spill(z, out, supplied, spacing_m=1.)
        second = fill_spill(z, out, supplied, spacing_m=1., storage_m3=first.storage_m3)
        self.assertAlmostEqual(second.storage_m3.sum()+second.exported_m3, 20.)
        self.assertLess(abs(second.residual_m3), 1.e-10)

    def test_sediment_needs_water_and_is_not_dumped_at_sink(self):
        z, out = bowl()
        supplied = np.zeros(z.shape)
        supplied[3, 3] = 200.
        water = fill_spill(z, out, supplied, spacing_m=1.)
        sediment = np.zeros(z.shape)
        sediment[3, 3] = 5.
        deposit, pending = settle_sediment(water, z, sediment, porosity=0.)
        self.assertGreater(np.count_nonzero(deposit), 1)
        self.assertAlmostEqual(deposit.sum()+pending.sum(), 5.)
        self.assertTrue(np.all(deposit <= np.nan_to_num(water.stage_m-z, nan=0.)+1.e-12))
        dry = fill_spill(z, out, 0., spacing_m=1.)
        dry_deposit, dry_pending = settle_sediment(dry, z, sediment)
        np.testing.assert_array_equal(dry_deposit, 0.)
        np.testing.assert_array_equal(dry_pending, sediment)

    def test_excess_sediment_remains_pending_below_water_stage(self):
        z, out = bowl()
        supplied = np.zeros(z.shape)
        supplied[3, 3] = 200.
        water = fill_spill(z, out, supplied, spacing_m=1.)
        sediment = np.zeros(z.shape)
        sediment[3, 3] = 1.e6
        deposit, pending = settle_sediment(water, z, sediment, porosity=.3)
        self.assertLess(deposit.sum(), sediment.sum())
        self.assertGreater(pending.sum(), 0.)
        self.assertAlmostEqual(deposit.sum()+pending.sum(), sediment.sum(), places=7)
        wet = np.isfinite(water.stage_m)
        self.assertTrue(np.all(z[wet]+deposit[wet]/.7 <= water.stage_m[wet]+1.e-12))

    def test_open_plane_exports_all_water_at_two_extents(self):
        for size in (9, 17):
            y, x = np.indices((size, size), dtype=float)
            z = 3.*x+y
            out = np.zeros(z.shape, bool)
            out[0] = out[-1] = True
            out[:, 0] = out[:, -1] = True
            result = fill_spill(z, out, 2., spacing_m=50.)
            self.assertEqual(result.storage_m3.sum(), 0.)
            self.assertAlmostEqual(result.exported_m3, z.size*2.)
            self.assertEqual(result.residual_m3, 0.)


if __name__ == '__main__':
    unittest.main()
