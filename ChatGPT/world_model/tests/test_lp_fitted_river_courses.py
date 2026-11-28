import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from world_model.contracts import ContractError
from world_model.lp_fitted_river_courses import clip_course,window
from world_model.lp_river_meanders import fit_inside_tight_turns,self_crosses


class FittedRiverCoursesTests(unittest.TestCase):
    def test_adjacent_windows_share_fractional_station_at_face(self):
        line=np.array([[2.25,-1.],[3.25,4.]])
        measure=np.array([180.,230.])
        west=next(clip_course(line,measure,[0,0,5,2]))
        east=next(clip_course(line,measure,[0,2,5,4]))
        np.testing.assert_array_equal(west[0][-1],east[0][0])
        self.assertEqual(west[1][-1],east[1][0])
        np.testing.assert_equal(west[0][-1],[2.75,1.5])
        self.assertEqual(east[1][0],205.)

    def test_parallel_course_belongs_to_one_window(self):
        line=np.array([[1.5,1.],[1.5,3.]])
        m=np.array([100.,250.])
        self.assertFalse(list(clip_course(line,m,[0,0,2,4])))
        x,s=next(clip_course(line,m,[2,0,3,4]))
        np.testing.assert_array_equal(x,line)
        np.testing.assert_array_equal(s,m)

    def test_unavailable_signed_release_rejects_fine_request(self):
        with TemporaryDirectory() as folder:
            with self.assertRaises(ContractError):
                window([0,0,1,1], Path(folder))

    def test_tight_turn_repair_keeps_remote_bends_exact(self):
        guide=np.column_stack((np.arange(80.),np.zeros(80)))
        proposed=guide.copy()
        proposed[39:42]=[[40.,1.],[40.,-1.],[39.,0.]]
        proposed[15:18,1]=[1.,2.,1.]
        self.assertTrue(self_crosses(proposed))
        fixed=fit_inside_tight_turns(guide,proposed,150.)
        self.assertFalse(self_crosses(fixed))
        np.testing.assert_array_equal(fixed[:20],proposed[:20])
        np.testing.assert_array_equal(fixed[-20:],proposed[-20:])


if __name__=='__main__':
    unittest.main()
