"""D02 drainage on a fixed donor beside an uplifted slope."""
import unittest
import numpy as np
from world_model.collision_front import carve_front
from world_model.collision_front_v2 import carve_front_on_parent


class RoutedFrontTests(unittest.TestCase):
    def setUp(self):
        self.base = np.broadcast_to(500.-np.arange(5)*1.e-6,(3,5)).copy()
        self.toe = np.broadcast_to(np.linspace(8000.,0.,5),(3,5))
        self.valley = np.full((3,5),8000.)
        self.keep = np.zeros((3,5),bool)
        self.keep[1,0] = True
        self.keep[:,-1] = True
        self.rec = np.arange(15,dtype=np.int32).reshape(3,5)+1
        self.rec[:,-1] = -1
        self.args = dict(width_m=8000.,wavelength_m=8000.,relief_m=110.)

    def build(self, **kwargs):
        return carve_front_on_parent(self.base,self.toe,self.valley,self.keep,**self.args,**kwargs)

    def test_preserve_strict_route_from_fixed_donor_below_float32_precision(self):
        old = self.build(enabled=True)
        self.assertGreaterEqual(old[:,0:2].min(),old[1,0])
        new = self.build(enabled=True,reference_receiver=self.rec)
        self.assertTrue(np.all(new[:,:-1] > new[:,1:]))
        self.assertEqual(new[1].tobytes(),self.base[1].tobytes())
        self.assertGreater(new[0,0],self.base[0,0]+100.)
        self.assertEqual(new[self.keep].tobytes(),self.base[self.keep].tobytes())

    def test_null_and_original_transport_are_exact(self):
        self.assertEqual(self.build(reference_receiver=self.rec).tobytes(),self.base.tobytes())
        b32 = self.base.astype(np.float32)
        old = carve_front(b32,self.toe,self.valley,self.keep,enabled=True,**self.args)
        expected = self.base + (old.astype(np.float64)-b32)
        self.assertEqual(self.build(enabled=True).tobytes(),expected.tobytes())

    def test_nonlocal_uphill_or_unregistered_endpoint_is_refused(self):
        for dest in (4,0,-1,25):
            invalid = self.rec.copy()
            invalid.flat[1] = dest
            with self.subTest(dest=dest), self.assertRaises(ValueError):
                self.build(enabled=True,reference_receiver=invalid)
