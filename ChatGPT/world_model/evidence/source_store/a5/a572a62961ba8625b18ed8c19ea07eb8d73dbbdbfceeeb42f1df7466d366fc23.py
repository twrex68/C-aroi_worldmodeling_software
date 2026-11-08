"""Assemble the exact required unowned raw heights from disjoint saved sources.

No fit or terrain mutation occurs. Native return arrays supply growth-domain
cells; prepared starts and post-saddle starts supply cells held by the driver.
"""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def returned_rows(control):
    with np.load(bound(control['payload']), allow_pickle=False) as archive:
        ids = archive['native_owned_index'].astype(np.int64, copy=False)
        box = archive['native_bbox'].astype(np.int64, copy=False)
        values = archive['assembled_native_m']
        y = ids // 8192 - box[0]
        x = ids % 8192 - box[2]
        assert values.dtype == np.float32 and np.all((y >= 0) & (x >= 0))
        assert np.all(y < values.shape[0]) and np.all(x < values.shape[1])
        return ids, values[y, x]


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    heights = load_json(bound(cfg['inputs']['unowned_heights']))
    domain = load_json(bound(cfg['inputs']['unowned_domain']))
    source = load_json(bound(cfg['inputs']['source_post_saddle']))
    contexts = load_json(bound(cfg['inputs']['context_returns']))
    native = load_json(bound(cfg['inputs']['native195']))
    overlap = load_json(bound(cfg['inputs']['overlap']))
    held = load_json(bound(cfg['inputs']['held_raw_verified']))
    assert all(x['passed'] for x in (heights, domain, source, contexts, native, overlap, held))
    assert held['raw_subset_qualified'] and held['cells'] == 63236
    assert overlap['retained_raw_in_required_unowned'] == 504803
    with np.load(bound(heights['payload']), allow_pickle=False) as archive:
        required = archive['native_index'].astype(np.int64, copy=False)
        hcat = archive['context_category']
        prepared = archive['observed_start_m']
    with np.load(bound(domain['payload']), allow_pickle=False) as archive:
        assert np.array_equal(archive['native_index'], required)
        dcat = archive['domain_category']
    assert len(required) == 5280702 and np.all(np.diff(required) > 0)
    result = np.empty(len(required), dtype=np.float32)
    assigned = np.zeros(len(required), dtype=np.uint8)
    prepared_held = dcat == 1
    assert int(prepared_held.sum()) == 4271834 and np.all(hcat[prepared_held] != 0)
    assert prepared.dtype == np.float32 and np.isfinite(prepared[prepared_held]).all()
    result[prepared_held] = prepared[prepared_held]
    assigned[prepared_held] = 1
    returned = 0
    rows = []
    controls = [load_json(bound(row['control'])) for row in contexts['regions']]
    controls.append(native)
    for control in controls:
        assert control['passed'] and control['native_owned_cells'] > 0
        ids, values = returned_rows(control)
        at = np.searchsorted(required, ids)
        inside = at < len(required)
        inside[inside] &= required[at[inside]] == ids[inside]
        target = at[inside]
        assert not np.any(assigned[target]) and np.isfinite(values[inside]).all()
        result[target] = values[inside]
        assigned[target] = 2
        returned += len(target)
        rows.append(dict(region=control.get('initial_region', 195),
                         owned_cells=len(ids), required_unowned_cells=len(target)))
    assert len(controls) == 52 and returned == 504803
    source_only = (hcat == 0) & (assigned == 0)
    assert int(source_only.sum()) == 504065 and not np.any(dcat[source_only])
    with np.load(bound(source['payload']), allow_pickle=False) as archive:
        source_index = archive['native_index'].astype(np.int64, copy=False)
        needed = required[source_only]
        at = np.searchsorted(source_index, needed)
        assert np.all(at < len(source_index)) and np.array_equal(source_index[at], needed)
        assert not archive['post_saddle_domain'][at].any()
        values = archive['z_start'][at]
        assert values.dtype == np.float32 and np.isfinite(values).all()
        result[source_only] = values
        assigned[source_only] = 3
    checks = dict(all_required_coordinates_once=bool(np.all(assigned > 0)),
        exact_partition=bool(np.array_equal(np.bincount(assigned, minlength=4),
                                            [0, 4271834, 504803, 504065])),
        prepared_outside_domain=bool(np.all(dcat[assigned == 1] == 1)),
        all_source_only_held=bool(np.all((hcat[assigned == 3] == 0) & (dcat[assigned == 3] == 0))),
        exact_52_native_return_owner_sets=len(controls) == 52,
        finite_float32_values=bool(result.dtype == np.float32 and np.isfinite(result).all()))
    assert all(checks.values()), checks
    payload = report.parent / 'CARRAND_UNOWNED_RAW_CONTEXT_v1.npz'
    with payload.open('xb') as output:
        np.savez_compressed(output, native_index=required, raw_height_m=result,
                            source_category=assigned)
    dest = report.parent / 'CARRAND_UNOWNED_RAW_CONTEXT_v1.json'
    write_new_json(dest, dict(passed=True, checks=checks, inputs=cfg['inputs'],
        source_counts=dict(prepared_held=4271834, retained_raw=returned,
                           source_only_held=int(source_only.sum())), return_rows=rows,
        payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        independently_verified=False, unowned_raw_complete=True,
        full_raw_surface_complete=False, whole_fits_complete=False,
        scope='Unowned raw pre-fit context only. No owned terrain assembly, whole fit or downstream hydrology.'))
    write_new_json(report, dict(passed=True,
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
