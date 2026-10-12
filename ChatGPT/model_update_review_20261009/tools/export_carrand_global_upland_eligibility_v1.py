"""Resolve positive upland membership, retaining complete legacy island labels.

Island texture choices can change heights without changing positive membership.
The reduced membership proof checks the cases where that equivalence could fail.
"""
import ast
from contextlib import ExitStack
from pathlib import Path
import sys
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
from carrand_lone_membership_v1 import ReturningComponents, final_map
from export_carrand_global_pass_release_v1 import writer
sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_s12_sheet_geom_v1 as SGEO

PROFILE = PKG/'profiles/carrand_global_upland_eligibility_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for k, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], k
    docs = {k: read(cfg['inputs'][k]) for k in ('source_context', 'land', 'release', 'inventory', 'gazetteer', 'metrics')}
    context = docs['source_context']; h, w = context['native_shape']
    inventory = {int(r['body']): r for r in docs['inventory']['islands'] if r.get('sheet') == 'lp' and r.get('body') is not None}
    records = {r['label']: r for r in docs['land']['components']}; main = docs['land']['mainland_component']
    checks = dict(all_inventory_rows_directly_match_current_bodies=set(inventory) == set(records)-{main} and all(
        r['px'] == records[b]['px'] and r['bbox_yxyx'] == [records[b]['bbox'][j] for j in (0, 2, 1, 3)] and
        np.linalg.norm(np.asarray(r['centroid_yx'])-records[b]['centroid_yx']) <= 1 for b, r in inventory.items()))
    assert checks['all_inventory_rows_directly_match_current_bodies']
    ref = docs['land']['payloads']['nonmain_land']; land_map = arrays(ref)['provisional_to_final']
    raw_land = docs['land']['payloads']['provisional_labels']
    refs = {k: docs['release']['payloads'][k] for k in ('lower', 'upper')}
    for ref in [raw_land, *refs.values()]:
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    regions = []
    for key in cfg['region_inputs']:
        r = read(cfg['inputs'][key]); a = arrays(r['payload']); regions.append((r['region']['native_bbox'], a['m'] > .01)); del a
    n = max(records)+1; contract = np.zeros(n, bool)
    for b, r in inventory.items():
        contract[b] = bool(r.get('eligible'))
    # Every eligible lake island is explicitly included by the selected C29 args.
    args = read(cfg['inputs']['args'])['sheets']['lp']['stageC']['args']
    assert '--island-contract-lake-islands' in args and '--island-contract-keep-fjord' in args
    assert '--island-contract-plain-pin' not in args and '--canyons' not in args
    body_counts = np.zeros(n, np.int64); body_fjord = np.zeros(n, np.int64); body_region = np.zeros(n, np.int64)
    builder = ReturningComponents(w, []); pairs = set(); free_by_provisional = [0]
    raw_legacy = report.parent/'CARRAND_GLOBAL_LEGACY_LAND_PROVISIONAL_v1.npz'
    paths = {k: ROOT/r['path'] for k, r in cfg['inputs'].items()}
    def primitives(extra=None):
        spec = dict(cls=(paths['partition'], 'cls'), lake_id=(paths['partition'], 'lake_id'),
            protect=(paths['aux'], 'protect'), district=(paths['districts'], 'lp'),
            inventory_label=(ROOT/raw_land['path'], 'provisional_land_component'))
        if extra: spec.update(extra)
        return Members(spec)
    def classify(v, y):
        cls = v['cls']; body = land_map[v['inventory_label']]
        held = ((v['protect'] & np.uint8(0xbf)) > 0) | np.isin(cls, (0, 1, 2, 3)) | (v['lake_id'] > 0)
        free = ~held & np.isin(cls, (6, 8, 9, 11, 12))
        fjord = free & (v['district'] > 0); regional = np.zeros(cls.shape, bool)
        for b, mask in regions:
            lo, hi = max(y, b[0]), min(y+len(cls), b[1])
            if lo < hi: regional[lo-y:hi-y, b[2]:b[3]] |= mask[lo-b[0]:hi-b[0]]
        regional &= free & (cls != 11) & ~fjord
        candidate = free & ~fjord & ~regional
        return body, free, fjord, regional, candidate
    source = primitives()
    with ExitStack() as stack:
        stream = writer(stack, raw_legacy, 'provisional_legacy_land_component', (h, w), 'int32')
        for y in range(0, h, 64):
            v = source.rows(min(64, h-y)); body, free, fjord, regional, candidate = classify(v, y)
            body_counts += np.bincount(body[candidate], minlength=n)
            body_fjord += np.bincount(body[fjord], minlength=n); body_region += np.bincount(body[regional], minlength=n)
            land = ~np.isin(v['cls'], (0, 1, 2)) & (v['lake_id'] == 0); zero = np.zeros(land.shape, np.float32)
            labels = builder.add(land, y, zero, zero); stream.write(labels.tobytes())
            local_counts = np.bincount(labels[free], minlength=len(builder.parent))
            free_by_provisional += [0]*(len(builder.parent)-len(free_by_provisional))
            for ident in np.flatnonzero(local_counts): free_by_provisional[ident] += int(local_counts[ident])
            take = body > 0
            encoded = labels[take].astype(np.int64)*n+body[take]
            pairs.update(map(int, np.unique(encoded)))
    source.close(); stats, _ = builder.finish([0, h, 0, w]); legacy_map = final_map(builder, stats)
    previous = context['components']['legacy_land']; geometry = ('label', 'first', 'px', 'sum_y', 'sum_x', 'bbox', 'centroid_yx')
    checks['all_complete_legacy_components_match_original'] = stats['n_components'] == previous['n_components'] and stats['pixels'] == previous['pixels'] and all(
        all(a[k] == b[k] for k in geometry) for a, b in zip(stats['records'], previous['records']))
    legacy = {r['label']: r for r in stats['records']}; members = {i: set() for i in legacy}
    for value in pairs:
        provisional, body = divmod(value, n); members[int(legacy_map[provisional])].add(body)
    inverse = {b: [i for i, bs in members.items() if b in bs] for b in records}
    checks['every_inventory_body_belongs_to_one_legacy_component'] = all(len(ids) == 1 for ids in inverse.values())
    free_counts = np.bincount(legacy_map, weights=np.asarray(free_by_provisional, np.float64), minlength=len(legacy)+1).astype(np.int64)
    legacy_main = max(legacy, key=lambda k: legacy[k]['px']); checks['same_legacy_mainland'] = legacy_main == main == 8
    metrics = docs['metrics']; cell = float(metrics['dy_km']*metrics['dx_km']); nt = SGEO.sheet_geom('lp', h, w)
    special = [(float(r['ledger']['lat']), float(r['ledger']['lon']), r['id']) for r in docs['gazetteer']['islands']
               if r.get('special_geology') and (r.get('ledger') or {}).get('lat') is not None]
    build_legacy = np.zeros(len(legacy)+1, bool); legacy_rows = []; ambiguous = []
    for i, r in legacy.items():
        size = float(np.float64(r['px'])*cell); in_size = i != legacy_main and size < 150000. and size >= 12*cell
        hit = None
        if in_size:
            lat, lon = nt.latlon(*r['centroid_yx']); radius = float(np.sqrt(size/np.pi))
            for sla, slo, sid in special:
                distance = 111.2*float(np.hypot(lat-sla, ((lon-slo+180.) % 360.-180.)*np.cos(np.radians(.5*(lat+sla)))))
                if distance <= radius+60.:
                    hit = sid; break
        contract_bodies = [b for b in sorted(members[i]) if contract[b]]
        # A kept-plain contract body has no fjord/region, is the only inventory
        # body in its legacy component, and passes this same size/free-cell gate.
        # Its positive mask is therefore the contract mask, unless a gazetteer
        # exclusion intervenes; refuse that unresolved case below.
        if hit:
            for b in contract_bodies:
                if not body_fjord[b] and not body_region[b] and len(members[i]) == 1 and free_counts[i] >= 3:
                    row = inventory[b]
                    if not row.get('override_note') and 'R101-3' not in str(row.get('status', '')):
                        ambiguous.append(dict(body=b, legacy_component=i, gazetteer_id=hit))
        build_legacy[i] = in_size and hit is None and not contract_bodies and free_counts[i] >= 3
        legacy_rows.append(dict(label=i, cells=r['px'], bbox=r['bbox'], size_km2=size, inventory_bodies=sorted(members[i]),
            contract_bodies=contract_bodies, free_cells=int(free_counts[i]), special_exclusion=hit, adds_legacy_support=bool(build_legacy[i])))
    checks['no_unresolved_plain_recipe_gazetteer_interaction'] = not ambiguous
    assert all(checks.values()), dict(checks=checks, ambiguous=ambiguous)
    build_contract = contract & (body_counts >= 3)
    payload = report.parent/'CARRAND_GLOBAL_UPLAND_ELIGIBILITY_v1.npz'
    source = primitives(dict(legacy_label=(raw_legacy, 'provisional_legacy_land_component')))
    packed = Members({k: (ROOT/ref['path'], 'packed_upland_'+k) for k, ref in refs.items()})
    count = added = removed = 0; between = True
    with ExitStack() as stack:
        stream = writer(stack, payload, 'packed_prepass_upland', (h, w//8), 'uint8')
        for y in range(0, h, 64):
            length = min(64, h-y); v = source.rows(length); bits = packed.rows(length)
            body, free, fjord, regional, candidate = classify(v, y)
            lower = np.unpackbits(bits['lower'], axis=1, count=w, bitorder='little').astype(bool)
            upper = np.unpackbits(bits['upper'], axis=1, count=w, bitorder='little').astype(bool)
            positive = lower | (build_contract[body] & candidate) | (build_legacy[legacy_map[v['legacy_label']]] & free)
            between &= not bool((lower & ~positive).any() or (positive & ~upper).any())
            count += int(positive.sum()); added += int((positive & ~lower).sum()); removed += int((upper & ~positive).sum())
            stream.write(np.packbits(positive, axis=1, bitorder='little').tobytes())
    source.close(); packed.close(); checks['exact_membership_between_previous_bounds'] = between
    assert between
    remap = report.parent/'CARRAND_GLOBAL_ISLAND_ELIGIBILITY_REMAP_v1.npz'
    with remap.open('xb') as f:
        np.savez_compressed(f, provisional_to_final=legacy_map, eligible_contract_body=contract,
            build_contract_body=build_contract, build_legacy_component=build_legacy, contract_candidate_cells=body_counts,
            fjord_cells=body_fjord, regional_cells=body_region, legacy_free_cells=free_counts)
    dest = report.parent/'CARRAND_GLOBAL_UPLAND_ELIGIBILITY_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_shape=[h, w],
        prepass_upland_cells=count, island_cells_added_to_guaranteed_support=added, false_possible_cells_removed=removed,
        eligible_inventory_bodies=int(contract.sum()), built_contract_memberships=int(build_contract.sum()),
        legacy_components=legacy_rows, unresolved_plain_recipe_interactions=ambiguous,
        payloads={k: dict(path=p.relative_to(ROOT).as_posix(), **file_identity(p)) for k, p in
                  (('provisional_legacy', raw_legacy), ('prepass_upland', payload), ('remap', remap))},
        scope='Exact positive pre-pass upland membership for the selected LP source rules. No numeric island heights, texture draws, upland types/groups or driver domain are replaced. The kept-plain recipe may change island heights but has the same positive membership under the explicitly checked exclusions. Original global component IDs and raw labels are retained.'))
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
