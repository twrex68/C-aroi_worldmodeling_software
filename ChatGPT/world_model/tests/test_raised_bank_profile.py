"""Analytical sections and continuity at physical rock contacts."""
import unittest
import numpy as np
from world_model.raised_bank_profile import layered_bank_height


class RaisedBankProfileTests(unittest.TestCase):
    def test_known_soft_and_hard_runs_and_cap(self):
        distance=np.array([0.,200.,400.,425.,450.,650.,1000.])
        height=layered_bank_height(distance,0.,200.,[(100.,150.)],.25,1.)
        np.testing.assert_allclose(height,[0.,50.,100.,125.,150.,200.,200.],atol=1e-12)

    def test_actual_bed_inside_layer_and_continuous_contacts(self):
        np.testing.assert_allclose(layered_bank_height([0.,10.,30.,70.],120.,200.,[(100.,150.)],.25,1.),
                                   [120.,130.,150.,160.],atol=1e-12)
        d=np.linspace(0.,1000.,10001)
        z=layered_bank_height(d,0.,250.,[(100.,150.)],.25,1.)
        self.assertTrue(np.all(np.diff(z)>=0.))
        self.assertLessEqual(np.diff(z).max(),.100000000001)
        np.testing.assert_array_equal(z,np.concatenate([
            layered_bank_height(part,0.,250.,[(100.,150.)],.25,1.) for part in np.array_split(d,19)]))

    def test_no_layers_and_invalid_layer_order(self):
        np.testing.assert_allclose(layered_bank_height([0.,10.,100.],20.,30.,[],.25,1.),[20.,22.5,30.])
        for layers in ([(150.,100.)],[(0.,100.),(50.,150.)]):
            with self.assertRaises(ValueError):layered_bank_height(10.,0.,200.,layers,.25,1.)
