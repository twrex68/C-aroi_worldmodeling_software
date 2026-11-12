"""Correct observed service routing and bound oversized forest geometry.

IDE's public aliases returned capabilities regardless of the feature query.
Use their advertised GetFeature endpoints. Preserve the 25 MB forest partial;
request its 2015 map with explicit 0.00002 degree geometric generalization.
The two intersecting road districts replace the rejected all-district query.
"""
from pathlib import Path
from urllib.parse import urlsplit, parse_qs, urlencode, urlunsplit
import argparse
from collections import Counter
import hashlib
import json
import sys
import xml.etree.ElementTree as ET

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
previous = read(B/'uruguay_final_features_20261111/out/REPORT.json')
items = []
for row in previous['results']:
    if row['id'] == 'landcover2015_count':
        continue
    u = urlsplit(row['url'])
    query = {k: v[0] for k, v in parse_qs(u.query).items()}
    if row['id'] == 'landcover2015':
        query.update(maxAllowableOffset='0.00002', geometryPrecision='6')
    else:
        service = row['id'].replace('_features', '')
        xml = ET.fromstring((P/service/'response.bin').read_bytes())
        op = next(n for n in xml.iter() if n.tag.endswith('Operation') and n.attrib.get('name') == 'GetFeature')
        endpoint = next(n.attrib['{http://www.w3.org/1999/xlink}href'] for n in op.iter() if n.tag.endswith('Get'))
        if service == 'rural_roads_wfs':
            endpoint = 'https://geoservicios.mtop.gub.uy/geoserver/caminerias_intendencias/wfs'
            query['typeName'] = 'caminerias_intendencias:v_camineria_durazno,caminerias_intendencias:v_camineria_tacuarembo'
        u = urlsplit(endpoint)
    items.append((row['id'], urlunsplit((u.scheme, u.netloc, u.path, urlencode(query), ''))))
results = []
for name, url in items:
    row = dict(id=name, url=url)
    try:
        dest = a.out/name
        with verified_windows_response(url, 35_000_000, dest, request_seconds=30):
            pass
        p = dest/'response.bin'
        raw = p.read_bytes()
        j = json.loads(raw)
        assert 'error' not in j and j['type'] == 'FeatureCollection'
        features = j['features']
        assert not j.get('exceededTransferLimit', False)
        assert len(features) < (2000 if name == 'landcover2015' else 10000)
        if isinstance(j.get('totalFeatures'), int):
            assert len(features) == j['totalFeatures']
        if name == 'landcover2015':
            assert len(features) == previous['results'][0]['count'] == 1061
            row.update(classes=dict(Counter(f['properties']['LABE_15'] for f in features)),
                       maxAllowableOffset_degrees=.00002, geometryPrecision=6)
        row.update(path=str(p.relative_to(R)), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                   count=len(features), totalFeatures=j.get('totalFeatures'),
                   feature_types=dict(Counter(str(f.get('id', '')).split('.')[0] for f in features)),
                   property_examples=[f['properties'] for f in features[:2]])
    except Exception as exc:
        row['failure'] = repr(exc)
    results.append(row)
    (a.out/(name+'.json')).write_text(json.dumps(row, indent=2), encoding='utf-8')
    print(json.dumps(row), flush=True)
(a.out/'REPORT.json').write_text(json.dumps(dict(results=results, layouts=0, terrain_attempts=0,
                                                bbox_wgs84=previous['bbox_wgs84']), indent=2), encoding='utf-8')
