"""Independently gather every prepared owner from a complete sparse assembly."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    plan = load_json(bound(cfg['inputs']['assembly_plan']))
    candidate = load_json(bound(cfg['inputs']['candidate']))
    assert plan['passed'] and plan['assembly_admissible'] and not plan['missing_native_return_regions']
    assert plan['expected_regions'] == plan['complete_regions'] == len(plan['regions']) == 126
    assert all(r['native_return_complete'] for r in plan['regions'])
    assert candidate['passed'] and candidate['raw_owned_assembly_complete'] and all(candidate['checks'].values())
    assert candidate['inputs']['assembly_plan'] == cfg['inputs']['assembly_plan']
    with np.load(bound(candidate['payload']), allow_pickle=False) as f:
        assert set(f.files) == {'native_index', 'initial_growth_region', 'raw_native_m'}
        indices, region, height = f['native_index'], f['initial_growth_region'], f['raw_native_m']
    assert indices.dtype == np.int64 and region.dtype == np.int16 and height.dtype == np.float32
    count = plan['expected_owned_cells']
    assert indices.shape == region.shape == height.shape == (count,) and np.isfinite(height).all()
    assert np.all(indices[1:] > indices[:-1])
    h, w = plan['native_shape']
    assert indices[0] >= 0 and indices[-1] < h*w
    seen = np.zeros(count, bool)
    rows = []
    for row in plan['regions']:
        prep = load_json(bound(row['preparation']))
        box = prep['native_bbox']
        assert box == row['native_bbox']
        with np.load(bound(prep['payloads']['secondary']), allow_pickle=False) as f:
            own = f['owned']
            protected = f['driver_protect']
        native = load_json(bound(row['native_return']))
        assert native['passed'] and native['raw_native_return_complete']
        assert native['inputs']['preparation'] == row['preparation'] and native['payload'] == row['payload']
        with np.load(bound(row['payload']), allow_pickle=False) as f:
            raw = f['assembled_native_m']
            fixed_reference = f['tile_native_m']
            floor_ids, floor_m = f['native_floor_index'], f['native_floor_m']
        local = np.flatnonzero(own)
        expected = (local // own.shape[1] + box[0])*w + local % own.shape[1] + box[2]
        positions = np.searchsorted(indices, expected)
        assert (positions < count).all()
        checks = dict(original_prepared_owner_locations_exact=np.array_equal(indices[positions], expected),
            original_region_identity_exact=bool((region[positions] == row['initial_region']).all()),
            every_original_height_bit_exact=np.array_equal(height[positions].view(np.uint32), raw.ravel()[local].view(np.uint32)),
            every_restored_height_bit_exact=np.array_equal(height[positions].view(np.uint32), fixed_reference.ravel()[local].view(np.uint32)),
            no_protected_owner=not bool(protected.ravel()[local].any()),
            no_region_overlap=not bool(seen[positions].any()),
            exact_owner_count=len(local) == row['owned_cells'],
            every_present_floor_preserved=bool((raw.ravel()[floor_ids].astype(np.float64) >= floor_m).all()))
        assert all(checks.values()), (row['initial_region'], checks)
        seen[positions] = True
        rows.append(dict(initial_region=row['initial_region'], passed=True, checks=checks,
            owned_cells=len(local), native_floor_cells=len(floor_ids)))
    assert seen.all() and len(rows) == 126
    assert sum(r['owned_cells'] for r in rows) == count == candidate['owned_cells']
    dest = report.parent / 'CARRAND_OWNED_NATIVE_RAW_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], regions=rows,
        checks=dict(every_original_owner_covered=True, no_unexpected_output_cell=True,
            exact_heights_and_region_mapping=True, no_protected_cell_written=True),
        owned_cells=count, raw_owned_assembly_verified=True,
        whole_native_context_complete=False, whole_fits_complete=False, terrain_complete=False,
        scope='Independent full sparse-vector gather against every original prepared ownership mask and every terminal native return. No omitted owner, extra cell, changed float32 height, duplicate owner or protected-cell write is admitted. This is raw terrain before whole fits.'))
    write_new_json(report, dict(passed=True, control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
