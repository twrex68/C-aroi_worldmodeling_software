"""Regression checks for the inland-rising fjord bed and two intersecting receiving levels."""
import unittest

import numpy as np

from world_model.lp_fjord_terrain import carve_window


class FjordTerrainTests(unittest.TestCase):
    def test_inland_bed_and_100_metre_bank(self):
        # A 500 m-wide channel runs 11.5 km inland, where the bed is 5 m higher.
        vertices = np.array([[8.5, 0.5, 5.0, -100.0, 1.0],
                             [8.5, 230.5, 5.0, -95.0, 1.0]])
        arguments = (np.array([0]), np.array([0]), np.array([0]),
                     np.array([True]), np.array([-1]), vertices, np.array([0.0]))
        mouth = carve_window(0, 0, 16, *arguments)[0]
        head = carve_window(0, 220, 16, *arguments)[0]
        self.assertEqual(mouth[8, 0], -100)
        self.assertEqual(head[8, 10], -95)
        self.assertEqual(mouth[4, 0], -50)
        self.assertEqual(mouth[5, 0], -100)
        self.assertFalse(np.isfinite(mouth[3, 0]))

    def test_intersecting_water_levels_retain_independent_beds(self):
        vertices = np.array([[6.5, 0.5, 5.0, -110.0, 1.0],
                             [6.5, 15.5, 5.0, -109.0, 1.0],
                             [0.5, 8.5, 4.0, 730.0, 1.0],
                             [15.5, 8.5, 4.0, 731.0, 1.0]])
        ids = np.arange(2)
        bed, owner, alternative, other_bed, _ = carve_window(
            0, 0, 16, ids, np.array([0, 2]), ids, np.ones(2, bool),
            np.array([-1, -1]), vertices, np.array([0.0, 853.44]))
        self.assertEqual(owner[6, 8], 0)
        self.assertEqual(alternative[6, 8], 1)
        self.assertAlmostEqual(bed[6, 8], -110 + 8/15, places=4)
        self.assertAlmostEqual(other_bed[6, 8], 730 + 6/15, places=4)
