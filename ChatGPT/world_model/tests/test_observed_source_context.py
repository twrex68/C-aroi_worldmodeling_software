"""Complete observed cores can have unavailable surrounding source cells.

Seven manufactured donors exercise real cell integration at 50 m, including
poisoned excluded heights. They do not qualify morphology or physical reuse.
"""
import unittest
import numpy as np
import l3_plains_stage_v128 as prior
import l3_plains_stage_v129 as current


def fixture(hole=None, poison=0.):
    y,x=np.indices((51,51));height=(.1*x*x+.2*y+np.sin(y/3.)).astype(float)
    eligible=np.ones(height.shape,bool)
    if hole is not None:eligible[hole]=False;height[hole]=poison
    labels=np.zeros(height.shape,np.int32);labels[23:28,23:28]=1
    donors=[dict(id=f'source-{i}',height_m=height.copy(),eligible=eligible.copy(),
        observed=eligible.copy(),labels=labels.copy(),step_m=25.,primary_label=1,
        contexts=[dict(label=1,bbox_yxyx=[0,51,0,51],branch_area_km2=25/1600)]) for i in range(7)]
    base=np.zeros((45,195));free=np.zeros(base.shape,bool)
    centres=np.array([[20,20+25*i] for i in range(7)])
    for cy,cx in centres:free[cy-1:cy+2,cx-1:cx+2]=True
    return base,free,donors,np.full(45,50.),50.,centres


def run(module,data):
    return module._prepare_observed_earth_neighbourhoods(*data,
        feature_key='excluded-context-regression',require_distinct_observed_units=True)


class ObservedSourceContextTests(unittest.TestCase):
    def test_excluded_context_regression_and_poison_invariance(self):
        data=fixture(np.s_[5:10,5:10],1e9)
        with self.assertRaisesRegex(ValueError,'Context outside author footprint'):run(prior,data)
        actual,report=run(current,data)
        other,other_report=run(current,fixture(np.s_[5:10,5:10],-1e9))
        self.assertEqual(report,other_report)
        for key in actual:np.testing.assert_array_equal(actual[key],other[key])
        self.assertEqual(report['unsupported_cells'],0)
        self.assertEqual(report['primary_cores'],7)
        self.assertEqual(np.count_nonzero(actual['context_owner']),63)
        self.assertTrue(np.isfinite(actual['east_difference_m']).all())
        self.assertTrue(np.isfinite(actual['south_difference_m']).all())

    def test_complete_context_preserves_prior_outputs_exactly(self):
        actual,report=run(current,fixture());expected,old_report=run(prior,fixture())
        self.assertEqual(report,old_report)
        for key in actual:np.testing.assert_array_equal(actual[key],expected[key])

    def test_missing_core_support_is_still_refused(self):
        with self.assertRaisesRegex(ValueError,'core observation support incomplete'):
            run(current,fixture(np.s_[24:26,24:26]))

    def test_excluded_cells_cannot_be_marked_observed(self):
        data=fixture(np.s_[5:10,5:10]);data[2][0]['observed'][:]=True
        with self.assertRaisesRegex(ValueError,'Registered observed source bank'):run(current,data)

    def test_incomplete_exact_gradient_stencil_is_still_refused(self):
        # The 5x5 centre erosion alone cannot certify a 50 m gradient stencil.
        # This hole misses the core erosion but reaches its outer sample cells.
        with self.assertRaisesRegex(ValueError,'exact sampler support'):
            run(current,fixture(np.s_[20:21,23:28]))


if __name__=='__main__':unittest.main()
