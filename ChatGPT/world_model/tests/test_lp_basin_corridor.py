"""A physical basin route must reach its indicated water on the raw candidate surface."""
import unittest

import numpy as np

from world_model.lp_basin_corridor import CorridorUnavailable, solve


def metric(p, q):
    return np.hypot(*(100.*(p-q)).T)


class BasinCorridorTests(unittest.TestCase):
    def setUp(self):
        self.plain = np.ones((17,30),bool)
        self.water = np.zeros_like(self.plain)
        self.water[:,27:] = True
        self.plain[self.water] = False
        self.source = np.zeros_like(self.plain)
        self.source[6:11,2:6] = True
        self.origin = np.array([33,48])

    def route(self, direction=(0,1), stage=35.):
        return solve(self.plain,self.source,self.water,np.array([8,28]),direction,
                     metric,self.origin,stage,.0001,.002)

    def test_route_detours_through_gap_and_terminates_on_shared_wet_face(self):
        self.plain[:13,14] = False
        z, _, native, chain = self.route()
        local = native-self.origin
        self.assertTrue(self.source[tuple(local[0])])
        self.assertTrue(np.all(local[local[:,1]==14,0]>=13))
        wet = self.water[tuple(local.T)]
        self.assertEqual(np.flatnonzero(wet).tolist(),[len(local)-1])
        self.assertEqual(np.abs(local[-1]-local[-2]).sum(),1)
        self.assertEqual(z[tuple(local[-1])],35.)
        self.assertTrue((np.diff(z[tuple(local.T)])<0).all())
        self.assertEqual(np.count_nonzero(np.isfinite(z)&~self.plain),1)
        np.testing.assert_allclose(np.diff(chain),metric(local[1:],local[:-1]),rtol=1e-12)

    def test_enclosed_basin_does_not_get_cut_through_protected_ground(self):
        self.plain[:,14] = False
        with self.assertRaisesRegex(CorridorUnavailable,'disconnected'):
            self.route()

    def test_other_water_body_and_wrong_receiving_direction_excluded(self):
        self.water[5:12,9:11] = True
        self.plain[self.water] = False
        z, _, native, _ = self.route()
        self.assertTrue(np.isnan(z[5:12,9:11]).all())
        self.assertGreaterEqual((native[-1]-self.origin)[1],27)
        with self.assertRaisesRegex(CorridorUnavailable,'direction'):
            self.route(direction=(0,-1))

    def test_common_boundary_shift_preserves_dry_receiver_path(self):
        za, _, a, _ = self.route(stage=35.)
        zb, _, b, _ = self.route(stage=105.)
        np.testing.assert_array_equal(a,b)
        np.testing.assert_allclose(zb-za,np.where(np.isfinite(za),70.,np.nan),rtol=0,atol=2e-12)
