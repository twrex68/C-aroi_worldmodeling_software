"""Verify exact initial support and trace whole-group 15 km fitting dependencies."""
import ast
import gc
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read
from carrand_source_context_v1 import Members
from inspect_carrand_source_support_v1 import member_crops
from verify_carrand_global_pass_support_v1 import packed_crops
from export_carrand_global_pass_release_v1 import writer
import carrand_fjord_source_v1
import cearoi_native_geom_v1 as geometry

PROFILE = PKG/'profiles/carrand_full_fit_support_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for key, ref in cfg['inputs'].items(): assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    upper = read(cfg['inputs']['upper']); post = read(cfg['inputs']['postpass']); holes = read(cfg['inputs']['holes'])
    assert read(cfg['inputs']['donor_verification'])['passed'] and read(cfg['inputs']['hole_verification'])['passed']
    for ref in (upper['payload'], post['payloads']['group'], holes['payloads']['membership']):
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    h, w = upper['native_shape']; checks = {}
    raw = Members(dict(cls=(ROOT/upper['inputs']['partition']['path'], 'cls'),
        lake=(ROOT/upper['inputs']['partition']['path'], 'lake_id'), bits=(ROOT/upper['inputs']['aux']['path'], 'protect'),
        group=(ROOT/post['payloads']['group']['path'], 'upl_group')))
    packed = Members(dict(upper=(ROOT/upper['payload']['path'], 'packed_initial_source_domain_upper'),
        holes=(ROOT/holes['payloads']['membership']['path'], 'packed_hole_enclosed')))
    same = True; total = 0
    for y in range(0, h, 47):
        count = min(47, h-y); v = raw.rows(count); b = packed.rows(count); cls = v['cls']
        held = ((v['bits'] & 191) != 0) | np.isin(cls, (0, 1, 2, 3)) | (v['lake'] > 0)
        hole = np.unpackbits(b['holes'], axis=1, count=w, bitorder='little').astype(bool)
        expected = (~held & (np.isin(cls, (4, 5, 6, 11)) | (hole & (cls == 12)))) | (v['group'] > 0)
        actual = np.unpackbits(b['upper'], axis=1, count=w, bitorder='little').astype(bool)
        same &= np.array_equal(actual, expected); total += int(actual.sum())
    raw.close(); packed.close(); checks['whole_native_exact_hole_and_upland_support_equation'] = same
    checks['whole_native_support_total_exact'] = total == upper['upper_source_domain_cells']
    targets = upper['targets']; box = targets[0]['source_rectangle_with_24_cell_buffer']
    assert all(t['source_rectangle_with_24_cell_buffer'] == box for t in targets)
    mask = packed_crops(upper['payload'], 'packed_initial_source_domain_upper', [box])[0]
    near = np.zeros_like(mask)
    for dy in range(-4, 5):
        half = int(np.sqrt(16-dy*dy)); horizontal = ndi.maximum_filter1d(mask, size=2*half+1, axis=1, mode='constant', cval=0)
        if dy < 0: near[:dy] |= horizontal[-dy:]
        elif dy > 0: near[dy:] |= horizontal[:-dy]
        else: near |= horizontal
    del horizontal
    labels, _ = ndi.label(near, np.ones((3, 3), bool)); del near
    seeds = {100: [1461, 3998], 103: [1533, 4343], 108: [1554, 4020]}
    identities = [int(labels[seeds[t['lone']][0]-box[0], seeds[t['lone']][1]-box[2]]) for t in targets]
    checks['all_three_contact_mountains_in_one_positive_group'] = len(set(identities)) == 1 and identities[0] > 0
    own = labels == identities[0]; del labels
    yy = np.flatnonzero(own.any(axis=1)); xx = np.flatnonzero(own.any(axis=0))
    bounds = [int(yy[0]+box[0]), int(yy[-1]+box[0]+1), int(xx[0]+box[2]), int(xx[-1]+box[2]+1)]
    checks['independent_monolithic_target_bounds_and_count_exact'] = all(bounds == t['dilated_group_bbox'] and int(own.sum()) == t['dilated_envelope_cells'] for t in targets)
    checks['target_component_closed_inside_known_support'] = not (own[0].any() or own[-1].any() or own[:, 0].any() or own[:, -1].any())
    own &= mask; del mask
    local_groups = member_crops(ROOT/post['payloads']['group']['path'], 'upl_group', [box])[0]
    direct = sorted(int(k) for k in np.unique(local_groups[own]) if k > 0)
    direct_counts = {int(k): int(n) for k, n in zip(*np.unique(local_groups[own & (local_groups > 0)], return_counts=True))}
    possible_source_cells = int(own.sum()); del own, local_groups; gc.collect()
    transform = geometry.NativeTransform.from_json(ROOT/cfg['inputs']['transform']['path'])
    step = float(np.mean(transform.mean_step_km()))
    sigma = max(1., 15./step); radius = int(4*sigma+.5)
    # Freeze the literal source equations being traced; this is not a new fitting rule.
    source_text = (ROOT/cfg['inputs']['driver']['path']).read_text(encoding='utf-8')
    assert 'sig_u = max(1.0, 15.0 / step)' in source_text and 'num_ = ndimage.gaussian_filter(rc_, sig_u)' in source_text
    assert radius <= 40
    records = post['groups']; graph = {}; batch = []; area = 0; batches = []
    for row in records:
        b = row['bbox']; crop = [max(0, b[0]-radius), min(h, b[1]+radius), max(0, b[2]-radius), min(w, b[3]+radius)]
        cells = (crop[1]-crop[0])*(crop[3]-crop[2]); assert cells <= 8000000
        if batch and area+cells > 8000000: batches.append(batch); batch = []; area = 0
        batch.append((row, crop)); area += cells
    if batch: batches.append(batch)
    all_complete = True
    for batch in batches:
        crops = member_crops(ROOT/post['payloads']['group']['path'], 'upl_group', [b for _, b in batch])
        for (row, b), values in zip(batch, crops):
            group = row['group']; own = values == group
            all_complete &= int(own.sum()) == row['cells']
            # Gaussian support is a square with the exact finite source radius.
            near = ndi.maximum_filter(own, size=2*radius+1, mode='constant', cval=0)
            graph[group] = sorted(int(k) for k in np.unique(values[near]) if k > 0 and k != group)
        del crops, values, own, near; gc.collect()
    checks['every_global_group_complete_in_dependency_scan'] = all_complete
    checks['all_dependency_edges_symmetric'] = all(a in graph[b] for a, neighbours in graph.items() for b in neighbours)
    reached = set(direct); front = set(direct); rounds = []
    while front:
        nxt = {b for a in front for b in graph[a]}-reached
        if nxt: rounds.append(sorted(nxt))
        reached |= nxt; front = nxt
    checks['transitive_group_dependency_closure_complete'] = all(set(graph[k]) <= reached for k in reached)
    selected = [r for r in records if r['group'] in reached]
    bounds = [min(r['bbox'][0] for r in selected), max(r['bbox'][1] for r in selected), min(r['bbox'][2] for r in selected), max(r['bbox'][3] for r in selected)]
    support = report.parent/'CARRAND_COMPLETE_FIT_GROUP_MEMBERSHIP_v1.npz'
    source = Members(dict(group=(ROOT/post['payloads']['group']['path'], 'upl_group')))
    keep = np.zeros(40009, bool); keep[list(reached)] = True; retained = 0
    with ExitStack() as stack:
        stream = writer(stack, support, 'packed_complete_fit_group_membership', (h, w//8), 'uint8')
        for y in range(0, h, 47):
            values = source.rows(min(47, h-y))['group']; own = keep[values]; retained += int(own.sum())
            stream.write(np.packbits(own, axis=1, bitorder='little').tobytes())
    source.close(); checks['complete_selected_group_cell_total_exact'] = retained == sum(r['cells'] for r in selected)
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_FULL_FIT_SUPPORT_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks={k: bool(v) for k, v in checks.items()},
        native_shape=[h, w], target_source_bbox=box, target_possible_source_cells=possible_source_cells,
        driver_native_step_km=step, source_smoothing_sigma_pixels=sigma, source_smoothing_radius_pixels=radius,
        direct_groups=direct, direct_counts_in_target=direct_counts,
        full_direct_group_cells=sum(r['cells'] for r in records if r['group'] in direct),
        transitive_groups=sorted(reached), closure_rounds=rounds, complete_group_cells=retained, complete_group_bbox=bounds,
        group_dependency_graph={str(k): v for k, v in graph.items()}, selected_group_records=selected,
        payload=dict(path=support.relative_to(ROOT).as_posix(), **file_identity(support)),
        scope='Exact whole-native source support and whole source group identities; transitive finite-support closure for the driver 15 km upland scale spread on those identities. This is source ownership, not completed numeric fields, actual prepared driver domain, growth-group closure, other post-fit operators or a fitted terrain surface. Raw stamp/margin uplift zeros still need numeric construction.'))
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
