"""Apply the bound driver's exact make_tiles function to the initial domain.

The result is provisional: later pass/domain edits precede the real call.
"""
import ast
import numpy as np
from scipy import ndimage

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def original_make_tiles(source):
    tree = ast.parse(source)
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'make_tiles']
    assert len(nodes) == 1 and nodes[0].lineno == 848
    names = dict(GROUP_PX=4, BUFFER_PX=24, SMALL_PX=192, BUCKET_PX=512)
    for name, expected in names.items():
        matches = [n.value.value for n in tree.body if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)
                   and isinstance(n.value, ast.Constant)]
        assert matches == [expected], name
    ns = dict(np=np, ndimage=ndimage, **names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), '<bound v48 make_tiles>', 'exec'), ns)
    return ns['make_tiles']


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    full = load_json(bound(cfg['inputs']['full_native_control']))
    raw = load_json(bound(cfg['inputs']['raw_control']))
    prior = load_json(bound(cfg['inputs']['initial_domain_control']))
    assert all(x['passed'] for x in (full, raw, prior))
    shape = (7572, 8192)
    domain = np.zeros(shape, bool)
    support = np.zeros(domain.size, bool)
    with np.load(bound(raw['payload']), allow_pickle=False) as d:
        index = d['native_index']
    support[index] = True
    support = support.reshape(shape)
    for group in full['groups']:
        control = load_json(bound(group['producer_control']))
        for tile in control['tiles']:
            y0, y1, x0, x1 = tile['bbox']
            with np.load(bound(tile['payload']), allow_pickle=False) as d:
                cls = d['legacy_cls']
                protect = d['driver_protect']
                u = d['u_shape']
                extra = d['lem_extra']
                domain[y0:y1, x0:x1] = ~protect & (u > 0) & (np.isin(cls, (4, 5, 6, 11)) | extra)
    outside = domain & ~support
    assert int(domain.sum()) == prior['counts']['initial_domain']
    assert int(outside.sum()) == prior['counts']['initial_domain_off_support']
    source = bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8')
    make_tiles = original_make_tiles(source)
    label, tile_of_group, tiles = make_tiles(domain, *shape)
    ng = int(label.max())
    group_cells = np.bincount(label[domain], minlength=ng+1)
    group_outside = np.bincount(label[outside], minlength=ng+1)
    assert int(group_cells.sum()) == int(domain.sum())
    assert int(group_outside.sum()) == int(outside.sum())
    groups = []
    for gid in np.flatnonzero(group_outside[1:] > 0)+1:
        groups.append(dict(group_id=int(gid), tile_id=int(tile_of_group[gid]),
                           total_cells=int(group_cells[gid]),
                           outside_support_cells=int(group_outside[gid]),
                           inside_support_cells=int(group_cells[gid]-group_outside[gid])))
    groups.sort(key=lambda row: (-row['outside_support_cells'], row['group_id']))
    affected_tile_ids = {row['tile_id'] for row in groups}
    tile_rows = [dict(tile_id=int(i), bbox=t['bbox'], group_ids=[int(g) for g in t['groups']],
                      box_cells=int((t['bbox'][1]-t['bbox'][0])*(t['bbox'][3]-t['bbox'][2])))
                 for i, t in enumerate(tiles) if i in affected_tile_ids]
    dest = report.parent / 'CARRAND_INITIAL_DRIVER_TILE_MAP_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
                              initial_domain_cells=int(domain.sum()),
                              outside_support_cells=int(outside.sum()),
                              original_make_tiles_line=848,
                              group_px=4, buffer_px=24, small_px=192, bucket_px=512,
                              group_count=ng, tile_count=len(tiles),
                              affected_groups=len(groups), affected_tiles=len(tile_rows),
                              crossing_groups=sum(row['inside_support_cells'] > 0 for row in groups),
                              max_affected_tile_box_cells=max(row['box_cells'] for row in tile_rows),
                              groups=groups, affected_tile_boxes=tile_rows,
                              later_domain_edits_included=False,
                              numerical_growth_run=False, whole_fits_complete=False,
                              scope='Exact original grouping on initial domain only; real driver edits dom before make_tiles.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
