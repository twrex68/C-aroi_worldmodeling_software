"""Manufactured native-landscape material, topology and restart witnesses."""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from world_model.terrain_history import NativeLandscape


def hills(size=17):
    y, x = np.indices((size, size), dtype=float)
    z = 100.+3.*y+2.*x+12.*np.exp(-((x-.55*size)**2+(y-.45*size)**2)/16.)
    fixed = np.zeros(z.shape, bool)
    fixed[0] = fixed[-1] = True
    fixed[:, 0] = fixed[:, -1] = True
    return z, fixed


class NativeHistoryTests(unittest.TestCase):
    def test_material_moves_with_uplift(self):
        z, fixed = hills()
        model = NativeLandscape(z, spacing_m=50., fixed=fixed, outlets=fixed,
            datum_m=20., displacement_m=z-120., cap_contact_m=90., cap_strength=6.)
        coordinate, resistance = model.material_coordinate_m.copy(), model.resistance().copy()
        model.evolve(2000., uplift_m_per_year=.003, erodibility=0.)
        np.testing.assert_allclose(model.material_coordinate_m, coordinate, atol=2.e-14)
        np.testing.assert_allclose(model.resistance(), resistance, rtol=0., atol=1.e-13)
        np.testing.assert_array_equal(model.surface_m[fixed], z[fixed])
        self.assertGreater(model.ledger.uplift_m3, 0.)

    def test_current_surface_changes_receivers(self):
        z, fixed = hills()
        model = NativeLandscape(z, fixed=fixed, outlets=fixed)
        before = model.route()[0].copy()
        model.bedrock_m[8, 7:10] -= 40.
        # The alteration here is an explicit manufactured material removal,
        # not an engine operation. Establish its corresponding initial stock.
        model.initial_solid_m3 = model.solid_volume_m3()
        after = model.route()[0]
        self.assertTrue(np.any(before != after))
        self.assertGreater(model.ledger.receiver_changes, 0)

    def test_source_free_bowl_does_not_fill(self):
        y, x = np.indices((17, 17), dtype=float)
        bowl = .1*((x-8)**2+(y-8)**2)
        model = NativeLandscape(bowl, 0.)
        model.evolve(10000., erodibility=0., diffusivity=0., weathering_m_per_year=0.)
        np.testing.assert_array_equal(model.bedrock_m, bowl)
        np.testing.assert_array_equal(model.cover_m, 0.)
        self.assertEqual(model.ledger.export_m3, 0.)

    def test_source_stock_balance_at_two_extents(self):
        for size in (17, 29):
            z, fixed = hills(size)
            model = NativeLandscape(z, .8, fixed=fixed, outlets=fixed,
                strength=1., cap_contact_m=120., cap_strength=4.)
            for _ in range(3):
                residual = model.evolve(500., uplift_m_per_year=.0002,
                    erodibility=4.e-5, weathering_m_per_year=.0001,
                    diffusivity=.1, settling_velocity_m_per_year=.2)
                self.assertLess(abs(residual), 1.e-3)
                self.assertGreaterEqual(model.cover_m.min(), 0.)
            self.assertGreater(model.ledger.incised_m3, 0.)
            self.assertGreater(model.ledger.export_m3, 0.)
            np.testing.assert_array_equal(model.surface_m[fixed], (z+.8)[fixed])

    def test_failed_material_is_not_discarded(self):
        z, fixed = hills()
        z[7:10, 7:10] += 180.
        model = NativeLandscape(z, .1, fixed=fixed, outlets=fixed)
        residual = model.evolve(1000., erodibility=0., critical_slope=.8,
                               failure_rate_per_year=.0005)
        self.assertGreater(model.ledger.failed_m3, 0.)
        self.assertLess(abs(residual), 1.e-3)
        self.assertGreaterEqual(model.cover_m.min(), 0.)

    def test_restart_preserves_inherited_state(self):
        z, fixed = hills()
        model = NativeLandscape(z, .7, fixed=fixed, outlets=fixed,
            datum_m=5., displacement_m=10., cap_contact_m=100., cap_strength=3.)
        options = dict(erodibility=4.e-5, weathering_m_per_year=.0001,
            diffusivity=.1, uplift_m_per_year=.0003, settling_velocity_m_per_year=.1)
        model.evolve(500., **options)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'restart.npz'
            model.save(path)
            resumed = NativeLandscape.load(path)
        for item in ('bedrock_m', 'cover_m', 'displacement_m', 'datum_m',
                     'strength', 'pending_solid_m3', 'last_receivers',
                     'water_storage_m3', 'water_stage_m', 'hydraulic_receiver'):
            np.testing.assert_array_equal(getattr(resumed, item), getattr(model, item))
        model.evolve(500., **options)
        resumed.evolve(500., **options)
        np.testing.assert_array_equal(model.bedrock_m, resumed.bedrock_m)
        np.testing.assert_array_equal(model.cover_m, resumed.cover_m)
        self.assertEqual(model.ledger, resumed.ledger)
        self.assertEqual(model.water_ledger, resumed.water_ledger)

    def test_soft_cover_cannot_bypass_hard_cap(self):
        bed = np.zeros((3, 3))
        bed[1, 1] = 100.
        fixed = np.ones(bed.shape, bool)
        fixed[1, 1] = False
        model = NativeLandscape(bed, .5, spacing_m=1., fixed=fixed, outlets=fixed,
                                cap_contact_m=28., cap_strength=1000.)
        model.evolve(10., erodibility=1., threshold_cells=0.,
                     settling_velocity_m_per_year=0.)
        # The half-metre of soft cover can go quickly. The remaining time
        # must use the hard cap, not the starting cover's soft coefficient.
        self.assertLess(model.cover_m[1, 1], 1.e-9)
        self.assertGreater(model.bedrock_m[1, 1], 95.)
        self.assertGreater(model.bedrock_m[1, 1], model.cap_contact_m[1, 1])

    def test_terminal_supply_never_becomes_an_unbounded_point_pile(self):
        y, x = np.indices((9, 9), dtype=float)
        bed = (x-4.)**2+(y-4.)**2
        fixed = np.zeros(bed.shape, bool)
        fixed[0] = fixed[-1] = True
        fixed[:, 0] = fixed[:, -1] = True
        model = NativeLandscape(bed, 0., spacing_m=1., fixed=fixed, outlets=fixed)
        # A finite pre-existing sediment supply, vastly larger than this
        # basin's accommodation, is explicitly included in the initial stock.
        model.pending_solid_m3[4, 4] = 1.e8
        model.initial_solid_m3 = model.solid_volume_m3()
        residual = model.evolve(1., erodibility=0., runoff_m_per_year=1000.)
        self.assertLess(model.cover_m.max(), 32.)
        self.assertGreater(model.pending_solid_m3.sum(), 1.e7)
        self.assertLess(abs(residual), 1.e-4)
        self.assertLess(abs(model.water_storage_m3.sum()-model.water_ledger.supplied_m3
                            +model.water_ledger.export_m3), 1.e-6)

    def test_bank_work_restarts_without_creating_material(self):
        z, fixed = hills()
        model = NativeLandscape(z, .3, fixed=fixed, outlets=fixed)
        model.bank_credit = {(11, 12): 51.25, (44, 51): 18.}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'banks.npz'
            model.save(path)
            resumed = NativeLandscape.load(path)
        self.assertEqual(resumed.bank_credit, model.bank_credit)
        self.assertEqual(resumed.ledger.bank_m3, 0.)
        self.assertEqual(resumed.solid_volume_m3(), model.solid_volume_m3())

    def test_fixed_summit_still_delivers_runoff(self):
        z, boundary = hills()
        fixed = boundary.copy()
        fixed[9, 9] = True
        model = NativeLandscape(z, fixed=fixed, outlets=boundary)
        graph = model.route()
        self.assertTrue(np.any(graph[0][9*z.shape[1]+9] >= 0))
        self.assertAlmostEqual(float(model.discharge_m3_per_year[boundary].sum()),
                               z.size*model.spacing_m**2, places=6)

    def test_invalid_material_or_metrics_are_rejected(self):
        z, fixed = hills()
        for kwargs in ({'spacing_m': 0.}, {'cover_m': -1.},
                       {'strength': 0.}, {'cap_strength': .5}):
            with self.assertRaises(ValueError):
                NativeLandscape(z, **kwargs)
        with self.assertRaises(ValueError):
            NativeLandscape(z, outlets=fixed)

    def test_zero_settling_retains_suspended_material(self):
        y, x = np.indices((17, 17), dtype=float)
        bowl = .1*((x-8)**2+(y-8)**2)
        boundary = np.zeros(bowl.shape, bool)
        boundary[[0, -1], :] = boundary[:, [0, -1]] = True
        model = NativeLandscape(bowl, fixed=boundary, outlets=boundary)
        model.pending_solid_m3[8, 8] = 100000.
        model.initial_solid_m3 = model.solid_volume_m3()
        model.evolve(100., erodibility=0., settling_velocity_m_per_year=0.)
        np.testing.assert_array_equal(model.surface_m, bowl)
        self.assertAlmostEqual(model.pending_solid_m3.sum(), 100000.)


if __name__ == '__main__':
    unittest.main()
