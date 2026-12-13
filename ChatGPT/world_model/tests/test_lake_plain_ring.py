import unittest

import numpy as np
from world_model.contracts import ContractError
from world_model.lake_plain_ring import measure_stage, plain_ring


class LakePlainRingTests(unittest.TestCase):
    def test_complete_weighted_plain_and_missing_cell(self):
        body = np.zeros((9,9),bool)
        body[4,4] = True
        plain = ~body
        plain[3,3] = False
        ring = plain_ring(body,plain,1)
        self.assertEqual(ring.sum(),7)
        height = np.full(body.shape,75.)
        height[4,3] = 50.
        weight = np.ones_like(height)
        weight[4,3] = 2.
        self.assertEqual(measure_stage(ring,height,weight)['lake_stage_m'],33.75)
        height[4,3] = np.nan
        missing = measure_stage(ring,height,weight)
        self.assertIsNone(missing['lake_stage_m'])
        self.assertEqual(missing['area_fraction'],0.75)
        self.assertEqual(missing['present_samples'],6)

    def test_window_must_include_shore_ring(self):
        body = np.zeros((12,12),bool)
        body[1,6] = True
        with self.assertRaises(ContractError):
            plain_ring(body,~body,2)
