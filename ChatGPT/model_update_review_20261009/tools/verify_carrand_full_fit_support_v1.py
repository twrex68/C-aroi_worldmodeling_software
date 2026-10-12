"""Independent chessboard-distance oracle for finite Gaussian group support."""
import ast
import gc
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read
from carrand_source_context_v1 import Members
from inspect_carrand_source_support_v1 import member_crops

PROFILE = PKG/'profiles/carrand_full_fit_support_verified_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for key, ref in cfg['inputs'].items(): assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    doc = read(cfg['inputs']['support']); post = read(doc['inputs']['postpass'])
    ref = post['payloads']['group']; assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    assert file_identity(ROOT/doc['payload']['path'])['sha256'] == doc['payload']['sha256']
    h, w = doc['native_shape']; radius = doc['source_smoothing_radius_pixels']
    records = post['groups']; ids = [r['group'] for r in records]; batches = []; batch = []; area = 0
    for row in reversed(records):
        b = row['bbox']; box = [max(0, b[0]-radius), min(h, b[1]+radius), max(0, b[2]-radius), min(w, b[3]+radius)]
        cells = (box[1]-box[0])*(box[3]-box[2]); assert cells <= 8000000
        if batch and area+cells > 8000000: batches.append(batch); batch = []; area = 0
        batch.append((row, box)); area += cells
    if batch: batches.append(batch)
    oracle = {}; exact = True
    for batch in batches:
        crops = member_crops(ROOT/ref['path'], 'upl_group', [b for _, b in batch])
        for (row, box), values in zip(batch, crops):
            distance = ndi.distance_transform_cdt(values != row['group'], metric='chessboard')
            near = (distance >= 0) & (distance <= radius)
            oracle[row['group']] = sorted(int(k) for k in np.unique(values[near]) if k > 0 and k != row['group'])
            exact &= oracle[row['group']] == doc['group_dependency_graph'][str(row['group'])]
        del crops, values, distance, near; gc.collect()
    checks = dict(all_179_group_neighbour_sets_match_independent_distance_oracle=exact and len(oracle) == 179)
    positions = {k: i for i, k in enumerate(ids)}; graph = np.eye(len(ids), dtype=bool)
    for k, neighbours in oracle.items(): graph[positions[k], [positions[v] for v in neighbours]] = True
    count, labels = connected_components(csr_matrix(graph), directed=False)
    used = np.unique(labels[[positions[k] for k in doc['direct_groups']]])
    selected = [k for k, label in zip(ids, labels) if label in used]
    checks['independent_graph_components_reproduce_transitive_closure'] = selected == doc['transitive_groups']
    checks['graph_is_symmetric'] = np.array_equal(graph, graph.T)
    keep = np.zeros(40009, bool); keep[selected] = True
    raw = Members(dict(group=(ROOT/ref['path'], 'upl_group')))
    packed = Members(dict(mask=(ROOT/doc['payload']['path'], 'packed_complete_fit_group_membership')))
    same = True; retained = 0
    for y in range(0, h, 53):
        n = min(53, h-y); expected = keep[raw.rows(n)['group']]
        actual = np.unpackbits(packed.rows(n)['mask'], axis=1, count=w, bitorder='little').astype(bool)
        same &= np.array_equal(actual, expected); retained += int(actual.sum())
    raw.close(); packed.close()
    checks['every_saved_complete_fit_membership_bit_exact'] = same
    checks['complete_fit_cell_total_exact'] = retained == doc['complete_group_cells']
    selected_rows = [r for r in records if r['group'] in selected]
    bounds = [min(r['bbox'][0] for r in selected_rows), max(r['bbox'][1] for r in selected_rows),
              min(r['bbox'][2] for r in selected_rows), max(r['bbox'][3] for r in selected_rows)]
    checks['complete_fit_bounds_exact'] = bounds == doc['complete_group_bbox']
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_FULL_FIT_SUPPORT_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks={k: bool(v) for k, v in checks.items()},
        all_groups=len(ids), whole_graph_components=count, direct_groups=len(doc['direct_groups']),
        transitive_groups=len(selected), complete_source_group_cells=retained,
        scope='Every global source-group smoothing neighbour checked by chessboard distance, independent sparse-graph connectivity and every retained native membership bit. Closes the source-identity 15 km spread dependency graph only; actual driver-domain exclusions, other operators, numeric fields and growth remain.'))
    write_new_json(report, dict(passed=True, control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))


if __name__ == '__main__':
    local = Path(__file__).parent; seen = set(); queue = [Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names = [node.module] if isinstance(node, ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node, ast.Import) else []
            for name in names:
                child = local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen: seen.add(child); queue.append(child)
    raise SystemExit(run(__file__, PROFILE, worker, extra_sources=tuple(sorted(seen))))
