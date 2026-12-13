"""Analytical downstream solves, runoff conservation and physical tile joins."""
import unittest
import numpy as np
from scipy import ndimage

from world_model.landscape_incision import incise, transport, breach_forest, relax_banks, erode_curvature


def topology(coords):
    index = {tuple(q): i for i, q in enumerate(coords)}
    return np.array([[[index.get((y+dy, x+dx), -1) for dx in (-1, 0, 1)]
                      for dy in (-1, 0, 1)] for y, x in coords], dtype=np.int32)


def pack(z, edge):
    coords = [(y, x) for y in range(z.shape[0]//edge) for x in range(z.shape[1]//edge)]
    return np.array([z[y*edge:(y+1)*edge, x*edge:(x+1)*edge] for y, x in coords]), coords


def unpack(tiles, coords):
    h, w = tiles.shape[1:]
    result = np.empty(((max(y for y, x in coords)+1)*h,
                       (max(x for y, x in coords)+1)*w), tiles.dtype)
    for tile, (y, x) in zip(tiles, coords):
        result[y*h:(y+1)*h, x*w:(x+1)*w] = tile
    return result


class LandscapeIncisionTests(unittest.TestCase):
    def test_distant_bank_fit_preserves_immediate_drainage(self):
        source = np.broadcast_to(11.-np.arange(12.), (12, 12)).copy()
        held = np.ones_like(source, bool); held[6, 6] = False
        for edge, permutation in ((12, False), (6, False), (6, True)):
            z, coords = pack(source, edge); fixed, _ = pack(held, edge)
            if permutation:
                z, fixed, coords = z[::-1].copy(), fixed[::-1].copy(), coords[::-1]
            for directions in (8, 32):
                result, _ = relax_banks(z, np.ones_like(z, bool), fixed,
                                         topology(coords), 1., np.ones(len(z)),
                                         np.full_like(z, .1), directions=directions)
                actual = unpack(result, coords)
                np.testing.assert_array_equal(actual[held], source[held])
                self.assertLess(actual[6, 6], source[6, 6])
                self.assertGreater(actual[6, 6], source[6, 7])

    def test_curvature_erodes_convexity_without_filling_and_honors_floor(self):
        z = np.array([0., 1., 5., 8., 12.]).reshape(1, 1, 5)
        valid = np.ones_like(z, bool); fixed = np.zeros_like(valid)
        fixed[0, 0, 0] = fixed[0, 0, -1] = True
        lower = np.full_like(z, -np.inf); lower[0, 0, 2] = 4.95
        result = erode_curvature(z, valid, fixed, topology([(0, 0)]), 50.,
                                  np.array([44.]), lower, .3, 1)
        np.testing.assert_array_equal(result.ravel(), [0., 1., 4.95, 8., 12.])
        with self.assertRaises(ValueError):
            erode_curvature(z, valid, fixed, topology([(0, 0)]), 50., np.array([44.]), z+1.)
        with self.assertRaises(ValueError):
            erode_curvature(z, valid, fixed, topology([(0, 0)]), 50., np.array([44.]), lower, 1.)

    def test_curvature_creates_no_sink_and_is_tile_invariant(self):
        y, x = np.indices((32, 32)); source = 1.+.5*(y+x)+.2*np.sin(x/3.)*np.sin(y/3.)
        reference = None
        for edge, permutation in ((32, False), (16, False), (16, True)):
            z, coords = pack(source, edge)
            if permutation:
                z, coords = z[::-1].copy(), coords[::-1]
            valid = np.ones_like(z, bool); fixed = np.zeros_like(valid)
            fixed[coords.index((0, 0)), 0, 0] = True
            result = erode_curvature(z, valid, fixed, topology(coords), 50.,
                                      np.full(len(z), 44.), z-.4, iterations=20)
            self.assertTrue(np.all(result <= z)); self.assertTrue(np.all(result >= z-.4))
            np.testing.assert_array_equal(result[fixed], z[fixed])
            actual = unpack(result, coords)
            if reference is None:
                reference = actual
            else:
                np.testing.assert_array_equal(actual, reference)
        for r in range(32):
            for c in range(32):
                if r+c:
                    self.assertTrue((r and reference[r-1, c] < reference[r, c])
                                    or (c and reference[r, c-1] < reference[r, c]))

    def test_extended_bank_stencil_resolves_oblique_physical_distance(self):
        z = np.full((1, 16, 16), 10000.); z[0, 0, 0] = 0.
        valid = np.ones_like(z, bool); fixed = np.zeros_like(valid); fixed[0, 0, 0] = True
        old, _ = relax_banks(z, valid, fixed, topology([(0, 0)]), 50.,
                              np.array([50.]), np.ones_like(z))
        wide, _ = relax_banks(z, valid, fixed, topology([(0, 0)]), 50.,
                               np.array([50.]), np.ones_like(z), directions=32)
        expected = np.hypot(6.*50., 2.*50.)
        self.assertAlmostEqual(wide[0, 6, 2], expected, places=10)
        self.assertGreater(old[0, 6, 2], expected+20.)
        tiles, coords = pack(z[0], 8)
        held, _ = pack(fixed[0], 8)
        result, _ = relax_banks(tiles, np.ones_like(tiles, bool), held,
                                 topology(coords), 50., np.full(4, 50.),
                                 np.ones_like(tiles), directions=32)
        np.testing.assert_allclose(unpack(result, coords), wide[0], atol=1.e-7, rtol=0.)

    def test_bank_chain_has_physical_width_and_preserves_controls(self):
        z = np.array([0., 1000., 1000., 1000., 1000.]).reshape(1, 1, 5)
        valid = np.ones(z.shape, bool); fixed = np.zeros_like(valid)
        fixed[0, 0, 0] = fixed[0, 0, -1] = True
        actual, _ = relax_banks(z, valid, fixed, topology([(0, 0)]), 50.,
                                 np.array([40.]), np.ones_like(z))
        np.testing.assert_allclose(actual.ravel(), [0., 40., 80., 120., 1000.])
        scaled, _ = relax_banks(z, valid, fixed, topology([(0, 0)]), 50.,
                                 np.array([80.]), np.ones_like(z))
        np.testing.assert_allclose(scaled.ravel(), [0., 80., 160., 240., 1000.])

    def test_bank_tiling_and_permutation_do_not_change_valley(self):
        y, x = np.indices((32, 32)); source = 1000.+.2*y+.1*x
        source[:, 15] -= 600.
        reference = None
        for edge, permutation in ((32, False), (16, False), (16, True)):
            z, coords = pack(source, edge)
            if permutation:
                z, coords = z[::-1].copy(), coords[::-1]
            result, _ = relax_banks(z, np.ones_like(z, bool), np.zeros_like(z, bool),
                                     topology(coords), 50., np.full(len(z), 44.),
                                     np.ones_like(z))
            actual = unpack(result, coords)
            if reference is None:
                reference = actual
            else:
                np.testing.assert_allclose(actual, reference, atol=1.e-7, rtol=0.)

    def test_bank_transport_retains_plane_and_masked_diagonals(self):
        y, x = np.indices((17, 23)); plane = (100.+.2*y+.1*x)[None]
        result, _ = relax_banks(plane, np.ones_like(plane, bool), np.zeros_like(plane, bool),
                                 topology([(0, 0)]), 50., np.array([44.]), np.ones_like(plane))
        np.testing.assert_array_equal(result, plane)
        z = np.array([1000., np.nan, np.nan, 0.]).reshape(1, 2, 2)
        valid = np.isfinite(z)
        result, _ = relax_banks(z, valid, np.zeros_like(valid), topology([(0, 0)]),
                                 50., np.array([44.]), np.ones_like(z))
        np.testing.assert_array_equal(result, z)
        with self.assertRaises(ValueError):
            relax_banks(z, valid, np.zeros_like(valid), topology([(0, 0)]),
                        50., np.array([44.]), np.zeros_like(z))

    def test_breach_cuts_internal_barrier_and_retains_root_floor(self):
        z = np.array([0., 1000., 20., 30., 40.])
        valid = np.ones(5, bool); roots = np.array([True, False, False, False, False])
        result, lower = breach_forest(z, valid, roots, np.arange(5)-1,
                                      np.ones(5), np.arange(5))
        np.testing.assert_array_equal(result, [0., 19., 20., 30., 40.])
        np.testing.assert_array_equal(lower, np.arange(5))
        with self.assertRaises(ValueError):
            breach_forest(z, valid, roots, np.arange(5)-1, np.ones(5), np.arange(5)[::-1])

    def test_breach_retains_strict_descent_after_raised_datum(self):
        # A positive design drop can be smaller than the spacing of Float64
        # heights at the raised datum. Preserve the root and use the nearest
        # representable descending chain instead of returning a flat bed.
        z = np.full(3, 3000.)
        result, lower = breach_forest(z, np.ones(3, bool),
                                      np.array([True, False, False]),
                                      np.array([-1, 0, 1]),
                                      np.full(3, 1.e-15), np.arange(3))
        expected = np.array([3000., np.nextafter(3000., np.inf),
                             np.nextafter(np.nextafter(3000., np.inf), np.inf)])
        np.testing.assert_array_equal(result, expected)
        np.testing.assert_array_equal(lower, expected)

    def test_analytical_chain_and_physical_scale(self):
        z = np.array([4., 3., 2., 1., 0.]).reshape(1, 5, 1)
        valid = np.ones(z.shape, bool)
        fixed = np.zeros_like(valid); fixed[0, -1, 0] = True
        expected = np.empty(5); expected[-1] = 0.; expected[0] = 4.
        expected[3] = 8./17.
        coefficient = np.sqrt(3.)*4./9.
        expected[2] = (2.+coefficient*expected[3])/(1.+coefficient)
        coefficient = np.sqrt(2.)/4.
        expected[1] = (3.+coefficient*expected[2])/(1.+coefficient)
        for scale in (1., 2.):
            result, area = incise(z, valid, fixed, topology([(0, 0)]), scale,
                                  np.array([scale]), np.ones_like(z), 1., 1.)
            np.testing.assert_allclose(result.ravel(), expected, atol=1.e-14)
            np.testing.assert_allclose(area.ravel(), np.arange(1, 6)*scale**2)
            self.assertEqual(result[0, 0, 0], 4.)
            self.assertEqual(result[0, -1, 0], 0.)

    def test_split_runoff_and_blocked_diagonal(self):
        z = np.array([0., 2., 0.]).reshape(1, 1, 3)
        valid = np.ones(z.shape, bool); fixed = z == 0.
        result, area = incise(z, valid, fixed, topology([(0, 0)]), 1.,
                              np.ones(1), np.ones_like(z), 1.)
        np.testing.assert_array_equal(result, z)
        np.testing.assert_array_equal(area.ravel(), [1.5, 1., 1.5])
        z = np.array([2., np.nan, np.nan, 0.]).reshape(1, 2, 2)
        valid = np.isfinite(z); fixed = z == 0.
        result, area = incise(z, valid, fixed, topology([(0, 0)]), 1.,
                              np.ones(1), np.ones_like(z), 1.)
        np.testing.assert_array_equal(area[valid], [1., 1.])
        np.testing.assert_array_equal(result, z)

    def test_fixed_summit_is_not_a_hydrologic_sink(self):
        z = np.array([4., 3., 2., 1., 0.]).reshape(1, 5, 1)
        valid = np.ones(z.shape, bool); fixed = np.zeros_like(valid)
        fixed[0, 0, 0] = fixed[0, -1, 0] = True
        outlets = np.zeros_like(valid); outlets[0, -1, 0] = True
        result, area = incise(z, valid, fixed, topology([(0, 0)]), 1.,
                              np.ones(1), np.ones_like(z), 1., outlets=outlets)
        np.testing.assert_array_equal(area.ravel(), np.arange(1, 6))
        self.assertEqual(result[0, 0, 0], 4.)

    def test_real_join_matches_one_raster_and_tile_permutation(self):
        y, x = np.indices((32, 32))
        source = 12.-.03*x-.02*y+.5*np.sin(x/6.)*np.cos(y/5.)
        reference = None
        for edge, permutation in ((32, False), (16, False), (16, True)):
            z, coords = pack(source, edge)
            if permutation:
                z, coords = z[::-1].copy(), coords[::-1]
            valid = np.ones(z.shape, bool); fixed = np.zeros_like(valid)
            nb = topology(coords)
            result, area = incise(z, valid, fixed, nb, 50., np.full(len(z), 45.),
                                  np.ones_like(z), .65)
            moved = transport(result, valid, fixed, nb, 50., np.full(len(z), 45.))
            actual = (unpack(result, coords), unpack(area, coords), unpack(moved, coords))
            if reference is None:
                reference = actual
            else:
                for got, expected in zip(actual, reference):
                    np.testing.assert_allclose(got, expected, rtol=1.e-12, atol=1.e-10)

    def test_transport_matches_physical_gaussian_and_preserves_unknowns(self):
        y, x = np.indices((32, 32)); z = (np.sin(x/4.)+np.cos(y/7.))[None]
        valid = np.ones(z.shape, bool); fixed = np.zeros_like(valid)
        nb = topology([(0, 0)])
        result = transport(z, valid, fixed, nb, 50., np.array([45.]))
        sigma = (110./50., 110./45.)
        expected = ndimage.gaussian_filter(z[0], sigma, mode='constant')
        expected /= ndimage.gaussian_filter(np.ones((32, 32)), sigma, mode='constant')
        np.testing.assert_allclose(result[0], z[0]+.55*(expected-z[0]), atol=2.e-15)
        z[:] = 7.; valid[:, 10:13, 8:11] = False; z[~valid] = np.nan
        fixed[0, 18, 18] = True
        result = transport(z, valid, fixed, nb, 50., np.array([45.]))
        np.testing.assert_allclose(result[valid], 7., atol=2.e-15)
        self.assertTrue(np.isnan(result[~valid]).all())
        self.assertEqual(result[0, 18, 18], 7.)

    def test_invalid_physical_inputs_and_controls_rejected(self):
        z = np.ones((1, 16, 16)); valid = np.ones(z.shape, bool)
        fixed = np.zeros_like(valid); nb = topology([(0, 0)])
        with self.assertRaises(ValueError):
            incise(z, valid, fixed, nb, 0., np.ones(1), z, 1.)
        with self.assertRaises(ValueError):
            transport(z, valid, fixed, nb, 50., np.array([np.nan]))
        with self.assertRaises(ValueError):
            transport(z, valid, fixed, nb, 50., np.ones(1), radius_m=500.)
        valid[0, 0, 0] = False; fixed[0, 0, 0] = True
        with self.assertRaises(ValueError):
            incise(z, valid, fixed, nb, 50., np.ones(1), z, 1.)
