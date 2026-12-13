import unittest

import numpy as np

from world_model.lp_sheet_capacity import land_work_windows, row_areas_km2, storage_scenario


class RegisteredSheet:
    source = 2, 3

    def latlon(self, y, x):
        return 60 - (y + .5) * 30, (350 + (x + .5) * 10) % 360 + y * 0


class TestSheetCapacity(unittest.TestCase):
    def test_wrapped_longitude_and_latitude_integral(self):
        areas = row_areas_km2(RegisteredSheet(), 1.)
        expected = np.radians(10) * np.array([np.sin(np.pi/3) - .5, .5])
        np.testing.assert_allclose(areas, expected)

    def test_partial_edge_and_nonuniform_area(self):
        mask = np.array([[1,0,1],[0,0,1],[0,1,0]], bool)
        windows = list(land_work_windows(mask, np.array([3.,4.,5.]),2))
        self.assertEqual(windows, [([0,0,2,2],1,3.),([0,2,2,3],2,7.),([2,0,3,2],1,5.)])
        self.assertEqual(storage_scenario(.005,50,4),8)
