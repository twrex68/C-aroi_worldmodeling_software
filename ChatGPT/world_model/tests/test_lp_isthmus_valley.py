import unittest

import numpy as np

from world_model.contracts import ContractError
from scipy import ndimage
from world_model.lp_isthmus_valley import extend_source, fin_rise


class IsthmusValleyTests(unittest.TestCase):
    def test_regional_fins_preserve_raised_bottoms_and_signed_cycle_mean_and_peak(self):
        phase = np.linspace(0., 2*np.pi, 720, endpoint=False)
        heights = fin_rise(phase, 180., 350.)
        self.assertAlmostEqual(heights.mean(), 180.)
        self.assertEqual(heights.max(), 350.)
        self.assertEqual(heights.min(), 78.)
        self.assertLess(np.count_nonzero(heights >= 320.), len(heights)//4)
        with self.assertRaises(ContractError):
            fin_rise(phase, 70., 350.)

    def test_headwater_extension_preserves_existing_surface_and_uses_only_its_source_connection(self):
        size = (9, 11)
        nan = np.full(size, np.nan)
        surface = nan.copy()
        surface[4,1:5] = [10., 20., 30., 40.]
        targets = np.zeros(size, bool)
        targets[4,7:10] = True
        allowed = np.zeros(size, bool)
        allowed[4,1:10] = True
        # A parallel but unrelated valley must keep its original missing heights.
        allowed[6,3:9] = True
        fields = dict(surface_m=surface.copy(), background_m=surface.copy(), plain_datum_m=surface.copy(),
                      distance_to_channel_m=np.where(np.isfinite(surface),0.,np.nan),
                      rough_outside_valley=np.zeros(size,bool), membership=np.ones(size))
        distance = lambda left,right: np.linalg.norm(left-right,axis=1)*1000.
        extend_source(fields,targets,allowed,np.ones(size)*50.,1.,np.array([0,0]),distance)
        np.testing.assert_array_equal(fields['surface_m'][4,1:5],surface[4,1:5])
        self.assertTrue((np.diff(fields['surface_m'][4,1:10])>0.).all())
        self.assertTrue(np.isnan(fields['surface_m'][6]).all())
        np.testing.assert_array_equal(fields['surface_m'][4,5:10],fields['background_m'][4,5:10])

    def test_new_sparse_diagonal_spur_contains_the_supporting_faces(self):
        surface = np.full((6,6), np.nan)
        surface[1,1] = 10.
        known = np.isfinite(surface)
        target = np.zeros_like(known)
        target[4,4] = True
        fields = dict(surface_m=surface.copy(),background_m=surface.copy(),plain_datum_m=surface.copy(),
                      distance_to_channel_m=np.where(known,0.,np.nan),rough_outside_valley=np.zeros_like(known),
                      membership=np.ones_like(surface))
        extend_source(fields,target,np.ones_like(known),np.full_like(surface,30.),1.,np.array([0,0]),
                      lambda a,b: np.linalg.norm(a-b,axis=1)*1000.)
        components,count = ndimage.label(np.isfinite(fields['surface_m']))
        self.assertEqual(count,1)
        self.assertEqual(components[1,1],components[4,4])
