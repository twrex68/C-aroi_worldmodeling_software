"""Fresh source family lookups with certified 400 km range support and native warps."""
import ast
from pathlib import Path
import sys
import numpy as np
from scipy import ndimage as ndi
import inspect_carrand_source_support_v1 as reader
import inventory_carrand_v4 as inventory
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_districts_loader_v1 as districts
PROFILE = PKG/'profiles/carrand_families_v1.json'


def source_api(path):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    names = {'BLOCK', 'LONE_REACH_KM', 'FAMILY_NAME', 'MOUNTAIN_FAMILY_CODES', 'CARVE'}
    nodes = [n for n in tree.body if isinstance(n, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id in names for t in n.targets)]
    scope = dict(np=np)
    exec(compile(ast.Module(nodes, []), str(path)+'[family-constants]', 'exec'), scope)
    return scope


def block_lookup(blocks, ys, xs, block=96):
    return blocks[np.minimum(ys//block, blocks.shape[0]-1), np.minimum(xs//block, blocks.shape[1]-1)]


def within_reach(cls, owner, ruled, dy, dx, reach):
    mapping = np.zeros(max(max(ruled), int(owner.max()))+1, np.uint8)
    for rid, code in ruled.items():
        mapping[rid] = code
    family = np.where(cls == 4, mapping[owner], 0).astype(np.uint8)
    have = family > 0
    if have.any():
        dist, (yy, xx) = ndi.distance_transform_edt(~have, sampling=(dy, dx), return_indices=True)
        near = dist <= reach
        return dict(within_range_reach=near, nearest_family=np.where(near, family[yy, xx], 0).astype(np.uint8),
                    nearest_range_id=np.where(near, owner[yy, xx], 0).astype(np.int32),
                    range_distance_within_reach_km=np.where(near, dist, np.inf), ruled_range_family=family)
    return dict(within_range_reach=np.zeros(cls.shape, bool), nearest_family=family.copy(),
                nearest_range_id=np.zeros(cls.shape, np.int32),
                range_distance_within_reach_km=np.full(cls.shape, np.inf), ruled_range_family=family)


def payload(row):
    path = ROOT/row['payload']['path']
    if file_identity(path)['sha256'] != row['payload']['sha256']:
        raise ValueError('Changed saved field '+str(path))
    with np.load(path, allow_pickle=False) as f:
        return {k: f[k] for k in f.files}


def worker(report):
    cfg = load_json(PROFILE); paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    context = load_json(paths['context']); geom = load_json(paths['provinces'])
    wy = load_json(paths['warp_y']); wx = load_json(paths['warp_x'])
    if not all(c['passed'] for a in (wy, wx) for c in a['checks']):
        raise ValueError('Unverified warp fields')
    api = source_api(paths['source']); reach = api['LONE_REACH_KM']; block = api['BLOCK']
    h, w = context['native_shape']; dy, dx = geom['dy_km'], geom['dx_km']
    # Both the original purpose=terrain gate and normalized frozen identities
    # apply. No review-purpose fallback or invented district default is used.
    dl = districts.load_districts('lp', purpose='terrain')
    frozen = {k.replace('\\', '/'): v for rows in load_json(paths['freeze'])['files'].values() for k, v in rows.items()}
    for key in ('district_data', 'district_report'):
        rel = paths[key].relative_to(ROOT).as_posix()
        if frozen.get(rel) != cfg['inputs'][key]['sha256']:
            raise ValueError('District freeze identity mismatch: '+key)
    with np.load(paths['district_data'], allow_pickle=False) as f:
        if not np.array_equal(dl['district'], f['district']) or not np.array_equal(dl['glacial'], f['glacial']):
            raise ValueError('District loader selected a different generation')
    with np.load(paths['structure'], allow_pickle=False) as f:
        coherence = f['coherence'].astype(np.float32)
    ruled = {r['range_id']: r['family_code'] for r in load_json(paths['ruled'])['ranges'] if r['sheet'] == 'lp'}
    wins = context['windows']; py = int(np.ceil(reach/dy))+2; px = int(np.ceil(reach/dx))+2
    boxes = [[max(0, b['bbox'][0]-py), min(h, b['bbox'][1]+py),
              max(0, b['bbox'][2]-px), min(w, b['bbox'][3]+px)] for b in wins]
    classes = reader.member_crops(paths['partition'], 'cls', boxes)
    owners = reader.member_crops(paths['ranges'], 'owner', boxes)
    checks = [dict(check='district_terrain_and_frozen_gates', passed=True)]
    records = []
    for win, box, cls, owner in zip(wins, boxes, classes, owners):
        b = win['bbox']; sy = slice(b[0]-box[0], b[1]-box[0]); sx = slice(b[2]-box[2], b[3]-box[2])
        raw = payload(win); near = within_reach(cls, owner, ruled, dy, dx, reach)
        near = {k: v[sy, sx].copy() for k, v in near.items()}
        checks.append(dict(check=win['id']+'_source_crop', passed=np.array_equal(raw['cls'], cls[sy, sx])))
        # Every omitted source cell is strictly farther than the threshold.
        margins = [(b[0]-box[0]+1)*dy if box[0] > 0 else np.inf,
                   (box[1]-b[1]+1)*dy if box[1] < h else np.inf,
                   (b[2]-box[2]+1)*dx if box[2] > 0 else np.inf,
                   (box[3]-b[3]+1)*dx if box[3] < w else np.inf]
        checks.append(dict(check=win['id']+'_complete_range_support', passed=min(margins) > reach,
                           nearest_possible_omitted_cell_km=float(min(margins))))
        yy, xx = np.mgrid[b[0]:b[1], b[2]:b[3]]
        disp_y = payload(next(r for r in wy['windows'] if r['id'] == win['id']))['displacement_km']
        disp_x = payload(next(r for r in wx['windows'] if r['id'] == win['id']))['displacement_km']
        lookup_y = np.clip(np.rint(yy+disp_y/dy), 0, h-1).astype(np.intp)
        lookup_x = np.clip(np.rint(xx+disp_x/dx), 0, w-1).astype(np.intp)
        dfam = block_lookup(dl['district'], yy, xx, block).astype(np.uint8)
        warped = block_lookup(dl['district'], lookup_y, lookup_x, block).astype(np.uint8)
        fallback = np.where(np.isin(dfam, api['MOUNTAIN_FAMILY_CODES']), dfam, 1).astype(np.uint8)
        native_cls = raw['cls']; ranges = native_cls == 4; mountains = np.isin(native_cls, (4, 5, 6))
        family = np.where(ranges, near['ruled_range_family'], np.where(mountains & near['within_range_reach'],
                   near['nearest_family'], np.where(mountains, fallback, warped))).astype(np.uint8)
        family[ranges & (near['ruled_range_family'] == 0)] = fallback[ranges & (near['ruled_range_family'] == 0)]
        plain_family = np.where(ranges, near['ruled_range_family'], np.where(mountains & near['within_range_reach'],
                         near['nearest_family'], np.where(mountains, fallback, dfam))).astype(np.uint8)
        plain_family[ranges & (near['ruled_range_family'] == 0)] = fallback[ranges & (near['ruled_range_family'] == 0)]
        checks.append(dict(check=win['id']+'_drawn_families_unwarped', passed=np.array_equal(family[mountains], plain_family[mountains])))
        fields = dict(near, family=family, district_family_raw=dfam, district_family_warped=warped,
                      glacial=block_lookup(dl['glacial'], yy, xx, block).astype(bool),
                      coherence=np.clip(block_lookup(coherence, yy, xx, block), 0, 1),
                      warp_lookup_y=lookup_y.astype(np.int32), warp_lookup_x=lookup_x.astype(np.int32))
        dest = report.with_name(win['id']+'_families.npz')
        with dest.open('xb') as f:
            np.savez_compressed(f, **fields, native_bbox=np.array(b, np.int32))
        codes, counts = np.unique(family, return_counts=True)
        records.append(dict(id=win['id'], bbox=b, source_bbox=box,
            family_counts={str(int(k)): int(v) for k, v in zip(codes, counts)},
            within_range_reach_cells=int(near['within_range_reach'].sum()),
            warped_background_changes=int(((family != plain_family) & ~mountains).sum()),
            drawn_stamp_cells=int(mountains.sum()), margin_cells=int((native_cls == 11).sum()),
            payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
    for k, path in paths.items():
        checks.append(dict(check='unchanged_'+k, passed=file_identity(path)['sha256'] == cfg['inputs'][k]['sha256']))
    out = report.with_name('CARRAND_FAMILIES_v1.json')
    write_new_json(out, dict(inputs=cfg['inputs'], windows=records, checks=checks, range_reach_km=reach,
        scope='Fresh Stage C pre-upland family/glacial/coherence fields. Distances/IDs beyond 400 km are deliberately unreported; final upland family overrides and blending remain downstream.',
        runnable_uplift_field=False, fresh_stage_c_complete=False))
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks,
        families=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker,
        extra_sources=(Path(reader.__file__), Path(inventory.__file__), Path(districts.__file__))))
