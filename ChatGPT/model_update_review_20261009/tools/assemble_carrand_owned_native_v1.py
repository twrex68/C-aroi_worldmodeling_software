"""Assemble complete raw native ownership, without fitting or changing heights.

Only a bounded profile with a complete assembly plan may call this worker.
Missing terminal returns cause rejection before any array is opened.
"""
import numpy as np
from carrand_bounded_job_v1 import load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    plan = load_json(bound(cfg['inputs']['assembly_plan']))
    assert plan['passed'] and plan['assembly_admissible'] and not plan['missing_native_return_regions']
    assert plan['complete_regions'] == plan['expected_regions'] == len(plan['regions']) == 126
    assert all(row['native_return_complete'] for row in plan['regions'])
    count = plan['expected_owned_cells']
    assert count == plan['completed_owned_cells'] == sum(r['owned_cells'] for r in plan['regions'])
    h, w = plan['native_shape']
    ids = np.empty(count, np.int64)
    owners = np.empty(count, np.int16)
    values = np.empty(count, np.float32)
    offset = 0
    records = []
    for row in plan['regions']:
        ident = row['initial_region']
        assert 0 < ident <= np.iinfo(np.int16).max
        prep = load_json(bound(row['preparation']))
        native = load_json(bound(row['native_return']))
        proof = load_json(bound(row['verification']))
        batch = load_json(bound(row['batch']))
        assert proof['passed'] and proof['raw_native_returns_verified'] and all(proof['checks'].values())
        assert proof['inputs']['candidate'] == row['batch'] and batch['passed']
        witnesses = [r for r in proof['regions'] if r['initial_region'] == ident]
        assert len(witnesses) == 1 and witnesses[0]['passed'] and all(witnesses[0]['checks'].values())
        assert witnesses[0]['control'] == row['native_return'] and witnesses[0]['payload'] == row['payload']
        assert native['passed'] and native['raw_native_return_complete'] and all(native['checks'].values())
        assert native['initial_region'] == ident and native['payload'] == row['payload']
        assert native['inputs']['preparation'] == row['preparation']
        box = row['native_bbox']
        assert box == prep['native_bbox'] == native['native_bbox']
        assert 0 <= box[0] < box[1] <= h and 0 <= box[2] < box[3] <= w
        with np.load(bound(prep['payloads']['secondary']), allow_pickle=False) as f:
            own = f['owned']
            assert own.dtype == bool and not (own & f['driver_protect']).any()
        yy, xx = np.nonzero(own)
        expected_ids = (yy + box[0])*w + xx + box[2]
        with np.load(bound(row['payload']), allow_pickle=False) as f:
            raw = f['assembled_native_m']
            stored_ids = f['native_owned_index']
            saved_own = np.unpackbits(f['packed_owned'], axis=1, count=own.shape[1], bitorder='little').astype(bool)
            assert np.array_equal(f['native_bbox'], box)
            assert raw.shape == own.shape == (box[1]-box[0], box[3]-box[2])
            assert raw.dtype == np.float32 and np.isfinite(raw).all()
            assert np.array_equal(saved_own, own) and np.array_equal(stored_ids, expected_ids)
            floor_ids, floors = f['native_floor_index'], f['native_floor_m']
            assert len(floor_ids) == len(floors) == native['native_floor_cells']
            assert own.ravel()[floor_ids].all() and (raw.ravel()[floor_ids].astype(np.float64) >= floors).all()
        n = len(expected_ids)
        assert n == row['owned_cells'] == native['native_owned_cells']
        ids[offset:offset+n] = expected_ids
        owners[offset:offset+n] = ident
        values[offset:offset+n] = raw[own]
        records.append(dict(initial_region=ident, owned_cells=n, native_return=row['native_return'],
            preparation=row['preparation'], verification=row['verification'], native_floor_cells=len(floors)))
        offset += n
    assert offset == count and np.isfinite(values).all()
    order = np.argsort(ids, kind='stable')
    ids, owners, values = ids[order], owners[order], values[order]
    assert np.all(np.diff(ids) > 0) and ids[0] >= 0 and ids[-1] < h*w
    output = report.parent / 'CARRAND_OWNED_NATIVE_RAW_v1.npz'
    with output.open('xb') as stream:
        np.savez_compressed(stream, native_index=ids, initial_growth_region=owners, raw_native_m=values)
    assert output.stat().st_size < 220*1048576
    dest = report.parent / 'CARRAND_OWNED_NATIVE_RAW_v1.json'
    from carrand_bounded_job_v1 import ROOT
    payload = dict(path=output.relative_to(ROOT).as_posix(), **file_identity(output))
    checks = dict(every_required_region_complete=True, complete_original_ownership=True,
        no_duplicate_native_indices=True, every_value_original_float32=True,
        no_protected_cell_written=True, all_present_native_shore_floors_preserved=True,
        no_fitting_or_interpolation_performed=True, output_within_budget=True)
    write_new_json(dest, dict(passed=True, checks=checks, inputs=cfg['inputs'],
        payload=payload, native_shape=[h, w], regions=records, owned_cells=count,
        raw_owned_assembly_complete=True, independently_verified=False,
        whole_native_context_complete=False, whole_fits_complete=False, terrain_complete=False,
        scope='Complete raw owned terrain vector only. Unowned and fixed context remains in its original source arrays; no fill values are supplied for it. Complete-group fitting and all downstream terrain stages remain.'))
    write_new_json(report, dict(passed=True, control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
