"""Independent geometry and registration regression checks; no project data mutations."""
import importlib.util
from pathlib import Path
import sys
import unittest

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1]/"scripts/c1_registration_review_v1.py"
spec = importlib.util.spec_from_file_location("review", SCRIPT)
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)


def point(lat, lon):
    lat, lon = np.deg2rad([lat, lon])
    return np.array([[np.cos(lat)*np.cos(lon), np.cos(lat)*np.sin(lon), np.sin(lat)]])


class GeometryTests(unittest.TestCase):
    def test_great_circle_equator_and_latitude(self):
        radius = 10509.
        equator = m.nearest_km(point(0, 0), point(0, 1), radius, "numpy")[0]
        north = m.nearest_km(point(60, 0), point(60, 1), radius, "numpy")[0]
        expected = 2*radius*np.arcsin(np.cos(np.deg2rad(60))*np.sin(np.deg2rad(.5)))
        self.assertAlmostEqual(equator, radius*np.pi/180, places=8)
        self.assertAlmostEqual(north, expected, places=8)
        self.assertAlmostEqual(north/equator, .5, places=4)

    def test_dateline_short_path(self):
        distance = m.nearest_km(point(0,359.5), point(0,.5), 1000., "numpy")[0]
        self.assertAlmostEqual(distance, 1000*np.pi/180, places=8)

    def test_pixel_centers_and_partial_latitude_extent(self):
        mask = np.ones((2,4), bool)
        g = dict(north=80., south=-80., west=0., east=360.)
        p = m.sphere_points(mask, g)
        np.testing.assert_allclose(p[0], point(40,45)[0])
        np.testing.assert_allclose(p[-1], point(-40,315)[0])

    def test_empty_query_but_missing_reference_is_error(self):
        self.assertEqual(m.nearest_km(np.empty((0,3)), np.empty((0,3)), 1).size, 0)
        with self.assertRaises(ValueError):
            m.nearest_km(point(0,0), np.empty((0,3)), 1)


class RegistrationTests(unittest.TestCase):
    def test_quadrant_rotation_matches_numpy(self):
        a = np.arange(35).reshape(5,7)
        for angle in (0,90,180,270,360):
            np.testing.assert_array_equal(m.rotate_nearest(a, angle), np.rot90(a, angle//90))

    def test_off_center_lake_does_not_move_land_or_terrain(self):
        land = np.zeros((40,50), bool); land[4:34,8:42] = True
        target = np.zeros((90,120), bool); target[20:50,40:74] = True
        t = m.baseline_transform(land, target, False, 0, reduction=1)
        original = m.asdict(t)
        lake = np.zeros_like(land); lake[5:15,9:18] = True
        a = t.apply(land); b = t.apply(land & ~lake); water = t.apply(lake)
        np.testing.assert_array_equal(a & ~water, b)
        np.testing.assert_array_equal(a, target)
        self.assertEqual(m.asdict(t), original)
        terrain = land.astype(float)*777.
        np.testing.assert_array_equal(t.apply(terrain)>0, a)
        # Off-center lake would change the old centroid; fixed registration does not.
        self.assertFalse(np.allclose(m.centroid(land), m.centroid(land & ~lake)))

    def test_labels_legacy_ids_and_wrapped_topology(self):
        a = np.zeros((5,8), bool); a[2,0] = a[2,-1] = True
        _, unwrapped = m.components(a)
        _, wrapped = m.components(a, wrap=True)
        self.assertEqual(len(unwrapped)-1, 2)
        self.assertEqual(len(wrapped)-1, 1)
        self.assertEqual(wrapped[1], 2)

    def test_identical_external_coast_with_lake_excluded(self):
        land = np.zeros((30,60), bool); land[8:22,20:40] = True
        lake = np.zeros_like(land); lake[12:16,24:28] = True
        world = land & ~lake
        geometry = dict(radius_km=10509., north=84.375, south=-84.375, west=0., east=360.)
        result, _, _ = m.evaluate(land, lake, world, world, geometry)
        self.assertLess(result["iou_full_land_fixed_transform"], 1)
        self.assertEqual(result["iou_freshwater_excluded_fixed_transform"], 1)
        self.assertEqual(result["detail_coast_to_world_coast"]["max_km"], 0)
        self.assertEqual(result["world_coast_to_detail_coast"]["max_km"], 0)
        self.assertEqual(result["fringe_cells"]+result["interior_cells"]+result["detached_cells"], 0)


if __name__ == "__main__":
    unittest.main()
