"""Use the proven spatial query after the long object-ID request returned 403."""
from pathlib import Path
from urllib.parse import urlencode
import argparse,hashlib,json,sys
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);a=ap.parse_args();a.out.mkdir()
sys.stdout=(a.out/'stdout.txt').open('x',buffering=1);sys.stderr=(a.out/'stderr.txt').open('x',buffering=1)
prior=read(B/'urf12/out/REPORT.json');receipt=next(x for x in prior['receipts'] if x['id']=='landcover_ids');assert sha(R/receipt['path'])==receipt['sha256']
ids=set(read(R/receipt['path'])['objectIds']);assert len(ids)<2000
arc='https://sit.mvot.gub.uy/arcgis/rest/services/04_MTERR/PRODUCCI%C3%93N/MapServer/2/query?';receipts=[]
def fetch(name,query):
    url=arc+urlencode(query)
    with verified_windows_response(url,35000000,a.out/name,request_seconds=25):pass
    p=a.out/name/'response.bin';j=read(p);assert 'error' not in j and not j.get('exceededTransferLimit',False)
    receipts.append(dict(path=str(p.relative_to(R)),sha256=sha(p),url=url));return j['features']
try:
    rows=fetch('spatial',dict(where='1=1',geometry=','.join(map(str,prior['bounds_utm'])),geometryType='esriGeometryEnvelope',inSR=32721,spatialRel='esriSpatialRelIntersects',outFields='OBJECTID,LABE_15,TEMA_15,CODE_15',returnGeometry='true',outSR=4326,f='geojson',maxAllowableOffset='.00002',geometryPrecision=6,resultRecordCount=2000))
    have={f['properties']['OBJECTID'] for f in rows};assert have<=ids
    if ids-have:
        assert len(ids-have)<50
        rows+=fetch('missing',dict(objectIds=','.join(map(str,sorted(ids-have))),outFields='OBJECTID,LABE_15,TEMA_15,CODE_15',returnGeometry='true',outSR=4326,f='geojson',maxAllowableOffset='.00002',geometryPrecision=6))
    assert len(rows)==len(ids) and {f['properties']['OBJECTID'] for f in rows}==ids and all(f['geometry'] for f in rows)
    p=a.out/'landcover_complete.json';p.write_text(json.dumps(dict(type='FeatureCollection',features=rows)))
    result=dict(complete=True,count=len(rows),path=str(p.relative_to(R)),sha256=sha(p))
except Exception as exc:result=dict(complete=False,failure=repr(exc))
(a.out/'REPORT.json').write_text(json.dumps(dict(result=result,receipts=receipts,prior_ids=receipt),indent=2));print(json.dumps(result))
