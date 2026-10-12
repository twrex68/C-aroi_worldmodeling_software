"""Replay original island cell predicates over every retained native cell."""
import ast
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
from verify_carrand_global_pass_support_v1 import packed_crops

PROFILE = PKG/'profiles/carrand_global_upland_eligibility_verified_v1.json'


def source_predicates(path):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    legacy = next(n for n in ast.walk(tree) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'cells' for t in n.targets)
                  and ast.unparse(n.value) == 'm & free_[sl] & np.isin(cls[sl], (6, 8, 9, 11, 12))')
    loop = next(n for n in ast.walk(tree) if isinstance(n, ast.For) and ast.unparse(n.iter) == "ic18['contract']")
    start = next(i for i, n in enumerate(loop.body) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'cells' for t in n.targets))
    selected = loop.body[start:start+4]
    assert ast.unparse(selected[-1]).startswith('if a.island_contract_keep_fjord:')
    threshold = next(n for n in loop.body[start+4:] if isinstance(n, ast.If))
    assert ast.unparse(threshold.test) == 'int(cells.sum()) < 3'
    return tuple(compile(ast.Module(nodes, []), str(path)+'['+name+']', 'exec')
                 for name, nodes in (('legacy-cell-predicate', [legacy]), ('contract-cell-predicate', selected)))


