"""Check the official current USDA service identified by California's 2024 item."""
import argparse,json,hashlib,sys,traceback
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/fd13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
item=read(D/'dates_r1/out/california_2024_item/response.bin');base=item['url'];assert base.startswith('https://apps.geo.fpac.usda.gov/')
e=read(D/'detail_r1/out/REPORT.json')['returned_extent'];bbox=[e[k] for k in ('xmin','ymin','xmax','ymax')]
params=dict(f='json',where='Category=1',geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR=3857,outSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='true',resultRecordCount=1000)
jobs=[dict(id='service',url=base+'?f=pjson'),dict(id='catalogue',url=base+'/query?'+urlencode(params))]
def fetch(row):
 try:
  with verified_windows_response(row['url'],3000000,a.out/row['id'],request_seconds=15):pass
  p=a.out/row['id']/'response.bin';v=read(p);assert 'error' not in v,v.get('error');assert not v.get('exceededTransferLimit',False)
  row.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
  if row['id']=='catalogue':row['features']=v.get('features',[])
 except Exception as ex:row.update(status='FAILED',failure=f'{type(ex).__name__}: {ex}')
 return row
with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(fetch,jobs))
(a.out/'REPORT.json').write_text(json.dumps(dict(source_item_sha256=sha(D/'dates_r1/out/california_2024_item/response.bin'),base=base,requests=rows,source_admissions=0),indent=2)+'\n')
print(json.dumps([dict(id=x['id'],status=x['status'],count=len(x.get('features',[])),first=[f['attributes'] for f in x.get('features',[])[:2]]) for x in rows]))
