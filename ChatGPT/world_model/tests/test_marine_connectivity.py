import unittest

import numpy as np
from world_model.marine_connectivity import ordered_water_path


class MarinePassageTests(unittest.TestCase):
    def test_ordered_faces(self):
        roles = np.array([[1,1,0,0],[0,2,2,3]],dtype=np.uint8)
        self.assertEqual(ordered_water_path(roles,(0,0),(1,3)),
                         [(0,0),(0,1),(1,1),(1,2),(1,3)])
        for a in ([[1,3]],[[1,2,1,2,3]],[[1,0,3]],[[1,0],[0,2]]):
            field = np.array(a)
            end = tuple(n-1 for n in field.shape)
            self.assertIsNone(ordered_water_path(field,(0,0),end))

    def test_anchor_and_boundaries(self):
        a = np.array([[1,0,1]])
        self.assertEqual(ordered_water_path(a,(0,0),(0,0)),[(0,0)])
        self.assertIsNone(ordered_water_path(a,(0,1),(0,1)))
        self.assertIsNone(ordered_water_path(a,(0,0),(0,2)))
        with self.assertRaises(ValueError):
            ordered_water_path(a,(0,-1),(0,2))
        with self.assertRaises(ValueError):
            ordered_water_path(a.astype(float),(0,0),(0,2))
