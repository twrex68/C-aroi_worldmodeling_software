"""Retain original held-saddle geometry and prove complete finite support."""
import ast
import hashlib
import sys
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound


def digest(a):
    return hashlib.sha256(memoryview(np.ascontiguousarray(a)).cast('B')).hexdigest()


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values(): bound(ref)
    source = load_json(bound(cfg['inputs']['regional_source'])); plan = load_json(bound(cfg['inputs']['plan']))
    held = load_json(bound(cfg['inputs']['held_passes']))
    assert source['passed'] and plan['passed'] and held['passed']
    assert source['inputs']['plan'] == cfg['inputs']['plan'] and source['initial_region'] == plan['initial_region']
    b = source['native_bbox']; shape = tuple(source['native_shape'])
    with np.load(bound(source['payload']), allow_pickle=False) as f:
        a = {k: f[k] for k in ('cls', 'driver_protect', 'pass_col', 'carrand_reference_m', 'z_start')}
    before = {k: digest(v) for k, v in a.items()}
    with np.load(bound(held['payloads']['provisional']), allow_pickle=False) as f:
        provisional = f['provisional_held_pass_component'][b[0]:b[1], b[2]:b[3]].copy()
    with np.load(bound(held['payloads']['remap']), allow_pickle=False) as f:
        global_labels = f['provisional_to_final'][provisional]
    del provisional
    selected = plan['held_pass_dependencies']; labels = [r['label'] for r in selected]
    assert labels and sorted(int(v) for v in np.unique(global_labels) if v) == labels
    boxes = [r['padded_bbox'] for r in selected]
    inside = lambda box: b[0] <= box[0] < box[1] <= b[1] and b[2] <= box[2] < box[3] <= b[3]
    overlaps = lambda box: b[0] < box[1] and b[1] > box[0] and b[2] < box[3] and b[3] > box[2]
    checks = dict(all_registered_passes_present=True,
                  complete_padded_effect_support=all(inside(bb) for bb in boxes),
                  all_external_pass_effects_disjoint=not any(overlaps(r['padded_bbox']) for r in held['components'] if r['label'] not in labels),
                  every_held_candidate_exact=np.array_equal(np.isin(a['cls'], (7, 9)) & a['driver_protect'] & ~a['pass_col'], global_labels > 0))
    assert all(checks.values()), checks
    path = bound(cfg['inputs']['driver']); text = path.read_text(encoding='utf-8'); tree = ast.parse(text)
    nodes = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id.startswith('PASS_') for target in node.targets for t in ([target] if isinstance(target, ast.Name) else (target.elts if isinstance(target, ast.Tuple) else []))):
            nodes.append(node)
        if isinstance(node, ast.FunctionDef) and node.name in ('_smooth01', '_grid_graph', '_geodesic', 'pass_geometry'):
            nodes.append(node)
    env = dict(np=np, ndimage=ndimage, S8_=np.ones((3, 3), bool))
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), env)
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    nt = SGEO.sheet_geom('lp', 7572, 8192)
    geometry = env['pass_geometry'](a['cls'], a['driver_protect'], a['pass_col'], a['carrand_reference_m'], a['z_start'], nt, b[0], b[2])
    # A second origin and enclosing rectangle must give identical global frames.
    # Keep all candidates and all 36-cell support rectangles in original order.
    rb = [min(x[0] for x in boxes)-1, max(x[1] for x in boxes)+1, min(x[2] for x in boxes)-1, max(x[3] for x in boxes)+1]
    assert inside(rb)
    sl = (slice(rb[0]-b[0], rb[1]-b[0]), slice(rb[2]-b[2], rb[3]-b[2]))
    replay = env['pass_geometry'](a['cls'][sl], a['driver_protect'][sl], a['pass_col'][sl], a['carrand_reference_m'][sl], a['z_start'][sl], nt, rb[0], rb[2])
    checks['both_contexts_have_every_component'] = len(geometry) == len(replay) == len(labels)
    arrays = {}; records = []
    def equivalent(left, right):
        if isinstance(left, np.ndarray): return isinstance(right, np.ndarray) and left.dtype == right.dtype and np.array_equal(left, right, equal_nan=True)
        if isinstance(left, list): return isinstance(right, list) and len(left) == len(right) and all(equivalent(x, y) for x, y in zip(left, right))
        if isinstance(left, dict): return left.keys() == right.keys() and all(equivalent(left[k], right[k]) for k in left)
        if isinstance(left, float) and np.isnan(left): return isinstance(right, float) and np.isnan(right)
        return left == right
    for row, other, expected in zip(geometry, replay, selected):
        label = expected['label']; local = global_labels[row['bs']][row['cx0']]
        checks[f'pass_{label}_global_identity_exact'] = bool((local == label).all()) and len(local) == expected['cells']
        checks[f'pass_{label}_full_padded_bbox_exact'] = row['bbox'] == expected['padded_bbox']
        checks[f'pass_{label}_alternate_context_exact'] = row.keys() == other.keys() and all(equivalent(row[k], other[k]) for k in row if k != 'bs')
        meta = dict(global_label=label, fields={}, metadata={})
        for key, value in row.items():
            if key == 'bs': continue
            if isinstance(value, np.ndarray):
                name = f'pass_{label:03d}_{key}'; arrays[name] = value; meta['fields'][key] = name
            elif isinstance(value, list) and value and all(isinstance(v, np.ndarray) for v in value):
                names = []
                for i, v in enumerate(value):
                    name = f'pass_{label:03d}_{key}_{i}'; arrays[name] = v; names.append(name)
                meta['fields'][key] = names
            else:
                meta['metadata'][key] = value.item() if isinstance(value, np.generic) else value
        records.append(meta)
    checks['source_fields_unchanged'] = all(digest(a[k]) == value for k, value in before.items())
    payload = report.parent/'CARRAND_HELD_REGION_GEOMETRY_v1.npz'
    with payload.open('xb') as f: np.savez_compressed(f, **arrays)
    fields = {k: dict(shape=list(v.shape), dtype=v.dtype.str, sha256=digest(v)) for k, v in arrays.items()}
    with np.load(payload, allow_pickle=False) as f:
        checks['all_saved_geometry_arrays_exact'] = set(f.files) == set(arrays) and all(digest(f[k]) == fields[k]['sha256'] for k in arrays)
    dest = report.parent/'CARRAND_HELD_REGION_GEOMETRY_v1.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks={k: bool(v) for k, v in checks.items()}, inputs=cfg['inputs'],
                   initial_region=plan['initial_region'], native_bbox=b, alternate_context_bbox=rb, records=records, fields=fields,
                   held_candidates=len(geometry), shaped=sum(r['skip'] is None for r in geometry),
                   skipped={str(reason): sum(r['skip'] == reason for r in geometry) for reason in sorted({r['skip'] for r in geometry if r['skip']})},
                   payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
                   full_driver_prepared=False, saddle_heights_applied=False, actual_growth_ownership_verified=False, terrain_grown=False,
                   scope='Original D47 held-pass geometry retained, including every mask, distance, control height, crest, spur, rim and approach zone. A second enclosing rectangle reproduces every frame value exactly. Seeded saddle start, donor coefficients, protection changes, complete post-saddle ownership and downstream preparation remain unapplied.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
