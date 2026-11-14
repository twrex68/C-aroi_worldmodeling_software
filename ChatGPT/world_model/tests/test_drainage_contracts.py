"""Analytic barriers and fixed controls that height custody alone misses."""
import unittest
import numpy as np
from world_model.contracts import ContractError
from world_model.drainage_contracts import cut_barrier_bound, fixed_outflow_check, repair_preflight


def plane():
    z = np.tile(np.arange(14, 0, -2, dtype=np.float32), (7, 1))
    fixed = np.zeros(z.shape, bool)
    fixed[[0, -1], :] = True
    fixed[:, [0, -1]] = True
    fixed[3, 3] = True
    ports = np.zeros(z.shape, bool)
    ports[:, -1] = True
    return z, fixed, ports


class DrainageContractTests(unittest.TestCase):
    def test_finite_cut_barrier_not_detected_by_receiving_floor(self):
        z, fixed, ports = plane()
        fixed[3, 3] = False
        z[3, 3] = 1
        floor = np.full(z.shape, -100., dtype=np.float32)
        # With unlimited incision the 1 m centre can reach a 0 m port.
        z[3, -1] = 0
        unlimited = cut_barrier_bound(z, fixed, ports, max_cut_m=100., floor_m=floor)
        limited = cut_barrier_bound(z, fixed, ports, max_cut_m=2., floor_m=floor)
        self.assertLessEqual(unlimited[3, 3], 1.)
        self.assertEqual(limited[3, 3], 4.)  # eastern 6 m neighbor cannot fall below 4 m
        self.assertGreater(limited[3, 3], z[3, 3])
        stages = dict(initial_m=z, carved_m=z, feasibility_floor_m=floor)
        result = repair_preflight(z, stages, fixed, ports, max_cut_m=2.)
        self.assertFalse(result['passed'])
        self.assertGreater(result['cut_infeasible_cells'], 0)

    def test_preserved_anchor_height_does_not_preserve_witnessed_outflow(self):
        base, fixed, ports = plane()
        changed = base.copy()
        changed[2:5, 2:5] = 12.
        changed[3, 3] = base[3, 3]
        result = fixed_outflow_check(base, changed, fixed, ports)
        self.assertEqual(result['lost_witnesses'], 1)
        self.assertFalse(result['passed'])
        # A new westward edge was not witnessed in the baseline.
        changed[3, 2] = 7.
        self.assertEqual(fixed_outflow_check(base, changed, fixed, ports)['lost_witnesses'], 1)
        changed[3, 4] = 7.
        self.assertTrue(fixed_outflow_check(base, changed, fixed, ports)['passed'])

    def test_valid_draining_plane_passes_without_promising_repair(self):
        z, fixed, ports = plane()
        stages = dict(initial_m=z, carved_m=z, feasibility_floor_m=z-10.)
        result = repair_preflight(z, stages, fixed, ports, max_cut_m=0.)
        self.assertTrue(result['passed'])
        self.assertEqual(result['cut_infeasible_cells'], 0)
        self.assertFalse(result['sufficient_for_drainage'])
        self.assertFalse(result['scientific_acceptance'])

    def test_invalid_bounds_masks_and_changed_controls_refused(self):
        z, fixed, ports = plane()
        for cap in (-1., float('nan')):
            with self.assertRaises(ContractError):
                cut_barrier_bound(z, fixed, ports, max_cut_m=cap, floor_m=z-1.)
        for floor in (z+1., np.full(z.shape, np.nan)):
            with self.assertRaises(ContractError):
                cut_barrier_bound(z, fixed, ports, max_cut_m=1., floor_m=floor)
        with self.assertRaises(ContractError):
            cut_barrier_bound(z, fixed.astype(int), ports, max_cut_m=1., floor_m=z-1.)
        changed=z.copy(); changed[3, 3] += 1
        with self.assertRaisesRegex(ContractError, 'Fixed heights'):
            fixed_outflow_check(z, changed, fixed, ports)