def worker(report):
    cfg = load_json(PROFILE)
    for key, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    result = read(cfg['inputs']['eligibility']); release = read(cfg['inputs']['release']); land = read(cfg['inputs']['land'])
    for doc in (result, release, land):
        for ref in doc['payloads'].values():
            assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    rmap = arrays(result['payloads']['remap']); lmap = arrays(land['payloads']['nonmain_land'])['provisional_to_final']
    source = Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'], 'cls'), lake_id=(ROOT/cfg['inputs']['partition']['path'], 'lake_id'),
        protect=(ROOT/cfg['inputs']['aux']['path'], 'protect'), district=(ROOT/cfg['inputs']['districts']['path'], 'lp'),
        body=(ROOT/land['payloads']['provisional_labels']['path'], 'provisional_land_component'),
        legacy=(ROOT/result['payloads']['provisional_legacy']['path'], 'provisional_legacy_land_component')))
    bits = Members(dict(actual=(ROOT/result['payloads']['prepass_upland']['path'], 'packed_prepass_upland'),
        lower=(ROOT/release['payloads']['lower']['path'], 'packed_upland_lower'),
        upper=(ROOT/release['payloads']['upper']['path'], 'packed_upland_upper')))
    regions = []
    for key in cfg['region_inputs']:
        d = read(cfg['inputs'][key]); a = arrays(d['payload']); regions.append((d['region']['native_bbox'], a['m'] > .01)); del a
    legacy_code, contract_code = source_predicates(ROOT/cfg['inputs']['source']['path'])
    h, w = result['native_shape']; n = len(rmap['eligible_contract_body'])
    cnt = np.zeros(n, np.int64); fc = cnt.copy(); rc = cnt.copy(); lc = np.zeros(len(rmap['legacy_free_cells']), np.int64)
    exact = valid = subset = True; count = additions = removals = 0
    for y in range(0, h, 47):
        length = min(47, h-y); v = source.rows(length); packed = bits.rows(length); cls = v['cls']
        body = lmap[v['body']]; legacy = rmap['provisional_to_final'][v['legacy']]
        wet = np.isin(cls, (0, 1, 2)) | (v['lake_id'] > 0)
        protect = ((v['protect'] & np.uint8(0xbf)) > 0) | np.isin(cls, (0, 1, 2, 3)) | (v['lake_id'] > 0)
        free = ~wet & ~protect & ~np.isin(cls, (4, 5))
        fjord = free & (v['district'] > 0) & np.isin(cls, (6, 8, 9, 11, 12))
        regional = np.zeros(cls.shape, bool)
        for b, mask in regions:
            lo, hi = max(y, b[0]), min(y+length, b[1])
            if lo < hi: regional[lo-y:hi-y, b[2]:b[3]] |= mask[lo-b[0]:hi-b[0]]
        regional &= free & ~fjord & np.isin(cls, (6, 8, 9, 12))
        upl = np.where(fjord, 1, np.where(regional, 2, 0)).astype(np.uint8)
        groups = np.where(regional, 40001, 0).astype(np.int32)
        env = dict(np=np, m=np.ones(cls.shape, bool), sl=(slice(None), slice(None)), free_=free, cls=cls,
            protect=protect, upl_type=upl, upl_group=groups, REGION_GROUP0=40000,
            a=SimpleNamespace(island_contract_keep_fjord=True))
        exec(contract_code, env); all_contract_cells = env['cells']
        cnt += np.bincount(body[all_contract_cells], minlength=n)
        fc += np.bincount(body[fjord], minlength=n); rc += np.bincount(body[regional], minlength=n)
        env['m'] = np.ones(cls.shape, bool); exec(legacy_code, env); all_legacy_cells = env['cells']
        lc += np.bincount(legacy[all_legacy_cells], minlength=len(lc))
        env['m'] = rmap['build_legacy_component'][legacy]; exec(legacy_code, env); legacy_cells = env['cells'].copy()
        env['m'] = rmap['build_contract_body'][body]; exec(contract_code, env); contract_cells = env['cells']
        lower = np.unpackbits(packed['lower'], axis=1, count=w, bitorder='little').astype(bool)
        upper = np.unpackbits(packed['upper'], axis=1, count=w, bitorder='little').astype(bool)
        actual = np.unpackbits(packed['actual'], axis=1, count=w, bitorder='little').astype(bool)
        expected = lower | legacy_cells | contract_cells
        exact &= np.array_equal(actual, expected); valid &= np.array_equal(legacy > 0, ~wet)
        subset &= not bool((lower & ~actual).any() or (actual & ~upper).any())
        count += int(actual.sum()); additions += int((actual & ~lower).sum()); removals += int((upper & ~actual).sum())
    source.close(); bits.close()
    checks = dict(all_native_bits_equal_original_island_cell_predicates=exact,
        legacy_labels_cover_exact_original_land=valid, whole_native_membership_inside_bounds=subset,
        original_contract_candidate_counts_exact=np.array_equal(cnt, rmap['contract_candidate_cells']),
        original_fjord_and_region_exclusions_exact=np.array_equal(fc, rmap['fjord_cells']) and np.array_equal(rc, rmap['regional_cells']),
        original_legacy_free_cell_counts_exact=np.array_equal(lc, rmap['legacy_free_cells']),
        original_contract_three_cell_threshold_exact=np.array_equal(rmap['build_contract_body'], rmap['eligible_contract_body'] & (cnt >= 3)),
        total_and_added_removed_counts_exact=(count, additions, removals) == (result['prepass_upland_cells'], result['island_cells_added_to_guaranteed_support'], result['false_possible_cells_removed']))
    inv = read(cfg['inputs']['inventory']); eligible = np.zeros(n, bool)
    for row in inv['islands']:
        if row.get('sheet') == 'lp' and row.get('body') is not None: eligible[int(row['body'])] = bool(row.get('eligible'))
    checks['all_inventory_eligibility_flags_exact'] = np.array_equal(eligible, rmap['eligible_contract_body'])
    cores = [read(cfg['inputs'][key]) for key in ('carried_1', 'carried_2')]
    windows = packed_crops(result['payloads']['prepass_upland'], 'packed_prepass_upland', [r['bbox'] for r in cores])
    for r, positive in zip(cores, windows):
        a = arrays(r['payload'])
        checks[r['id']+'_actual_C29_positive_membership_exact'] = np.array_equal(positive, (a['upl_type'] > 0) & ~a['pass_col'])
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_GLOBAL_UPLAND_ELIGIBILITY_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_cells=h*w,
        positive_prepass_upland_cells=count, added_island_cells=additions, false_possible_cells_removed=removals,
        scope='Every retained membership bit and original island selection predicate replayed with an independent 47-row scan, complete component thresholds and actual saved C29 core comparisons. This verifies positive membership, not numeric island recipes, their selected types/fit groups or terrain heights.'))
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
    raise SystemExit(run(__file__, PROFILE, worker, extra_sources=tuple(sorted(seen))))
