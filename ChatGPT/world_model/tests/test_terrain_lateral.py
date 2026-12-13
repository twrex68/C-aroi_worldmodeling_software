"""Current-bank release must preserve solids and restart its geometric work."""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from world_model.terrain_history import NativeLandscape
from world_model.terrain_lateral import retreat


def bend():
    y, x = np.indices((45, 45), dtype=float)
    axis = 21.+5.*np.sin(y/9.)
    z = 100.+2.*y+95.*(1.-np.exp(-((x-axis)/3.2)**2))
    fixed = np.zeros(z.shape, bool)
    fixed[[0, -1], :] = fixed[:, [0, -1]] = True
    return NativeLandscape(z, .3, fixed=fixed, outlets=fixed)


class LateralTests(unittest.TestCase):
    def test_bank_release_enters_custody_without_channel_pile(self):
        model = bend()
        before, solid = model.surface_m.copy(), model.solid_volume_m3()
        count = retreat(model, 100000., lateral_k=.01, min_area_m2=5000.)
        self.assertGreater(count, 0)
        self.assertGreater(model.pending_solid_m3.sum(), 0.)
        self.assertGreater(model.ledger.bank_m3, 0.)
        self.assertAlmostEqual(model.solid_volume_m3(), solid, places=4)
        self.assertTrue(np.all(model.surface_m <= before))
        np.testing.assert_array_equal(model.surface_m[model.fixed], before[model.fixed])

    def test_undercut_work_and_continuation_survive_restart(self):
        model = bend()
        retreat(model, 10., lateral_k=1.e-5, min_area_m2=5000.)
        self.assertGreater(len(model.bank_credit), 0)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'bank.npz'
            model.save(path)
            resumed = NativeLandscape.load(path)
        self.assertEqual(resumed.bank_credit, model.bank_credit)
        retreat(model, 3000., lateral_k=.001, min_area_m2=5000.)
        retreat(resumed, 3000., lateral_k=.001, min_area_m2=5000.)
        np.testing.assert_array_equal(model.surface_m, resumed.surface_m)
        np.testing.assert_array_equal(model.pending_solid_m3, resumed.pending_solid_m3)


if __name__ == '__main__':
    unittest.main()
