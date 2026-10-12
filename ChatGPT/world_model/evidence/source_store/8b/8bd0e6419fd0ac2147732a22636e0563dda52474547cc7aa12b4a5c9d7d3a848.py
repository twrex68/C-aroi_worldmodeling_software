"""Resolve original contract/plain recipe choices with complete island shores."""
import ast
from pathlib import Path
from types import SimpleNamespace
import sys
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_seeds_v1 as SS

PROFILE = PKG/'profiles/carrand_island_recipes_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for key, ref in cfg['inputs'].items(): assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    eligibility = read(cfg['inputs']['eligibility']); land = read(cfg['inputs']['land'])
    lut = arrays(eligibility['payloads']['remap']); mapping = arrays(land['payloads']['nonmain_land'])['provisional_to_final']
    raw = land['payloads']['provisional_labels']; assert file_identity(ROOT/raw['path'])['sha256'] == raw['sha256']
    inventory = {int(r['body']): r for r in read(cfg['inputs']['inventory'])['islands'] if r.get('sheet') == 'lp' and r.get('body') is not None}
    legacy = {r['label']: r for r in eligibility['legacy_components']}; by_body = {b: r for r in legacy.values() for b in r['inventory_bodies']}
    n = len(lut['eligible_contract_body']); ring = np.zeros(n, np.int64); lake_ring = ring.copy()
    source = Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'], 'cls'), lake=(ROOT/cfg['inputs']['partition']['path'], 'lake_id'),
                          body=(ROOT/raw['path'], 'provisional_land_component')))
    h, w = source.shape; origin = consumed = 0; buf = None
    for y in range(0, h, 64):
        end = min(h, y+64); lo = max(0, y-2); hi = min(h, end+2)
        if buf is not None: buf = {k: a[lo-origin:].copy() for k, a in buf.items()}
        origin = lo; more = source.rows(hi-consumed)
        buf = more if buf is None else {k: np.concatenate((buf[k], more[k])) for k in buf}; consumed = hi
        bodies = mapping[buf['body']]; sl = slice(y-origin, end-origin); water = bodies[sl] == 0
        padded = np.pad(bodies, 2); start = y-origin+2; size = water.size; pairs = []
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                neighbour = padded[start+dy:start+dy+end-y, 2+dx:2+dx+w]
                touch = water & lut['eligible_contract_body'][neighbour]
                index = np.flatnonzero(touch)
                if index.size: pairs.append(neighbour.ravel()[index].astype(np.int64)*size+index)
        if pairs:
            unique = np.unique(np.concatenate(pairs)); body, cell = np.divmod(unique, size)
            is_lake = (buf['lake'][sl].ravel()[cell] > 0) | (buf['cls'][sl].ravel()[cell] == 2)
            ring += np.bincount(body, minlength=n); lake_ring += np.bincount(body[is_lake], minlength=n)
    source.close()
    source_path = ROOT/cfg['inputs']['source']['path']; tree = ast.parse(source_path.read_text(encoding='utf-8'))
    seed = next(n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SEED' for t in n.targets))
    env = {}; exec(compile(ast.Module([seed], []), str(source_path)+'[seed]', 'exec'), env)
    args = read(cfg['inputs']['args'])['sheets']['lp']['stageC']['args']; share = float(args[args.index('--island-contract-plain-share')+1])
    assert '--island-contract-plain-pin' not in args and share == .225
    contract = [(b, r) for b, r in sorted(inventory.items()) if r.get('eligible')]; pool = []; excluded = []
    for b, r in contract:
        lr = by_body[b]; lake = ring[b] > 0 and lake_ring[b]/ring[b] > .5; reason = None
        if r.get('override_note') or 'R101-3' in str(r.get('status', '')) or lake: reason = 'override_or_lake'
        elif lr['label'] == land['mainland_component']: reason = 'main_legacy_component'
        elif not (lr['size_km2'] < 150000. and lr['cells'] >= 12): reason = 'legacy_size'
        elif len(lr['inventory_bodies']) != 1: reason = 'shared_legacy_component'
        elif lut['fjord_cells'][b] > 0: reason = 'kept_fjord'
        elif lut['regional_cells'][b] > 0: reason = 'region_precedence'
        elif lr['free_cells'] < 3: reason = 'fewer_than_three_free_cells'
        draw = float(SS.rng(env['SEED'], 'island_contract_plain_v20', *[str(k) for k in (r.get('seed_key') or ['body', b])]).random())
        ent = dict(body=b, gazetteer_id=r.get('gazetteer_id'), name=r.get('name'), size_bin=r.get('size_bin'),
            plateau_class_m=r.get('plateau_class_m'), texture=r.get('feature_category'), area_km2=r.get('area_km2'),
            draw=round(draw, 6), v17_component=lr['label'])
        if reason: excluded.append(dict(body=b, reason=reason, ring_cells=int(ring[b]), lake_ring_cells=int(lake_ring[b])))
        else: pool.append(ent)
    # Execute the original stratified selection verbatim, including tie breaks.
    branch = next(n for n in ast.walk(tree) if isinstance(n, ast.If) and ast.unparse(n.test) == 'a.island_contract_plain_share > 0 and contract18')
    start = next(i for i, n in enumerate(branch.body) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'N20' for t in n.targets))
    stop = next(i for i, n in enumerate(branch.body) if isinstance(n, ast.If) and ast.unparse(n.test) == 'a.island_contract_plain_pin')
    pick = dict(np=np, contract18=contract, pool20=pool, a=SimpleNamespace(island_contract_plain_share=share))
    exec(compile(ast.Module(branch.body[start:stop], []), str(source_path)+'[original-stratified-pick]', 'exec'), pick)
    plain = np.zeros(n, bool); plain[list(pick['plain20'])] = True
    remaining = lut['eligible_contract_body'] & ~plain; legacy_build = lut['build_legacy_component'].copy()
    for b in np.flatnonzero(plain):
        lr = by_body[int(b)]; assert lr['special_exclusion'] is None and len(lr['inventory_bodies']) == 1
        legacy_build[lr['label']] = True
    checks = dict(all_eligible_bodies_have_shore_measurements=bool(np.all(ring[lut['eligible_contract_body']] > 0)),
        allocation_count_exact=int(plain.sum()) == pick['nt20'],
        picked_and_remaining_partition_eligible=np.array_equal(plain | remaining, lut['eligible_contract_body']) and not bool((plain & remaining).any()),
        picked_bodies_keep_same_positive_mask=all(lut['build_contract_body'][b] and lut['fjord_cells'][b] == 0 and lut['regional_cells'][b] == 0 for b in np.flatnonzero(plain)))
    assert all(checks.values()), checks
    payload = report.parent/'CARRAND_ISLAND_RECIPES_v1.npz'
    with payload.open('xb') as f: np.savez_compressed(f, plain_kept_body=plain, contract_body=remaining,
        build_legacy_component=legacy_build, ring_cells=ring, lake_ring_cells=lake_ring)
    dest = report.parent/'CARRAND_ISLAND_RECIPES_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks=checks, plain_share=share, eligible_bodies=len(contract),
        pool=pool, excluded=excluded, plain_kept=pick['kept20'], contract_bodies=np.flatnonzero(remaining).tolist(),
        plain_count=int(plain.sum()), strata={str(k): dict(pool=len(pick['strata20'][k]), kept=int(q)) for k, q in zip(pick['keys20'], pick['q20'])},
        payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        scope='Complete shore-based lake-island exclusion and original seeded stratified 22.5 percent plain selection. Resolves recipe ownership and fit-group IDs; numeric island terrain remains to run.'))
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
