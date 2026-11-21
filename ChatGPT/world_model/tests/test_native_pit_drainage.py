"""Native precision, fixed donors, and immutable outlet choices for the D09 pilot."""
import unittest

import numpy as np

from world_model.network_first import interior_minima
from world_model.pit_drainage import repair


class NativePitDrainageTests(unittest.TestCase):
    def apply(self, parent, shaped, fixed, ports):
        base = parent.astype(np.float32)
        distance = np.full(base.size, 0.05)
        zeros = np.zeros_like(distance)
        upper = np.where(fixed, base, base+4.)
        lower = np.where(fixed, base, base-2.)
        return repair(parent, base, shaped, fixed, ports, upper, lower,
                      (distance, zeros, zeros, distance), interior_minima)

    def test_path_from_fixed_donor_preserves_sub_float32_drop(self):
        y, x = np.indices((5, 7))
        parent = 500. + 2.*abs(y-2) - 1.e-6*x
        fixed = np.zeros(parent.shape, bool)
        ports = fixed.copy()
        ports[:, -1] = True
        fixed |= ports
        fixed[2, 1] = True
        shaped = parent.astype(np.float32)
        shaped[2, 2:5] += 1.
        saved = shaped.copy()
        result, lower, upper, report = self.apply(parent, shaped, fixed, ports)
        np.testing.assert_array_equal(saved.view(np.uint32), shaped.view(np.uint32))
        self.assertEqual(result[fixed].tobytes(), parent[fixed].tobytes())
        self.assertTrue(np.all(np.diff(result[2, 1:6]) < 0))
        self.assertEqual(result[2, 1:6].tobytes(), parent[2, 1:6].tobytes())
        self.assertEqual(report["distinct_lowered_cells"], 3)
        self.assertTrue(np.all((result >= lower) & (result <= upper)))
        self.assertFalse(interior_minima(result, ports).any())

    def test_fixed_perimeter_donor_keeps_original_inward_choice(self):
        parent = np.array([[12., 10., 9.], [11., 7., 8.], [10., 6., 5.]])
        ports = np.zeros(parent.shape, bool)
        ports[-1, -1] = True
        fixed = ports.copy()
        fixed[0, 1] = True
        shaped = parent.astype(np.float32)
        shaped[1, 1] += 3.
        result, _, _, report = self.apply(parent, shaped, fixed, ports)
        self.assertEqual(result[1, 1], 7.)
        self.assertEqual(report["inward_receiver_cells_restored"], 1)
        self.assertEqual(result[fixed].tobytes(), parent[fixed].tobytes())

    def test_unbound_native_minimum_refuses_without_partial_edits(self):
        parent = np.zeros((3, 4))
        ports = np.zeros(parent.shape, bool)
        ports[0, 0] = True
        shaped = parent.astype(np.float32)
        with self.assertRaisesRegex(ValueError, "No native descending"):
            self.apply(parent, shaped, ports.copy(), ports)
        self.assertFalse(shaped.any())
