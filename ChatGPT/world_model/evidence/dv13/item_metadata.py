"""Retain linked item XML, map metadata, and the official dataset list."""
import argparse,hashlib,json,re,sys,traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dv13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=read(D/'catalogue_r1/out/REPORT.json');items=c['requests'][0]['items'];selected=[]
for tile in ('n36w117','n36w118','n37w117','n37w118'):
 group=[x for x in items if tile in x['title']];chosen=max(group,key=lambda x:(x['publicationDate'],x['lastUpdated']));selected.append(chosen)
queries=[dict(id=re.search(r'n\d+w\d+',x['title'])[0],url=x['vendorMetaUrl'],kind='xml',catalogue_source_id=x['sourceId']) for x in selected]
for name in ('00README.txt','SIM3013.met'):
 assert ('href="'+name+'"') in (D/'catalogue_r1/out/sim3013_index/response.bin').read_text()
 queries.append(dict(id=name.replace('.','_'),url='https://pubs.usgs.gov/sim/3013/downloads/'+name,kind='text'))
queries.append(dict(id='datasets',url='https://tnmaccess.nationalmap.gov/api/v1/datasets',kind='json'))
def fetch(q):
 q=dict(q);folder=a.out/q['id']
 try:
  with verified_windows_response(q['url'],1500000,folder,request_seconds=4):pass
  p=folder/'response.bin';q.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
 except Exception as e:q.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return q
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(fetch,queries))
out=dict(catalogue_sha256=sha(D/'catalogue_r1/out/REPORT.json'),selected_historical_10m=selected,selection_rule='Latest publication in the returned historical collection per tile; not a claim of current latest product.',requests=rows,source_admissions=0,elevation_bytes_downloaded=0)
(a.out/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps([dict(id=x['id'],status=x['status']) for x in rows]))
