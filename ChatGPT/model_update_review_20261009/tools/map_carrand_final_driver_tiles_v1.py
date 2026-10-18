"""Apply exact v48 make_tiles to the independently verified final domain."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from map_carrand_initial_driver_tiles_v1 import original_make_tiles


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    domain = load_json(bound(cfg['inputs']['final_domain_control']))
    proof = load_json(bound(cfg['inputs']['final_domain_verified']))
    raw = load_json(bound(cfg['inputs']['raw_control']))
    assert domain['passed'] and proof['passed'] and raw['passed']
    assert proof['final_domain_independently_verified']
    shape = (7572, 8192)
    with np.load(bound(domain['payload']), allow_pickle=False) as d:
        final = d['final_domain']
    assert final.shape == shape and final.dtype == bool
    with np.load(bound(raw['payload']), allow_pickle=False) as d:
        index = d['native_index']
    support = np.zeros(final.size, bool)
    support[index] = True
    support = support.reshape(shape)
    outside = final & ~support
    assert int(outside.sum()) == proof['final_outside_support_cells'] == 3401922
    make_tiles = original_make_tiles(bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8'))
    labels, tile_of_group, tiles = make_tiles(final, *shape)
    n = int(labels.max())
    group_cells = np.bincount(labels[final], minlength=n+1)
    group_outside = np.bincount(labels[outside], minlength=n+1)
    assert int(group_cells.sum()) == int(final.sum())
    assert int(group_outside.sum()) == int(outside.sum())
    affected = []
    for gid in np.flatnonzero(group_outside[1:] > 0)+1:
        affected.append(dict(group_id=int(gid), tile_id=int(tile_of_group[gid]),
                             total_cells=int(group_cells[gid]),
                             outside_support_cells=int(group_outside[gid]),
                             inside_support_cells=int(group_cells[gid]-group_outside[gid])))
    affected.sort(key=lambda row: (-row['outside_support_cells'], row['group_id']))
    affected_tiles = {row['tile_id'] for row in affected}
    boxes = [dict(tile_id=int(i), bbox=t['bbox'], group_ids=[int(g) for g in t['groups']],
                  box_cells=int((t['bbox'][1]-t['bbox'][0])*(t['bbox'][3]-t['bbox'][2])))
             for i, t in enumerate(tiles) if i in affected_tiles]
    assert all(0 <= row['tile_id'] < len(tiles) for row in affected)
    dest = report.parent / 'CARRAND_FINAL_DRIVER_TILE_MAP_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], native_shape=list(shape),
                              final_domain_cells=int(final.sum()),
                              outside_support_cells=int(outside.sum()),
                              original_make_tiles_line=848,
                              group_px=4, buffer_px=24, small_px=192, bucket_px=512,
                              group_count=n, tile_count=len(tiles),
                              affected_groups=len(affected), affected_tiles=len(boxes),
                              crossing_groups=sum(row['inside_support_cells'] > 0 for row in affected),
                              largest_affected_tile_box_cells=max(row['box_cells'] for row in boxes),
                              groups=affected, affected_tile_boxes=boxes,
                              final_domain_independently_verified=True,
                              current_raw_complement_complete=False,
                              whole_fits_complete=False,
                              scope='Exact final-domain v48 grouping; numerical raw growth and global fit have not run.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
