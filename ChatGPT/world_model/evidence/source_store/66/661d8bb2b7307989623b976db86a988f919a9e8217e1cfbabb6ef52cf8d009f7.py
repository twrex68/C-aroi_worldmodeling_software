"""Serial bounded export of complete current-carry native sheet tiles."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from check_carrand_combined_carry_seams_v1 import Carry


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    plan = load_json(bound(cfg['inputs']['plan']))
    assert plan['passed'] and plan['native_shape'] == [7572, 8192]
    group = plan['groups'][cfg['group_number'] - 1]
    assert group['group_number'] == cfg['group_number']
    by_id = {row['id']: row for row in plan['tiles']}
    carry = Carry(cfg)
    records = []
    output_bytes = 0
    for tile_id in group['tile_ids']:
        row = by_id[tile_id]
        box = row['bbox']
        fields, counts = carry.query(box)
        shape = (box[1]-box[0], box[3]-box[2])
        assert len(fields) == 60 and all(a.shape == shape and a.dtype != object
                                         for a in fields.values())
        path = report.parent / (tile_id + '_current_carry_v1.npz')
        with path.open('xb') as stream:
            np.savez_compressed(stream, **fields, native_bbox=np.array(box, np.int32))
        output_bytes += path.stat().st_size
        assert output_bytes < 128 * 1048576
        records.append(dict(tile_id=tile_id, bbox=box, cells=shape[0]*shape[1],
                            field_count=len(fields), raw_array_bytes=sum(a.nbytes for a in fields.values()),
                            counts=counts, payload=dict(path=path.relative_to(ROOT).as_posix(),
                                                        **file_identity(path))))
    assert sum(row['cells'] for row in records) == group['cells']
    control = report.parent / 'CARRAND_FULL_NATIVE_GROUP_v1.json'
    write_new_json(control, dict(passed=True, inputs=cfg['inputs'],
                                 group_number=cfg['group_number'], tiles=records,
                                 cells=group['cells'], array_bytes=output_bytes,
                                 full_sheet_complete=False, whole_fits_complete=False,
                                 scope='One serial group of current-carry native tiles; no whole-sheet claim.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=control.relative_to(ROOT).as_posix(),
                                             **file_identity(control))))
