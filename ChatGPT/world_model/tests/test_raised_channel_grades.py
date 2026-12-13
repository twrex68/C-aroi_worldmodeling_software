"""Known barrier cuts, outlet floors and independent catchments."""
import unittest
import numpy as np
from world_model.raised_channel_grades import carve_channel_grades


class RaisedChannelGradeTests(unittest.TestCase):
    def test_interior_barrier_is_cut_without_raising_upstream_valley(self):
        for count in (5,9):
            parent=np.arange(count)-1;proposed=np.linspace(0.,40.,count);proposed[1]=1000.
            stage,lower=carve_channel_grades(parent,proposed,np.ones(count))
            self.assertEqual(stage[0],0.)
            self.assertEqual(stage[1],proposed[2]-1.)
            np.testing.assert_array_equal(stage[2:],proposed[2:])
            self.assertTrue(np.all(stage[1:]-stage[:-1]>=1.))
            self.assertTrue(np.all(stage<=np.maximum(proposed,lower)))

    def test_required_outlet_lifts_keep_independent_destinations(self):
        parent=np.array([-1,0,1,-1,3,4]);proposed=np.array([10.,0.,1.,100.,50.,60.])
        stage,lower=carve_channel_grades(parent,proposed,np.ones(6))
        np.testing.assert_array_equal(stage,[10.,11.,12.,100.,101.,102.])
        np.testing.assert_array_equal(stage,lower)

    def test_cycles_and_missing_outlets_rejected(self):
        for parent in (np.array([1,0]),np.array([-1,2,1])):
            with self.assertRaises(ValueError):carve_channel_grades(parent,np.zeros(len(parent)),np.ones(len(parent)))
