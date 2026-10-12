"""Independent native hole retention and complete-island recipe checks."""
import ast
import gc
from pathlib import Path
import sys
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
from inspect_carrand_source_support_v1 import member_crops
sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_seeds_v1 as seeds

PROFILE = PKG/'profiles/carrand_hole_island_support_verified_v1.json'


def check_holes(cfg, checks):
    doc = read(cfg['inputs']['holes']); old = read(doc['inputs']['holes'])
    for ref in doc['payloads'].values():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    lut = arrays(doc['payloads']['remap']); h, w = doc['native_shape']; n = doc['n_components']+1
    counts = np.zeros(n, np.int64); touching = np.zeros(n, bool)
    source = Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'], 'cls'),
        lake=(ROOT/cfg['inputs']['partition']['path'], 'lake_id'),
        bits=(ROOT/cfg['inputs']['aux']['path'], 'protect'),
        labels=(ROOT/doc['payloads']['provisional']['path'], 'provisional_hole_component')))
    saved = Members(dict(mask=(ROOT/doc['payloads']['membership']['path'], 'packed_hole_enclosed')))
    origin = consumed = 0; buf = None; candidates_exact = accepted_exact = True
    for y in range(0, h, 47):
        stop = min(h, y+47); lo, hi = max(0, y-1), min(h, stop+1)
        if buf is not None: buf = {k: v[lo-origin:].copy() for k, v in buf.items()}
        origin = lo; more = source.rows(hi-consumed); consumed = hi
        buf = more if buf is None else {k: np.concatenate((buf[k], more[k])) for k in buf}
        cls = buf['cls']; sea = (cls == 0) | (cls == 1) | (cls == 2)
        held = ((buf['bits'] & 191) != 0) | sea | (cls == 3) | (buf['lake'] != 0)
        possible = ((cls == 11) | (cls == 12)) & ~held
        bad = ~((cls == 4) | (cls == 5) | (cls == 6) | possible | (held & ~sea)) | sea | (buf['lake'] != 0)
        sl = slice(y-origin, stop-origin); labels = lut['provisional_to_final'][buf['labels'][sl]]
        adjacent = ndi.maximum_filter(bad, size=3, mode='constant', cval=0)[sl]
        candidates_exact &= np.array_equal(labels > 0, possible[sl])
        counts += np.bincount(labels.ravel(), minlength=n)
        touching[np.unique(labels[adjacent & (labels > 0)])] = True
        actual = np.unpackbits(saved.rows(stop-y)['mask'], axis=1, count=w, bitorder='little').astype(bool)
        accepted_exact &= np.array_equal(actual, lut['accepted_final_id'][labels])
    source.close(); saved.close()
    checks['whole_native_hole_candidate_cells_exact'] = candidates_exact
    checks['all_hole_component_sizes_match_original'] = all(counts[r[0]] == r[1] for r in old['components'])
    checks['all_hole_bad_neighbour_decisions_match_original'] = all(touching[r[0]] == bool(r[2]) for r in old['components'])
    metrics = read(doc['inputs']['metrics']); expected = (counts*metrics['dy_km']*metrics['dx_km'] <= 1000.) & ~touching
    expected[0] = False
    checks['all_hole_acceptance_decisions_recomputed'] = np.array_equal(expected, lut['accepted_final_id'])
    checks['every_saved_accepted_hole_bit_matches_remap'] = accepted_exact
    checks['accepted_hole_total_exact'] = int(counts[expected].sum()) == doc['accepted_cells']
    # These are original small complete holes, checked monolithically, independent of strip unions.
    chosen = [r for r in old['components'] if expected[r[0]]]
    boxes = [[max(0, r[3]-1), min(h, r[4]+1), max(0, r[5]-1), min(w, r[6]+1)] for r in chosen]
    crops = member_crops(ROOT/doc['payloads']['provisional']['path'], 'provisional_hole_component', boxes)
    checks['every_accepted_hole_is_one_complete_component'] = all(
        ndi.label(lut['provisional_to_final'][a] == r[0], np.ones((3, 3), bool))[1] == 1
        and int((lut['provisional_to_final'][a] == r[0]).sum()) == r[1] for r, a in zip(chosen, crops))
    return dict(components=doc['n_components'], accepted_components=len(chosen), accepted_cells=doc['accepted_cells'])


