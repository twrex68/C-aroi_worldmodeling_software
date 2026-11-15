"""Network-first constructor: drainage by construction, exact controls, limits and refusals.

REUSE CHECK: the raw oracle of test_witness_construction walks D8 neighbours directly and shares no
code with the constructor. Geometry is a plain square metric; no producer is imported.
"""
import unittest
import numpy as np
from scipy import ndimage
from world_model import network_first as nf
from world_model.tests.test_witness_construction import raw_oracle

TARGETS = dict(slope_p50_deg=2., slope_p90_deg=5., relief_1km_mw_m=20., structure_hurst=.55)


def fixture(h=72, w=60, collar=4, anchor=(30, 24), seed=7):
    y, x = np.mgrid[:h, :w]
    base = (100.-.002*(y+x)).astype(np.float32)
    context = (y < collar) | (y >= h-collar) | (x < collar) | (x >= w-collar)
    authored = np.zeros((h, w), bool)
    if anchor is not None:
        authored[anchor] = True
    ports = (y == h-1) | (x == w-1)
    step = .05
    geometry = {k: np.full((h, w), v) for k, v in dict(gyy=step, gxy=0., gyx=0., gxx=step, area_km2=step*step).items()}
    noise = ndimage.gaussian_filter(np.random.default_rng(seed).standard_normal((h, w)), 3.)
    noise = (noise-noise.mean())/noise.std()
    distance = ndimage.distance_transform_edt(~(authored | context))*step*1000.
    return base, authored, context, ports, geometry, noise, distance


def build(parts, **kwargs):
    options = dict(targets=TARGETS, max_raise_m=20., max_lower_m=30., taper_m=250.)
    options.update(kwargs)
    return nf.construct(*parts, **options)


class NetworkFirstTests(unittest.TestCase):
    def test_drains_with_exact_controls_and_limits(self):
        parts = fixture()
        base, authored, context, ports = parts[:4]
        height, stages, report = build(parts)
        fixed = authored | context
        self.assertEqual(height.dtype, np.float32)
        self.assertTrue(np.array_equal(height[fixed], base[fixed]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertTrue(report['drains_by_construction'])
        self.assertFalse(stages['interior_minima'].any())
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        self.assertGreater(float((height.astype(float)-base)[~fixed].max()), 5.)
        self.assertEqual(report['error_reference'], None)

    def test_anchor_trunk_descends_to_lower_fixed_support(self):
        parts = fixture()
        base, authored = parts[0], parts[1]
        height, stages, report = build(parts)
        w = base.shape[1]
        node = int(np.flatnonzero(authored.ravel())[0])
        receiver = stages['receiver'].ravel()
        levels = [float(height.ravel()[node])]
        while receiver[node] >= 0:
            node = int(receiver[node])
            levels.append(float(height.ravel()[node]))
        self.assertTrue(parts[2].ravel()[node])
        self.assertTrue(np.all(np.diff(levels) < 0))
        self.assertEqual(len(report['trunks']), 1)
        self.assertEqual(report['trunks'][0]['cells'], len(levels))

    def test_deterministic_and_no_anchor_case(self):
        parts = fixture()
        first, _, _ = build(parts)
        second, _, _ = build(parts)
        self.assertTrue(np.array_equal(first, second))
        plain = fixture(anchor=None)
        height, _, report = build(plain)
        self.assertEqual(raw_oracle(height, plain[3]), plain[0].size)
        self.assertEqual(report['trunks'], [])

    def test_travel_measure_drains_and_rolls_fewer_cells(self):
        parts = fixture()
        base, authored, context, ports = parts[:4]
        plain, _, before = build(parts)
        height, stages, report = build(parts, hillslope_measure='travel')
        self.assertTrue(np.array_equal(height[authored | context], base[authored | context]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        self.assertEqual(report['hillslope_measure'], 'travel')
        self.assertEqual(before['hillslope_measure'], 'straight')
        self.assertLessEqual(report['rolled_cells']/report['hillslope_cells'], before['rolled_cells']/before['hillslope_cells'])
        with self.assertRaises(ValueError):
            build(parts, hillslope_measure='other')

    def test_design_relief_keeps_layout_and_uses_extra_room(self):
        parts = fixture()
        base, authored, context, ports = parts[:4]
        _, _, tight = build(parts)
        height, stages, report = build(parts, max_raise_m=40., design_relief_m=20.)
        self.assertTrue(np.array_equal(height[authored | context], base[authored | context]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        # Same design relief, so the same channel layout; the extra room only delays the roll-over.
        self.assertEqual(report['channel_threshold_m2'], tight['channel_threshold_m2'])
        self.assertEqual(report['channel_cells'], tight['channel_cells'])
        self.assertLess(report['rolled_cells'], tight['rolled_cells'])
        self.assertEqual(tight['design_relief_m'], None)
        for bad in (0., 41., '20'):
            with self.assertRaises(ValueError):
                build(parts, max_raise_m=40., design_relief_m=bad)

    def test_transposed_grid_gives_transposed_heights(self):
        parts = fixture()
        height, _, _ = build(parts)
        base, authored, context, ports, geometry, noise, distance = parts
        swapped = (np.ascontiguousarray(base.T), authored.T.copy(), context.T.copy(), ports.T.copy(),
                   {k: np.ascontiguousarray(v.T) for k, v in geometry.items()}, np.ascontiguousarray(noise.T), np.ascontiguousarray(distance.T))
        other, _, _ = build(swapped)
        self.assertEqual(raw_oracle(other, swapped[3]), base.size)
        # Tie order in the heap may differ under transposition; the surfaces must still agree closely.
        self.assertLess(float(np.max(abs(other.T.astype(float)-height))), 2.)

    def test_refuses_anchor_without_lower_support_and_bad_inputs(self):
        parts = list(fixture())
        parts[0] = parts[0].copy()
        parts[0][parts[1]] = 50.
        with self.assertRaises(ValueError):
            build(tuple(parts))
        good = fixture()
        with self.assertRaises(ValueError):
            build((good[0].astype(np.float64),)+good[1:])
        with self.assertRaises(ValueError):
            build(good, targets=dict(TARGETS, extra=1.))
        with self.assertRaises(ValueError):
            build(good, max_raise_m=0.)


if __name__ == '__main__':
    unittest.main()
