"""Resolve exact local quality-vector files and a bounded imagery ID query."""
import argparse,hashlib,json,sys,traceback,xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=read(D/'context_r1/out/REPORT.json');q=[]
for prefix in next(x for x in c['requests'] if x['id']=='wu5_quality')['prefixes']:
 ident=prefix.rstrip('/').rsplit('/',1)[-1]
 if ident in ('low_confidence_polygons','snow_extent_polygon','temporal_polygon','work_unit_index'):
  q.append(dict(id=ident,url='https://prd-tnm.s3.amazonaws.com/?'+urlencode({'list-type':2,'prefix':prefix,'max-keys':1000}),kind='listing',cap=1000000))
reports=next(x for x in c['requests'] if x['id']=='wu5_reports')['entries']
for entry in reports:
 if entry['key'].endswith('_FINAL_DEM_Report.txt'):q.append(dict(id='qa_dem_report',url='https://prd-tnm.s3.amazonaws.com/'+entry['key'],kind='text',cap=2000000))
base=read(R/'ChatGPT/world_model/evidence/dv13/catalogue_r1/out/REPORT.json');p=base['geometry']['study']['outline_lonlat'];bbox=[min(v[0] for v in p),min(v[1] for v in p),max(v[0] for v in p),max(v[1] for v in p)]
params=dict(f='json',where="Category=1 AND State='CA'",geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',returnIdsOnly='true')
q.append(dict(id='imagery_ids',url='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer/query?'+urlencode(params),kind='json',cap=1000000))
def fetch(row):
 row=dict(row);folder=a.out/row['id']
 try:
  with verified_windows_response(row['url'],row['cap'],folder,request_seconds=12):pass
  p=folder/'response.bin';row.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
  if row['kind']=='listing':
   root=ET.parse(p).getroot();ns={'s':'http://s3.amazonaws.com/doc/2006-03-01/'};assert root.findtext('s:IsTruncated',namespaces=ns)=='false'
   row['entries']=[dict(key=e.findtext('s:Key',namespaces=ns),size=int(e.findtext('s:Size',namespaces=ns))) for e in root.findall('s:Contents',ns)]
  elif row['kind']=='json':
   v=read(p);assert 'error' not in v,v.get('error');assert not v.get('exceededTransferLimit',False);row['result']=v
 except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return row
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(fetch,q))
(a.out/'REPORT.json').write_text(json.dumps(dict(requests=rows,source_admissions=0),indent=2)+'\n',encoding='utf-8');print(json.dumps([dict(id=x['id'],status=x['status']) for x in rows]))
