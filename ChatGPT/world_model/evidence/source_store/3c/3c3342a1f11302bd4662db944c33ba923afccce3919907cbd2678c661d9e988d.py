"""Retain original whole-native upland type/group ownership before pass donors."""
import ast
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
from export_carrand_global_pass_release_v1 import writer
import carrand_fjord_source_v1 as fjord

PROFILE = PKG/'profiles/carrand_global_upland_groups_v1.json'


def accumulate(records, groups, types, y):
    for ident in np.unique(groups[groups > 0]):
        own = groups == ident; yy, xx = np.nonzero(own); key = int(ident); kinds = np.unique(types[own]); assert len(kinds) == 1
        b = [int(yy.min()+y), int(yy.max()+y+1), int(xx.min()), int(xx.max()+1)]
        if key not in records: records[key] = dict(group=key, upl_type=int(kinds[0]), cells=0, bbox=b)
        r = records[key]; assert r['upl_type'] == kinds[0]; r['cells'] += len(yy)
        r['bbox'] = [min(r['bbox'][0], b[0]), max(r['bbox'][1], b[1]), min(r['bbox'][2], b[2]), max(r['bbox'][3], b[3])]


def worker(report):
    cfg = load_json(PROFILE)
    for key, ref in cfg['inputs'].items(): assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    docs = {k: read(cfg['inputs'][k]) for k in ('land', 'lones', 'eligibility', 'recipes', 'fjord_geometry')}
    for k in ('land', 'lones', 'eligibility'):
        for ref in docs[k]['payloads'].values(): assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    recipes = arrays(docs['recipes']['payload']); rules = arrays(docs['eligibility']['payloads']['remap'])
    land_map = arrays(docs['land']['payloads']['nonmain_land'])['provisional_to_final']
    lone_rules = arrays(docs['lones']['payloads']['accepted_membership'])
    legacy_map = rules['provisional_to_final']; h, w = docs['eligibility']['native_shape']
    gy, gx = fjord.metric_rows(ROOT/cfg['inputs']['transform']['path'], ROOT/cfg['inputs']['erosion_metric']['path'], (h, w))
    for key in ('transform', 'erosion_metric'):
        assert cfg['inputs'][key]['sha256'] == docs['fjord_geometry']['inputs'][key]['sha256']
    axis = docs['fjord_geometry']['axis']; assert axis['cells'] == 4565277
    regions = []
    for key in cfg['region_inputs']:
        r = read(cfg['inputs'][key]); a = arrays(r['payload']); reg = r['region']
        regions.append((reg['source_index'], reg['id'], reg['native_bbox'], a['m'])); del a
    regions.sort(key=lambda r: r[0]); assert [r[0] for r in regions] == list(range(1, 9))
    contract = recipes['contract_body'] & rules['build_contract_body']
    source = Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'], 'cls'), lake=(ROOT/cfg['inputs']['partition']['path'], 'lake_id'),
        protect=(ROOT/cfg['inputs']['aux']['path'], 'protect'), district=(ROOT/cfg['inputs']['districts']['path'], 'lp'),
        body=(ROOT/docs['land']['payloads']['provisional_labels']['path'], 'provisional_land_component'),
        legacy=(ROOT/docs['eligibility']['payloads']['provisional_legacy']['path'], 'provisional_legacy_land_component'),
        lone=(ROOT/docs['lones']['payloads']['provisional_labels']['path'], 'provisional_candidate_component')))
    positive = Members(dict(positive=(ROOT/docs['eligibility']['payloads']['prepass_upland']['path'], 'packed_prepass_upland')))
    type_path = report.parent/'CARRAND_GLOBAL_PREPASS_UPLAND_TYPE_v1.npz'
    group_path = report.parent/'CARRAND_GLOBAL_PREPASS_UPLAND_GROUP_v1.npz'
    records = {}; exact_positive = True; count = 0
    with ExitStack() as stack:
        ts = writer(stack, type_path, 'upl_type', (h, w), 'uint8'); gs = writer(stack, group_path, 'upl_group', (h, w), 'uint16')
        for y in range(0, h, 32):
            length = min(32, h-y); v = source.rows(length); cls = v['cls']
            held = ((v['protect'] & np.uint8(0xbf)) > 0) | np.isin(cls, (0, 1, 2, 3)) | (v['lake'] > 0)
            free = ~held & ~np.isin(cls, (4, 5)); eligible = free & np.isin(cls, (6, 8, 9, 11, 12))
            types = np.zeros(cls.shape, np.uint8); groups = np.zeros(cls.shape, np.uint16)
            ft = (v['district'] > 0) & eligible
            coord = fjord.coordinate_t(axis, gy, gx, [y, y+length, 0, w])
            band = np.clip(((coord+np.float32(1.))/np.float32(2.)*np.float32(32.)).astype(np.int32), 0, 31)
            types[ft] = 1; groups[ft] = (64+band[ft]).astype(np.uint16); del coord, band
            lone = lone_rules['provisional_to_final'][v['lone']]
            take = lone_rules['accepted_final_id'][lone] & free & np.isin(cls, (6, 8, 9, 12)) & (types == 0)
            types[take] = 2; groups[take] = 10000+lone[take]
            legacy = legacy_map[v['legacy']]
            take = recipes['build_legacy_component'][legacy] & eligible
            types[take] = 3; groups[take] = 20000+legacy[take]
            best = np.zeros(cls.shape, np.float32); region_id = np.zeros(cls.shape, np.uint16)
            for index, name, b, mem in regions:
                lo, hi = max(y, b[0]), min(y+length, b[1])
                if lo >= hi: continue
                sl = (slice(lo-y, hi-y), slice(b[2], b[3])); m = mem[lo-b[0]:hi-b[0]]; better = m > best[sl]
                best[sl][better] = m[better]; region_id[sl][better] = index
            take = (best > .01) & free & np.isin(cls, (6, 8, 9, 12)) & np.isin(types, (0, 2))
            types[take] = 2; groups[take] = 40000+region_id[take]; del best, region_id
            body = land_map[v['body']]
            take = contract[body] & eligible & ~((types == 2) & (groups >= 40000)) & (types != 1)
            types[take] = 3; groups[take] = 25000+body[take]
            expected = np.unpackbits(positive.rows(length)['positive'], axis=1, count=w, bitorder='little').astype(bool)
            exact_positive &= np.array_equal(types > 0, expected); count += int((types > 0).sum())
            accumulate(records, groups, types, y); ts.write(types.tobytes()); gs.write(groups.tobytes())
    source.close(); positive.close()
    checks = dict(every_native_positive_membership_exact=exact_positive,
        total_positive_cells_exact=count == docs['eligibility']['prepass_upland_cells'],
        all_group_cells_accounted=sum(r['cells'] for r in records.values()) == count,
        source_region_order_retained=[r[1] for r in regions] == ['LP-1', 'LP-3', 'LP-4', 'LP-5', 'LP-6', 'LP-2', 'LP-7', 'LP-8'])
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_GLOBAL_PREPASS_UPLAND_GROUPS_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_shape=[h, w],
        prepass_upland_cells=count, group_count=len(records), groups=[records[k] for k in sorted(records)],
        region_order=[dict(id=name, source_index=index, upl_group=40000+index) for index, name, _, _ in regions],
        payloads={k: dict(path=p.relative_to(ROOT).as_posix(), **file_identity(p)) for k, p in (('type', type_path), ('group', group_path))},
        scope='Whole-native original pre-pass upland types and fitting-group identities with global fjord coordinates, accepted lone labels, selected island recipes and region precedence. Every positive-membership bit matches the independently verified eligibility. Source-pass donor groups and actual driver fitting exclusions remain to apply; no numeric heights generated.'))
    write_new_json(report, dict(passed=True, checks=checks, control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))


if __name__ == '__main__':
    roots = (Path(__file__).parent, ROOT/'v3_new_world/modeling/scripts'); seen = set(); queue = [Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names = [node.module] if isinstance(node, ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node, ast.Import) else []
            for name in names:
                child = next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()), None)
                if child is not None and child not in seen:
                    seen.add(child); queue.append(child)
    raise SystemExit(run(__file__, PROFILE, worker, extra_sources=tuple(sorted(seen))))
