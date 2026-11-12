"""Bounded official feature reads inside the retained candidate's envelope."""
from pathlib import Path
from urllib.parse import urlencode
import argparse
import hashlib
import json
import sys
import xml.etree.ElementTree as ET

import rasterio
from rasterio.warp import transform_bounds
from c1_etopo_windows_v11 import verified_windows_response

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
P = B/'uruguay_final_inventory_20261111/out'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True, type=Path)
a = ap.parse_args()
a.out.mkdir()
sys.stdout = (a.out/'stdout.txt').open('x', buffering=1)
sys.stderr = (a.out/'stderr.txt').open('x', buffering=1)
inv = read(P/'INVENTORY.json')
boxes = [r['bounds_utm'] for r in inv['imagery_tiles']]
bounds = [min(b[0] for b in boxes), min(b[1] for b in boxes),
          max(b[2] for b in boxes), max(b[3] for b in boxes)]
wgs = transform_bounds(inv['crs'], 'EPSG:4326', *bounds, densify_pts=21)
arc = 'https://sit.mvot.gub.uy/arcgis/rest/services/04_MTERR/PRODUCCI%C3%93N/MapServer/2/query?'
base = dict(where='1=1', geometry=','.join(map(str, bounds)), geometryType='esriGeometryEnvelope',
            inSR=32721, spatialRel='esriSpatialRelIntersects')
items = [('landcover2015_count', arc+urlencode(dict(base, returnCountOnly='true', f='json'))),
         ('landcover2015', arc+urlencode(dict(base, outFields='OBJECTID,LABE_15,TEMA_15,CODE_15',
                                            outSR=4326, returnGeometry='true', resultRecordCount=2000, f='geojson')))]
caps = dict((r['id'], r) for r in read(P/'SERVICES.json'))
names = {}
for service in ('national_hydro_wfs', 'urban_areas_wfs', 'rural_roads_wfs'):
    root = ET.fromstring((R/caps[service]['path']).read_bytes())
    names[service] = [n.text for ft in root.iter() if ft.tag.split('}')[-1] == 'FeatureType'
                     for n in ft if n.tag.split('}')[-1] == 'Name']
hydro_names = ['hidrografia:'+name for name in ('embalse_tajamar_a', 'agua_estancada_desconocida_a',
                'lago_laguna_a', 'canal_l', 'canal_a', 'limite_obra_civil_l', 'limite_obra_civil_a')]
assert set(hydro_names) <= set(names['national_hydro_wfs'])
for service, selected in [('national_hydro_wfs', hydro_names), ('urban_areas_wfs', names['urban_areas_wfs']),
                           ('rural_roads_wfs', names['rural_roads_wfs'])]:
    endpoint = caps[service]['url'].split('?')[0]+'?'
    query = dict(service='WFS', version='1.0.0', request='GetFeature', typeName=','.join(selected),
                 srsName='EPSG:4326', bbox=','.join(map(str, wgs))+',EPSG:4326',
                 outputFormat='application/json', maxFeatures=10000)
    items.append((service+'_features', endpoint+urlencode(query)))
results = []
for name, url in items:
    item = dict(id=name, url=url)
    try:
        dest = a.out/name
        with verified_windows_response(url, 25_000_000, dest, request_seconds=25):
            pass
        payload = dest/'response.bin'
        raw = payload.read_bytes()
        j = json.loads(raw)
        assert 'error' not in j, j
        item.update(path=str(payload.relative_to(R)), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        if 'features' in j:
            item.update(count=len(j['features']), totalFeatures=j.get('totalFeatures'),
                        exceededTransferLimit=j.get('exceededTransferLimit', False),
                        feature_types=sorted(set(str(f.get('id', '')).split('.')[0] for f in j['features'])),
                        property_examples=[f['properties'] for f in j['features'][:2]])
            assert not item['exceededTransferLimit']
            assert len(j['features']) < (2000 if name == 'landcover2015' else 10000)
            if isinstance(j.get('totalFeatures'), int):
                assert len(j['features']) == j['totalFeatures']
            if name == 'landcover2015':
                from collections import Counter
                item['classes'] = dict(Counter(f['properties']['LABE_15'] for f in j['features']))
        else:
            item['count'] = j['count']
    except Exception as exc:
        item['failure'] = repr(exc)
    results.append(item)
    (a.out/(name+'.json')).write_text(json.dumps(item, indent=2), encoding='utf-8')
    print(json.dumps(item), flush=True)
report = dict(bounds_utm=bounds, bbox_wgs84=wgs, results=results, layouts=0, terrain_attempts=0,
              source_provenance='IDE Uruguay hydro/urban, MTOP rural roads, MVOT DINOT LCCS 2015; screening evidence, not surveyed completeness.')
(a.out/'REPORT.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
