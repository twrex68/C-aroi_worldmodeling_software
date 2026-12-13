"""Regression cases for actual terrain evolution, not a naturalness assertion."""
import unittest
import numpy as np
from world_model.evidence.tf111.growth import erosion_step,topology
from world_model.district_descriptors import _d8_receivers


class NativeTerrainGrowthTests(unittest.TestCase):
    def test_valid_simultaneous_channel_deepening_is_not_vetoed_by_old_bed(self):
        old=np.array([[1000.,900.,500.,0.]])
        proposed=np.array([[20.,10.,5.,0.]])
        fixed=np.array([[False,False,False,True]])
        actual,delay=erosion_step(old,proposed,fixed)
        np.testing.assert_array_equal(actual,proposed)
        self.assertEqual(delay,0.)

    def test_roundoff_sink_is_guarded_against_updated_diagonal_receiver(self):
        old=np.array([[100.,110.],[105.,90.]])
        proposed=np.array([[80.,85.],[83.,80.]])
        fixed=np.array([[False,False],[False,True]])
        proposed[fixed]=old[fixed]
        actual,delay=erosion_step(old,proposed,fixed)
        rec,_=_d8_receivers(actual,np.ones(old.shape,bool),50.)
        self.assertEqual(np.flatnonzero(rec<0).tolist(),[3])
        self.assertTrue(np.all(actual<=old))
        np.testing.assert_array_equal(actual[fixed],old[fixed])
        self.assertGreater(delay,0.)

    def test_declared_receiving_interface_is_the_only_raw_destination(self):
        y,x=np.indices((15,19));z=100.-x+.1*y
        z[6:9,7:10]-=8.
        roots=np.zeros(z.shape,bool);roots[:,-1]=True
        actual,report=topology(z,roots)
        rec,_=_d8_receivers(actual,np.ones(z.shape,bool),50.)
        self.assertTrue(np.all(roots.ravel()[rec<0]))
        np.testing.assert_array_equal(actual[roots],z[roots])
        self.assertGreater(report['max_cut_m'],0.)

    def test_subordinate_reach_is_an_open_floor_in_actual_saved_terrain(self):
        from world_model.evidence.tf111.continuous import build
        result=build('sharp_alpine',800.)
        # Independent va112/twig_r1 found a240.849m false lift here. The
        # repaired planned bowl datum is verified in va112/twig_r2.
        axis=result['axis_m'];r=int(np.flatnonzero(axis==-450.)[0]);c=int(np.flatnonzero(axis==500.)[0])
        self.assertTrue(result['valley'][r,c]);self.assertTrue(result['fixed'][r,c])
        self.assertAlmostEqual(result['height_m'][r,c],345.3811628,places=6)
        self.assertEqual(result['final_grading']['maximum_floor_change_m'],0.)
