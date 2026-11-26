"""Facts for verifying the LP obligations assumed to be in the 1 October geography base (read-only).

Usage: python verify_base_facts.py <project root>   -> writes BASE_FACTS.json beside this script
"""
import collections
import glob
import json
import os
import sys

import numpy as np

ROOT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
RF1 = os.path.join(ROOT, 'v3_new_world', 'modeling', 'intermediates', 'rf1')
F = {}

part = np.load(os.path.join(RF1, 'partition_20260924_v17d_lp', 'lp_partition.npz'))
cls, lake_id, land = part['cls'], part['lake_id'], part['land_final']
H, W = cls.shape


def touches(a, b):
    """Count cells of mask a with a 4-neighbour in mask b."""
    t = np.zeros_like(a)
    t[1:, :] |= b[:-1, :]
    t[:-1, :] |= b[1:, :]
    t[:, 1:] |= b[:, :-1]
    t[:, :-1] |= b[:, 1:]
    return int((a & t).sum())


lake, ocean, fjord, chan, rift = cls == 2, cls == 0, cls == 1, cls == 3, cls == 10
ids, cnt = np.unique(lake_id[lake_id > 0], return_counts=True)
F['lakes'] = dict(bodies={int(i): int(c) for i, c in zip(ids, cnt)}, lake_px=int(lake.sum()),
                  lake_cells_touching_ocean=touches(lake, ocean), lake_cells_touching_fjord=touches(lake, fjord))
F['fjord'] = dict(px=int(fjord.sum()), fjord_cells_touching_ocean=touches(fjord, ocean),
                  fjord_cells_touching_lake=touches(fjord, lake))
F['channels'] = dict(px=int(chan.sum()))
F['rift'] = dict(px=int(rift.sum()), ruled_core_px=162636, ruled_full_basin_px=540404)

# districts
dj = json.load(open(os.path.join(RF1, 'districts_20260920_v9', 'lp_districts.json'), encoding='utf-8-sig'))
dz = np.load(os.path.join(RF1, 'districts_20260920_v9', 'lp_districts.npz'))
inst = dz['instance']
bp = int(dj['block_px'])
by_id = {r['district_instance_id']: (k, r) for k, r in enumerate(dj['instances'], 1)}
lon_of = lambda xb: 17.2889 + (xb * bp + bp / 2) * 0.012311
lat_of = lambda yb: 81.6445 - (yb * bp + bp / 2) * 0.012243
F['instances'] = {}
for name in ('LP-E038', 'LP-E002', 'LP-E008', 'LP-E052', 'LP-E067', 'LP-E068', 'LP-E041'):
    k, r = by_id[name]
    ys, xs = np.nonzero(inst == k)
    F['instances'][name] = dict(class_id=r['class_id'], glacial=bool(r['glacial']), note=r['note'],
                                centroid_lat=round(float(lat_of(ys.mean())), 2), centroid_lon=round(float(lon_of(xs.mean())), 2),
                                blocks=int(len(ys)))
F['d15_instances'] = [r['district_instance_id'] for r in dj['instances'] if r['class_id'] == 'D15']

# rough regions against district classes
up = np.load(os.path.join(RF1, 'uplift_field_20260927_v2_lp', 'lp_uplift_field.npz'))
rid = up['region_id']
names = {1: 'LP-1', 2: 'LP-3', 3: 'LP-4', 4: 'LP-5', 5: 'LP-6', 6: 'LP-2', 7: 'LP-7', 8: 'LP-8'}
cid = {k: r['class_id'] for k, r in enumerate(dj['instances'], 1)}
inst_px = np.zeros((H, W), inst.dtype)  # the block raster stops short of the sheet edge; pad with zero
_k = np.kron(inst, np.ones((bp, bp), dtype=inst.dtype))[:H, :W]
inst_px[:_k.shape[0], :_k.shape[1]] = _k
F['regions'] = {}
for k, nm in names.items():
    m = rid == k
    c = collections.Counter(cid.get(int(i), 'none') for i in inst_px[m][::7])
    tot = sum(c.values())
    pc = collections.Counter(int(v) for v in cls[m][::7])
    F['regions'][nm] = dict(px=int(m.sum()), district_class_share={a: round(b / tot, 3) for a, b in c.most_common(4)},
                            partition_class_share={str(a): round(b / tot, 3) for a, b in pc.most_common(4)},
                            upl_mean_m=round(float(np.nanmedian(up['upl_mean'][m][::7])), 1),
                            upl_peak_m=round(float(np.nanmedian(up['upl_peak'][m][::7])), 1))
