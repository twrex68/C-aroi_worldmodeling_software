"""Retain one full-size native Carrand carry tile before whole-sheet rollout."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from check_carrand_combined_carry_seams_v1 import Carry


BOX = (2176, 2432, 2560, 2688)


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    fields, counts = Carry(cfg).query(BOX)
    assert len(fields) == 60
    assert all(value.shape == (256, 128) and value.dtype != object
               for value in fields.values())
    raw_bytes = sum(value.nbytes for value in fields.values())
    assert raw_bytes < 192 * 1048576
    payload = report.parent / 'CARRAND_FULL_NATIVE_TILE_PILOT_v1.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream, **fields, native_bbox=np.array(BOX, np.int32))
    assert payload.stat().st_size < 256 * 1048576
    control = report.parent / 'CARRAND_FULL_NATIVE_TILE_PILOT_v1.json'
    write_new_json(control, dict(passed=True, inputs=cfg['inputs'], bbox=BOX,
                                 cell_count=32768, field_count=len(fields),
                                 raw_array_bytes=raw_bytes, counts=counts,
                                 payload=dict(path=payload.relative_to(ROOT).as_posix(),
                                              **file_identity(payload)),
                                 full_sheet_complete=False,
                                 scope='One complete-size current-carry native tile; no whole-sheet or fit claim.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=control.relative_to(ROOT).as_posix(),
                                             **file_identity(control))))
