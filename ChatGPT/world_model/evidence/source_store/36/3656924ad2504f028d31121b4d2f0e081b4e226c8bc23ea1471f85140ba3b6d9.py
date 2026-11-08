"""Compare two saved native preparations on their actual shared coordinates.

Diagnostic pilot. A passing execution report does not imply equal fields or
admit whole fitting; each field's mismatch count is reported explicitly.
"""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


FIELDS = ('zs', 'ceil', 'u', 'km', 'accf', 'dmf')


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    inventory = load_json(bound(cfg['inputs']['payload_inventory']))
    assert inventory['passed'] and inventory['region_count'] == 126
    target = cfg['pair']
    rows = {row['region']: row for row in inventory['regions']}
    assert len(target) == 2 and target[0] != target[1]
    selected = []
    for region_id in target:
        record = rows[region_id]
        primary = [x for x in record['preparation_arrays']
                   if all(name in x['members'] for name in FIELDS)]
        assert len(primary) == 1
        reference = primary[0]['reference']
        with np.load(bound(reference), allow_pickle=False) as archive:
            bbox = tuple(int(x) for x in archive['native_bbox'])
            arrays = {name: archive[name] for name in FIELDS}
        assert len(bbox) == 4 and all(array.shape ==
            (bbox[1]-bbox[0], bbox[3]-bbox[2]) for array in arrays.values())
        selected.append(dict(region=region_id, reference=reference,
                             bbox=bbox, arrays=arrays))
    first, second = selected
    a, b = first['bbox'], second['bbox']
    common = (max(a[0], b[0]), min(a[1], b[1]),
              max(a[2], b[2]), min(a[3], b[3]))
    assert common[0] < common[1] and common[2] < common[3]
    cells = (common[1]-common[0])*(common[3]-common[2])
    rows = []
    for name in FIELDS:
        views = []
        for item in selected:
            q = item['bbox']
            views.append(item['arrays'][name][
                common[0]-q[0]:common[1]-q[0],
                common[2]-q[2]:common[3]-q[2]])
        x, y = views
        assert x.shape == y.shape and x.size == cells and x.dtype == y.dtype
        xb, yb = np.ascontiguousarray(x), np.ascontiguousarray(y)
        element_type = np.dtype(f'V{xb.dtype.itemsize}')
        different = int(np.count_nonzero(xb.view(element_type) != yb.view(element_type)))
        exact = different == 0
        finite = np.isfinite(x) & np.isfinite(y)
        maximum = (float(np.max(np.abs(x[finite].astype(np.float64)
                        - y[finite].astype(np.float64)))) if finite.any() else None)
        rows.append(dict(field=name, dtype=str(x.dtype), same_dtype=x.dtype == y.dtype,
                         bit_exact=exact, unequal_stored_values=different,
                         nonfinite_in_either=int(np.count_nonzero(~finite)),
                         max_finite_absolute_difference=maximum))
    equal = all(row['bit_exact'] for row in rows)
    dest = report.parent / 'CARRAND_PREPARATION_OVERLAP_v2.json'
    write_new_json(dest, dict(passed=True, pair=target,
        inputs=cfg['inputs'], primary_payloads=[x['reference'] for x in selected],
        native_bboxes=[x['bbox'] for x in selected], common_bbox=common,
        common_cells=cells, fields=rows, exact_overlap_fields_equal=equal,
        whole_fit_input_qualified=False, whole_fits_complete=False,
        scope='Six fields, one pair of saved preparations only; unequal fields must be explained before any full-sheet assembly.'))
    write_new_json(report, dict(passed=True,
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
