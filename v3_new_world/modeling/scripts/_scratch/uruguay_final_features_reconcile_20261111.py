"""Resolve the one land-cover ID omitted by the generalized spatial query."""
from pathlib import Path
from urllib.parse import urlsplit, parse_qs, urlencode
from collections import Counter
import argparse
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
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
records = []


def fetch(name, url, cap=12_000_000):
    p = a.out/name
    with verified_windows_response(url, cap, p, request_seconds=25):
        pass
    payload = p/'response.bin'
    raw = payload.read_bytes()
    records.append(dict(id=name, url=url, path=str(payload.relative_to(R)),
                        bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()))
    return raw


prev = read(B/'uruguay_final_features_20261111/out/REPORT.json')
query = {k: v[0] for k, v in parse_qs(urlsplit(prev['results'][0]['url']).query).items()}
query.pop('returnCountOnly')
query['returnIdsOnly'] = 'true'
endpoint = prev['results'][0]['url'].split('?')[0]+'?'
ids_doc = json.loads(fetch('landcover_ids', endpoint+urlencode(query)))
ids = set(ids_doc['objectIds'])
part = B/'uruguay_final_features_r2_20261111/out/landcover2015/response.bin'
part_doc = json.loads(part.read_bytes())
present = {f['properties']['OBJECTID'] for f in part_doc['features']}
assert len(ids) == 1061 and len(present) == len(part_doc['features']) == 1060 and present <= ids
missing = sorted(ids-present)
query = dict(objectIds=','.join(map(str, missing)), outFields='OBJECTID,LABE_15,TEMA_15,CODE_15',
             returnGeometry='true', outSR=4326, f='geojson', maxAllowableOffset='.00002', geometryPrecision=6)
extra = json.loads(fetch('missing_landcover', endpoint+urlencode(query)))
assert len(extra['features']) == len(missing)
assert {f['properties']['OBJECTID'] for f in extra['features']} == set(missing)
assert all(f['geometry'] for f in extra['features'])
all_features = part_doc['features']+extra['features']
report = dict(landcover_complete=True, expected_ids=1061, unique_returned_ids=len(present|set(missing)),
              reused_feature_path=str(part.relative_to(R)), reused_sha256=hashlib.sha256(part.read_bytes()).hexdigest(),
              recovered_ids=missing, recovered_properties=[f['properties'] for f in extra['features']],
              classes=dict(Counter(f['properties']['LABE_15'] for f in all_features)),
              maxAllowableOffset_degrees=.00002, geometryPrecision=6, layouts=0)
try:
    raw = fetch('live_urban_capabilities', 'https://mapas.ide.uy/geoserver-vectorial/ideuy/wfs?service=WFS&version=2.0.0&request=GetCapabilities', 4_000_000)
    tree = ET.fromstring(raw)
    names = [n.text for ft in tree.iter() if ft.tag.split('}')[-1] == 'FeatureType'
             for n in ft if n.tag.split('}')[-1] == 'Name']
    report['current_urban_workspace_names'] = names
except Exception as exc:
    report['urban_failure'] = repr(exc)
report['records'] = records
(a.out/'REPORT.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report), flush=True)
