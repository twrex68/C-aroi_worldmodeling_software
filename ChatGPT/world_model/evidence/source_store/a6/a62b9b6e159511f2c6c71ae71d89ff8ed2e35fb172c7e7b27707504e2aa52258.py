"""Independent nearest-neighbour oracle and post-pass retained-array checks."""
import ast
import gc
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
from inspect_carrand_source_support_v1 import member_crops

PROFILE = PKG/'profiles/carrand_global_pass_donors_verified_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for key, ref in cfg['inputs'].items(): assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    post = read(cfg['inputs']['postpass']); pre = read(post['inputs']['groups']); release = read(post['inputs']['release'])
    for doc in (post, pre, release):
        for ref in doc['payloads'].values(): assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    a = arrays(post['payloads']['donors']); h, w = post['native_shape']; checks = {}
    boxes = [[max(0, r['bbox'][0]-160), min(h, r['bbox'][1]+160), max(0, r['bbox'][2]-160), min(w, r['bbox'][3]+160)] for r in post['components']]
    crops = {k: member_crops(ROOT/pre['payloads'][k]['path'], 'upl_'+k, boxes) for k in ('type', 'group')}
    nearest = same_context = copied = omitted_far = True; minimum_clearance = np.inf
    for row, b, t, g in zip(post['components'], boxes, crops['type'], crops['group']):
        selected = a['pass_component'] == row['label']; index = a['native_index'][selected]; donor = a['donor_native_index'][selected]
        yy, xx = np.divmod(index, w); ny, nx = np.divmod(donor, w)
        positive = np.column_stack(np.nonzero(t)); points = np.column_stack((yy-b[0], xx-b[2]))
        tree = cKDTree(positive); distance, _ = tree.query(points, k=1, workers=1)
        d2 = (yy-ny)**2+(xx-nx)**2
        nearest &= bool(np.all(np.abs(distance**2-d2) < 1e-8)) and np.array_equal(d2, a['distance_squared'][selected])
        omitted = np.full(len(yy), np.inf)
        for valid, values in ((b[0] > 0, yy-b[0]+1), (b[1] < h, b[1]-yy), (b[2] > 0, xx-b[2]+1), (b[3] < w, b[3]-xx)):
            if valid: omitted = np.minimum(omitted, values)
        minimum_clearance = min(minimum_clearance, float((omitted-distance).min())); omitted_far &= bool(np.all(omitted > distance))
        _, indices = ndi.distance_transform_edt(t == 0, return_indices=True)
        dy, dx = indices[:, yy-b[0], xx-b[2]]
        same_context &= np.array_equal(donor, (dy.astype(np.int64)+b[0])*w+dx+b[2])
        copied &= np.array_equal(a['upl_type'][selected], t[ny-b[0], nx-b[2]]) and np.array_equal(a['upl_group'][selected], g[ny-b[0], nx-b[2]])
    checks['every_donor_has_independently_nearest_distance'] = nearest
    checks['every_donor_and_tie_replays_with_larger_context'] = same_context
    checks['every_donor_type_and_group_matches_source'] = copied
    checks['every_omitted_candidate_is_strictly_farther'] = omitted_far
    del crops, positive, tree, indices, t, g; gc.collect()
    remap = arrays(release['payloads']['classification'])
    source = Members(dict(pre_type=(ROOT/pre['payloads']['type']['path'], 'upl_type'),
        pre_group=(ROOT/pre['payloads']['group']['path'], 'upl_group'),
        post_type=(ROOT/post['payloads']['type']['path'], 'upl_type'),
        post_group=(ROOT/post['payloads']['group']['path'], 'upl_group'),
        labels=(ROOT/release['payloads']['provisional']['path'], 'provisional_pass_component')))
    exact = membership = True; count = 0; group_counts = np.zeros(40009, np.int64)
    for y in range(0, h, 47):
        stop = min(h, y+47); v = source.rows(stop-y); lo, hi = np.searchsorted(a['native_index'], [y*w, stop*w])
        indices = a['native_index'][lo:hi]-y*w; selected = np.zeros(v['pre_type'].shape, bool); selected.ravel()[indices] = True
        labels = remap['provisional_to_final'][v['labels']]; expected = remap['released_final_id'][labels]
        membership &= np.array_equal(selected, expected) and np.array_equal(labels.ravel()[indices], a['pass_component'][lo:hi])
        for key in ('type', 'group'):
            predicted = v['pre_'+key].copy(); predicted.ravel()[indices] = a['upl_'+key][lo:hi]
            exact &= np.array_equal(predicted, v['post_'+key])
        count += int((v['post_type'] > 0).sum()); group_counts += np.bincount(v['post_group'].ravel(), minlength=40009)
    source.close()
    checks['all_and_only_released_pass_cells_changed'] = membership
    checks['every_postpass_type_and_group_bit_exact'] = exact
    checks['postpass_positive_total_exact'] = count == post['postpass_upland_cells']
    checks['every_postpass_group_count_exact'] = all(group_counts[r['group']] == r['cells'] for r in post['groups'])
    for key in ('carried_1', 'carried_2'):
        row = read(cfg['inputs'][key]); core = arrays(row['payload']); b = row['bbox']
        yy, xx = np.nonzero(core['pass_col']); index = (yy.astype(np.int64)+b[0])*w+xx+b[2]
        j = np.searchsorted(a['native_index'], index)
        checks[key+'_saved_pass_donor_coordinates_exact'] = np.array_equal(a['native_index'][j], index) and np.array_equal(
            a['donor_native_index'][j], core['pass_donor_y'][yy, xx].astype(np.int64)*w+core['pass_donor_x'][yy, xx])
        checks[key+'_saved_pass_ownership_exact'] = np.array_equal(a['upl_type'][j], core['upl_type'][yy, xx]) and np.array_equal(a['upl_group'][j], core['upl_group'][yy, xx])
        del core
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_GLOBAL_PASS_DONORS_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks={k: bool(v) for k, v in checks.items()},
        released_cells=len(a['native_index']), released_components=post['released_components'],
        minimum_independent_omitted_support_clearance_pixels=minimum_clearance,
        scope='All source-pass donors independently nearest by KD-tree, exact EDT tie replay on enlarged support, every post-pass cell and both saved original C29 cores. Numeric donor values and full driver fitting are still separate.'))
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
