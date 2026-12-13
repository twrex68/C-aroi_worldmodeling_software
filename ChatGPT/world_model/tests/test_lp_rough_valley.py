import unittest

import numpy as np

from world_model.contracts import ContractError
from world_model.lp_rough_valley import construct


class RoughValleyTests(unittest.TestCase):
    def test_banks_remain_at_the_background_surface_outside_the_cut(self):
        land=np.ones((51,76),bool)
        land[:,73:]=False
        land[10:14,30:54]=False
        route=np.column_stack((np.full(66,25),np.arange(8,74)))
        levels=np.linspace(85.,35.,len(route))
        support=np.ones(land.shape)
        def run(a,b):
            return 1000.*np.hypot(*(a-b).T)
        fields, raw=construct(land,route,levels,np.array([0,0]),[1.,1.],run,
                              160.*support,288.*support,support,8.)
        z,before=fields['surface_m'],fields['background_m']
        np.testing.assert_array_equal(raw[[0,-1]],route[[0,-1]])
        np.testing.assert_array_equal(z[fields['rough_outside_valley']],before[fields['rough_outside_valley']])
        roi=tuple(raw.T)
        self.assertTrue((np.diff(z[roi])<0).all())
        self.assertEqual(z[roi][-1],35.)
        self.assertTrue(np.isnan(z[10:14,30:54]).all())
        self.assertGreater(np.nanmax(before-z),50.)
        land[25,30]=False
        with self.assertRaisesRegex(ContractError,'Lost dry corridor'):
            construct(land,route,levels,np.array([0,0]),[1.,1.],run,
                      160.*support,288.*support,support,8.)