def check_islands(cfg, checks):
    doc = read(cfg['inputs']['recipes']); actual = arrays(doc['payload'])
    eligibility = read(doc['inputs']['eligibility']); rules = arrays(eligibility['payloads']['remap'])
    land = read(doc['inputs']['land']); remap = arrays(land['payloads']['nonmain_land'])['provisional_to_final']
    inventory = {int(r['body']): r for r in read(doc['inputs']['inventory'])['islands']
                 if r.get('sheet') == 'lp' and r.get('body') is not None and r.get('eligible')}
    geometry = {r['label']: r for r in land['components']}; h, w = land['native_shape']
    bodies = sorted(inventory); boxes = []
    for b in bodies:
        q = geometry[b]['bbox']; boxes.append([max(0, q[0]-3), min(h, q[1]+3), max(0, q[2]-3), min(w, q[3]+3)])
    raw = land['payloads']['provisional_labels']; assert file_identity(ROOT/raw['path'])['sha256'] == raw['sha256']
    labels = member_crops(ROOT/raw['path'], 'provisional_land_component', boxes)
    classes = member_crops(ROOT/cfg['inputs']['partition']['path'], 'cls', boxes)
    lakes = member_crops(ROOT/cfg['inputs']['partition']['path'], 'lake_id', boxes)
    ring = np.zeros_like(actual['ring_cells']); lake_ring = np.zeros_like(actual['lake_ring_cells']); complete = True
    for b, raw_labels, cls, lake in zip(bodies, labels, classes, lakes):
        lab = remap[raw_labels]; own = lab == b
        complete &= int(own.sum()) == geometry[b]['px']
        shore = ndi.binary_dilation(own, np.ones((3, 3), bool), iterations=2) & ~own & (lab == 0)
        ring[b] = int(shore.sum()); lake_ring[b] = int(((lake[shore] > 0) | (cls[shore] == 2)).sum())
    checks['all_160_island_crops_complete'] = complete and len(bodies) == 160
    checks['all_original_dilation_shore_counts_exact'] = np.array_equal(ring, actual['ring_cells'])
    checks['all_original_lake_shore_counts_exact'] = np.array_equal(lake_ring, actual['lake_ring_cells'])
    del labels, classes, lakes
    by_body = {b: r for r in eligibility['legacy_components'] for b in r['inventory_bodies']}
    args = read(doc['inputs']['args'])['sheets']['lp']['stageC']['args']
    assert '--island-contract-lake-islands' in args and '--island-contract-keep-fjord' in args
    assert '--island-contract-plain-pin' not in args
    share = float(args[args.index('--island-contract-plain-share')+1])
    tree = ast.parse((ROOT/doc['inputs']['source']['path']).read_text(encoding='utf-8'))
    node = next(n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SEED' for t in n.targets))
    seed = ast.literal_eval(node.value); pool = []; excluded = []
    for b in bodies:
        row = inventory[b]; old = by_body[b]
        keep = not row.get('override_note') and 'R101-3' not in str(row.get('status', ''))
        keep &= not (ring[b] > 0 and 2*lake_ring[b] > ring[b])
        keep &= old['label'] != land['mainland_component'] and old['size_km2'] < 150000. and old['cells'] >= 12
        keep &= len(old['inventory_bodies']) == 1 and rules['fjord_cells'][b] == 0 and rules['regional_cells'][b] == 0 and old['free_cells'] >= 3
        if not keep: excluded.append(b); continue
        draw = round(float(seeds.rng(seed, 'island_contract_plain_v20', *map(str, row.get('seed_key') or ['body', b])).random()), 6)
        pool.append(dict(body=b, key=(str(row.get('size_bin')), str(row.get('feature_category'))), draw=draw))
    checks['recipe_pool_membership_exact'] = sorted(r['body'] for r in pool) == sorted(r['body'] for r in doc['pool'])
    checks['recipe_exclusion_membership_exact'] = excluded == sorted(r['body'] for r in doc['excluded'])
    checks['all_seeded_draws_exact'] = {r['body']: r['draw'] for r in pool} == {r['body']: r['draw'] for r in doc['pool']}
    strata = {}
    for row in pool: strata.setdefault(row['key'], []).append(row)
    keys = sorted(strata); target = min(int(share*len(bodies)+.5), len(pool))
    # Integer quotient/remainder apportionment independently reproduces source float quotas.
    quotas = {k: target*len(strata[k])//len(pool) for k in keys}
    order = sorted(keys, key=lambda k: (-(target*len(strata[k]) % len(pool)), k))
    for k in order[:target-sum(quotas.values())]: quotas[k] += 1
    selected = sorted(r['body'] for k in keys for r in sorted(strata[k], key=lambda r: (r['draw'], r['body']))[:quotas[k]])
    checks['integer_apportionment_reproduces_original_selection'] = selected == np.flatnonzero(actual['plain_kept_body']).tolist()
    remaining = rules['eligible_contract_body'].copy(); remaining[selected] = False
    legacy = rules['build_legacy_component'].copy()
    for b in selected: legacy[by_body[b]['label']] = True
    checks['remaining_contract_body_flags_exact'] = np.array_equal(remaining, actual['contract_body'])
    checks['selected_legacy_recipe_flags_exact'] = np.array_equal(legacy, actual['build_legacy_component'])
    return dict(eligible=len(bodies), pool=len(pool), plain_kept=len(selected), selected_bodies=selected)


def worker(report):
    cfg = load_json(PROFILE)
    for key, ref in cfg['inputs'].items(): assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    checks = {}; hole_result = check_holes(cfg, checks); gc.collect(); island_result = check_islands(cfg, checks)
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_HOLE_ISLAND_SUPPORT_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks={k: bool(v) for k, v in checks.items()},
        holes=hole_result, islands=island_result,
        scope='Independent all-native mask/remap and bad-neighbour checks, monolithic accepted holes and complete-island original dilation shores, seeded draws and integer quota selection. Numeric hole/island terrain and final driver fitting remain pending.'))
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
