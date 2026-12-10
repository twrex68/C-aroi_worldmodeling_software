import unittest
import numpy as np
from bedding import rounded_phase

def old(x):
    k=np.floor(x)
    q=x-k
    return k+np.where(q<.68,.18*q,.18*.68+(q-.68)*(1-.18*.68)/.32)

class BeddingTest(unittest.TestCase):
    def test_independent_convolution(self):
        x=np.linspace(0,.999,300)
        u=np.linspace(-.14,.14,2001)
        weights=1-abs(u)/.14
        expected=np.average(old(x[:,None]+u),axis=1,weights=weights)
        np.testing.assert_allclose(rounded_phase(x),expected,rtol=0,atol=1e-7)
    def test_detail_outside_contacts(self):
        x=np.array([.16,.21,.3,.51,.83,.85])
        np.testing.assert_allclose(rounded_phase(x),old(x),rtol=0,atol=3e-16)
    def test_no_inversions_and_smooth_periodic_join(self):
        x=np.arange(0,1,1e-4)
        y=rounded_phase(x)
        slopes=np.diff(np.r_[y,y[0]+1])/1e-4
        self.assertGreater(slopes.min(),.17999)
        self.assertLess(np.max(abs(slopes-np.roll(slopes,1))),.003)
        self.assertAlmostEqual(float(np.mean(y-old(x))),0,places=10)
    def test_invalid_window(self):
        with self.assertRaises(ValueError): rounded_phase(.5,.2)

if __name__=='__main__': unittest.main()
