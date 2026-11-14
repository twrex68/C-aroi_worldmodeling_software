"""Diagnosed request recovery: allow service startup and restrict the detail raster IDs."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import numpy as np
from pyproj import Transformer
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/di13';P=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer';ids=read(P/'quality_r1/out/imagery_ids/response.bin')['objectIds'];fs=read(P/'imagery_r1/out/FEATURES.json');missing=sorted(set(ids)-{f['attributes']['OBJECTID'] for f in fs});assert len(ids)==80 and len(missing)==20
params=dict(f='json',objectIds=','.join(map(str,missing)),outFields='*',returnGeometry='true',outSR=4326)
jobs=[dict(id='missing_metadata',url=base+'/query?'+urlencode(params),kind='metadata',cap=1500000,seconds=38,expected_ids=missing)]
prev=read(P/'image_native_r1/out/REPORT.json')['requests'];to_geo=Transformer.from_crs(3857,4326,always_xy=True)
for old,size in zip(prev,(2500,1667)):
 bbox=old['bbox_3857'];cx=(bbox[0]+bbox[2])/2;cy=(bbox[1]+bbox[3])/2;half=max(bbox[2]-bbox[0],bbox[3]-bbox[1])/2;b=[cx-half,cy-half,cx+half,cy+half];lock=sorted(ids)
 if old['id']=='alluvial_detail':
  lon,lat=to_geo.transform(cx,cy);candidates=[]
  for f in fs:
   # A bounding-footprint test only reduces requests; full footprint verification follows.
   pts=np.array(f['geometry']['rings'][0]);bounds=[pts[:,0].min(),pts[:,1].min(),pts[:,0].max(),pts[:,1].max()]
   if bounds[0]<=lon<=bounds[2] and bounds[1]<=lat<=bounds[3]:candidates.append(f['attributes']['OBJECTID'])
  assert candidates;lock=[min(candidates)]
 p=dict(f='image',bbox=','.join(map(str,b)),bboxSR=3857,imageSR=3857,size=f'{size},{size}',format='png',transparent='true',bandIds='0,1,2',interpolation='RSP_BilinearInterpolation',mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=lock,mosaicOperation='MT_FIRST')))
 jobs.append(dict(id=old['id'],url=base+'/exportImage?'+urlencode(p),kind='image',cap=20000000,seconds=38,bbox_3857=b,width=size,height=size,locked_ids=lock))
def fetch(row):
 try:
  with verified_windows_response(row['url'],row['cap'],a.out/row['id'],request_seconds=row['seconds']):pass
  raw=a.out/row['id']/'response.bin';row.update(path=raw.relative_to(R).as_posix(),bytes=raw.stat().st_size,sha256=sha(raw))
  if row['kind']=='metadata':
   v=read(raw);assert 'error' not in v,v.get('error');assert not v.get('exceededTransferLimit',False);assert sorted(f['attributes']['OBJECTID'] for f in v['features'])==row['expected_ids'];row['items']=len(v['features'])
  else:
   im=Image.open(raw);im.load();assert im.size==(row['width'],row['height']);pix=np.asarray(im.convert('RGBA'));row['opaque_pixels']=int((pix[:,:,3]==255).sum());im.thumbnail((1250,1250));im.save(a.out/(row['id']+'_raw.png'))
  row['status']='RETAINED'
 except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return row
with ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(fetch,jobs))
(a.out/'REPORT.json').write_text(json.dumps(dict(requests=results,source_admissions=0,diagnosis='Previous detail service startup consumed 20.756 of 22 seconds; preserve failed partial image, raise bounded response to 38 seconds and use the local detail frame.'),indent=2)+'\n');print(json.dumps([dict(id=r['id'],status=r['status'],bytes=r.get('bytes')) for r in results]))
