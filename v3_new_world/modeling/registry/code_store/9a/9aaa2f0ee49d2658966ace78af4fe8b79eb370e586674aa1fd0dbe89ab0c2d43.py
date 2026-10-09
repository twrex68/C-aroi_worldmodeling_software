"""Recover a known whole-sheet placement, including longitude-wrap scoring."""
import io
from pathlib import Path
import sys
import unittest
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import c1_registration_review_v1 as geom
import refit_registration_v1 as refit


class RefitTests(unittest.TestCase):
    def test_recovers_planted_rotation(self):
        source=np.zeros((60,70),bool)
        source[10:44,12:39]=True;source[32:50,28:58]=True;source[13:23,39:48]=True
        source[15:21,15:20]=False
        rotated=geom.rotate_nearest(source,6.)
        y0,y1,x0,x1=geom.bbox(rotated);tile=rotated[y0:y1,x0:x1]
        target=refit.stamp(tile,(120,160),(33,62))
        baseline=geom.baseline_transform(source,target,False,0,reduction=1)
        candidate,trial,count=refit.search(source,source.shape,target,baseline,io.StringIO())
        result=candidate.apply(source)
        self.assertGreater(geom.iou(result,target,np.ones_like(target)),.98)
        self.assertLessEqual(abs(candidate.rotation_deg-6),1.)
        self.assertGreater(count,6000)

    def test_wrap_and_clipped_land_scoring(self):
        a=np.ones((3,4),bool);target=refit.stamp(a,(8,12),(2,10))
        self.assertEqual(refit.overlap_score(a,target,(2,10)),1.)
        clipped=refit.stamp(a,(8,12),(-1,10))
        self.assertAlmostEqual(refit.overlap_score(a,clipped,(-1,10)),2/3)


if __name__=="__main__":unittest.main()
