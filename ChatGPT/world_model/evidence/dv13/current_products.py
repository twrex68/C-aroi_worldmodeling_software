"""Resolve the provider's explicit Current tags and pin their linked XML."""
import argparse,hashlib,json,re,sys,traceback,xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dv13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
cat=read(D/'catalogue_r1/out/REPORT.json');ds=read(D/'metadata_r1/out/datasets/response.bin');tags=next(x for x in ds if x['id']=='elevation-products-three-dep')['tags']
queries=[]
for name,ident in [('dem10','one-third-arc-second-dem'),('dem30','one-arc-second-dem')]:
 tag=next(x for x in tags if x['id']==ident);assert tag['addCurrent']
 params=dict(datasets=tag['sbDatasetTag']+' Current',bbox=','.join(map(str,cat['query_bbox_lonlat'])),prodFormats='GeoTIFF',max=100,offset=0)
 queries.append(dict(id=name,url='https://tnmaccess.nationalmap.gov/api/v1/products?'+urlencode(params),kind='json'))
def fetch(q):
 q=dict(q);folder=a.out/q['id']
 try:
  with verified_windows_response(q['url'],1500000,folder,request_seconds=5):pass
  p=folder/'response.bin';q.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
  if q['kind']=='json':
   data=read(p);assert not data.get('error');assert data['total']==len(data['items'])<=100;q.update(total=data['total'],items=data['items'])
  else:
   root=ET.parse(p).getroot();get=lambda s:[' '.join((x.text or '').split()) for x in root.findall('.//'+s)]
   q['fields']={s:get(s) for s in ('title','pubdate','begdate','enddate','current','horizdn','altdatum','altunits','latres','longres','altres','accconst','useconst','vertaccr','horizpar','procdesc','onlink','networkr')}
 except Exception as e:q.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return q
with ThreadPoolExecutor(max_workers=3) as pool:catalogues=list(pool.map(fetch,queries))
requests=[]
for group in catalogues:
 if group['status']!='RETAINED':continue
 assert len(group['items'])<=4,'Unexpected product partition; inspect before further requests'
 for item in group['items']:
  assert '/historical/' not in item['downloadURL']
  requests.append(dict(id=group['id']+'_'+re.search(r'n\d+w\d+',item['title'])[0],url=item['vendorMetaUrl'],kind='xml',source_id=item['sourceId']))
with ThreadPoolExecutor(max_workers=3) as pool:metadata=list(pool.map(fetch,requests))
out=dict(catalogue_sha256=sha(D/'catalogue_r1/out/REPORT.json'),dataset_list_sha256=sha(D/'metadata_r1/out/datasets/response.bin'),catalogues=catalogues,metadata=metadata,source_admissions=0,elevation_bytes_downloaded=0)
(a.out/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(catalogues=[dict(id=x['id'],status=x['status'],total=x.get('total')) for x in catalogues],metadata=[dict(id=x['id'],status=x['status']) for x in metadata])))
