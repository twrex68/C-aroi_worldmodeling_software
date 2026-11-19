"""Oracle and boundary tests for district_descriptors (manufactured surfaces only)."""
import math
import unittest

import numpy as np

from world_model.district_descriptors import (
    FrameMeasure, STABILITY_LIMIT, block_mean, describe, route, summarize_frames,
    reference_measures, conditioning_ranges)
from world_model.tests.test_reference_use import contract
from world_model.contracts import ContractError

T25 = [25.0, 0.0, 0.0, 0.0, -25.0, 0.0, 0.0, 0.0, 1.0]


def fractal(n, beta, seed):
    """Isotropic surface with power spectrum proportional to k**-beta."""
    rng = np.random.default_rng(seed)
    k = np.fft.fftfreq(n)
    kr = np.sqrt(k[:, None] ** 2 + k[None, :] ** 2)
    kr[0, 0] = 1.0
    amp = kr ** (-beta / 2.0)
    amp[0, 0] = 0.0
    phase = np.exp(2j * np.pi * rng.random((n, n)))
    z = np.real(np.fft.ifft2(amp * phase))
    return z / z.std()


class BlockMeanTests(unittest.TestCase):
    def test_exact_means_and_nan_propagation(self):
        h = np.arange(16, dtype=float).reshape(4, 4)
        h[0, 0] = np.nan
        m = np.ones((4, 4), dtype=bool)
        m[0, 0] = False
        m[3, 3] = False
        mean, inmask, valid = block_mean(h, m, 2)
        self.assertTrue(np.isnan(mean[0, 0]))
        self.assertEqual(mean[0, 1], (2 + 3 + 6 + 7) / 4)
        self.assertFalse(valid[0, 0])
        self.assertFalse(inmask[1, 1])
        self.assertTrue(inmask[1, 0])

    def test_non_integer_factor_refused(self):
        with self.assertRaises(ValueError):
            FrameMeasure(np.zeros((40, 40)), np.ones((40, 40), bool),
                         [30.0, 0, 0, 0, -30.0, 0, 0, 0, 1])


class RoutingTests(unittest.TestCase):
    def test_pit_filled_to_spill_and_area_conserved(self):
        n = 41
        y, x = np.mgrid[0:n, 0:n]
        z = 0.01 * x.astype(float)          # tilts up to the east, drains west
        z[18:23, 18:23] -= 5.0              # closed pit
        valid = np.ones((n, n), bool)
        r = route(z, valid, 50.0)
        self.assertTrue(np.all(r["filled"][18:23, 18:23] >= z[18:23, 18:23] + 4.9))
        outlets = r["rec"] < 0
        # every cell's area ends at exactly one outlet: outlet totals = domain area
        self.assertAlmostEqual(r["area"][outlets].sum(), n * n * 2500.0, delta=1e-6)

    def test_plane_slope_relief_oracle(self):
        n = 400                              # 10 km at 25 m
        y, x = np.mgrid[0:n, 0:n] * 25.0
        a, b = 0.003, 0.004
        z = a * x - b * y
        fm = FrameMeasure(z, np.ones((n, n), bool), T25)
        d = summarize_frames([fm], [np.ones_like(fm.mask)])
        expect = math.degrees(math.atan(math.hypot(a, b)))
        self.assertAlmostEqual(d["slope_p50_deg"], expect, places=6)
        self.assertAlmostEqual(d["slope_p90_deg"], expect, places=6)
        self.assertAlmostEqual(d["relief_1km_m"], 950.0 * (a + b), places=6)
        self.assertEqual(d["depression_fraction"], 0.0)


class SpectralAndOrientationTests(unittest.TestCase):
    def test_recovers_spectral_exponent(self):
        for beta in (2.5, 3.5):
            z = 20.0 * fractal(768, beta, seed=3)
            fm = FrameMeasure(np.kron(z, np.ones((2, 2))), np.ones((1536, 1536), bool), T25,
                              smooth_sigma_m=4000.0)
            d = summarize_frames([fm], [np.ones_like(fm.mask)])
            # 2x2 replication + block mean returns z exactly at 50 m
            self.assertGreaterEqual(d["spectral_tiles"], 9)
            self.assertAlmostEqual(d["spectral_beta"], beta, delta=0.35)

    def test_ridges_are_anisotropic_and_noise_is_not(self):
        n = 800
        y, x = np.mgrid[0:n, 0:n] * 25.0
        ridges = 10.0 * np.sin(2 * np.pi * x / 1500.0)
        d = summarize_frames([FrameMeasure(ridges, np.ones((n, n), bool), T25)], [np.ones((400, 400), bool)])
        self.assertGreater(d["anisotropy"], 0.95)
        self.assertAlmostEqual(abs(d["gradient_axis_deg"] - 90.0), 0.0, delta=2.0)
        z = np.kron(10.0 * fractal(400, 3.0, seed=5), np.ones((2, 2)))
        d2 = summarize_frames([FrameMeasure(z, np.ones((n, n), bool), T25)], [np.ones((400, 400), bool)])
        self.assertLess(d2["anisotropy"], 0.3)


