"""Independent priority reconstruction of whole-native pre-pass fitting groups."""
import ast
import gc
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
from inspect_carrand_source_support_v1 import member_crops
from carrand_fjord_source_v1 import metric_rows

PROFILE = PKG/'profiles/carrand_global_upland_groups_verified_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for key, ref in cfg['inputs'].items(): assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    groups = read(cfg['inputs']['groups']); refs = groups['inputs']
    docs = {k: read(refs[k]) for k in ('land', 'lones', 'eligibility', 'recipes', 'fjord_geometry')}
    assert read(cfg['inputs']['island_verification'])['passed']
    for doc in (groups, docs['land'], docs['lones'], docs['eligibility']):
        for ref in doc['payloads'].values(): assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    rules = arrays(docs['eligibility']['payloads']['remap']); recipes = arrays(docs['recipes']['payload'])
    landmap = arrays(docs['land']['payloads']['nonmain_land'])['provisional_to_final']
    lonemap = arrays(docs['lones']['payloads']['accepted_membership'])
    regions = []
    for row in groups['region_order']:
        name = 'region_'+row['id'].lower().replace('-', ''); reg = read(refs[name]); arr = arrays(reg['payload'])
        regions.append((reg['region'], arr['m'])); del arr
    h, w = groups['native_shape']
    gy, gx = metric_rows(ROOT/refs['transform']['path'], ROOT/refs['erosion_metric']['path'], (h, w))
    axis = docs['fjord_geometry']['axis']; assert axis['axis'] == [0., 1.]
    sources = Members(dict(cls=(ROOT/refs['partition']['path'], 'cls'), lake=(ROOT/refs['partition']['path'], 'lake_id'),
        bits=(ROOT/refs['aux']['path'], 'protect'), district=(ROOT/refs['districts']['path'], 'lp'),
        body=(ROOT/docs['land']['payloads']['provisional_labels']['path'], 'provisional_land_component'),
        legacy=(ROOT/docs['eligibility']['payloads']['provisional_legacy']['path'], 'provisional_legacy_land_component'),
        lone=(ROOT/docs['lones']['payloads']['provisional_labels']['path'], 'provisional_candidate_component'),
        saved_type=(ROOT/groups['payloads']['type']['path'], 'upl_type'),
        saved_group=(ROOT/groups['payloads']['group']['path'], 'upl_group')))
    checks = {}; exact = kinds = fjord_region = True
    size = 40009; counts = np.zeros(size, np.int64)
    minimum = np.full((size, 2), np.iinfo(np.int32).max, np.int32); maximum = np.full((size, 2), -1, np.int32)
    for y in range(0, h, 43):
        stop = min(h, y+43); v = sources.rows(stop-y); cls = v['cls']
        free = ((v['bits'] & 191) == 0) & (v['lake'] == 0) & ~np.isin(cls, (0, 1, 2, 3, 4, 5))
        eligible = free & np.isin(cls, (6, 8, 9, 11, 12)); no_margin = eligible & (cls != 11)
        fjord = eligible & (v['district'] != 0); fjord_region &= bool(np.all(v['district'][fjord] == 1))
        legacy = rules['provisional_to_final'][v['legacy']]; legacy_mask = eligible & recipes['build_legacy_component'][legacy]
        region_scores = np.zeros((8, stop-y, w), np.float32)
        for index, (region, m) in enumerate(regions):
            b = region['native_bbox']; lo, hi = max(y, b[0]), min(stop, b[1])
            if lo < hi: region_scores[index, lo-y:hi-y, b[2]:b[3]] = m[lo-b[0]:hi-b[0]]
        winner = np.argmax(region_scores, axis=0); strength = np.max(region_scores, axis=0)
        region_mask = no_margin & (strength > .01) & ~legacy_mask & ~fjord
        body = landmap[v['body']]; contract = recipes['contract_body'][body] & rules['build_contract_body'][body]
        contract_mask = eligible & contract & ~region_mask & ~(fjord & ~legacy_mask)
        lone = lonemap['provisional_to_final'][v['lone']]
        lone_mask = no_margin & lonemap['accepted_final_id'][lone]
        # Independent E-W expression for this globally certified snapped axis.
        t = np.clip(((gx[y:stop, None]*np.arange(w)[None, :]-axis['mean_km'][1])-axis['centre_km'])/axis['half_length_km'], -1., 1.).astype(np.float32)
        bands = np.clip(((t+1.)/2.*32).astype(np.int32), 0, 31)
        expected = np.select([contract_mask, region_mask, legacy_mask, fjord, lone_mask],
            [25000+body, 40001+winner, 20000+legacy, 64+bands, 10000+lone], default=0)
        kind = np.select([contract_mask, region_mask, legacy_mask, fjord, lone_mask], [3, 2, 3, 1, 2], default=0)
        exact &= np.array_equal(expected, v['saved_group']); kinds &= np.array_equal(kind, v['saved_type'])
        counts += np.bincount(v['saved_group'].ravel(), minlength=size)
        yy, xx = np.nonzero(v['saved_group']); ids = v['saved_group'][yy, xx]
        np.minimum.at(minimum[:, 0], ids, yy+y); np.minimum.at(minimum[:, 1], ids, xx)
        np.maximum.at(maximum[:, 0], ids, yy+y); np.maximum.at(maximum[:, 1], ids, xx)
    sources.close()
    checks['every_native_group_matches_independent_priority_equation'] = exact
    checks['every_native_type_matches_independent_priority_equation'] = kinds
    checks['fjord_region_multiplier_is_one_everywhere_used'] = fjord_region
    checks['all_group_sizes_recomputed'] = all(counts[r['group']] == r['cells'] for r in groups['groups'])
    checks['all_group_bounds_recomputed'] = all(r['bbox'] == [int(minimum[r['group'], 0]), int(maximum[r['group'], 0]+1),
        int(minimum[r['group'], 1]), int(maximum[r['group'], 1]+1)] for r in groups['groups'])
    checks['no_unreported_positive_groups'] = np.flatnonzero(counts[1:]).size == groups['group_count']
    del regions, region_scores, expected, kind, v; gc.collect()
    cores = [read(cfg['inputs'][key]) for key in ('carried_1', 'carried_2')]; boxes = [r['bbox'] for r in cores]
    crops = {k: member_crops(ROOT/groups['payloads'][k]['path'], 'upl_'+k, boxes) for k in ('type', 'group')}
    for i, row in enumerate(cores):
        a = arrays(row['payload']); before = ~a['pass_col']
        for key in ('type', 'group'):
            checks[row['id']+'_original_C29_prepass_'+key+'_exact'] = np.array_equal(crops[key][i][before], a['upl_'+key][before])
        del a
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_GLOBAL_UPLAND_GROUPS_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks={k: bool(v) for k, v in checks.items()},
        groups=groups['group_count'], prepass_cells=groups['prepass_upland_cells'],
        scope='Whole-native independent priority reconstruction with stacked regional argmax, all group counts/bounds and exact original C29 source cores away from released passes. Numeric fields and post-pass donor inheritance are separate.'))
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
