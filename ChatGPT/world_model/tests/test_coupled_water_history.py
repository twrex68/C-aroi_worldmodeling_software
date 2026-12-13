"""Finite interval discharge, wet receiver heads and hydraulic freshness."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from world_model.terrain_history import NativeLandscape, _incise, _route


def lake_channel(*, mutable_sill=False):
    z = np.full((7, 9), 20.)
    z[3, :5] = [0., 1., 2., 6., 5.]
    fixed = np.ones(z.shape, bool)
    fixed[3, 2] = False
    if mutable_sill:
        fixed[3, 3] = False
    out = np.zeros(z.shape, bool)
    out[3, 0] = True
    runoff = np.zeros(z.shape)
    runoff[3, 4] = 2.
    return z, fixed, out, runoff


class CoupledWaterHistoryTests(unittest.TestCase):
    def test_lake_spill_drives_downstream_incision_without_adding_water_twice(self):
        z, fixed, out, runoff = lake_channel()
        k = np.zeros(z.shape)
        k[3, 2] = .1
        model = NativeLandscape(z, fixed=fixed, outlets=out, spacing_m=1., flow_partition='mfd')
        model.evolve(1., runoff_m_per_year=runoff, erodibility=k,
                     threshold_cells=0., settling_velocity_m_per_year=0.)
        self.assertAlmostEqual(model.discharge_m3_per_year[3, 2], 1.)
        self.assertLess(model.surface_m[3, 2], z[3, 2])
        self.assertGreaterEqual(model.surface_m[3, 2], z[3, 1])
        self.assertEqual(model.water_ledger.supplied_m3, 2.)
        self.assertAlmostEqual(model.water_ledger.export_m3, 1.)
        self.assertAlmostEqual(model.water_storage_m3.sum(), 1.)
        np.testing.assert_array_equal(model.surface_m[fixed], z[fixed])
        model.check()

    def test_incision_uses_receiving_water_head_not_submerged_bed(self):
        z = np.full((3, 3), 20.)
        z[1, 0], z[1, 1] = 0., 10.
        fixed = np.ones(z.shape, bool)
        fixed[1, 1] = False
        out = np.zeros(z.shape, bool)
        out[1, 0] = True
        stage = np.full(z.shape, np.nan)
        stage[1, 0] = 8.
        zeros, ones = np.zeros(z.shape), np.ones(z.shape)
        graph = _route(z, out, 1., ones)
        args = (z, z, zeros, zeros, zeros, ones, np.full(z.shape, np.inf),
                0., 0., 1., .7, fixed, np.isfinite(stage), *graph,
                ones*1.e6, 1000., 0.)
        old = _incise(*args)
        new = _incise(*args, stage)
        self.assertLess(old[1, 1], .01)
        self.assertGreaterEqual(new[1, 1], 8.)
        self.assertLess(new[1, 1], 8.01)
        np.testing.assert_array_equal(new[fixed], z[fixed])

    def test_external_sill_lowering_requires_refresh_and_exports_only_old_water(self):
        z, fixed, out, runoff = lake_channel(mutable_sill=True)
        model = NativeLandscape(z, fixed=fixed, outlets=out, spacing_m=1., flow_partition='mfd')
        model.evolve(1., runoff_m_per_year=runoff, erodibility=0., settling_velocity_m_per_year=0.)
        last_discharge = model.discharge_m3_per_year.copy()
        # Explicit manufactured removal with its rock-volume export recorded.
        model.bedrock_m[3, 3] -= 2.
        model.ledger.export_m3 += 2.
        with self.assertRaisesRegex(ValueError, 'Stale water geometry'):
            model.check()
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, 'Stale water geometry'):
                model.save(Path(directory)/'invalid.npz')
        model.refresh_water()
        self.assertEqual(model.water_ledger.supplied_m3, 2.)
        self.assertAlmostEqual(model.water_ledger.export_m3, 2.)
        self.assertAlmostEqual(model.water_storage_m3.sum(), 0.)
        np.testing.assert_array_equal(model.discharge_m3_per_year, last_discharge)
        with self.assertRaisesRegex(ValueError, 'active finite-water interval'):
            model.route(runoff)

    def test_restart_preserves_mode_and_next_coupled_step(self):
        z, fixed, out, runoff = lake_channel()
        model = NativeLandscape(z, fixed=fixed, outlets=out, spacing_m=1., flow_partition='mfd')
        options = dict(runoff_m_per_year=runoff, erodibility=.001,
                       settling_velocity_m_per_year=0., threshold_cells=0.)
        model.evolve(1., **options)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'coupled.npz'
            model.save(path)
            resumed = NativeLandscape.load(path)
        self.assertEqual(resumed.flow_partition, 'mfd')
        self.assertEqual(model.water_ledger, resumed.water_ledger)
        model.evolve(1., **options)
        resumed.evolve(1., **options)
        for key in ('surface_m', 'water_storage_m3', 'water_stage_m', 'discharge_m3_per_year'):
            np.testing.assert_array_equal(getattr(model, key), getattr(resumed, key))
        self.assertEqual(model.ledger, resumed.ledger)
        self.assertEqual(model.water_ledger, resumed.water_ledger)

    def test_unsupported_legacy_failure_rejected_before_mutating_state(self):
        z, fixed, out, runoff = lake_channel()
        model = NativeLandscape(z, fixed=fixed, outlets=out, spacing_m=1., flow_partition='mfd')
        with self.assertRaisesRegex(ValueError, 'Legacy neighbor-collapse'):
            model.evolve(1., critical_slope=1., failure_rate_per_year=1.)
        np.testing.assert_array_equal(model.surface_m, z)
        self.assertEqual(model.time_years, 0.)
        self.assertEqual(model.water_ledger.supplied_m3, 0.)


def compare_original_history(work):
    raw = subprocess.run(['git', 'show', 'c6fcbf254:ChatGPT/world_model/terrain_history.py'],
                         check=True, capture_output=True).stdout
    path = Path(work)/'pre_coupling_history.py'
    path.write_bytes(raw)
    spec = importlib.util.spec_from_file_location('world_model._pre_coupling_history', path)
    original = importlib.util.module_from_spec(spec)
    sys.modules[original.__name__] = original
    spec.loader.exec_module(original)
    from world_model.tests.test_terrain_history import hills
    z, fixed = hills(9)
    before = original.NativeLandscape(z, .3, fixed=fixed, outlets=fixed)
    after = NativeLandscape(z, .3, fixed=fixed, outlets=fixed)
    for _ in range(2):
        options = dict(erodibility=.00005, runoff_m_per_year=1.,
                       weathering_m_per_year=.0001, settling_velocity_m_per_year=.1)
        before.evolve(50., **options)
        after.evolve(50., **options)
        for key in ('bedrock_m', 'cover_m', 'water_storage_m3', 'water_stage_m',
                    'hydraulic_receiver', 'discharge_m3_per_year', 'pending_solid_m3'):
            np.testing.assert_array_equal(getattr(before, key), getattr(after, key), strict=True)
        assert vars(before.ledger) == vars(after.ledger)
        assert vars(before.water_ledger) == vars(after.water_ledger)
    return 2
