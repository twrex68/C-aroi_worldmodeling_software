"""Crosswalk of place names for the LP sheet: every identifier for a place, resolved to one locator.

Usage: python build_crosswalk.py <project root>   -> writes CROSSWALK.json beside this script
"""
import hashlib
import json
import os
import re
import sys

ROOT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
RF1 = 'v3_new_world/modeling/intermediates/rf1/'
PART = RF1 + 'partition_20260924_v17d_lp/lp_partition.npz'
EV = 'ChatGPT/world_model/evidence/'
names = {}
problems = []


def add(alias, canonical, kind, locator, source):
    k = re.sub(r'[\s_]+', ' ', alias.strip()).upper()
    if k in names and names[k]['canonical'] != canonical:
        problems.append('alias %s claimed by %s and %s' % (alias, names[k]['canonical'], canonical))
        return
    names[k] = dict(canonical=canonical, kind=kind, locator=locator, source=source)


def rd(p):
    return json.load(open(os.path.join(ROOT, p), encoding='utf-8-sig'))


# district instances
dj = rd(RF1 + 'districts_20260920_v9/lp_districts.json')
for r in dj['instances']:
    i = r['district_instance_id']
    add(i, i, 'district instance, class ' + r['class_id'], dict(type='instance', ids=[i]), 'districts v9')
    add(i.replace('LP-', ''), i, 'district instance, class ' + r['class_id'], dict(type='instance', ids=[i]), 'districts v9')

# ranges, with the instance aliases stated in R89-1
RNG = RF1 + 'ranges_20260918_v3/lp_ranges.npz'
rt = rd(RF1 + 'range_types_ruled_20260925_v4/range_types_ruled.json')
for r in rt['ranges']:
    if r['sheet'] != 'lp':
        continue
    loc = dict(type='npz_label', path=RNG, key='range_id', values=[r['range_id']])
    kind = 'range, %s, front bearing %s' % (r['type'], r['front_bearing_deg'])
    add(r['atlas_id'], r['atlas_id'], kind, loc, 'range types ruled v4')
    add('LP-R%d' % r['range_id'], r['atlas_id'], kind, loc, 'range types ruled v4')
# R89-1 names LP-R04 as E052 and LP-R05 as E008. Those are different footprints of the same feature, so the
# instance names keep their own locator; the link is recorded as a note for the reader.
links = [dict(a='LP-R04', b='LP-E052', source='R89-1'), dict(a='LP-R05', b='LP-E008', source='R89-1')]

# rough-country regions
UPL = RF1 + 'uplift_field_20260927_v2_lp/lp_uplift_field.npz'
for nm, k in {'LP-1': 1, 'LP-3': 2, 'LP-4': 3, 'LP-5': 4, 'LP-6': 5, 'LP-2': 6, 'LP-7': 7, 'LP-8': 8}.items():
    add(nm, nm, 'rough-country region (R100, R101)', dict(type='npz_label', path=UPL, key='region_id', values=[k]), 'region bindings v2')
    add('REGION ' + nm, nm, 'rough-country region (R100, R101)', dict(type='npz_label', path=UPL, key='region_id', values=[k]), 'region bindings v2')

# basins of the R127 and R128 routing ledger
DEP = RF1 + 'basin_inventory2_20261004_w1_lp/lp_depression_labels.npz'
route = rd(RF1 + 'basin_routing_20261004_v1/basin_routing_final.json')
for key, v in route['continents'].items():
    if v['sheet'] != 'lp':
        continue
    for b, x in v['basins'].items():
        loc = dict(type='npz_label', path=DEP, key='labels', values=[int(x['basin_id'])])
        kind = 'closed basin of %s, routing status %s' % (v['name'], x.get('status'))
        add(b, v['name'] + ' basin ' + b, kind, loc, 'basin routing ledger (R127, R128)')
        add('BASIN ' + b, v['name'] + ' basin ' + b, kind, loc, 'basin routing ledger (R127, R128)')

# The combined and numbered aliases refer to the original partition bodies, including connecting water.
for alias, ids in (('Carrand system', [1]), ('Carrand Wuran Osul', [1]), ('LP-LAKE-01', [1]),
                   ('LP-LAKE-03', [3]), ('four lakes', [1, 3]), ('four-lake system', [1, 3])):
    add(alias, 'lake body ' + '+'.join(map(str, ids)), 'lake on the class raster', dict(type='partition_lake', path=PART, lake_ids=ids), 'partition v17d, R16-3')

# Each approved sparse bed has a separate native frame in its companion control JSON.
approval_path = 'ChatGPT/world_model/profiles/carrand_named_lake_beds_approval_v1.json'
approval = rd(approval_path)
lake_names = {'carrand': 'Carrand Sea', 'wuran': 'Wuran Lake', 'osul': 'Osul Lake', 'saral': 'Lake Saral'}
if not approval['approved'] or sorted(r['lake'] for r in approval['accepted_lakes']) != sorted(lake_names):
    raise ValueError('expected the four approved named lake beds')
