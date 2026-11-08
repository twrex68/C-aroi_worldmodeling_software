"""Independent interval proof that native tiles partition the entire sheet."""
from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    plan = load_json(bound(cfg['inputs']['plan']))
    h, w = plan['native_shape']
    assert [h, w] == [7572, 8192]
    assert len(plan['tiles']) == plan['tile_count'] == 1920
    assert len(plan['groups']) == plan['group_count'] == 240
    rows = {}
    for tile in plan['tiles']:
        y0, y1, x0, x1 = tile['bbox']
        assert 0 <= y0 < y1 <= h and 0 <= x0 < x1 <= w
        assert y1-y0 <= 256 and x1-x0 == 128
        assert tile['cells'] == (y1-y0)*(x1-x0)
        assert (y1-y0+68)*(x1-x0+68) < plan['source_reader_cell_limit']
        rows.setdefault((y0, y1), []).append((x0, x1, tile['id']))
    y = 0
    for (y0, y1), spans in sorted(rows.items()):
        assert y0 == y
        x = 0
        for x0, x1, _ in sorted(spans):
            assert x0 == x
            x = x1
        assert x == w
        y = y1
    assert y == h
    tiles = {tile['id']: tile for tile in plan['tiles']}
    ids = [tile_id for group in plan['groups'] for tile_id in group['tile_ids']]
    assert len(ids) == len(tiles) and set(ids) == set(tiles)
    assert all(group['group_number'] == i+1 and len(group['tile_ids']) == 8
               and group['cells'] == sum(tiles[tile_id]['cells'] for tile_id in group['tile_ids'])
               for i, group in enumerate(plan['groups']))
    assert sum(tile['cells'] for tile in plan['tiles']) == h*w == 62029824
    dest = report.parent / 'CARRAND_FULL_NATIVE_PLAN_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
                              native_shape=[h,w], tiles=len(tiles), groups=len(plan['groups']),
                              native_cells=h*w, disjoint_interval_partition=True,
                              all_group_ids_exactly_once=True,
                              source_context_under_limit=True,
                              arrays_complete=False, whole_fits_complete=False))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
