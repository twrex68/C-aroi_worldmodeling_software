"""Assemble owner-authoritative pre-fit starts and ceilings at native indices.

This is a sparse owned-cell operand, not a complete native sheet or a fit.
"""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    inventory = load_json(bound(cfg['inputs']['payload_inventory']))
    context = load_json(bound(cfg['inputs']['postfit_context']))
    raw = load_json(bound(cfg['inputs']['owned_raw']))
    overlaps = load_json(bound(cfg['inputs']['overlaps_v4']))
    assert all(item['passed'] for item in (inventory, context, raw, overlaps))
    assert inventory['region_count'] == 126 and raw['raw_owned_assembly_complete']
    assert overlaps['compared_pairs'] == 247
    assert all(overlaps['mismatch_owner_classes'][name]['unowned'] == 0
               for name in ('zs', 'ceil'))
    with np.load(bound(context['payload']), allow_pickle=False) as archive:
        owners = archive['owners']
    assert list(owners.shape) == inventory['native_shape']
    with np.load(bound(raw['payload']), allow_pickle=False) as archive:
        expected_index = archive['native_index']
        expected_region = archive['initial_growth_region']
    count = len(expected_index)
    assert count == 7098556 and np.all(np.diff(expected_index) > 0)
    start = np.empty(count, np.float32)
    ceiling = np.empty(count, np.float64)
    filled = np.zeros(count, bool)
    width = owners.shape[1]
    regions = []
    for record in inventory['regions']:
        region_id = int(record['region'])
        matches = [entry for entry in record['preparation_arrays']
                   if 'zs' in entry['members'] and 'ceil' in entry['members']]
        assert len(matches) == 1
        reference = matches[0]['reference']
        with np.load(bound(reference), allow_pickle=False) as archive:
            bbox = tuple(int(x) for x in archive['native_bbox'])
            zs = archive['zs']
            ceil = archive['ceil']
        assert zs.dtype == np.float32 and ceil.dtype == np.float64
        assert zs.shape == ceil.shape == (bbox[1]-bbox[0], bbox[3]-bbox[2])
        local_owner = owners[bbox[0]:bbox[1], bbox[2]:bbox[3]] == region_id
        y, x = np.nonzero(local_owner)
        native_index = (y + bbox[0]).astype(np.int64)*width + (x + bbox[2])
        positions = np.searchsorted(expected_index, native_index)
        assert np.all(positions < count)
        assert np.array_equal(expected_index[positions], native_index)
        assert np.all(expected_region[positions] == region_id)
        assert not filled[positions].any()
        start[positions], ceiling[positions] = zs[local_owner], ceil[local_owner]
        filled[positions] = True
        regions.append(dict(region=region_id, cells=len(positions), payload=reference))
    assert filled.all() and sum(row['cells'] for row in regions) == count
    assert np.isfinite(start).all()
    payload = report.parent / 'CARRAND_OWNED_PREFIT_ZS_CEIL_v1.npz'
    with payload.open('xb') as output:
        np.savez_compressed(output, native_index=expected_index,
                            initial_growth_region=expected_region,
                            prepared_start_m=start, prepared_ceiling_m=ceiling)
    assert payload.stat().st_size < 220*1048576
    dest = report.parent / 'CARRAND_OWNED_PREFIT_ZS_CEIL_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
        native_shape=inventory['native_shape'], regions=regions,
        owned_cells=count, start_dtype=str(start.dtype), ceiling_dtype=str(ceiling.dtype),
        finite_start_cells=int(np.isfinite(start).sum()),
        finite_ceiling_cells=int(np.isfinite(ceiling).sum()),
        nonfinite_ceiling_cells=int(np.count_nonzero(~np.isfinite(ceiling))),
        payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        owner_authoritative_values_assembled=True,
        independently_verified=False, complete_full_sheet_state=False,
        whole_fits_complete=False,
        scope='Exact saved owner-preparation starts and ceilings at7,098,556 owned cells only; no unowned/global field or fit adoption.'))
    write_new_json(report, dict(passed=True,
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