F['lone_target_cells'] = int(np.isfinite(up['lone_target']).sum() if up['lone_target'].dtype.kind == 'f' else (up['lone_target'] > 0).sum())

# ranges
rng = np.load(os.path.join(RF1, 'ranges_20260918_v3', 'lp_ranges.npz'))
F['range_ids'] = [int(v) for v in np.unique(rng['range_id']) if v > 0]
rt = sorted(glob.glob(os.path.join(RF1, 'range_types_ruled_20260925_v4', '*')))
F['range_types_files'] = [os.path.basename(p) for p in rt]
for p in rt:
    if p.endswith('.json') and 'PROVENANCE' not in p:
        d = json.load(open(p, encoding='utf-8'))
        s = d.get('sheets', d)
        lp = s.get('lp') if isinstance(s, dict) else None
        F['range_types_lp'] = json.loads(json.dumps(lp))[:20] if isinstance(lp, list) else lp
        break

# islands
inv = json.load(open(os.path.join(RF1, 'island_inventory_20261001_v3', 'inventory.json'), encoding='utf-8'))
isl = {x['gazetteer_id']: x for x in inv['islands'] if x.get('sheet') == 'lp' and x.get('gazetteer_id')}
F['islands'] = {g: dict(group=isl[g].get('group'), size_bin=isl[g].get('size_bin'), authored_exception=isl[g].get('authored_exception'),
                        status=str(isl[g].get('status'))[:140]) for g in ('LP-ISL-097', 'LP-ISL-010', 'LP-ISL-003', 'LP-ISL-004', 'LP-ISL-017', 'LP-ISL-141') if g in isl}
F['island_overrides_applied'] = inv.get('overrides_applied')

# boxes
F['angrathan_box_land_share'] = round(float(land[4855:7514, 2747:4790].mean()), 3)
F['lp_isl_141_box'] = dict(land_px=int(land[7559:7572, 6686:6741].sum()), touches_sheet_bottom=bool(land[7571, 6686:6741].any()))
F['north_of_55N_land_px'] = int(land[:2176].sum())

# marine registry and fjord regions
mr = sorted(glob.glob(os.path.join(RF1, 'l2_marine_registry_v*.json')))
F['marine_registry_files'] = [os.path.basename(p) for p in mr]
if mr:
    t = open(mr[-1], encoding='utf-8').read()
    F['marine_registry_mentions'] = {k: (k in t) for k in ('CB-01', 'east-dipping', 'Sana Ger', 'Isles of Fain', 'Deep Channel', 'Minith', 'HS-01', 'B3', 'B10')}
fr = os.path.join(RF1, 'fjord_regions_20260926_v2_lp')
F['fjord_regions_v2_files'] = sorted(os.listdir(fr)) if os.path.isdir(fr) else None
F['lake_level_base'] = {}
elev = np.load(os.path.join(RF1, 'drainage_integrity_20261001_c2_lp', 'lp_elev_integrity.npy'), mmap_mode='r')
for i in ids:
    v = np.asarray(elev[::2, ::2])[lake_id[::2, ::2] == i]
    F['lake_level_base'][int(i)] = dict(median_m=round(float(np.median(v)), 2), spread_m=round(float(v.max() - v.min()), 3))
json.dump(F, open(os.path.join(HERE, 'BASE_FACTS.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(json.dumps(F, indent=1, ensure_ascii=False)[:6000])
