import unittest

import numpy as np

from world_model.contracts import ContractError
from world_model.lp_drawn_channel_stages import SOURCE_RING, regional_lake_head_m, stage_network, water_levels_from_ring


class DrawnChannelWaterTests(unittest.TestCase):
    def test_regional_head_reproduces_the_current_shore_plain_datum(self):
        self.assertAlmostEqual(regional_lake_head_m()+35.,293.0877533341884,places=8)

    @staticmethod
    def line(n):
        water=np.zeros((5,n+2),bool)
        water[2,1:-1]=True
        lake=np.zeros_like(water);lake[2,0]=True
        sea=np.zeros_like(water);sea[2,-1]=True
        return water,lake,sea

    def test_does_not_grade_across_dry_land_and_keeps_physical_chainage(self):
        for n in (5,11):
            water,lake,sea=self.line(n)
            def distance(a,b):
                return 50.*np.linalg.norm(a-b,axis=1)
            result=stage_network(water,lake,sea,(30,20),distance,np.array([[0,1],[.5,.3],[1,0]]))
            self.assertEqual(len(result['native_yx']),n)
            self.assertEqual(result['centre_chainage_m'][-1],50*(n+1))
            self.assertAlmostEqual(result['stage_fraction'][n//2],.3)
            np.testing.assert_array_equal(result['terminal_ocean_yx'],np.tile([32,21+n],(n,1)))
            water[2,2]=False
            with self.assertRaises(ContractError):
                stage_network(water,lake,sea,(30,20),distance,[[0,1],[1,0]])

    def test_mean_ring_in_metres_and_missing_sample(self):
        with np.load(SOURCE_RING,allow_pickle=False) as ring:
            yx=ring['native_yx'][::-1]
        heights=np.full(len(yx),95.)
        np.testing.assert_allclose(water_levels_from_ring([0,.5,1],yx,heights),[0,30,60],rtol=1.e-14)
        with self.assertRaises(ContractError):
            water_levels_from_ring([.5],yx[:-1],heights[:-1])
        heights[2]=np.nan
        with self.assertRaises(ContractError):
            water_levels_from_ring([.5],yx,heights)
