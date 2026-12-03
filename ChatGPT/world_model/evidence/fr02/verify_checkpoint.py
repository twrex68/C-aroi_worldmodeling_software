"""Checkpoint I/O and recovery prerequisite, no regional terrain evolution."""
from copy import deepcopy
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np

from world_model.evidence.fr02.checkpoints import publish, read
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.terrain_history import NativeLandscape
from world_model.tests.test_coupled_water_history import lake_channel


def main(a):
    assert declared.record()['declaration']['no_world_region']
    frozen = json.loads((Path(__file__).parent/'CHECKPOINT-INPUTS.json').read_bytes())
    for name, identity in frozen.items():
        assert file_identity(a.root/name) == identity, name
    z, fixed, outlets, runoff = lake_channel()
    model = NativeLandscape(z, fixed=fixed, outlets=outlets, spacing_m=1., flow_partition='mfd')
    rng = np.random.default_rng(17)
    target = a.out/'LATEST.npz'
    kwargs = dict(inputs_identity=dict(sha256='manufactured-checkpoint-test', bytes=0))
    first = publish(model, target, completed_updates=0, rng_state=deepcopy(rng.bit_generator.state), **kwargs)
    assert first['physical_and_rng_readback_exact']
    options = dict(erodibility=.001, runoff_m_per_year=runoff,
                   threshold_cells=0., settling_velocity_m_per_year=0.)
    model.evolve(1., **options)
    rng.integers(0, 2**31-1)
    second = publish(model, target, completed_updates=1, rng_state=deepcopy(rng.bit_generator.state), **kwargs)
    assert first['identity'] != second['identity']
    resumed, record = read(target)
    resumed_rng = np.random.default_rng()
    resumed_rng.bit_generator.state = record['wall_rng_state']
    assert resumed_rng.integers(0, 2**31-1) == rng.integers(0, 2**31-1)
    model.evolve(1., **options)
    resumed.evolve(1., **options)
    np.testing.assert_array_equal(model.surface_m, resumed.surface_m)
    np.testing.assert_array_equal(model.water_storage_m3, resumed.water_storage_m3)
    assert vars(model.ledger) == vars(resumed.ledger)
    assert vars(model.water_ledger) == vars(resumed.water_ledger)
    intact = file_identity(target)

    def interrupted(path):
        Path(path).write_bytes(b'interrupted NPZ write')
        raise OSError('Manufactured interrupted write')

    with patch.object(model, 'save', side_effect=interrupted):
        try:
            publish(model, target, completed_updates=2, rng_state=deepcopy(rng.bit_generator.state), **kwargs)
        except OSError as error:
            assert 'interrupted' in str(error)
        else:
            raise AssertionError('Interrupted write incorrectly published')
    assert file_identity(target) == intact
    assert read(target)[1]['completed_updates'] == 1
    # A readable but wrong model must also be rejected before replacing the
    # last complete state. Keep each failed stage rather than deleting it.
    with patch.object(model, 'save', side_effect=lambda path: resumed.save(path)):
        # Same model so far; deliberately make its state different first.
        resumed.evolve(1., **options)
        try:
            publish(model, target, completed_updates=3, rng_state=deepcopy(rng.bit_generator.state), **kwargs)
        except (AssertionError, ValueError):
            pass
        else:
            raise AssertionError('Wrong checkpoint contents incorrectly published')
    assert file_identity(target) == intact
    with patch.object(Path, 'replace', side_effect=OSError('Manufactured publication failure')):
        try:
            publish(model, target, completed_updates=4, rng_state=deepcopy(rng.bit_generator.state), **kwargs)
        except OSError as error:
            assert 'publication' in str(error)
        else:
            raise AssertionError('Failed replace reported success')
    assert file_identity(target) == intact
    assert read(target)[1]['completed_updates'] == 1
    final = publish(model, target, completed_updates=5, rng_state=deepcopy(rng.bit_generator.state), **kwargs)
    assert read(target)[1]['completed_updates'] == 5
    write(a.out/'CHECKS.json', dict(all_required_checks_passed=True,
        save_reload_all_arrays_and_metadata_exact=True, rolling_replacement_verified=True,
        resumed_next_model_step_and_rng_draw_exact=True, interrupted_write_preserves_previous=True,
        wrong_contents_preserve_previous=True, failed_replace_preserves_previous=True,
        successful_publication_after_failures=True, last=final))


if __name__ == '__main__':
    dispatch(main)
