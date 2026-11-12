"""Registered exclusion screens from reconciled official vector evidence.

Adapt the existing 25 m distance-cut recipe; keep the exact candidate and all
accepted masks immutable. These cuts still require whole-candidate imagery.
"""
from pathlib import Path
from urllib.parse import urlencode
from collections import Counter
import argparse
import hashlib
import json
import sys

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from scipy.ndimage import distance_transform_edt, label
from c1_etopo_windows_v11 import verified_windows_response

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
ap = argparse.ArgumentParser()
ap.add_argument('--out', type=Path, required=True)
a = ap.parse_args()
a.out.mkdir()
sys.stdout = (a.out/'stdout.txt').open('x', buffering=1)
sys.stderr = (a.out/'stderr.txt').open('x', buffering=1)
inv = read(B/'uruguay_final_inventory_20261111/out/INVENTORY.json')
q = read(B/'uruguay_final_features_reconcile_20261111/out/REPORT.json')
feature_report = read(B/'uruguay_final_features_r2_20261111/out/REPORT.json')
assert q['landcover_complete']
receipts = []


def load(path, expected=None):
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if expected:
        assert digest == expected
    receipts.append(dict(path=str(path.relative_to(R)), sha256=digest, bytes=len(raw)))
    return json.loads(raw)


cover = load(R/q['reused_feature_path'], q['reused_sha256'])['features']
extra = next(r for r in q['records'] if r['id'] == 'missing_landcover')
cover += load(R/extra['path'], extra['sha256'])['features']
assert len(cover) == len({f['properties']['OBJECTID'] for f in cover}) == 1061
features = {}
for name in ('national_hydro_wfs_features', 'rural_roads_wfs_features'):
    row = next(r for r in feature_report['results'] if r['id'] == name)
    features[name] = load(R/row['path'], row['sha256'])['features']
    assert len(features[name]) == row['totalFeatures']
live = ['ideuy:areas_urbanizadas_3', 'ideuy:ejes_viales_ide']
assert set(live) <= set(q['current_urban_workspace_names'])
url = 'https://mapas.ide.uy/geoserver-vectorial/ideuy/wfs?'+urlencode(dict(
    service='WFS', version='1.0.0', request='GetFeature', typeName=','.join(live),
    srsName='EPSG:4326', bbox=','.join(map(str, feature_report['bbox_wgs84']))+',EPSG:4326',
    outputFormat='application/json', maxFeatures=10000))
with verified_windows_response(url, 20_000_000, a.out/'live_urban_roads', request_seconds=25):
    pass
live_doc = load(a.out/'live_urban_roads/response.bin')
assert len(live_doc['features']) == live_doc['totalFeatures'] < 10000
features['urban'] = [f for f in live_doc['features'] if f['id'].startswith('areas_urbanizadas_3.')]
features['ide_roads'] = [f for f in live_doc['features'] if f['id'].startswith('ejes_viales_ide.')]
assert len(features['urban'])+len(features['ide_roads']) == live_doc['totalFeatures']
path = B/'district_priority_masks_20261111/out/review_masks.npz'
assert hashlib.sha256(path.read_bytes()).hexdigest() == '69c86542cae032ceb2a73ab720a5cd17b6f1817f5b53d33dc35e9b18a5b3bb8a'
with np.load(path) as f:
    candidate = f['uruguay_lomadas_expanded_candidate']
    anchor = f['uruguay_lomadas_expanded_prior_anchor']
source = inv['source_record']
with rasterio.open(R/source['grid']) as ds:
    t, crs, shape = ds.transform, ds.crs, ds.shape
    assert shape == candidate.shape and ds.res == (25, 25)


def burn(rows):
    geoms = [transform_geom('EPSG:4326', crs, f['geometry']) for f in rows if f['geometry']]
    if not geoms:
        return np.zeros(shape, bool)
    return rasterize(((g, 1) for g in geoms), out_shape=shape, transform=t,
                     all_touched=True, fill=0, dtype='uint8').astype(bool)


def buffer(mask, metres):
    if not mask.any():
        return mask.copy()
    return distance_transform_edt(~mask, sampling=25) <= metres


allowed_classes = {'Herbaceo Natural', 'Cultivos > 4-5 ha', 'Cultivos Regados y de Secano < 4-5 ha'}
good = burn([f for f in cover if f['properties']['LABE_15'] in allowed_classes])
other = burn([f for f in cover if f['properties']['LABE_15'] not in allowed_classes])
forest = burn([f for f in cover if f['properties']['LABE_15'] in {'Monte Nativo', 'Plantacion Forestal'}])
hydro = burn(features['national_hydro_wfs_features'])
roads = burn(features['rural_roads_wfs_features']+features['ide_roads'])
urban = burn(features['urban'])
cuts = [('2015_other_cover_150m_or_unmapped', ~good | buffer(other, 150)),
        ('ponds_canals_civil_works_100m', buffer(hydro, 100)),
        ('mapped_roads_100m', buffer(roads, 100)), ('urban_250m', buffer(urban, 250))]
proposed = candidate.copy()
removed = {}
payload = dict(original_candidate=candidate, prior_anchor=anchor, lc2015_good=good,
               lc2015_other=other, forest2015=forest, mapped_hydro_works=hydro,
               mapped_roads=roads, mapped_urban=urban)
for name, cut in cuts:
    removed[name] = int((proposed & cut).sum())/1600
    proposed &= ~cut
    payload[name] = cut
assert not (proposed & ~candidate).any() and not (proposed & anchor).any()
payload['screened_candidate'] = proposed
np.savez_compressed(a.out/'screening_masks.npz', **payload)
with np.load(a.out/'screening_masks.npz') as f:
    assert all(np.array_equal(f[k], v) for k, v in payload.items())
groups, n = label(proposed, np.ones((3, 3), bool))
sizes = np.bincount(groups.ravel())[1:]
tiles = []
for tile in inv['imagery_tiles']:
    y0, y1, x0, x1 = tile['bbox_yxyx']
    area = int(proposed[y0:y1, x0:x1].sum())/1600
    tiles.append(dict(tile, screened_candidate_km2=area))
report = dict(status='MAPPED_CUTS_AWAIT_FULL_IMAGERY_REVIEW', candidate_before_km2=int(candidate.sum())/1600,
              candidate_after_km2=int(proposed.sum())/1600, removed_sequential_km2=removed,
              forest2015_inside_candidate_km2=int((candidate & forest).sum())/1600,
              good2015_inside_candidate_km2=int((candidate & good).sum())/1600,
              feature_counts={k: len(v) for k, v in features.items()},
              components=int(n), largest_component_km2=float(sizes.max()/1600) if sizes.size else 0,
              feature_receipts=receipts, live_features_url=url, imagery_tiles=tiles,
              mask_sha256=hashlib.sha256((a.out/'screening_masks.npz').read_bytes()).hexdigest(),
              transform=list(t), crs=crs.to_string(), layouts=0, newly_admitted_area_km2=0,
              limitations=['2015 land cover and current feature services are dated/incomplete screening evidence.',
                           '150/100/250 m guards are conservative review choices, not calibrated accuracy bounds.',
                           'Small farm works and later land-cover changes still require imagery inspection.',
                           'No source height changed; no source admission or terrain fitting.'])
(a.out/'REPORT.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps({k: report[k] for k in ('candidate_after_km2', 'removed_sequential_km2',
                                        'forest2015_inside_candidate_km2', 'feature_counts', 'components', 'largest_component_km2')}))
