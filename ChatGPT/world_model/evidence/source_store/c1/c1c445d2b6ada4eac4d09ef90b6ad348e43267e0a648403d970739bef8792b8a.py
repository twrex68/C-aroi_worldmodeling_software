"""Resolve full source-pass nearest upland donors and retain post-pass groups."""
import ast
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
from inspect_carrand_source_support_v1 import member_crops
from export_carrand_global_pass_release_v1 import writer
from export_carrand_global_upland_groups_v1 import accumulate

PROFILE = PKG/'profiles/carrand_global_pass_donors_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for key, ref in cfg['inputs'].items(): assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    groups = read(cfg['inputs']['groups']); release = read(cfg['inputs']['release'])
    assert read(cfg['inputs']['groups_verified'])['passed'] and read(cfg['inputs']['release_verified'])['passed']
    for doc in (groups, release):
        for ref in doc['payloads'].values(): assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    h, w = groups['native_shape']; lut = arrays(release['payloads']['classification'])
    components = [r for r in release['components'] if r['source_pass_col']]
    boxes = [[max(0, r['bbox'][0]-128), min(h, r['bbox'][1]+128), max(0, r['bbox'][2]-128), min(w, r['bbox'][3]+128)] for r in components]
    crop_cells = sum((b[1]-b[0])*(b[3]-b[2]) for b in boxes); assert crop_cells <= 4100000
    crops = {key: member_crops(ROOT/groups['payloads'][key]['path'], 'upl_'+key, boxes) for key in ('type', 'group')}
    labels = member_crops(ROOT/release['payloads']['provisional']['path'], 'provisional_pass_component', boxes)
    indices = []; donors = []; types = []; gids = []; pids = []; distances = []; rows = []
    for r, b, t, g, raw in zip(components, boxes, crops['type'], crops['group'], labels):
        own = lut['provisional_to_final'][raw] == r['label']; yy, xx = np.nonzero(own)
        assert len(yy) == r['px'] and not bool((t[own] > 0).any())
        distance, nearest = ndi.distance_transform_edt(t == 0, return_indices=True)
        ny, nx = nearest[:, yy, xx]; gy, gx = yy+b[0], xx+b[2]
        omitted = np.full(len(yy), np.inf)
        for valid, values in ((b[0] > 0, yy+1), (b[1] < h, b[1]-b[0]-yy),
                              (b[2] > 0, xx+1), (b[3] < w, b[3]-b[2]-xx)):
            if valid: omitted = np.minimum(omitted, values)
        margin = omitted-distance[own]
        assert bool(np.all(margin > 0)) and bool(np.all(t[ny, nx] > 0)), ('incomplete donor support', r['label'])
        d2 = (ny-yy)**2+(nx-xx)**2
        indices.append(gy.astype(np.int64)*w+gx); donors.append((ny.astype(np.int64)+b[0])*w+nx+b[2])
        types.append(t[ny, nx]); gids.append(g[ny, nx]); pids.append(np.full(len(yy), r['label'], np.uint16)); distances.append(d2.astype(np.int32))
        rows.append(dict(label=r['label'], cells=len(yy), bbox=r['bbox'], oracle_bbox=b,
            maximum_donor_distance_pixels=float(distance[own].max()), minimum_omitted_donor_clearance_pixels=float(margin.min()),
            donor_groups=np.unique(g[ny, nx]).astype(int).tolist()))
    a = dict(native_index=np.concatenate(indices), donor_native_index=np.concatenate(donors),
        upl_type=np.concatenate(types), upl_group=np.concatenate(gids), pass_component=np.concatenate(pids), distance_squared=np.concatenate(distances))
    order = np.argsort(a['native_index']); a = {k: v[order] for k, v in a.items()}
    assert np.all(np.diff(a['native_index']) > 0)
    del crops, labels, distance, nearest
    sparse = report.parent/'CARRAND_GLOBAL_PASS_DONORS_v1.npz'
    with sparse.open('xb') as f: np.savez_compressed(f, **a)
    outputs = {k: report.parent/('CARRAND_GLOBAL_POSTPASS_UPLAND_'+k.upper()+'_v1.npz') for k in ('type', 'group')}
    source = Members({k: (ROOT/groups['payloads'][k]['path'], 'upl_'+k) for k in ('type', 'group')})
    records = {}
    with ExitStack() as stack:
        streams = {k: writer(stack, path, 'upl_'+k, (h, w), 'uint8' if k == 'type' else 'uint16') for k, path in outputs.items()}
        for y in range(0, h, 43):
            stop = min(h, y+43); data = {k: v.copy() for k, v in source.rows(stop-y).items()}
            lo, hi = np.searchsorted(a['native_index'], [y*w, stop*w]); local = a['native_index'][lo:hi]-y*w
            for k in ('type', 'group'):
                data[k].ravel()[local] = a['upl_'+k][lo:hi]; streams[k].write(data[k].tobytes())
            accumulate(records, data['group'], data['type'], y)
    source.close(); total = sum(r['cells'] for r in records.values())
    checks = dict(all_released_source_components_complete=len(rows) == release['released_components'],
        all_released_source_cells_retained=len(a['native_index']) == sum(r['px'] for r in components),
        every_possible_omitted_donor_strictly_farther=all(r['minimum_omitted_donor_clearance_pixels'] > 0 for r in rows),
        postpass_cell_count_exact=total == groups['prepass_upland_cells']+len(a['native_index']))
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_GLOBAL_POSTPASS_UPLAND_GROUPS_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_shape=[h, w],
        released_components=len(rows), released_cells=len(a['native_index']), postpass_upland_cells=total,
        minimum_omitted_donor_clearance_pixels=min(r['minimum_omitted_donor_clearance_pixels'] for r in rows),
        maximum_donor_distance_pixels=max(r['maximum_donor_distance_pixels'] for r in rows), components=rows,
        group_count=len(records), groups=[records[k] for k in sorted(records)],
        payloads={k: dict(path=p.relative_to(ROOT).as_posix(), **file_identity(p)) for k, p in dict(outputs, donors=sparse).items()},
        scope='Original index-space Euclidean nearest-positive-upland donor for every released source-pass cell. Strict omitted-support separation certifies complete donor context. Whole post-pass type/group arrays retained; donor numeric fields, actual driver fit exclusions and height fitting remain pending.'))
    write_new_json(report, dict(passed=True, control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))


if __name__ == '__main__':
    roots = (Path(__file__).parent, ROOT/'v3_new_world/modeling/scripts'); seen = set(); queue = [Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names = [node.module] if isinstance(node, ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node, ast.Import) else []
            for name in names:
                child = next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()), None)
                if child is not None and child not in seen: seen.add(child); queue.append(child)
    raise SystemExit(run(__file__, PROFILE, worker, extra_sources=tuple(sorted(seen))))
