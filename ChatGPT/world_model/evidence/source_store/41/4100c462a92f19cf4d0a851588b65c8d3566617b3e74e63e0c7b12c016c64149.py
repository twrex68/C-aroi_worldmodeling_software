"""Actual profiler footprints and native connectivity of all 148 appended links.

The unit-height response measures operator support only. It is never saved as
terrain, a receiving bed or a hydraulic result. All actual controls are retained.
"""
import ast
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
import inspect_carrand_source_support_v1 as crops
import carrand_receiving_raster_v1 as raster
from verify_carrand_glacial_v11 import api

PROFILE = PKG / 'profiles/carrand_receiving_rasters_v1.json'


def connected(mask, start, end):
    labels, _ = ndimage.label(mask, np.ones((3, 3), bool))
    a, b = labels[tuple(start)], labels[tuple(end)]
    return bool(a > 0 and a == b)


def worker(report):
    cfg = load_json(PROFILE)
    for ref in cfg['inputs'].values():
        assert file_identity(ROOT / ref['path'])['sha256'] == ref['sha256'], ref['path']
    sys.path.insert(0, str(ROOT / 'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    geom = SGEO.sheet_geom('lp', 7572, 8192)
    links = read(cfg['inputs']['links'])
    data = arrays(links['payload'])
    rows = links['features']
    byid = {r['id']: i for i, r in enumerate(rows)}
    selected = [r for r in rows if r['geometry_link_added']]
    assert len(selected) == 148
    sampled = {}
    for fid in set([r['id'] for r in selected] + [r['parent'] for r in selected]):
        sampled[fid] = raster.feature(data, byid[fid], geom)
    boxes = []
    for row in selected:
        child, parent = sampled[row['id']], sampled[row['parent']]
        cut = child['frac'] >= child['vertex_frac'][row['original_vertex_count'] - 1]
        points = np.stack((child['y'][cut], child['x'][cut]), axis=1)
        g = geom.geom_grid(points[:, 0], np.array([points[:, 1].mean()]))
        minimum_step = min(float(np.hypot(g['gyy'], g['gxy']).min()), float(np.hypot(g['gyx'], g['gxx']).min()))
        halo = int(np.ceil(max(child['radius'].max(), parent['radius'].max()) / minimum_step)) + 5
        box = [int(np.floor(points[:, 0].min())) - halo, int(np.ceil(points[:, 0].max())) + halo + 1,
               int(np.floor(points[:, 1].min())) - halo, int(np.ceil(points[:, 1].max())) + halo + 1]
        assert 0 <= box[0] < box[1] <= 7572 and 0 <= box[2] < box[3] <= 8192
        boxes.append(box)
    total_cells = sum((b[1] - b[0]) * (b[3] - b[2]) for b in boxes)
    assert total_cells < 1500000
    classes = crops.member_crops(ROOT / cfg['inputs']['partition']['path'], 'cls', boxes)
    lakes = crops.member_crops(ROOT / cfg['inputs']['partition']['path'], 'lake_id', boxes)
    bits = crops.member_crops(ROOT / cfg['inputs']['aux']['path'], 'protect', boxes)
    code = api(ROOT / cfg['inputs']['candidate']['path'])[0]
    results, output, release_union = [], {}, set()
    checks = dict(all_148_links=True, all_footprints_bounded=True,
                  all_unprotected_link_rasters_connected=True, all_parent_rasters_overlap=True,
                  all_release_cells_exactly_old_seal=True, all_hard_protections_retained=True,
                  all_source_geometry_retained=True)
    for k, (row, box, cls, lake, raw) in enumerate(zip(selected, boxes, classes, lakes, bits)):
        child, parent = sampled[row['id']], sampled[row['parent']]
        select = child['frac'] >= child['vertex_frac'][row['original_vertex_count'] - 1]
        c, p = raster.stamp(child, box, select), raster.stamp(parent, box)
        y0, y1, x0, x1 = box
        h, w = cls.shape
        g = geom.geom_grid(np.arange(y0, y1, dtype=float), np.arange(x0, x1, dtype=float))
        gy = np.hypot(g['gyy'], g['gxy']); gx = np.hypot(g['gyx'], g['gxx'])
        env = dict(np=np, ndimage=ndimage, H=h, W=w, zD=np.ones((h, w)),
                   sculpt=np.ones((h, w), bool), gyy_l=gy, gxx_l=gx, FF=.3)
        exec(code, env)
        child_fraction = env['_v7_profile'](c['trunk'], np.where(c['trunk'], 0., np.nan), c['radius'])
        parent_fraction = env['_v7_profile'](p['trunk'], np.where(p['trunk'], 0., np.nan), p['radius'])
        footprint = child_fraction < 1.
        parent_footprint = parent_fraction < 1.
        start = np.round([child['y'][select][0], child['x'][select][0]]).astype(int) - [y0, x0]
        end = np.round([child['y'][select][-1], child['x'][select][-1]]).astype(int) - [y0, x0]
        original_water = np.isin(cls, [0, 1, 2]) | (lake > 0)
        protected = ((raw & np.uint8(0xbf)) > 0) | np.isin(cls, [0, 1, 2, 3]) | (lake > 0)
        solid = protected & ~original_water
        release = footprint & solid & (raw == 1) & (cls == 12) & (lake == 0)
        hard = solid & ~release
        yy, xx = np.nonzero(release)
        global_cells = (yy + y0) * 8192 + xx + x0
        release_union.update(global_cells.tolist())
        checks['all_footprints_bounded'] &= not bool(footprint[0].any() or footprint[-1].any() or footprint[:, 0].any() or footprint[:, -1].any())
        checks['all_unprotected_link_rasters_connected'] &= connected(footprint, start, end)
        checks['all_parent_rasters_overlap'] &= bool(parent_footprint[tuple(end)] and footprint[tuple(end)])
        checks['all_release_cells_exactly_old_seal'] &= bool(np.all(raw[release] == 1) and np.all(cls[release] == 12) and np.all(lake[release] == 0))
        checks['all_hard_protections_retained'] &= not bool((release & hard).any())
        lo, hi = data['geometry_offset'][byid[row['id']]:byid[row['id']] + 2]
        source_line = data['geometry_native_yx'][lo:hi]
        checks['all_source_geometry_retained'] &= np.array_equal([child['y'][-1], child['x'][-1]], source_line[-1])
        results.append(dict(id=row['id'], parent=row['parent'], bbox=box,
                            footprint_cells=int(footprint.sum()), release_cells=len(yy),
                            release_native_yx=np.stack((yy + y0, xx + x0), axis=1).tolist(),
                            hard_protected_contacts=int((footprint & hard).sum()),
                            lone_stamp_contacts=int((footprint & (cls == 5)).sum()),
                            route_before=connected(footprint & ~solid, start, end),
                            route_after_local_seal_migration=connected(footprint & ~hard, start, end),
                            route_avoiding_entire_lone_stamps=connected(footprint & ~hard & (cls != 5), start, end),
                            start_local_yx=start.tolist(), end_local_yx=end.tolist(),
                            parent_overlap_cells=int((footprint & parent_footprint).sum())))
        for name, value in dict(cls=cls, raw_protect=raw, original_water=original_water,
                                child_trunk=c['trunk'], child_radius_km=c['radius'],
                                child_depth_m=c['depth'], child_profile_fraction=child_fraction,
                                parent_footprint=parent_footprint, release=release,
                                protected_solid=solid, native_bbox=np.array(box)).items():
            output[f'link_{k:03d}_{name}'] = value
    output['release_global_native_index'] = np.asarray(sorted(release_union), np.int64)
    payload = report.parent / 'CARRAND_RECEIVING_RASTERS_v1.npz'
    with payload.open('xb') as f:
        np.savez_compressed(f, **output)
    result = dict(schema='carrand-receiving-raster-survey-v1', passed=all(checks.values()),
                  checks={k: bool(v) for k, v in checks.items()}, inputs=cfg['inputs'], links=results,
                  measurements=dict(links=len(results), local_grid_cells=total_cells,
                                    unique_seal_release_cells=len(release_union),
                                    links_requiring_seal_migration=sum(r['release_cells'] > 0 for r in results),
                                    routes_before=sum(r['route_before'] for r in results),
                                    routes_after_local_seal_migration=sum(r['route_after_local_seal_migration'] for r in results),
                                    routes_avoiding_entire_lone_stamps=sum(r['route_avoiding_entire_lone_stamps'] for r in results),
                                    links_with_actual_lone_stamp_contacts=sum(r['lone_stamp_contacts'] > 0 for r in results),
                                    hard_protected_contacts=sum(r['hard_protected_contacts'] for r in results)),
                  payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
                  maximum_dense_step_km=.125, full_width_convention=True,
                  scope='Actual v12 U-profile support on registered native grids, using a unit-height response, current unchanged controls and original protection. Eight-neighbour structural routes and parent overlap are measured. Proposed local seal release is not installed. No finished terrain elevation, current summit safety, cardinal navigation, hydraulic solve or full glacial-stage completion is claimed.')
    write_new_json(report.parent / 'CARRAND_RECEIVING_RASTERS_v1.json', result)
    write_new_json(report, result)


if __name__ == '__main__':
    local = Path(__file__).parent; seen = set(); queue = [Path(__file__)]
    while queue:
        source = queue.pop()
        for node in ast.walk(ast.parse(source.read_text(encoding='utf-8'))):
            names = [node.module] if isinstance(node, ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node, ast.Import) else []
            for name in names:
                child = local / (name.split('.')[0] + '.py')
                if child.exists() and child not in seen:
                    seen.add(child); queue.append(child)
    raise SystemExit(run(__file__, PROFILE, worker, extra_sources=tuple(sorted(seen))))
