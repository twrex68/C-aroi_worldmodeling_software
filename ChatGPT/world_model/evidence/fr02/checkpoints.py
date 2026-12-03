"""Verified rolling NativeLandscape restart; retain old state until publication."""
from dataclasses import asdict
import io
import json
import os
from pathlib import Path
import zipfile

import numpy as np

from world_model.safe_io import file_identity
from world_model.terrain_history import NativeLandscape


def read(path):
    model = NativeLandscape.load(path)
    with np.load(path, allow_pickle=False) as saved:
        record = json.loads(str(saved['benchmark_checkpoint']))
    if record['schema'] != 'native-benchmark-checkpoint-v1':
        raise ValueError('Unknown checkpoint record')
    if record['model_time_years'] != model.time_years:
        raise ValueError('Checkpoint phase and physical time disagree')
    return model, record


def publish(model, target, *, completed_updates, rng_state, inputs_identity):
    """Save, sync and verify staging before replacing the last valid restart.

    A failed save, verification or replace leaves the previous target intact.
    Failed staging files are retained as evidence; callers stop rather than
    overwrite/retry them. NPZ remains readable by the existing model loader.
    """
    target = Path(target)
    staging = target.with_name(target.stem+f'.stage-{completed_updates:04d}.npz')
    if staging.exists():
        raise FileExistsError('Checkpoint stage already exists; preserve failure evidence')
    model.check()
    record = dict(schema='native-benchmark-checkpoint-v1', completed_updates=int(completed_updates),
                  model_time_years=model.time_years, wall_rng_state=rng_state,
                  inputs_identity=inputs_identity)
    model.save(staging)
    # Append one standard NPY member. The original model metadata/arrays are
    # untouched; NativeLandscape.load ignores this driver-specific record.
    buffer = io.BytesIO()
    np.save(buffer, np.array(json.dumps(record, allow_nan=False)), allow_pickle=False)
    with zipfile.ZipFile(staging, 'a', compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('benchmark_checkpoint.npy', buffer.getvalue())
    with staging.open('r+b') as handle:
        handle.flush()
        os.fsync(handle.fileno())
    restored, observed = read(staging)
    assert observed == record, 'Checkpoint driver state differs on readback'
    # Check every saved physical/forcing array, including exact float bits.
    with np.load(staging, allow_pickle=False) as saved:
        for name in saved.files:
            if name in ('metadata', 'benchmark_checkpoint'):
                continue
            expected = model.forcing[name[8:]] if name.startswith('forcing_') else getattr(model, name)
            actual = saved[name]
            assert actual.shape == expected.shape and actual.dtype == expected.dtype, name
            np.testing.assert_array_equal(actual.view(np.uint8), expected.view(np.uint8), err_msg=name)
    for name in ('spacing_m', 'porosity', 'layer_spacing_m', 'cap_thickness_m',
                 'cap_strength', 'time_years', 'initial_solid_m3', 'flow_partition',
                 'spill_ports', 'bank_credit'):
        assert getattr(restored, name) == getattr(model, name), name
    assert asdict(restored.ledger) == asdict(model.ledger)
    assert asdict(restored.water_ledger) == asdict(model.water_ledger)
    # Hash and verify while the old target still exists. Replacement is the
    # last filesystem operation; a later stage cannot overwrite this file.
    identity = file_identity(staging)
    staging.replace(target)
    return dict(completed_updates=int(completed_updates), identity=identity,
                path=target.name, physical_and_rng_readback_exact=True)
