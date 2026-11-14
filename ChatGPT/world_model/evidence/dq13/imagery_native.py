"""Bounded diagnostic export in the service's native CRS, avoiding custom projection."""
import argparse,json,hashlib,traceback,sys
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import distance_transform_edt
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
fs=read(D/'imagery_r1/out/FEATURES.json');ids=sorted(f['attributes']['OBJECTID'] for f in fs);crs=read(D/'masks_r1/out/REPORT.json')['crs'];tr=Transformer.from_crs(crs,3857,always_xy=True)
with np.load(D/'grid_r3/out/SCREENING.npz') as z,np.load(D/'image_screen_r1/out/COVERAGE.npz') as c:
 m=z['alluvial_interior_after_known_holds']&c['metadata_coverage'];dist=distance_transform_edt(m);r,c0=np.unravel_index(dist.argmax(),dist.shape);xx=c0*50-24975;yy=24975-r*50
rows=[]
for ident,x0,y0,x1,y1,size in [('overview_native',-25000,-25000,25000,25000,1000),('alluvial_detail',xx-500,yy-500,xx+500,yy+500,1667)]:
 x,y=tr.transform([x0,x1,x1,x0],[y0,y0,y1,y1]);bbox=[min(x),min(y),max(x),max(y)]
 p=dict(f='image',bbox=','.join(map(str,bbox)),bboxSR=3857,imageSR=3857,size=f'{size},{size}',format='png',transparent='true',bandIds='0,1,2',mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=ids,mosaicOperation='MT_FIRST')))
 rows.append(dict(id=ident,bbox_3857=bbox,size=size,url='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer/exportImage?'+urlencode(p)))
def fetch(row):
 try:
  with verified_windows_response(row['url'],16000000,a.out/row['id'],request_seconds=22):pass
  path=a.out/row['id']/'response.bin';im=Image.open(path);im.load();assert im.size==(row['size'],row['size']);im.save(a.out/(row['id']+'.png'));pix=np.asarray(im.convert('RGBA'));row.update(status='RETAINED',bytes=path.stat().st_size,sha256=sha(path),opaque_pixels=int((pix[:,:,3]==255).sum()))
 except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return row
with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(fetch,rows))
(a.out/'REPORT.json').write_text(json.dumps(dict(requests=rows,detail_centre_aeqd=[int(xx),int(yy)],selection='Largest inscribed mapped-alluvial interior within retained metadata coverage; diagnostic only.',source_admissions=0),indent=2)+'\n');print(json.dumps(rows))
