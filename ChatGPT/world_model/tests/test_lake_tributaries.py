"""Joining branches, threshold cuts and spherical area on synthetic native fields."""
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from world_model.contracts import ContractError
from world_model.district_carver import execute
from world_model.lake_tributaries import build_tributaries, native_dry_areas


class SmallGrid:
    def latlon(self, y, x):
        return .001 * np.asarray(y), .001 * np.asarray(x)

    def lat_affine(self):
        return 0., .001, 0.

    def cell_area_km2(self, lat):
        return 1 + 100 * lat


def fixture():
    surface = np.full((5, 8), np.nan)
    surface[:, 2] = [12, 11, 3, 2, 0]
    surface[2, :5] = [12, 11, 3, 11, 12]
    channel = np.zeros(surface.shape, np.uint8)
    channel[3:, 2] = 1
    return dict(surface_m=surface, channel_id=channel, eligible_land=np.isfinite(surface),
                catchment=np.isfinite(surface).astype(int), outlet_1=np.array([[3, 2], [4, 2]]))


class TributaryTests(unittest.TestCase):
    def test_district_request_rejects_invalid_area_cutoffs_before_opening_world_data(self):
        request = dict(schema='district-carver-lake-divergence-v1', sheet='lp', network={},
                       water_body='fixture', lake_stage_m=35., stage_basis='engineering_trial',
                       channel_depth_m=2., valley_side_grade=.0025, upland_grade=.0005, native_bbox=None)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            profile = root / 'request.json'
            for invalid in (None, [], 20, [True], ['12'], [0.], [50., 25.], [25., 25.]):
                with self.subTest(invalid=invalid):
                    profile.write_text(json.dumps(dict(request, tributary_thresholds_km2=invalid)))
                    with self.assertRaisesRegex(ContractError, '[Tt]ributary'):
                        execute(profile, root, root / 'output')
                    self.assertFalse((root / 'output').exists())

    def test_confluence_first_trunk_contact_and_threshold_nesting(self):
        fields = fixture()
        arrays, proof = build_tributaries(fields, [0, 0, 5, 8], SmallGrid(), (.99, 2., 6., 20.))
        self.assertEqual(proof['contributing_dry_cells'], 7)
        self.assertAlmostEqual(proof['dry_area_delivered_km2'], 8.1)
        self.assertEqual([s['stream_cells'] for s in proof['scales']], [7, 4, 1, 0])
        self.assertEqual([s['reaches'] for s in proof['scales']], [4, 4, 1, 0])
        outlet = proof['scales'][0]['outlets'][0]
        self.assertEqual((outlet['headwaters'], outlet['confluences'], outlet['feeder_count']), (3, 1, 1))
        self.assertEqual(outlet['directly_at_mouth'], 0)
        self.assertEqual(outlet['largest_feeder']['first_contact_yx'], [3, 2])
        self.assertAlmostEqual(outlet['largest_feeder']['area_km2'], 8.1)
        for scale in range(4):
            offsets, members = arrays[f't{scale}_path_offsets'], arrays[f't{scale}_path_node']
            self.assertEqual(len(np.unique(members)), len(members))
            for lo, hi in zip(offsets[:-1], offsets[1:]):
                path = members[lo:hi]
                np.testing.assert_array_equal(arrays['receiver_yx'][path[:-1]], arrays['node_yx'][path[1:]])
                self.assertIn(tuple(arrays['receiver_yx'][path[-1]]), [(2, 2), (3, 2)])

    def test_independent_coast_requires_identified_water_and_exact_raw_catchment(self):
        fields = fixture()
        fields['surface_m'][:2, 7] = [9, 0]
        fields['eligible_land'][0, 7] = True
        fields['catchment'][:2, 7] = 2
        with self.assertRaisesRegex(ContractError, 'sink'):
            build_tributaries(fields, [0, 0, 5, 8], SmallGrid(), (.9,))
        _, proof = build_tributaries(fields, [0, 0, 5, 8], SmallGrid(), (.9,),
                                    independent_coast_yx=[(1, 7)])
        coast = proof['scales'][0]['outlets'][1]
        self.assertEqual((coast['outlet_kind'], coast['directly_at_mouth']), ('independent_coast', 1))
        self.assertAlmostEqual(coast['dry_area_km2'], 1.)
        fields['catchment'][0, 7] = 1
        with self.assertRaisesRegex(ContractError, 'catchment'):
            build_tributaries(fields, [0, 0, 5, 8], SmallGrid(), (.9,), independent_coast_yx=[(1, 7)])

    def test_rotated_spherical_pixel_area_matches_product_quadrature(self):
        class TiltedGrid:
            def latlon(self, y, x):
                return 47. + 12.*y - 7.*x, 0.

            def lat_affine(self):
                return 47., 12., -7.

            def cell_area_km2(self, latitude):
                return 18. * np.cos(np.deg2rad(latitude))

        transform = TiltedGrid()
        xy, weights = np.polynomial.legendre.leggauss(8)
        for y, x in ((0, 0), (1, 1)):
            lat = transform.latlon(y + .5*xy[:, None], x + .5*xy[None, :])[0]
            expected = .25 * weights @ transform.cell_area_km2(lat) @ weights
            value = native_dry_areas(transform, np.array([[y, x]]))
            self.assertAlmostEqual(value[0], expected, places=12)
