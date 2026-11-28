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


def _channel_rise_of(parts, **kwargs):
    return build(parts, **kwargs)[1]['channel_rise_m']


class NetworkFirstTests(unittest.TestCase):
    def test_breach_reports_receiver_cycle_and_continues_with_a_draining_path(self):
        heights = np.array([10., 10., 10., 8., 8., 0.], dtype=np.float32)
        parents = np.array([1, 2, 0, 4, 5, -1], dtype=np.int64)
        fixed = np.array([False, False, False, False, False, True])
        lowered, blocked = nf._breach(heights, parents, fixed, np.array([0, 3], dtype=np.int64))
        self.assertEqual(blocked, 1)
        self.assertEqual(lowered, 4)
        self.assertGreater(heights[3], heights[4])
        self.assertGreater(heights[4], heights[5])
        self.assertEqual(heights[5], 0.)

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

    def test_surface_mode_on_level_ground_keeps_every_obligation(self):
        parts = fixture()
        base, authored, context, ports = parts[:4]
        height, stages, report = build(parts, floor_mode='surface')
        self.assertTrue(np.array_equal(height[authored | context], base[authored | context]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertFalse(stages['interior_minima'].any())
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        self.assertEqual(report['floor_mode'], 'surface')
        plain, _, before = build(parts)
        self.assertEqual((before['floor_mode'], before['free_grade']), ('root', None))
        # The base falls far less than the free grade, so routing is the same and the layout with it.
        self.assertEqual(report['channel_cells'], before['channel_cells'])
        for bad in (dict(floor_mode='other'),):
            with self.assertRaises(ValueError):
                build(parts, **bad)

    def test_surface_mode_follows_a_sloping_base_that_root_mode_refuses(self):
        parts = list(fixture())
        y, x = np.mgrid[:72, :60]
        parts[0] = (400.-1.*(y+x)).astype(np.float32)                  # 2 percent fall along each axis
        base, authored, context, ports = parts[:4]
        # Root mode hangs each channel at the level of a collar cell that may be tens of metres away in height.
        with self.assertRaises(ValueError):
            build(tuple(parts), max_lower_m=5.)
        height, stages, report = build(tuple(parts), floor_mode='surface', max_lower_m=5.)
        self.assertTrue(np.array_equal(height[authored | context], base[authored | context]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        self.assertLess(report['floor_above_base_m']['channel_median'], 1.)
        # A floor may stand above the coarse surface by the channel relief (5 m here) plus its own designed rise (5 m).
        self.assertLessEqual(report['floor_above_base_m']['channel_p95'], 10.)
        again, _, _ = build(tuple(parts), floor_mode='surface', max_lower_m=5.)
        self.assertTrue(np.array_equal(height, again))

    def test_saturating_channels_lift_small_valleys_and_keep_every_obligation(self):
        parts = fixture()
        base, authored, context, ports = parts[:4]
        plain, _, before = build(parts, channel_relief_share=.5)
        height, stages, report = build(parts, channel_relief_share=.5, channel_profile='saturating')
        self.assertTrue(np.array_equal(height[authored | context], base[authored | context]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        self.assertEqual((before['channel_profile'], report['channel_profile']), ('scaled', 'saturating'))
        self.assertEqual(report['channel_cells'], before['channel_cells'])          # same network, different climb
        self.assertLessEqual(report['channel_rise_max_m'], .5*20.)                   # never above the channel relief
        channels = stages['channel']
        self.assertGreater(float(np.median(stages['channel_rise_m'][channels])),
                           float(np.median(_channel_rise_of(parts, channel_relief_share=.5)[channels])))
        with self.assertRaises(ValueError):
            build(parts, channel_profile='other')

    def test_upland_ratio_sets_the_level_off_height_apart_from_valley_density(self):
        parts = fixture()
        base, authored, context, ports = parts[:4]
        kwargs = dict(max_raise_m=40., design_relief_m=30., channel_relief_share=2/3, channel_profile='saturating')
        low, _, before = build(parts, **kwargs)
        height, stages, report = build(parts, upland_ratio=.4, **kwargs)
        self.assertTrue(np.array_equal(height[authored | context], base[authored | context]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        self.assertEqual(report['channel_cells'], before['channel_cells'])          # density is unchanged
        self.assertLessEqual(report['channel_rise_max_m'], .4*30.)
        self.assertAlmostEqual(report['hillslope_budget_m'], .6*30.)
        self.assertEqual((before['upland_ratio'], report['upland_ratio']), (None, .4))
        for bad in (dict(upland_ratio=.4), dict(upland_ratio=1., **kwargs), dict(upland_ratio='x', **kwargs)):
            with self.assertRaises(ValueError):
                build(parts, **bad)

    def test_level_channels_fit_the_summed_rise_under_the_level_off_height(self):
        parts = fixture(h=160, w=140)
        base, authored, context, ports = parts[:4]
        kwargs = dict(max_raise_m=40., design_relief_m=30., channel_relief_share=2/3, channel_profile='saturating', upland_ratio=.3)
        plain, before_stages, before = build(parts, **kwargs)
        height, stages, report = build(parts, level_channel_quantile=.5, **kwargs)
        self.assertTrue(np.array_equal(height[authored | context], base[authored | context]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        self.assertEqual(report['channel_cells'], before['channel_cells'])          # same network
        self.assertIsNotNone(report['level_channel_area_m2'])
        self.assertGreater(report['level_channel_cells'], 0)
        self.assertLessEqual(report['level_channel_fit_m'], .3*30.)                  # the rule itself
        level = stages['channel'] & (stages['drainage_area_m2'] >= report['level_channel_area_m2'])
        self.assertLess(float(stages['channel_rise_m'][level].max()), .05)           # large channels climb by float steps only
        self.assertLess(float(np.median(stages['channel_rise_m'][stages['channel']])),
                        float(np.median(before_stages['channel_rise_m'][stages['channel']])))
        # Room to spare: nothing runs level and the heights are those of the form without the option.
        roomy = dict(kwargs, upland_ratio=.9, max_raise_m=4000., design_relief_m=3000.)
        same, _, untouched = build(parts, level_channel_quantile=.5, **roomy)
        self.assertIsNone(untouched['level_channel_area_m2'])
        self.assertTrue(np.array_equal(same, build(parts, **roomy)[0]))
        for bad in (dict(level_channel_quantile=.5), dict(level_channel_quantile=1., **kwargs), dict(level_channel_quantile=1, **kwargs)):
            with self.assertRaises(ValueError):
                build(parts, **bad)

    def test_envelope_form_is_one_continuous_surface(self):
        parts = fixture()
        base, authored, context, ports = parts[:4]
        kwargs = dict(max_raise_m=40., design_relief_m=30., channel_relief_share=2/3, channel_profile='saturating', upland_ratio=.65)
        joined, _, before = build(parts, **kwargs)
        height, stages, report = build(parts, hillslope_form='envelope', **kwargs)
        fixed = authored | context
        self.assertTrue(np.array_equal(height[fixed], base[fixed]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        self.assertEqual((before['hillslope_form'], report['hillslope_form']), ('joined', 'envelope'))
        self.assertGreater(report['lowered_channel_cells'], 0)

        def largest_step(z):                               # between neighbours that are both editable
            free = ~fixed
            z = z.astype(float)
            return max(float(np.abs(np.diff(z, axis=0))[free[1:] & free[:-1]].max()),
                       float(np.abs(np.diff(z, axis=1))[free[:, 1:] & free[:, :-1]].max()))
        # No step can exceed one cell at the steepest local gradient; the joined form jumps where floors differ.
        steepest = np.tan(np.radians(TARGETS['slope_p50_deg']))*float(np.exp(report['hillslope_log_sigma']*parts[5]).max())*50.
        self.assertLessEqual(largest_step(height), steepest+1e-3)
        self.assertGreater(largest_step(joined), largest_step(height))
        again, _, _ = build(parts, hillslope_form='envelope', **kwargs)
        self.assertTrue(np.array_equal(height, again))
        for bad in (dict(hillslope_form='other'), dict(hillslope_form='envelope', floor_mode='surface')):
            with self.assertRaises(ValueError):
                build(parts, **bad)

    def test_graded_form_keeps_the_joined_surface_and_removes_its_jumps(self):
        parts = fixture()
        base, authored, context, ports = parts[:4]
        kwargs = dict(max_raise_m=40., design_relief_m=30., channel_relief_share=2/3, channel_profile='saturating', upland_ratio=.65)
        joined, _, _ = build(parts, **kwargs)
        height, stages, report = build(parts, hillslope_form='graded', **kwargs)
        fixed = authored | context
        self.assertTrue(np.array_equal(height[fixed], base[fixed]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        self.assertEqual(report['hillslope_form'], 'graded')
        self.assertGreater(report['ramped_cells'], 0)
        # Nothing is raised (beyond float32 strictness), and cells that were not ramped keep their joined heights.
        self.assertLessEqual(float((height.astype(float)-joined).max()), 1e-2)
        kept = ~fixed & (np.abs(height.astype(float)-joined) <= 1e-2)
        self.assertGreater(int(kept.sum()), int((~fixed).sum())//4)
        gradient = np.tan(np.radians(TARGETS['slope_p50_deg']))*np.exp(report['hillslope_log_sigma']*parts[5])

        def worst(z):                                       # largest step over what the local gradient allows
            z = z.astype(float)
            out = 0.
            for a, b in (((slice(1, None),), (slice(None, -1),)), ((slice(None), slice(1, None)), (slice(None), slice(None, -1)))):
                ok = ~fixed[a] & ~fixed[b]
                out = max(out, float(((np.abs(z[a]-z[b])-np.maximum(gradient[a], gradient[b])*50.)[ok]).max()))
            return out
        self.assertLessEqual(worst(height), 1e-2)
        self.assertGreater(worst(joined), 1.)
        again, _, _ = build(parts, hillslope_form='graded', **kwargs)
        self.assertTrue(np.array_equal(height, again))

    def test_graded_form_follows_the_coarse_surface(self):
        parts = list(fixture())
        kwargs = dict(max_raise_m=40., design_relief_m=30., channel_relief_share=2/3, channel_profile='saturating', upland_ratio=.65,
                      hillslope_form='graded')
        # Level ground: the base falls far less than the free grade, so the result stays close to root mode.
        base, authored, context, ports = parts[:4]
        fixed = authored | context
        rooted, _, _ = build(tuple(parts), **kwargs)
        level, stages, report = build(tuple(parts), floor_mode='surface', **kwargs)
        self.assertTrue(np.array_equal(level[fixed], base[fixed]))
        self.assertEqual(raw_oracle(level, ports), base.size)
        self.assertTrue(np.all(level <= stages['upper_m']) and np.all(level >= stages['lower_m']))
        self.assertLess(float(np.sqrt(np.mean((level.astype(float)-rooted)**2))), 1.)
        # Sloping ground that root mode refuses.
        y, x = np.mgrid[:72, :60]
        parts[0] = base = (400.-1.*(y+x)).astype(np.float32)           # 2 percent fall along each axis
        with self.assertRaises(ValueError):
            build(tuple(parts), max_lower_m=5., **kwargs)
        joined, _, _ = build(tuple(parts), floor_mode='surface', max_lower_m=5., **dict(kwargs, hillslope_form='joined'))
        height, stages, report = build(tuple(parts), floor_mode='surface', max_lower_m=5., **kwargs)
        self.assertTrue(np.array_equal(height[fixed], base[fixed]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertFalse(stages['interior_minima'].any())
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        self.assertEqual((report['hillslope_form'], report['floor_mode']), ('graded', 'surface'))
        self.assertGreater(report['ramped_cells'], 0)
        self.assertLessEqual(float((height.astype(float)-joined).max()), 1e-2)             # nothing raised
        # The grading never cuts below the coarse surface.
        self.assertGreaterEqual(float((height.astype(float)-base)[~stages['root']].min()), 0.)
        gradient = np.tan(np.radians(TARGETS['slope_p50_deg']))*np.exp(report['hillslope_log_sigma']*parts[5])

        # Steps are bounded by the larger of the local gradient and the coarse step. A trunk cut into the
        # coarse surface keeps its bank (3 m on this fixture), so pairs that include a root are not claimed.
        root = stages['root']

        def worst(z):
            z = z.astype(float)
            out = 0.
            for a, b in (((slice(1, None),), (slice(None, -1),)), ((slice(None), slice(1, None)), (slice(None), slice(None, -1)))):
                ok = ~root[a] & ~root[b]
                allowed = np.maximum(np.maximum(gradient[a], gradient[b])*50., np.abs(base[a].astype(float)-base[b]))
                out = max(out, float(((np.abs(z[a]-z[b])-allowed)[ok]).max()))
            return out
        self.assertLessEqual(worst(height), 1e-2)
        self.assertGreater(worst(joined), 1.)
        again, _, _ = build(tuple(parts), floor_mode='surface', max_lower_m=5., **kwargs)
        self.assertTrue(np.array_equal(height, again))

    def test_trunk_reaches_an_anchor_that_the_floor_bounded_search_leaves_unjoined(self):
        # Real inland frame, ri16 attempt 21: least-cost routes reached the anchor's district carrying a level
        # above ground whose allowance closes with the taper, so the anchor was never joined and the run refused.
        # Here a 9 m ridge (more than the 4.2 to 7.8 m allowed on the eight cells beside the anchor) rings the anchor with one gap on the downhill side, and routing is cheap everywhere
        # but in the gap, so least-cost routes cross the ridge.
        parts = list(fixture())
        base, authored, context, ports = parts[:4]
        y, x = np.mgrid[:72, :60]
        radius = np.hypot(y-30, x-24)
        gap = (np.abs(np.arctan2(y-30, x-24)-np.pi/4) < .5) & (radius > 3)
        ridge = 9.*np.exp(-(radius-9.)**2/2.)*~gap
        parts[0] = base = (base.astype(float)+ridge).astype(np.float32)
        parts[5] = np.where(gap, 3., -1.)
        kwargs = dict(max_raise_m=40., design_relief_m=30., channel_relief_share=2/3, channel_profile='saturating', upland_ratio=.65,
                      hillslope_form='graded', floor_mode='surface', cost_contrast=2.)
        height, stages, report = build(tuple(parts), **kwargs)
        trunk = report['trunks'][0]
        self.assertEqual(trunk['search'], 'cost_only_then_cut')   # so the verified search did not reach the anchor
        self.assertGreater(trunk['deepest_cut_m'], 5.)             # the trunk is cut through the ridge
        self.assertLess(trunk['deepest_cut_m'], 9.1)
        fixed = authored | context
        self.assertTrue(np.array_equal(height[fixed], base[fixed]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        again, _, _ = build(tuple(parts), **kwargs)
        self.assertTrue(np.array_equal(height, again))
        nothing, stages_none, dry = build(tuple(parts), network_only=True, **kwargs)
        self.assertTrue(nothing is None and stages_none == {} and dry['network_connected'] and not dry['heights_built'])
        self.assertEqual((dry['trunks'], dry['connected_cells']), (report['trunks'], base.size))
        # An anchor that is the lowest fixed point has no trunk: refused with a plain reason.
        parts[0] = low = base.copy()
        low[30, 24] = base[context].min()-1.
        with self.assertRaisesRegex(ValueError, 'lower fixed support'):
            build(tuple(parts), **kwargs)
        # Verified cases do not use the new searches.
        self.assertNotIn('search', build(fixture(), floor_mode='surface')[2]['trunks'][0])

    def test_creep_step_keeps_every_obligation(self):
        parts = fixture()
        base, authored, context, ports = parts[:4]
        sharp, _, _ = build(parts)
        height, stages, report = build(parts, diffusion_m=60.)
        fixed = authored | context
        self.assertTrue(np.array_equal(height[fixed], base[fixed]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        curve = lambda z: float(np.abs(np.diff(z.astype(float), 2, axis=0))[~fixed[1:-1]].mean())
        self.assertLess(curve(height), curve(sharp))
        self.assertEqual(report['diffusion_m'], 60.)
        for bad in (0., 501., '60'):
            with self.assertRaises(ValueError):
                build(parts, diffusion_m=bad)

    def test_texture_keeps_every_obligation_and_the_null_path_is_exact(self):
        parts = fixture()
        base, authored, context, ports = parts[:4]
        kwargs = dict(channel_relief_share=2/3, channel_profile='saturating', upland_ratio=.65,
                      cost_contrast=2., hillslope_form='graded', floor_mode='surface', level_channel_quantile=.9)
        plain, _, before = build(parts, **kwargs)
        null, _, nothing = build(parts, texture_share=None, **kwargs)
        self.assertTrue(np.array_equal(null, plain))
        self.assertEqual((nothing['texture_share'], nothing['textured_cells'], nothing['texture_amplitude_m']), (None, 0, None))
        height, stages, report = build(parts, texture_share=.2, **kwargs)
        fixed = authored | context
        self.assertTrue(np.array_equal(height[fixed], base[fixed]))
        self.assertEqual(raw_oracle(height, ports), base.size)
        self.assertTrue(np.all(height <= stages['upper_m']) and np.all(height >= stages['lower_m']))
        self.assertFalse(np.array_equal(height, plain))
        self.assertGreater(report['textured_cells'], 0)
        self.assertEqual(report['texture_share'], .2)
        self.assertAlmostEqual(report['texture_amplitude_m'], .2*20.)
        self.assertEqual(report['channel_cells'], before['channel_cells'])           # the layout is untouched
        # In floor_mode surface the texture is clamped at the coarse surface; descent is restored by
        # lifting, so no editable non-trunk cell is cut below the base it follows.
        editable = ~fixed & ~stages['root']
        self.assertGreaterEqual(float((height.astype(float)-base)[editable].min()), -1e-4)
        # Root mode clamps at the registered lower limit instead and keeps every obligation.
        rooted, rstages, rreport = build(parts, texture_share=.2)
        self.assertTrue(np.array_equal(rooted[fixed], base[fixed]))
        self.assertEqual(raw_oracle(rooted, ports), base.size)
        self.assertTrue(np.all(rooted >= rstages['lower_m']) and np.all(rooted <= rstages['upper_m']))
        self.assertGreater(rreport['textured_cells'], 0)
        for bad in (0., 1.5, '0.2', True):
            with self.assertRaises(ValueError):
                build(parts, texture_share=bad, **kwargs)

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
