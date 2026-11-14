"""Acquire the four approved native DEMs, named quality vectors and frozen imagery records."""
import argparse,hashlib,json,traceback,sys
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
q=[];plan=read(R/'ChatGPT/world_model/evidence/dv13/NEXT_ROUND_PLAN.json')
for item in plan['dem_assets']:
 q.append(dict(id=item['downloadURL'].rsplit('/',1)[-1][:-4],url=item['downloadURL'],kind='dem',size=item['sizeInBytes'],cap=60000000,seconds=50))
assert sum(x['size'] for x in q)==212693983
quality=read(D/'quality_r1/out/REPORT.json')
for row in quality['requests']:
 if row['kind']=='listing':
  for entry in row['entries']:
   if entry['key'].endswith(('.dbf','.prj','.shp','.shx')):
    q.append(dict(id=row['id']+'_'+entry['key'].rsplit('.',1)[-1],url='https://prd-tnm.s3.amazonaws.com/'+entry['key'],kind='quality',size=entry['size'],cap=entry['size']+1024,seconds=12))
ids=next(x['result']['objectIds'] for x in quality['requests'] if x['id']=='imagery_ids')
for i in range(0,len(ids),20):
 part=ids[i:i+20];params=dict(f='json',objectIds=','.join(map(str,part)),outFields='*',returnGeometry='true',outSR=4326)
 q.append(dict(id='imagery_'+str(i),ids=part,url='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer/query?'+urlencode(params),kind='imagery',cap=1500000,seconds=15))
def fetch(row):
 row=dict(row);folder=a.out/row['id']
 try:
  with verified_windows_response(row['url'],row['cap'],folder,request_seconds=row['seconds']):pass
  p=folder/'response.bin';row.update(status='RETAINED',path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p))
  if 'size' in row:assert row['bytes']==row['size'], 'Catalogue byte mismatch'
  if row['kind']=='imagery':
   v=read(p);assert 'error' not in v,v.get('error');assert not v.get('exceededTransferLimit',False)
   assert sorted(f['attributes']['OBJECTID'] for f in v['features'])==sorted(row['ids'])
 except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return row
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(fetch,q))
(a.out/'REPORT.json').write_text(json.dumps(dict(requests=rows,source_admissions=0),indent=2)+'\n',encoding='utf-8')
print(json.dumps([dict(id=x['id'],status=x['status'],bytes=x.get('bytes')) for x in rows]))