class StabilityTests(unittest.TestCase):
    def test_stationary_surface_core_descriptors_stable(self):
        z = np.kron(15.0 * fractal(1024, 3.0, seed=11), np.ones((2, 2)))
        fm = FrameMeasure(z, np.ones(z.shape, bool), T25)
        rep = describe([fm])
        for key in ("slope_p50_deg", "slope_p90_deg", "relief_1km_m", "spectral_beta"):
            self.assertTrue(rep["stability"][key]["stable"], (key, rep["stability"][key]))

    def test_heterogeneous_surface_flagged_unstable(self):
        z = np.kron(15.0 * fractal(512, 3.0, seed=13), np.ones((2, 2)))
        z[:, : z.shape[1] // 2] *= 0.05     # nearly flat west half
        rep = describe([FrameMeasure(z, np.ones(z.shape, bool), T25)])
        st = rep["stability"]["slope_p50_deg"]
        self.assertFalse(st["stable"])
        self.assertGreater(st["we"], STABILITY_LIMIT)

    def test_mask_restricts_measurement(self):
        z = np.kron(15.0 * fractal(256, 3.0, seed=17), np.ones((2, 2)))
        m = np.zeros(z.shape, bool)
        m[:256, :] = True
        z_poison = z.copy()
        z_poison[300:, :] += 1000.0 * np.random.default_rng(1).random((212, 512))
        a = summarize_frames([FrameMeasure(z, m, T25)], [np.ones((256, 256), bool)])
        b = summarize_frames([FrameMeasure(z_poison, m, T25)], [np.ones((256, 256), bool)])
        for key in ("slope_p50_deg", "relief_1km_m", "laplacian_iqr_per_km"):
            self.assertEqual(a[key], b[key])
        self.assertAlmostEqual(a["area_km2"], 256 * 512 * 625 / 1e6)


class MaskRobustV2Tests(unittest.TestCase):
    def test_moving_window_plane_oracle(self):
        n = 400
        y, x = np.mgrid[0:n, 0:n] * 25.0
        a, b = 0.003, 0.004
        d = summarize_frames([FrameMeasure(a * x - b * y, np.ones((n, n), bool), T25)],
                             [np.ones((200, 200), bool)])
        self.assertAlmostEqual(d["relief_1km_mw_m"], 1000.0 * (a + b), places=6)
        self.assertAlmostEqual(d["relief_4km_mw_m"], 4000.0 * (a + b), places=6)
        self.assertAlmostEqual(d["hypsometric_4km_mw"], 0.5, places=6)

    def test_hurst_recovered_from_spectral_exponent(self):
        for beta in (3.0, 3.6):
            z = np.kron(20.0 * fractal(768, beta, seed=7), np.ones((2, 2)))
            d = summarize_frames([FrameMeasure(z, np.ones(z.shape, bool), T25)], [np.ones((768, 768), bool)])
            self.assertAlmostEqual(d["structure_hurst"], (beta - 2.0) / 2.0, delta=0.15)

    def test_fragmented_mask_refuses_incomplete_windows_and_ignores_all_outside_cells(self):
        z = np.kron(15.0 * fractal(512, 3.0, seed=19), np.ones((2, 2)))
        m = np.ones(z.shape, bool)
        m[::120, :] = False                 # 3 km cells cut by 25 m exclusion lines
        m[:, ::120] = False
        a = summarize_frames([FrameMeasure(z, m, T25)], [np.ones((512, 512), bool)])
        self.assertIsNone(a["relief_4km_m"])            # v1 complete blocks cannot exist
        self.assertEqual(a["relief_4km_mw_m_centres"], 0)
        self.assertIsNone(a["relief_4km_mw_m"])
        self.assertIsNone(a["hypsometric_4km_mw"])
        self.assertIsNotNone(a["structure_hurst"])
        zp = z.copy()
        zp[~m] += 5000.0
        b = summarize_frames([FrameMeasure(zp, m, T25)], [np.ones((512, 512), bool)])
        self.assertEqual(a, b)


class QualifiedSupportTests(unittest.TestCase):
    def test_hurst_cannot_bridge_excluded_line(self):
        n = 120
        y, x = np.indices((n, n))
        z = np.sin(x / 7) + np.cos(y / 13)
        m = np.ones(z.shape, bool)
        m[:, 60] = False
        fm = FrameMeasure(z, m, [50, 0, 0, 0, -50, 0])
        # At 100 m the left and right components yield 58+57 spans per row.
        sx, sy = fm.incr[100.0]
        self.assertEqual(np.isfinite(sx).sum(), 120 * 115)
        self.assertFalse(np.isfinite(sx[:, 59]).any())
        self.assertEqual(np.isfinite(sy).sum(), 118 * 119)

    def test_exact_window_requires_every_cell(self):
        y, x = np.indices((101, 101))
        z = 3 * x + 4 * y
        m = np.ones(z.shape, bool)
        m[50, 50] = False
        fm = FrameMeasure(z, m, [50, 0, 0, 0, -50, 0])
        centres = fm.mw[1000.0][0]
        for iy in range(101):
            for ix in range(101):
                expected = (iy % 5 == 0 and ix % 5 == 0 and 10 <= iy < 91 and 10 <= ix < 91
                            and not (abs(iy - 50) <= 10 and abs(ix - 50) <= 10))
                self.assertEqual(bool(centres[iy, ix]), expected)

    def test_qualified_roles_exclude_uncertainty_and_datum_shift_cancels(self):
        y, x = np.indices((80, 100))
        z = 0.3 * x + 0.4 * y
        m = np.ones(z.shape, bool)
        roles = np.ones(z.shape, np.uint8)
        roles[:, 50:] = 2
        uncertain = np.zeros(z.shape, bool)
        uncertain[:, 46:54] = True
        args = dict(roles=roles, role_boundary_uncertain=uncertain)
        groups = reference_measures(z, m, T25, contract(), **args)
        self.assertEqual(groups['landscape_context'].mask.sum(), 2000)
        self.assertEqual(groups['role_1'].mask.sum(), 920)
        self.assertEqual(groups['role_2'].mask.sum(), 920)
        shifted = reference_measures(z + 100, m, T25, contract(), **args)
        for key in groups:
            a = summarize_frames([groups[key]], [groups[key].mask])
            b = summarize_frames([shifted[key]], [shifted[key].mask])
            self.assertAlmostEqual(a['slope_p50_deg'], b['slope_p50_deg'], places=10)
        bad = contract()
        bad['uncertainty']['local_error_sigma_m'] = 1.0
        with self.assertRaises(ContractError):
            reference_measures(z, m, T25, bad, **args)

    def test_missing_ranges_and_routing_are_not_conditioning_targets(self):
        y, x = np.indices((40, 40))
        fm = FrameMeasure(x + y, np.ones(x.shape, bool), [50, 0, 0, 0, -50, 0])
        rep = describe([fm])
        ranges = conditioning_ranges(rep)
        self.assertIsNone(ranges['relief_4km_mw_m']['observed_range'])
        self.assertFalse(ranges['relief_4km_mw_m']['complete_split_support'])
        self.assertNotIn('drainage_density_1_km_per_km2', ranges)
        self.assertFalse(rep['carver_ready'])
        self.assertFalse(rep['complete_catchment_claim'])
        self.assertEqual(rep['routing_use'], 'truncated_eligible_mask_diagnostic_only')

    def test_invalid_support_refused(self):
        z, m = np.ones((40, 40)), np.ones((40, 40), bool)
        for spacing in (0, float('nan'), 100):
            with self.assertRaises(ValueError):
                FrameMeasure(z, m, T25, spacing=spacing)
        with self.assertRaises(ValueError):
            block_mean(z, m.astype(int), 2)
        z[0, 0] = np.nan
        with self.assertRaises(ValueError):
            FrameMeasure(z, m, T25)


class HypsometricTests(unittest.TestCase):
    def test_height_inversion_discriminates_shape_with_same_slope_and_relief(self):
        from world_model.district_descriptors import _hypsometric_values
        axis = np.arange(-500., 501., 50.)
        y, x = np.meshgrid(axis, axis, indexing='ij')
        z = 30*(1-np.exp(-(x/110.)**2))
        a = _hypsometric_values(z.reshape(1, -1), axis)['raw']
        b = _hypsometric_values((-z).reshape(1, -1), axis)['raw']
        self.assertGreater(a[1][0], .75)
        self.assertAlmostEqual(a[1][0]+b[1][0], 1.)
        np.testing.assert_allclose(np.abs(np.gradient(z)), np.abs(np.gradient(-z)))
        self.assertEqual(a[0][0], b[0][0])
        # All squared increments, hence structure-function Hurst, are identical.
        for lag in (1, 2, 4, 8):
            np.testing.assert_array_equal(np.diff(z[:, ::lag])**2, np.diff(-z[:, ::lag])**2)

    def test_direct_curve_offset_scale_and_shuffle_oracle(self):
        from world_model.district_descriptors import _hypsometric_values
        axis = np.arange(-100., 101., 50.)
        z = np.arange(25., dtype=float)**2
        a = _hypsometric_values(z[None], axis)['raw']
        u = z/576.
        self.assertAlmostEqual(a[1][0], sum(u)/25.)
        np.testing.assert_array_equal(a[2][0], [sum(u >= t)/25. for t in np.linspace(0, 1, 21)])
        permuted = np.random.default_rng(4).permutation(z)
        for values in (7*z+900., permuted):
            b = _hypsometric_values(values[None], axis)['raw']
            np.testing.assert_allclose(a[1], b[1], atol=1e-14)
            np.testing.assert_allclose(a[2], b[2], atol=1e-14)

    def test_plane_removal_and_flat_are_explicit(self):
        from world_model.district_descriptors import _hypsometric_values
        axis = np.arange(-500., 501., 50.)
        y, x = np.meshgrid(axis, axis, indexing='ij')
        z = 20*(1-np.exp(-(x/100.)**2))
        a = _hypsometric_values(z.reshape(1, -1), axis)
        b = _hypsometric_values((z+.012*x-.009*y+300).reshape(1, -1), axis)
        np.testing.assert_allclose(a['plane_removed'][1], b['plane_removed'][1], atol=1e-13)
        np.testing.assert_allclose(a['plane_removed'][0], b['plane_removed'][0], atol=1e-12)
        for v in (np.full_like(x, 300.), 300.+.01*x+.02*y):
            d = _hypsometric_values(v.reshape(1, -1), axis)
            self.assertTrue(np.isnan(d['plane_removed'][1][0]))
        self.assertAlmostEqual(_hypsometric_values((300.+x).reshape(1, -1), axis)['raw'][1][0], .5)

    def test_complete_support_independent_enumeration_and_poison(self):
        from world_model.district_descriptors import hypsometric_comparison
        y, x = np.mgrid[:31, :35]
        z = (x*x+2*y).astype(float)
        m = np.ones(z.shape, bool)
        m[10, 11] = False
        a = hypsometric_comparison(z, m, 50., window_m=200., stride_m=250.)
        count = sum(m[r-2:r+3, c-2:c+3].all() for r in range(0, 31, 5)
                    for c in range(0, 35, 5) if 2 <= r < 29 and 2 <= c < 33)
        self.assertEqual(a['complete_windows'], count)
        z[~m] = np.nan
        self.assertEqual(a, hypsometric_comparison(z, m, 50., window_m=200., stride_m=250.))
        z[~m] = 1.e30
        self.assertEqual(a, hypsometric_comparison(z, m, 50., window_m=200., stride_m=250.))
        b = hypsometric_comparison(z.T, m.T, 50., window_m=200., stride_m=250.)
        np.testing.assert_allclose(a['summaries']['raw']['all']['hi_p10_p50_p90'],
                                   b['summaries']['raw']['all']['hi_p10_p50_p90'])

    def test_noninteger_metric_interpolation_and_missing_contributor(self):
        from world_model.district_descriptors import hypsometric_comparison
        y, x = np.mgrid[:25, :25]
        z = 200.+.02*(x*49.)+.01*(y*48.)
        m = np.ones(z.shape, bool)
        a = hypsometric_comparison(z, m, (48., np.full(25, 49.)), window_m=1000.,
                                   stride_m=2000., origin_m=(600., 600.))
        self.assertEqual(a['complete_windows'], 1)
        self.assertAlmostEqual(a['summaries']['raw']['all']['hi_p10_p50_p90'][1], .5)
        self.assertAlmostEqual(a['summaries']['raw']['all']['relief_p10_p50_p90_m'][1], 30.)
        self.assertEqual(a['summaries']['plane_removed']['all']['numerical_flat_windows'], 1)
        m[1, 1] = False  # The clipped boundary needs this contributor.
        b = hypsometric_comparison(z, m, (48., np.full(25, 49.)), window_m=1000.,
                                   stride_m=2000., origin_m=(600., 600.))
        self.assertEqual(b['complete_windows'], 0)

    def test_empty_support_and_invalid_arguments(self):
        from world_model.district_descriptors import hypsometric_comparison
        z = np.zeros((21, 21)); m = np.zeros(z.shape, bool)
        a = hypsometric_comparison(z, m, 50.)
        self.assertEqual(a['complete_windows'], 0)
        self.assertIsNone(a['summaries']['raw']['all']['hi_p10_p50_p90'])
        for options in ({'window_m': 975.}, {'sample_m': 25.}, {'origin_m': (-1., 0.)}, {'stride_m': 0.}):
            with self.assertRaises(ValueError):
                hypsometric_comparison(z, m, 50., **options)


if __name__ == "__main__":
    unittest.main()
