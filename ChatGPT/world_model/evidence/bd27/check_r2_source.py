"""Independently read back D-108's block table against the signed LP sheet and D-107 artwork."""
import argparse
from collections import Counter, defaultdict
import gc
from hashlib import file_digest
import json
import os
from pathlib import Path
import traceback

import numpy as np

from binding_inputs import verify_inputs
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry


HERE = Path(__file__).resolve().parent
OBL = Path('ChatGPT/world_model/obligations')
RF = Path('v3_new_world/modeling/intermediates/rf1')
HEIGHT, WIDTH, BLOCK = 7572, 8192, 96
BOX = [0, 0, HEIGHT, WIDTH]
LAYERS = {'uplifted_seabed': 1, 'high_plains': 2, 'rift_seabed': 4, 'fjord_country': 8}
HIST = ['source_geology', 'bound_geology', 'held_geology']


def read(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table_path():
    good = []
    for path in HERE.glob('blocks_r*/out/BLOCK_BINDINGS.json'):
        job = path.parents[1].name
        owner = HERE / (job + '_owner.result.json')
        if owner.is_file() and read(owner)['exit_code'] == 0:
            good.append((int(job.removeprefix('blocks_r')), path))
    require(good, 'No successful owned block table')
    return max(good)[1]


def artwork(source):
    masks = read(source / 'source_masks.json')
    fit = read(source / 'registration.json')
    shape = (masks['height'], masks['width'])
    all_bits = np.zeros(shape, np.uint8)
    for name, bit in LAYERS.items():
        for y, spans in masks['layers'][name]:
            for lo, hi in spans:
                all_bits[y, lo:hi] |= bit
    joint = np.zeros(shape, bool)
    for y, spans in masks['layers']['fjord_uplift_overlap']:
        for lo, hi in spans:
            joint[y, lo:hi] = True
    require(np.array_equal(joint, all_bits == 9), 'Northern joint outline differs from the two painted layers')
    require(set(np.unique(all_bits)) == {0, 1, 2, 4, 8, 9}, 'Unexpected D-107 class in artwork')
    # Independent inverse of the registered north-up pan and zoom at integer pixel centres.
    [[dx, xy, tx], [yx, dy, ty]] = fit['screenshot_center_to_native_center_xy']
    require(xy == yx == 0 and dx > 0 and dy > 0, 'Expected the registered unrotated LP artwork')
    ix = np.floor((np.arange(WIDTH) - tx) / dx + .5).astype(int)
    iy = np.floor((np.arange(HEIGHT) - ty) / dy + .5).astype(int)
    require(fit['native_size_wh'] == [WIDTH, HEIGHT] and fit['source_size_wh'] == list(shape[::-1]), 'Affine shape')
    return all_bits, iy, ix


def hist(values):
    counts = np.bincount(values, minlength=16)
    return [[int(k), int(counts[k])] for k in np.flatnonzero(counts)]


def check_sheet(doc, table, branch, data, source, ledger, residual):
    provenance = doc['source_sha256']

    def retained(key):
        info = ledger['inputs'][key]
        path = data / info['path']
        require(digest(path) == info['sha256'] == provenance[info['path']], 'Ledger source changed: ' + key)
        return path

    with np.load(retained('partition'), allow_pickle=False) as partition:
        legacy = partition['land_final']
        classes = partition['cls']
        dry = (classes >= 4) & (partition['lake_id'] == 0)
    require(legacy.shape == dry.shape == (HEIGHT, WIDTH), 'Native partition shape')
    named = np.zeros(dry.shape, np.uint8)
    names = read(branch / OBL / 'CROSSWALK.json')['names']
    for number, name in enumerate(('CARRAND', 'WURAN', 'OSUL', 'SARAL'), 1):
        locator = names[name]['locator']
        path = data / locator['path']
        require(digest(path) == locator['sha256'] == provenance[locator['path']], 'Lake source changed: ' + name)
        y0, x0 = locator['origin_yx']
        with np.load(path, allow_pickle=False) as bed:
            y, x = y0 + bed['cell_y'].astype(int), x0 + bed['cell_x'].astype(int)
        require(not named[y, x].any(), 'Named waters overlap')
        named[y, x] = number
        dry[y, x] = False

    with np.load(retained('districts_npz'), allow_pickle=False) as districts:
        owners = districts['instance']
        areas = districts['area_blk_km2']
    owners_by_id = [None] + [i['district_instance_id'] for i in read(retained('districts_json'))['instances']]
    expected = {r['instance']: r for r in ledger['instances']}
    require(len(expected) == 105 and set(doc['instances']) == set(expected), 'Instance set differs')
    fine_fjord = RF / 'fjord_districts_20261002_v1/fjord_districts.npz'
    rift_path = RF / 'heights_v16_20260923_v12/authored_floor_outline_native.npy'
    require(digest(data/fine_fjord) == provenance[fine_fjord.as_posix()] ==
            '8e5e2e3a5721a8027445e8001c1f74bd37f4af9b7bf14a46a55d5e0e7da91736', 'Fjord outline identity')
    require(digest(data/rift_path) == provenance[rift_path.as_posix()] ==
            '32a8e71ac7c08de06ef7299be204384fac8624d8e8a924bb4c4ee2dd51231cee', 'Rift outline identity')
    with np.load(data/fine_fjord, allow_pickle=False) as bundle:
        fjord = bundle['lp'].astype(bool)
    packed = np.load(data/rift_path, allow_pickle=False)
    rift = np.unpackbits(packed, count=1389**2).reshape(1389,1389).view(bool)
    require(np.count_nonzero(rift) == 534254 and fjord.shape == dry.shape, 'Fine geography geometry')

    image, iy, ix = artwork(source)
    landmark_blocks = set()
    landmarks = read(source/'READBACK.json')['map_controls']
    for case in landmarks:
        y,x = case['native_yx']
        require([ix[x],iy[y]] == case['source_xy'], 'Landmark registration: ' + case['place'])
        require(image[iy[y],ix[x]] == sum(LAYERS.get(layer,0) for layer in case['source_classes']),
                'Landmark source class: ' + case['place'])
        landmark_blocks.add((y//BLOCK,x//BLOCK))
    require(len(landmarks) == 10, 'Incomplete landmark set')
    seen = set()
    owner_totals = defaultdict(Counter)
    outside, sums = Counter(), Counter()
    geo_counts = {key:Counter() for key in HIST}
    x_ok = (ix >= 0) & (ix < image.shape[1])
    examples = {}
    for y0 in range(0, HEIGHT, BLOCK):
        y1 = min(HEIGHT, y0+BLOCK)
        sy = iy[y0:y1]
        y_ok = (sy >= 0) & (sy < image.shape[0])
        covered = y_ok[:,None] & x_ok[None,:]
        raw = np.zeros((y1-y0, WIDTH), np.uint8)
        raw[np.ix_(y_ok, x_ok)] = image[np.ix_(sy[y_ok],ix[x_ok])]
        r = np.zeros(raw.shape, bool)
        start,end = max(y0,2254),min(y1,3643)
        if start < end:
            r[start-y0:end-y0,4537:5926] = rift[start-2254:end-2254]
        f = fjord[y0:y1]
        painted_r, painted_f = (raw & 4) != 0, (raw & 8) != 0
        assigned = (raw & 3) + 4*(r & painted_r).astype('u1') + 8*(f & painted_f).astype('u1')
        held = covered * (4*(r != painted_r).astype('u1') + 8*(f != painted_f).astype('u1'))
        require(not np.any(assigned & held), 'A feature is both assigned and held')
        for x0 in range(0, WIDTH, BLOCK):
            x1 = min(WIDTH, x0+BLOCK)
            key = (y0//BLOCK, x0//BLOCK)
            win = np.s_[y0:y1,x0:x1]
            s = np.s_[:,x0:x1]
            valid = dry[win]
            eligible = int(valid.sum())
            legacy_n = int(legacy[win].sum())
            inside = key[0] < owners.shape[0] and key[1] < owners.shape[1]
            iid = owners_by_id[int(owners[key])] if inside else None
            if not (iid or legacy_n or eligible):
                require(key not in table, f'Unexpected empty block {key}')
                continue
            seen.add(key)
            row = table[key]
            require(row['instance'] == iid and row['class'] == (expected[iid]['class_id'] if iid else None),
                    f'Owner or class {key}')
            require((legacy_n, eligible) == (row['land_final_cells'], row['dry_binding_cells']), f'Land mask {key}')
            cell_km2 = float(areas[key])/BLOCK**2 if inside else 0.
            km2 = legacy_n*cell_km2
            require(row['land_final_km2'] == (round(km2,5) if cell_km2 > 0 else None), f'Block area {key}')
            water_hist = [pair for pair in hist(named[win].ravel()) if pair[0]]
            require(water_hist == row['named_water_cells'], f'Named water {key}')
            require((row['fine_rift_cells'], row['fine_fjord_cells']) ==
                    (int((r[s]&valid).sum()), int((f[s]&valid).sum())), f'Fine outline {key}')
            for name, values in zip(HIST,(raw,assigned,held)):
                pairs = hist(values[s][valid])
                require(pairs == row[name], f'{name} differs on block {key}')
                geo_counts[name].update(dict(pairs))
            for field in ('range_ids','rough_region_ids','continent_ids','island_bodies','routed_origin_labels'):
                pairs = row[field]
                require(all(i > 0 and n > 0 for i,n in pairs) and sorted(dict(pairs).items()) == list(map(tuple,pairs))
                        and sum(n for i,n in pairs) <= eligible, f'{field} counts {key}')
            require(all(0 <= row[field] <= eligible for field in ['raise_cells','lake_country_cells']), f'Dry count {key}')
            present = dict(row['bound_geology'])
            if any(k & 1 for k in present) and 2 in present:
                sums['mixed_blocks'] += 1
                sums['mixed_dry_cells'] += eligible
                examples.setdefault('two_substrates',key)
            if eligible and not covered[s].any():
                examples.setdefault('beyond_screenshot', key)
            if 9 in present:
                examples.setdefault('northern_coexistence', key)
            if not inside:
                examples.setdefault('partial_native_strip', key)
            if key in residual:
                n = int((valid & (classes[win] == 12) & legacy[win]).sum())
                entry = residual[key]
                require(iid == entry['instance'] and n == entry['plain_cells'], f'Residual original class {key}')
                require(round(cell_km2*entry['unresolved_cells'],3) == entry['unresolved_km2_v9'], f'Residual area {key}')
            group = owner_totals[iid] if iid else outside
            group.update(dict(blocks=1, pixels=legacy_n, area=km2, dry=eligible))
            if not iid:
                outside['inside' if inside else 'beyond'] += legacy_n
    require(seen == set(table), 'Missing or duplicate block footprint')
    for iid, ref in expected.items():
        agg, item = owner_totals[iid], doc['instances'][iid]
        require(agg['blocks'] == ref['blocks'] == item['block_count'] and agg['pixels'] == ref['land_px'] ==
                item['ledger_land_cells'] and agg['dry'] == item['dry_binding_cells'] and
                abs(agg['area'] - ref['land_km2']) <= .051, 'Instance denominator ' + iid)
        require(all(item[k]==ref[k] for k in ('class_id','stable_feature_id','water_contact')) and
                item['neighbours'] == [n['neighbour'] for n in ref['neighbours']], 'Instance identity ' + iid)
    totals, historic = doc['totals'], ledger['totals']
    require(totals['instances'] == len(expected) and totals['owned_blocks'] == sum(v['blocks'] for v in owner_totals.values())
            == historic['blocks'] and sum(v['pixels'] for v in owner_totals.values()) == historic['instanced_land_px']
            and totals['all_listed_blocks'] == len(seen), 'Global denominator')
    area = sum(v['area'] for v in owner_totals.values())
    published_km2 = sum(round(row['land_km2']*10) for row in expected.values()) / 10
    require(abs(area - totals['instanced_land_final_km2']) < 1e-4 and published_km2 == historic['instanced_land_km2'],
            'Raw instanced area or sum of published district areas')
    require(totals['native_ledger_land'] == int(legacy.sum()) == historic['sheet_land_px'] and
            totals['dry_binding_cells'] == int(dry.sum()), 'Complete sheet coverage')
    require(totals['ownerless'] == dict(blocks=outside['blocks'], land_final_cells=outside['pixels'],
            area_known_km2=outside['area'], dry_binding_cells=outside['dry'], land_final_cells_inside_v9=outside['inside'],
            land_final_cells_beyond_v9=outside['beyond']) and outside['inside'] == historic['land_px_outside_instanced_blocks'],
            'Ownerless coverage')
    require(totals['dry_cells_with_two_substrates_in_block'] == sums['mixed_dry_cells'] and
            totals['blocks_with_uplift_and_plain'] == sums['mixed_blocks'], 'Mixed substrate coverage')
    for name, counts in geo_counts.items():
        require({str(k):v for k,v in counts.items()} == totals[name.split('_')[0]+'_cells_by_bits'] and
                sum(counts.values()) == totals['dry_binding_cells'], 'Sheet geology totals ' + name)
    require({'two_substrates','beyond_screenshot','northern_coexistence'} <= examples.keys(), 'Missing regional coverage')
    return sorted((landmark_blocks & seen) | set(examples.values())), dict(
        artwork_landmarks=len(landmarks), dry_native_cells=totals['dry_binding_cells'], native_ledger_cells=int(legacy.sum()),
        instanced_land_km2=area, verified_instances=len(expected), independently_rebuilt_blocks=len(seen),
        combined_substrate_blocks=sums['mixed_blocks'], examples=examples)


def run(args):
    data = Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp', BOX, root=data)
    manifest = verify_inputs()
    branch = args.root
    path = table_path()
    doc = read(path)
    require(doc['schema']=='lp-block-terrain-bindings-v1' and doc['native_shape']==BOX[2:] and doc['block_width']==BLOCK,
            'Unexpected table frame or schema')
    require(doc['binding_inputs_sha256'] == declared.record()['declaration']['binding_inputs_sha256'], 'Gate digest')
    source = branch / OBL / 'records/lp_geology_20261127'
    for name in ('source_masks.json','registration.json','author_map.png'):
        require(doc['map_provenance'][name] == digest(source/name), 'Artwork identity: ' + name)
    prof = doc['map_provenance']
    require(prof['map_authority']=='D-107' and digest(branch/prof['height_controls'])==prof['height_controls_sha256'],
            'Registered numerical controls')
    for name, sha in prof['numeric_control_sources'].items():
        location = branch/name if (branch/name).is_file() else data/name
        require(digest(location)==sha, 'Referenced numerical control identity: '+name)
    cols = doc['columns']
    table = {(r[0],r[1]):dict(zip(cols,r,strict=True)) for r in doc['rows']}
    require(len(set(cols))==len(cols) and len(table)==len(doc['rows']), 'Repeated table key')
    ledger_path = OBL / 'records/out/LEDGER.json'
    require(digest(branch/ledger_path) == doc['source_sha256'][ledger_path.as_posix()], 'Ledger identity')
    ledger = read(branch/ledger_path)
    proposals = read(branch/OBL/'records/out/D09_BLOCKS_r2.json')
    historical = {(by,bx):iid for iid,by,bx,area,label,*other in proposals['blocks']
                  if label == 'high plain: fjordland to confirm'}
    residual = {(r['block_y'],r['block_x']):r for r in doc['residual_high_plain_blocks']}
    require(len(doc['residual_high_plain_blocks']) == len(residual) == 50 and residual.keys() == historical.keys(),
            'Old D09 candidate footprints')
    for key, row in residual.items():
        require(row['instance'] == historical[key] and 0 <= row['island_and_ruled_context_cells'] <=
                min(row['island_cells'],row['ruled_context_cells']) and row['unresolved_cells'] >= 0 and
                row['unresolved_cells'] == row['plain_cells'] - row['island_cells'] - row['ruled_context_cells'] +
                row['island_and_ruled_context_cells'], f'Residual partition {key}')
    samples, results = check_sheet(doc,table,branch,data,source,ledger,residual)
    gc.collect()
    reg = Registry(str(data), str(branch/OBL/'REGISTRY.json'))
    active = {r['obligation_id']:r for r in reg.rows if r['status']=='CURRENT' and 'lp' in r['sheets']}
    ids, sets = doc['registry_codes'],doc['registry_sets']
    require(ids == sorted(active) and set(doc['unlocated'])==set(manifest['unlocated']), 'Registry roster')
    for indices in sets:
        require(indices == sorted(set(indices)) and all(0<=i<len(ids) for i in indices), 'Registry-set index')
    require(all(0 <= row['registry_set'] < len(sets) for row in table.values()), 'Block registry index')
    for key in samples:
        y,x = (n*BLOCK for n in key)
        lookup = reg.check(dict(bbox=[y,x,min(HEIGHT,y+BLOCK),min(WIDTH,x+BLOCK)]))
        reported = {ids[i] for i in sets[table[key]['registry_set']]}
        require(reported == {r['obligation_id'] for r in lookup['hits']}, f'Registry block lookup {key}')
    routes = {r['routing']['basin']:r for r in active.values() if 'routing' in r}
    require(routes.keys() == doc['basin_controls'].keys(), 'Incomplete routing inventory')
    origin_labels = set()
    for name, rul in routes.items():
        original, saved = rul['routing'], doc['basin_controls'][name]
        require(saved['native_label']==original['label'] and saved['source_obligation']==rul['obligation_id'] and
                saved['status']==original['ledger_status'] and saved['legs']==original['legs'] and
                saved['corridor_status']==original.get('corridor_status'), 'Source routing difference '+name)
        origin_labels.add(saved['native_label'])
    used = {i for row in table.values() for i,n in row['routed_origin_labels']}
    require(used <= origin_labels and len(origin_labels) == len(routes), 'Unknown or duplicated origin label')
    open_routes = sorted(r['obligation_id'] for r in routes.values() if r['routing'].get('corridor_status')=='unresolved')
    require(len(open_routes)==15 and open_routes==doc['unresolved_route_corridors'], 'Corridor count')
    results.update(registry_sample_blocks=samples, registry_sha256=manifest['registry_sha256'],
                   registry_rows=len(ids), basin_controls=len(routes), unresolved_corridors=len(open_routes),
                   historic_plain_candidates=len(residual), residual_open_blocks=sum(r['unresolved_cells']>0 for r in residual.values()),
                   residual_open_cells=sum(r['unresolved_cells'] for r in residual.values()),
                   block_table=path.relative_to(branch).as_posix(), block_table_sha256=digest(path))
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for param in ('root','work','out'):
        parser.add_argument('--'+param,type=Path,required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    try:
        result = run(args)
        (args.out/'CHECK_BLOCKS.json').write_text(json.dumps(result,indent=2)+'\n', encoding='utf-8')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
