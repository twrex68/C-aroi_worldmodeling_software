import unittest

import numpy as np

from world_model.contracts import ContractError
from world_model.trunk_tiles import plan_trunk_tiles, read_trunk_tile


class TrunkTilesTests(unittest.TestCase):
    def test_middle_tributary_reaches_its_own_trunk_station(self):
        # Tributary cell (0,3) first reaches (1,2), not its nearest station.
        z = np.array([[np.nan,7.,6.,8.,np.nan],[4.,3.,2.,1.,0.]])
        trunk = np.column_stack((np.ones(5,int), np.arange(5)))
        r = np.array([[0,6,7,7,4],[6,7,8,9,9]])
        distance = np.array([0.,600.,1200.,1800.,2200.])
        owner, station, tiles = plan_trunk_tiles(z,r,trunk,distance,1.,1)
        np.testing.assert_array_equal(station[0],[-1,1,2,2,-1])
        np.testing.assert_array_equal(owner[1],[2,1,1,0,0])
        self.assertEqual([t['exit_height_m'] for t in tiles],[0.,1.,3.])
        self.assertEqual(sum(t['projected_50m_trunk_intervals'] for t in tiles),44)
        counts = np.zeros_like(r)
        for tile in reversed(tiles):
            a,b,c,d=tile['local_read_bbox']
            core,read,local=read_trunk_tile(owner,z,tile)
            counts[a:c,b:d] += core
            np.testing.assert_array_equal(local[read],z[a:c,b:d][read])
        np.testing.assert_array_equal(counts,np.isfinite(z))
        r[0,2]=2
        with self.assertRaises(ContractError):
            plan_trunk_tiles(z,r,trunk,distance,1.,1)
