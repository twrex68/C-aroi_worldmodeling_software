import unittest

import numpy as np

from world_model.contracts import ContractError
from world_model.lp_river_meanders import crossed_cells, fit, self_crosses


class Metric:
    def latlon(self,y,x):
        from cearoi_metric_v1 import RADIUS_KM
        deg=np.rad2deg(.1/RADIUS_KM)
        return np.asarray(y)*deg,np.asarray(x)*deg

    def step_km(self,lat):
        return .1,.1*np.cos(np.deg2rad(lat))


class RiverCourseTests(unittest.TestCase):
    def test_terrain_pull_keeps_pins_and_makes_deterministic_s_curves(self):
        edge=dict(id='a',native_yx=[[35.,20.],[35.,180.]])
        graph=dict(edges=[edge])
        mask=np.ones((90,200),bool)
        high=np.zeros_like(mask)
        high[9]=True
        def place(h):
            return fit(edge,graph,Metric(),mask,h,np.zeros(2,dtype=int),400.,19)
        first,measures=place(high)
        repeat,_=place(high)
        flipped,_=place(np.flipud(high))
        np.testing.assert_array_equal(first['native_yx'],repeat['native_yx'])
        line=first['native_yx']
        np.testing.assert_array_equal(line[[0,-1]],edge['native_yx'])
        self.assertGreater(np.max(line[:,0]),35.)
        self.assertLess(np.min(line[:,0]),35.)
        mid=len(line)//2
        self.assertGreater(line[mid,0],flipped['native_yx'][len(flipped['native_yx'])//2,0])
        self.assertLessEqual(measures['maximum_station_chord_m'],50.01)
        mask[:,90]=False
        with self.assertRaisesRegex(ContractError,'protected'):
            place(high)

    def test_exact_cell_corner_and_nonlocal_crossing(self):
        line=np.array([[0.,0.],[2.,2.],[2.,0.],[0.,2.]])
        self.assertTrue(self_crosses(line))
        self.assertFalse(self_crosses(line[:3]))
        path=np.array([[0.,.49],[.99,1.145]])
        self.assertIn([0,1],crossed_cells(path).tolist())
