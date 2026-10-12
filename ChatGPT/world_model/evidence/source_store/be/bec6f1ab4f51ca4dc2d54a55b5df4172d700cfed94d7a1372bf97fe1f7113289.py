"""Complete original range ownership, family and closed-height reductions."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from carrand_source_context_v1 import Members
import build_carrand_families_v1 as families

PROFILE = PKG/'profiles/carrand_range_sources_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    paths = {k: ROOT/r['path'] for k, r in cfg['inputs'].items()}
    for k, path in paths.items():
        assert file_identity(path)['sha256'] == cfg['inputs'][k]['sha256'], k
    args = load_json(paths['arguments'])['sheets']['lp']['stageC']['args']
    assert '--extra' not in args, 'Bind promoted ranges before evaluating source'
    ruled = {int(r['range_id']): r for r in load_json(paths['ruled'])['ranges'] if r['sheet'] == 'lp'}
    api = families.source_api(paths['source'])
    district = families.districts.load_districts('lp', purpose='terrain')['district']
    frozen = {k.replace('\\', '/'): v for rows in load_json(paths['freeze'])['files'].values() for k, v in rows.items()}
    assert frozen[cfg['inputs']['district_data']['path']] == cfg['inputs']['district_data']['sha256']
    with np.load(paths['district_data'], allow_pickle=False) as f:
        assert np.array_equal(district, f['district'])
    z13 = np.load(paths['z13'], mmap_mode='r', allow_pickle=False)
    src = Members(dict(cls=(paths['partition'], 'cls'), owner=(paths['ranges'], 'owner')))
    h, w = src.shape
    assert z13.shape == (h, w)
    records = {}
    for y in range(0, h, 48):
        stop = min(h, y+48)
        raw = src.rows(stop-y)
        lo, hi = max(0, y-8), min(h, stop+8)
        # Two radius-four morphology operators: eight source rows are necessary.
        closed = ndi.grey_closing(np.asarray(z13[lo:hi]), size=(9, 9))[y-lo:stop-lo]
        yy, xx = np.nonzero(raw['cls'] == 4)
        ids = raw['owner'][yy, xx]
        bg = families.block_lookup(district, yy+y, xx, api['BLOCK'])
        fallback = np.where(np.isin(bg, api['MOUNTAIN_FAMILY_CODES']), bg, 1).astype(np.uint8)
        for rid in np.unique(ids):
            sel = ids == rid; sy, sx = yy[sel]+y, xx[sel]
            rr = ruled.get(int(rid), {})
            family = np.full(len(sy), rr['family_code'], np.uint8) if rr.get('family_code', 0) else fallback[sel]
            hist = np.bincount(family, minlength=256)
            zz = closed[yy[sel], sx]
            r = records.setdefault(int(rid), dict(range_id=int(rid), cells=0, sum_y=0, sum_x=0,
                bbox=[h, 0, w, 0], closed_z13_min=float('inf'), closed_z13_max=-float('inf'),
                family_counts=np.zeros(256, np.int64)))
            r['cells'] += len(sy); r['sum_y'] += int(sy.sum()); r['sum_x'] += int(sx.sum())
            r['bbox'] = [min(r['bbox'][0], int(sy.min())), max(r['bbox'][1], int(sy.max())+1),
                         min(r['bbox'][2], int(sx.min())), max(r['bbox'][3], int(sx.max())+1)]
            r['closed_z13_min'] = min(r['closed_z13_min'], float(zz.min()))
            r['closed_z13_max'] = max(r['closed_z13_max'], float(zz.max()))
            r['family_counts'] += hist
    src.close()
    rows = []
    for rid, r in sorted(records.items()):
        rr = ruled.get(rid, {})
        r['family_code'] = int(r['family_counts'].argmax())
        r['family_counts'] = {str(i): int(n) for i, n in enumerate(r['family_counts']) if n}
        r['centroid_yx'] = [r['sum_y']/r['cells'], r['sum_x']/r['cells']]
        r['front_bearing_deg'] = rr.get('front_bearing_deg')
        r['source_shape_built'] = rid != 0 and r['cells'] >= 20
        r['rectangle_cells'] = (r['bbox'][1]-r['bbox'][0])*(r['bbox'][3]-r['bbox'][2])
        rows.append(r)
    checks = dict(nonempty_complete_ranges=bool(rows), all_family_counts_complete=all(sum(r['family_counts'].values()) == r['cells'] for r in rows),
                  finite_complete_closed_height_reductions=all(np.isfinite([r['closed_z13_min'], r['closed_z13_max']]).all() for r in rows),
                  no_unbound_promotions=True, frozen_terrain_district=True)
    assert all(checks.values())
    dest = report.parent/'CARRAND_RANGE_SOURCES_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_shape=[h,w], ranges=rows,
        range_cells=sum(r['cells'] for r in rows), geometry_halo=8,
        scope='Whole C29 range-ID reductions, including original nine-cell grey closing and unwarped range family. Raw uplift geometry follows separately; no final source, grown terrain or carve is claimed.'))
    write_new_json(report, dict(passed=True, checks=checks, control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))


if __name__ == '__main__':
    local = Path(__file__).parent; seen = set(); queue = [Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names = [node.module] if isinstance(node, ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node, ast.Import) else []
            for name in names:
                child = local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:
                    seen.add(child); queue.append(child)
    seen.add(Path(families.districts.__file__))
    raise SystemExit(run(__file__, PROFILE, worker, extra_sources=tuple(sorted(seen))))