for lake in approval['accepted_lakes']:
    with open(os.path.join(ROOT, lake['control']['path']), 'rb') as f:
        data = f.read()
    if hashlib.sha256(data).hexdigest() != lake['control']['sha256']:
        raise ValueError('lake bed control hash mismatch: ' + lake['control']['path'])
    control = json.loads(data)
    payload = lake['payload']
    if control['lake'] != lake['lake'] or control['payload'] != payload:
        raise ValueError('lake bed control and approval disagree: ' + lake['lake'])
    loc = dict(type='cells_npz', path=payload['path'], sha256=payload['sha256'],
               origin_yx=control['origin_native_yx'], shape=control['shape'])
    name = lake_names[lake['lake']]
    for alias in (name, lake['lake']):
        add(alias, name, 'approved named lake bed footprint', loc, approval_path)
add('raise mask', 'four-lake raise extent', "the author's red circle (R138)",
    dict(type='npy_crop', path='Review/overlays and ai output/S13_compositions/r138_raise_mask_native.npy', origin_yx=[1150, 2088]), 'R138-1.4')
add('falls', 'Carrand falls site', "the author's yellow box (R138)", dict(type='bbox', yxyx=[1543, 4585, 1597, 4626]), 'R138-1.1')
add('Carrand falls', 'Carrand falls site', "the author's yellow box (R138)", dict(type='bbox', yxyx=[1543, 4585, 1597, 4626]), 'R138-1.1')
add('fjord district', 'LP fjord district', "the author's red outline (R122)",
    dict(type='npz_mask', path=RF1 + 'fjord_districts_20261002_v1/fjord_districts.npz', key='lp'), 'R122-1')
add('Riftlands', 'Riftlands', 'Riftlands class', dict(type='partition_class', path=PART, classes=[10]), 'partition v17d')
add('Saral connector', 'Saral to Carrand connector', 'approved planform v3',
    dict(type='courses_json', path=EV + 'saral_connection_design_v3.work/SARAL_CONNECTION_PLANFORM_v3.json', buffer_px=6), 'approval of 10 October')
add('Angrathan Peninsula', 'Angrathan Peninsula', 'box from R16-5', dict(type='bbox', yxyx=[4855, 2747, 7514, 4790]), 'R16-5, R17-2')

# islands
inv = rd(RF1 + 'island_inventory_20261001_v3/inventory.json')
gaz = rd(RF1 + 'island_gazetteer_authored_v4.json')
groups = {i['id']: i['group'] for i in gaz['islands']}
groups['LP-ISL-097'] = 'Isles of Fain'  # R44-2 and the November 25 author answer and map
island_groups = {g: [] for g in ('Eversummer Islands', 'Isles of Fain', 'Farhold Islands')}
for x in inv['islands']:
    if x.get('sheet') != 'lp' or not x.get('gazetteer_id'):
        continue
    y0, x0, y1, x1 = x['bbox_yxyx']
    loc = dict(type='bbox', yxyx=[y0, x0, y1 + 1, x1 + 1])
    identifier = x['gazetteer_id']
    group = groups.get(identifier, x.get('group'))
    if group in island_groups:
        # inventory stores scipy slice.stop, so its upper native coordinates are exclusive.
        member = dict(id=identifier, bbox=[y0, x0, y1, x1], pixels=x['px'])
        island_groups[group].append(member)
        loc = dict(type='island_footprints', path=PART, islands=[member])
    kind = 'island, %s, group %s' % (x.get('size_bin'), group)
    add(x['gazetteer_id'], x['gazetteer_id'], kind, loc, 'island inventory v3')
for group, members in island_groups.items():
    members.sort(key=lambda m: m['id'])
    if [m['id'] for m in members] != sorted(k for k, g in groups.items() if k.startswith('LP-') and g == group):
        raise ValueError('missing or duplicate LP inventory footprint for ' + group)
    loc = dict(type='island_footprints', path=PART, islands=members)
    for alias in ([group, 'Eversummser Islands'] if group == 'Eversummer Islands' else [group]):
        add(alias, group, 'LP members of island group', loc, 'gazetteer v4, inventory v3, R44-2, R108-3 and November 25 answer')
for alias, g in (('Odar Set', 'LP-ISL-010'), ('Grand Fain', 'LP-ISL-003'), ('Sana Ger', 'LP-ISL-004'), ('Murtal', 'LP-ISL-017'),
                 ('Corprey', 'LP-ISL-030')):
    k = g.upper()
    if k in names:
        add(alias, g, names[k]['kind'], names[k]['locator'], 'gazetteer')

# The map locators belong to the versioned registry in the running checkout.
# ROOT can point at a different checkout containing the larger historical rasters.
with open(os.path.join(HERE, 'REGISTRY.json'), encoding='utf-8') as registry_file:
    for row in json.load(registry_file)['obligations']:
        if row['status'] == 'CURRENT' and 'lp' in row['sheets']:
            # The October ledger remains a locator after a routing constraint is lifted.
            routing = row.get('routing') or {}
            if routing.get('ledger_status') == 'unconstrained':
                for alias in (routing['basin'], 'BASIN ' + routing['basin']):
                    entry = names[alias]
                    if entry['locator'] != row['locator']:
                        raise ValueError('Routing amendment locator mismatch for ' + alias)
                    entry.update(kind='historical basin footprint, drainage unconstrained',
                                 source=row['obligation_id'])
            for alias in row.get('lookup_aliases', []):
                add(alias, row['place'], 'authored regional map, conservative search footprint',
                    row['locator'], row['obligation_id'])

json.dump(dict(schema='lp-place-crosswalk-v1', built='2026-11-27', names=names, links=links, problems=problems),
          open(os.path.join(HERE, 'CROSSWALK.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(names), 'names;', len(problems), 'alias problems', problems[:5])
