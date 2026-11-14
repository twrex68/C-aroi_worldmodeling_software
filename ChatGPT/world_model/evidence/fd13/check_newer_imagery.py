"""Retain bounded primary-source date/endpoint checks after identifying intervening floods."""
import argparse,json,hashlib,sys,traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
jobs=[dict(id='cdfw_services',url='https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing?f=pjson'),
 dict(id='california_2024_item',url='https://www.arcgis.com/sharing/rest/content/items/061537e1c20744cb95506c12a028bff4?f=pjson'),
 dict(id='nps_2023_flood',url='https://www.nps.gov/deva/learn/nature/hilary.htm')]
def fetch(row):
 try:
  with verified_windows_response(row['url'],1000000,a.out/row['id'],request_seconds=15):pass
  p=a.out/row['id']/'response.bin';raw=p.read_text(encoding='utf-8-sig');row.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
  if row['id']!='nps_2023_flood':
   v=json.loads(raw);assert 'error' not in v,v.get('error');row['metadata']=v
  else:
   assert '2023' in raw and 'Hilary' in raw;row['finding']='NPS records August 2023 flooding and subsequent road repairs, after the June 2022 imagery and before the retained 2024 terrain. It does not map the exact affected area of this study.'
 except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return row
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(fetch,jobs))
(a.out/'REPORT.json').write_text(json.dumps(dict(requests=rows,source_admissions=0,new_layouts=0),indent=2)+'\n')
print(json.dumps([dict(id=x['id'],status=x['status'],url=x.get('metadata',{}).get('url'),owner=x.get('metadata',{}).get('owner'),services=x.get('metadata',{}).get('services')) for x in rows]))
