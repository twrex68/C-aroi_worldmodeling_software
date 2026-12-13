"""Bounded erosion/interface regressions; no regional terrain generation."""
import io
import json
from pathlib import Path
import unittest

import numpy as np

from world_model.evidence.rp03.adaptive import advance
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.terrain_history import NativeLandscape, _incise, _route


def fixture():
    z = np.full((3,3), 200.)
    z[1,1], z[1,0], z[2,1] = 100., 0., 99.
    fixed = np.ones(z.shape, bool)
    fixed[1,1] = False
    return z, fixed


def main(a):
    assert declared.record()['declaration']['no_world_region']
    inputs = json.loads((Path(__file__).parent/'EROSION-INPUTS.json').read_bytes())
    for name, identity in inputs.items():
        assert file_identity(a.root/name) == identity, name
    z, fixed = fixture()
    zero, one = np.zeros(z.shape), np.ones(z.shape)
    graph = _route(z, fixed, 1., one)
    args = (z,z,zero,zero,zero,one,np.full(z.shape,np.inf),0.,0.,1.,.7,
            fixed,np.zeros(z.shape,bool),*graph,one,100.,0.)
    dry = _incise(*args)
    dry_heads = _incise(*args, np.full(z.shape,np.nan))
    np.testing.assert_array_equal(dry_heads, dry)
    assert dry_heads[1,1] < 2.
    # A real wet head still constrains the operator; a dry 99 m branch does not.
    water = np.full(z.shape,np.nan)
    water[1,0] = 8.
    wet_args = (*args[:12],np.isfinite(water),*args[13:])
    bounded = _incise(*wet_args,water)
    assert 8. <= bounded[1,1] < 99.
    model = NativeLandscape(z, fixed=fixed, outlets=fixed, spacing_m=1., flow_partition='mfd')
    forcing = dict(erodibility=1., runoff_m_per_year=1., threshold_cells=0.,
                   settling_velocity_m_per_year=0.)
    result, stats = advance(model,100.,**forcing)
    assert result.surface_m[1,1] < 99.
    assert 7 not in result.last_receivers[4], 'Former high dry receiver did not retire'
    np.testing.assert_array_equal(result.surface_m[fixed],z[fixed])
    assert model.time_years == 0. and model.water_ledger.supplied_m3 == 0.
    assert abs(result.water_ledger.supplied_m3-900.) < 1.e-8
    assert abs(result.time_years-100.) < 1.e-10
    result.check()
    # Restart and next accepted advance must agree using the existing format.
    result.save(a.out/'EROSION-RESTART.npz')
    resumed = NativeLandscape.load(a.out/'EROSION-RESTART.npz')
    first, _ = advance(result,1.,**forcing)
    second, _ = advance(resumed,1.,**forcing)
    np.testing.assert_array_equal(first.surface_m,second.surface_m)
    assert vars(first.water_ledger) == vars(second.water_ledger)
    log = io.StringIO()
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in (
        'world_model.tests.test_coupled_water_history',
        'world_model.tests.test_water_partition',
        'world_model.tests.test_terrain_basins',
        'world_model.tests.test_terrain_history'))
    tests = unittest.TextTestRunner(stream=log,verbosity=2,failfast=True).run(suite)
    (a.out/'TESTS.txt').write_text(log.getvalue(),encoding='utf-8')
    write(a.out/'CHECKS.json',dict(all_required_checks_passed=tests.wasSuccessful(),
        dry_nan_heads_identical_to_original_operator=True,wet_head_retained=True,
        dry_branch_retired=True,model_input_unchanged=True,rain_supplied_once=True,
        restart_next_advance_exact=True,adaptive=stats,
        final_center_m=float(result.surface_m[1,1]),tests=tests.testsRun,
        failures=len(tests.failures),errors=len(tests.errors),skips=len(tests.skipped)))
    assert tests.wasSuccessful(), 'Affected regression failed; stop'
    for name, identity in inputs.items():
        assert file_identity(a.root/name) == identity, name


if __name__ == '__main__':
    dispatch(main)
