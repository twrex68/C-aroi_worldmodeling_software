"""Use the official California mirror of the same 2022 NAIP source after USGS export failures."""
import argparse,json,hashlib,sys,traceback
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import numpy as np
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/di13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base='https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer'
prior=read(D/'recover_r1/out/REPORT.json')['requests'];images=[x for x in prior if x['kind']=='image'];bbox=images[0]['bbox_3857']
query=dict(f='json',where='Category=1',geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR=3857,outSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='true',resultRecordCount=1000)
jobs=[dict(id='service',url=base+'?f=pjson',kind='metadata',cap=1000000),dict(id='catalogue',url=base+'/query?'+urlencode(query),kind='metadata',cap=3000000)]
for old in images:
 p=dict(f='json',bbox=','.join(map(str,old['bbox_3857'])),bboxSR=3857,imageSR=3857,size=f"{old['width']},{old['height']}",format='png',transparent='true',interpolation='RSP_BilinearInterpolation')
 jobs.append(dict(id=old['id'],url=base+'/exportImage?'+urlencode(p),kind='export',cap=1000000,requested_bbox_3857=old['bbox_3857'],width=old['width'],height=old['height']))
def fetch(row):
 try:
  with verified_windows_response(row['url'],row['cap'],a.out/row['id'],request_seconds=15):pass
  raw=a.out/row['id']/'response.bin';v=read(raw);assert 'error' not in v,v.get('error');assert not v.get('exceededTransferLimit',False);row.update(status='RETAINED',path=raw.relative_to(R).as_posix(),sha256=sha(raw),bytes=raw.stat().st_size)
  if row['kind']=='export':
   assert v['width']==row['width'] and v['height']==row['height'];row['returned_extent']=v['extent'];row['image_url']=v['href'];assert v['href'].startswith('https://gis.wildlife.ca.gov/')
   with verified_windows_response(v['href'],20000000,a.out/(row['id']+'_pixels'),request_seconds=15):pass
   image_path=a.out/(row['id']+'_pixels')/'response.bin';im=Image.open(image_path);im.load();assert im.size==(v['width'],v['height']);pixels=np.asarray(im.convert('RGBA'));row['image']=dict(path=image_path.relative_to(R).as_posix(),sha256=sha(image_path),bytes=image_path.stat().st_size,opaque_pixels=int((pixels[:,:,3]==255).sum()),total_pixels=pixels.shape[0]*pixels.shape[1]);im.thumbnail((1250,1250));im.save(a.out/(row['id']+'_raw.png'))
 except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return row
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(fetch,jobs))
(a.out/'REPORT.json').write_text(json.dumps(dict(requests=rows,official_service_listing='https://wildlife.ca.gov/Data/GIS/Map-Services',same_parent='USDA NAIP 2022; California service mirror is not an independent terrain example/provider family.',source_admissions=0),indent=2)+'\n');print(json.dumps([dict(id=x['id'],status=x['status'],image=x.get('image')) for x in rows]))
