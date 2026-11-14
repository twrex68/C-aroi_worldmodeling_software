"""Read bounded official catalogues for the frozen Death Valley proposal."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dv13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ctl=read(D/'CONTROL.json')
for f in ctl['frozen_inputs']:assert sha(R/f['path'])==f['sha256']
cat=read(R/ctl['frozen_inputs'][0]['path']);candidate=next(x for x in cat['candidates'] if x['candidate_id']=='death_valley_fans')
screen=read(R/ctl['frozen_inputs'][1]['path']);geometry=next(x for x in screen['proposed_geometries'] if x['candidate_id']=='death_valley_fans' and x['bank_id']=='D11')
xy=geometry['context']['outline_lonlat'];bbox=[min(p[0] for p in xy),min(p[1] for p in xy),max(p[0] for p in xy),max(p[1] for p in xy)]
queries=[]
for name,res in [('dem10','1/3'),('dem30','1')]:
 params=dict(datasets=f'National Elevation Dataset (NED) {res} arc-second',bbox=','.join(map(str,bbox)),prodFormats='GeoTIFF',max=100,offset=0)
 queries.append(dict(id=name,url='https://tnmaccess.nationalmap.gov/api/v1/products?'+urlencode(params),response_kind='json'))
queries.append(dict(id='sim3013_index',url='https://pubs.usgs.gov/sim/3013/downloads/',response_kind='html'))
def fetch(q):
 q=dict(q);folder=a.out/q['id']
 try:
  with verified_windows_response(q['url'],2000000,folder,request_seconds=8):pass
  p=folder/'response.bin';q.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
  if q['response_kind']=='json':
   data=read(p);assert not data.get('error'),data.get('error');items=data['items'];assert data['total']==len(items)<=100,'Catalogue pagination incomplete'
   q.update(total=data['total'],items=items,complete_catalogue_response=True)
 except Exception as e:q.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return q
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(fetch,queries))
report=dict(candidate=candidate,geometry=geometry,query_bbox_lonlat=bbox,requests=rows,source_admissions=0,elevation_bytes_downloaded=0,
 limits=['Catalogue tile footprints are not verified raster coverage or eligible area.','Publication dates are not local acquisition dates.','Old roster wording about unapproved footprints is superseded by approval of all eleven rosters; qualification remains separate.'])
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(requests=[dict(id=x['id'],status=x['status'],total=x.get('total')) for x in rows],bbox=bbox)))
