"""Classify preparation overlap differences by original growth ownership.

This proves source-buffer consistency, not full-sheet assembly or whole fitting.
"""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


FIELDS = ('zs', 'ceil', 'u', 'km', 'accf', 'dmf')


def intersection(a, b):
    box = (max(a[0], b[0]), min(a[1], b[1]),
           max(a[2], b[2]), min(a[3], b[3]))
    return box if box[0] < box[1] and box[2] < box[3] else None


def view(item, field, box):
    q = item['bbox']
    return item['arrays'][field][box[0]-q[0]:box[1]-q[0],
                                 box[2]-q[2]:box[3]-q[2]]


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    inventory = load_json(bound(cfg['inputs']['payload_inventory']))
    assert inventory['passed'] and inventory['region_count'] == 126
    previous = load_json(bound(cfg['inputs']['comparison_v3']))
    assert previous['passed'] and previous['compared_pairs'] == 247
    context = load_json(bound(cfg['inputs']['postfit_context']))
    assert context['passed'] and context['native_shape'] == inventory['native_shape']
    with np.load(bound(context['payload']), allow_pickle=False) as archive:
        owners = archive['owners']
    assert list(owners.shape) == inventory['native_shape']
    prepared = []
    for record in inventory['regions']:
        matches = [entry for entry in record['preparation_arrays']
                   if all(name in entry['members'] for name in FIELDS)]
        assert len(matches) == 1
        reference = matches[0]['reference']
        with np.load(bound(reference), allow_pickle=False) as archive:
            bbox = tuple(int(x) for x in archive['native_bbox'])
            arrays = {name: archive[name] for name in FIELDS}
        assert len(bbox) == 4 and all(array.shape ==
            (bbox[1]-bbox[0], bbox[3]-bbox[2]) for array in arrays.values())
        prepared.append(dict(region=record['region'], bbox=bbox,
                             reference=reference, arrays=arrays))
    pairs = []
    summary = {name: dict(pairs=0, compared_cells=0, unequal_stored_values=0,
                          nonfinite_in_either=0, max_finite_absolute_difference=0.0)
               for name in FIELDS}
    owner_classes = {name: dict(unowned=0, first_region=0,
                                second_region=0, third_region=0)
                     for name in FIELDS}
    for i, first in enumerate(prepared):
        for second in prepared[i+1:]:
            common = intersection(first['bbox'], second['bbox'])
            if common is None:
                continue
            cells = (common[1]-common[0])*(common[3]-common[2])
            differences = {}
            owner = owners[common[0]:common[1], common[2]:common[3]]
            assert owner.size == cells
            for name in FIELDS:
                x, y = view(first, name, common), view(second, name, common)
                assert x.shape == y.shape and x.size == cells and x.dtype == y.dtype
                xb, yb = np.ascontiguousarray(x), np.ascontiguousarray(y)
                element_type = np.dtype(f'V{xb.dtype.itemsize}')
                mismatch = xb.view(element_type) != yb.view(element_type)
                unequal = int(np.count_nonzero(mismatch))
                finite = np.isfinite(x) & np.isfinite(y)
                maximum = (float(np.max(np.abs(x[finite].astype(np.float64)
                           - y[finite].astype(np.float64)))) if finite.any() else None)
                row = summary[name]
                row['pairs'] += 1
                row['compared_cells'] += cells
                row['unequal_stored_values'] += unequal
                row['nonfinite_in_either'] += int(np.count_nonzero(~finite))
                if maximum is not None:
                    row['max_finite_absolute_difference'] = max(
                        row['max_finite_absolute_difference'], maximum)
                if unequal:
                    categories = dict(unowned=int(np.count_nonzero(mismatch & (owner == 0))),
                        first_region=int(np.count_nonzero(mismatch & (owner == first['region']))),
                        second_region=int(np.count_nonzero(mismatch & (owner == second['region']))),
                        third_region=int(np.count_nonzero(mismatch & (owner != 0) &
                            (owner != first['region']) & (owner != second['region']))))
                    assert sum(categories.values()) == unequal
                    for key, count in categories.items():
                        owner_classes[name][key] += count
                    differences[name] = dict(unequal_stored_values=unequal,
                                             max_finite_absolute_difference=maximum,
                                             owner_classes=categories)
            pairs.append(dict(regions=[first['region'], second['region']],
                              bbox=common, cells=cells, differences=differences))
    exact = all(row['unequal_stored_values'] == 0 for row in summary.values())
    assert len(pairs) == previous['compared_pairs']
    assert sum(row['cells'] for row in pairs) == previous['pair_overlap_cells']
    assert all(summary[name]['unequal_stored_values'] ==
               previous['fields'][name]['unequal_stored_values'] for name in FIELDS)
    dest = report.parent / 'CARRAND_PREPARATION_OVERLAPS_v4.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
        region_count=len(prepared), compared_pairs=len(pairs),
        pair_overlap_cells=sum(row['cells'] for row in pairs),
        fields=summary, mismatch_owner_classes=owner_classes,
        pairs_with_differences=[p for p in pairs if p['differences']],
        all_six_fields_bit_exact_at_overlaps=exact,
        complete_full_sheet_state=False, whole_fits_complete=False,
        scope='All saved region-preparation buffer intersections for six fields only; does not prove coverage outside buffers or later fit operands.'))
    write_new_json(report, dict(passed=True,
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
