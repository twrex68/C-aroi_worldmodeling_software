"""Independently verify every saved native tile in one serial group."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    plan = load_json(bound(cfg['inputs']['plan']))
    source = load_json(bound(cfg['inputs']['group_control']))
    number = cfg['group_number']
    group = plan['groups'][number-1]
    assert source['passed'] and source['group_number'] == group['group_number'] == number
    tiles = {row['id']: row for row in plan['tiles']}
    assert [row['tile_id'] for row in source['tiles']] == group['tile_ids']
    total_bytes = 0
    totals = dict(water=0, island=0, bank=0, valley=0, blend=0)
    for row in source['tiles']:
        expected = tiles[row['tile_id']]
        assert row['bbox'] == expected['bbox'] and row['cells'] == expected['cells']
        box = row['bbox']
        shape = (box[1]-box[0], box[3]-box[2])
        path = bound(row['payload'])
        total_bytes += path.stat().st_size
        with np.load(path, allow_pickle=False) as f:
            names = [name for name in f.files if name != 'native_bbox']
            assert len(names) == row['field_count'] == 60
            assert np.array_equal(f['native_bbox'], box)
            assert all(f[name].shape == shape and f[name].dtype != object for name in names)
            assert sum(f[name].nbytes for name in names) == row['raw_array_bytes']
            assert np.isfinite(f['z_start']).all()
            island = f['carrand_island_active']
            wet = (f['carrand_water_feature_id'] > 0) & ~island
            assert int(wet.sum()) == row['counts']['water']
            assert int(island.sum()) == row['counts']['island']
            assert f['carrand_effective_water'][wet].all()
            assert not f['carrand_effective_water'][island].any()
            assert np.array_equal(f['z_start'][wet],
                                  f['carrand_water_surface_m'][wet].astype(np.float32).astype(f['z_start'].dtype))
            assert int(f['saral_native_bank_active'].sum()) == row['counts']['bank']
            assert int(f['saral_native_valley_active'].sum()) == row['counts']['valley']
        for key in totals:
            totals[key] += row['counts'][key]
    assert total_bytes == source['array_bytes'] < 128*1048576
    assert sum(row['cells'] for row in source['tiles']) == group['cells'] == source['cells']
    dest = report.parent / 'CARRAND_FULL_NATIVE_GROUP_VERIFIED_v2.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], group_number=number,
                              tiles=len(source['tiles']), cells=source['cells'],
                              array_bytes=total_bytes, counts=totals,
                              all_payload_hashes_and_shapes_verified=True,
                              full_sheet_complete=False, whole_fits_complete=False))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
