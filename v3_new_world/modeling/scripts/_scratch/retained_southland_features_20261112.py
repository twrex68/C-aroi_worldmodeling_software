"""Bounded council feature evidence within the unchanged Southland frame.
REUSE CHECK: verified HTTPS transport; exact source bbox; explicit catalogue
completeness from returned IDs, not absence-of-works inference.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse,hashlib,json
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
source=read(B/'lc12/out/REPORT.json')['sources'][0]
base='https://maps.es.govt.nz/server/rest/services/Public/General/MapServer'
report=dict(source='nz_southland_downs',bbox=source['bbox_wgs84'],requests=[],layers=[],new_admission_km2=0)
def save():(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
def fetch(name,url,cap=4000000):
 row=dict(name=name,url=url);report['requests'].append(row)
 try:
  with verified_windows_response(url,cap,O/name,request_seconds=8):pass
  p=O/name/'response.bin';row.update(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size)
  q=read(p);assert 'error' not in q,q;save();return q,row
 except Exception as e:row['failure']=repr(e);save();return None,row
fetch('metadata',base+'/layers?f=pjson')
for ident,name in [(9,'roads'),(8,'highways'),(14,'river_polygons'),(16,'lakes'),(27,'drainage_network'),(28,'flood_protection'),(2,'towns')]:
 args=dict(where='1=1',geometry=','.join(map(str,source['bbox_wgs84'])),geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects')
 ids,ir=fetch(name+'_ids',base+f'/{ident}/query?'+urlencode(dict(args,f='json',returnIdsOnly='true')))
 fields='OBJECTID,Name' if name=='towns' else 'OBJECTID'
 q,fr=fetch(name+'_features',base+f'/{ident}/query?'+urlencode(dict(args,f='geojson',outFields=fields,returnGeometry='true',outSR=4326,resultRecordCount=2000,orderByFields='OBJECTID ASC')))
 row=dict(id=ident,name=name,ids_request=ir,feature_request=fr,query_complete=False)
 if q is not None:
  got=[f.get('properties',{}).get('OBJECTID',f.get('id')) for f in q.get('features',[])]
  expected=ids.get('objectIds',[]) if ids is not None else None
  row.update(count=len(got),expected_count=len(expected) if expected is not None else None,
    query_complete=expected is not None and len(got)==len(set(got)) and set(got)==set(expected) and not q.get('exceededTransferLimit',False))
 report['layers'].append(row);save();print(name,row.get('count'),row['query_complete'],flush=True)
