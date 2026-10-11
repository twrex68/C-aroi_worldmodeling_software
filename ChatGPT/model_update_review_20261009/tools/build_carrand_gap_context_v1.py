"""Certify unrestricted nearest ranges for the seven native pilot gaps."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_source_context_v1 as context
import build_carrand_families_v1 as families
import inspect_carrand_source_support_v1 as reader
import inventory_carrand_v4 as inventory
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_gap_context_v1.json'


def worker(report):
    cfg = load_json(PROFILE); paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    raw = load_json(paths['context']); holes = load_json(paths['holes']); geom = load_json(paths['provinces'])
    h, w = raw['native_shape']; dy, dx = geom['dy_km'], geom['dx_km']
    points = []
    for win in holes['windows']:
        a = families.payload(win); yy, xx = np.nonzero(a['hole_enclosed'])
        points.extend([dict(window=win['id'], y=int(y+win['bbox'][0]), x=int(x+win['bbox'][2]),
            gap_component=int(a['source_hole_component'][y, x])) for y, x in zip(yy, xx)])
    if len(points) != 7:
        raise ValueError('This bounded scope requires exactly the seven registered gaps')
    best = np.full(len(points), np.inf); ranges = {}
    source = context.Members({'cls': (paths['partition'], 'cls'), 'owner': (paths['ranges'], 'owner')})
    for y0 in range(0, h, 64):
        a = source.rows(min(64, h-y0)); yy, xx = np.nonzero(a['cls'] == 4); yy += y0
        own = a['owner'][yy-y0, xx]
        for rid in np.unique(own):
            mask = own == rid; y, x = yy[mask], xx[mask]; rid = int(rid)
            b = [int(y.min()), int(y.max()+1), int(x.min()), int(x.max()+1)]
            if rid not in ranges:
                ranges[rid] = dict(range_id=rid, cells=0, bbox=b)
            r = ranges[rid]; r['cells'] += len(y); old = r['bbox']
            r['bbox'] = [min(old[0], b[0]), max(old[1], b[1]), min(old[2], b[2]), max(old[3], b[3])]
        if len(yy):
            for i, p in enumerate(points):
                squared = ((yy-p['y'])*dy)**2 + ((xx-p['x'])*dx)**2
                best[i] = min(best[i], float(squared.min()))
    source.close(); distances = np.sqrt(best)
    pad_y = int(np.ceil(distances.max()/dy))+2; pad_x = int(np.ceil(distances.max()/dx))+2
    b = [max(0, min(p['y'] for p in points)-pad_y), min(h, max(p['y'] for p in points)+pad_y+1),
         max(0, min(p['x'] for p in points)-pad_x), min(w, max(p['x'] for p in points)+pad_x+1)]
    if (b[1]-b[0])*(b[3]-b[2]) > 2_000_000:
        raise ValueError('Certified EDT exceeds this bounded scope')
    cls = reader.member_crops(paths['partition'], 'cls', [b])[0]
    owner = reader.member_crops(paths['ranges'], 'owner', [b])[0]
    d, (iy, ix) = ndi.distance_transform_edt(cls != 4, sampling=(dy, dx), return_indices=True)
    checks = []; used = set()
    for p, expected in zip(points, distances):
        y, x = p['y']-b[0], p['x']-b[2]; ny, nx = int(iy[y, x]), int(ix[y, x])
        omitted = min((p['y']-b[0]+1)*dy if b[0] else np.inf,
            (b[1]-p['y'])*dy if b[1] < h else np.inf,
            (p['x']-b[2]+1)*dx if b[2] else np.inf,
            (b[3]-p['x'])*dx if b[3] < w else np.inf)
        rid = int(owner[ny, nx]); used.add(rid)
        local = cls[y-40:y+41, x-40:x+41]
        no_local_range = local.shape == (81, 81) and not np.any(local == 4)
        p.update(nearest_y=ny+b[0], nearest_x=nx+b[2], range_id=rid,
            distance_km=float(d[y, x]), nearest_possible_omitted_km=float(omitted),
            no_range_within_gaussian_support_40px=bool(no_local_range))
        checks.append(dict(check=f"gap_{p['y']}_{p['x']}_unrestricted", passed=bool(
            abs(d[y, x]-expected) <= 1e-10 and omitted > d[y, x] and no_local_range and rid > 0)))
    for k, p in paths.items():
        checks.append(dict(check='unchanged_'+k, passed=file_identity(p)['sha256'] == cfg['inputs'][k]['sha256']))
    out = report.with_name('CARRAND_GAP_CONTEXT_v1.json')
    write_new_json(out, dict(inputs=cfg['inputs'], points=points, native_shape=[h, w], dy_km=dy, dx_km=dx,
        complete_range_bounds=[ranges[r] for r in sorted(used)], certified_edt_bbox=b, checks=checks,
        scope='Global range-cell scan and unrestricted nearest source, before gap height/carving evaluation.',
        terrain_adopted=False, fresh_stage_c_complete=False))
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks,
        context=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker, extra_sources=(Path(context.__file__),
        Path(families.__file__), Path(reader.__file__), Path(inventory.__file__))))
