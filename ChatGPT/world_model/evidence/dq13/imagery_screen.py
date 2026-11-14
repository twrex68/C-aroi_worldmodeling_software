"""Freeze only successfully attributed imagery; missing frames remain a coverage hold."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
from urllib.parse import urlencode
import numpy as np
from PIL import Image
from pyproj import CRS,Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
features=read(D/'imagery_r1/out/FEATURES.json');assert len(features)==60
crs='+proj=aeqd +lat_0=36.2 +lon_0=-116.95 +datum=WGS84 +units=m';tr=Transformer.from_crs(4326,crs,always_xy=True);shapes=[]
for f in features:
 rings=[]
 for ring in f['geometry']['rings']:
  xy=np.array(ring);x,y=tr.transform(xy[:,0],xy[:,1]);rings.append(np.column_stack([x,y]).tolist())
 shapes.append((dict(type='Polygon',coordinates=rings),1))
coverage=rasterize(shapes,out_shape=(1000,1000),transform=Affine(50,0,-25000,0,-50,25000),dtype='uint8')>0
np.savez_compressed(a.out/'COVERAGE.npz',metadata_coverage=coverage)
base='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer';sr=json.dumps({'wkt':CRS.from_user_input(crs).to_wkt(version='WKT1_ESRI')});ids=sorted(f['attributes']['OBJECTID'] for f in features)
p=dict(f='image',bbox='-25000,-25000,25000,25000',bboxSR=sr,imageSR=sr,size='2500,2500',format='png',transparent='true',bandIds='0,1,2',interpolation='RSP_BilinearInterpolation',mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=ids,mosaicOperation='MT_FIRST')))
url=base+'/exportImage?'+urlencode(p);row=dict(url=url)
try:
 with verified_windows_response(url,20000000,a.out/'overview',request_seconds=25):pass
 raw=a.out/'overview/response.bin';im=Image.open(raw);im.load();assert im.size==(2500,2500);pixels=np.array(im.convert('RGBA'));np.savez_compressed(a.out/'OVERVIEW.npz',rgba=pixels)
 im.thumbnail((1250,1250));im.save(a.out/'raw_overview.png');row.update(status='RETAINED',sha256=sha(raw),bytes=raw.stat().st_size,opaque_pixels=int((pixels[:,:,3]==255).sum()),total_pixels=6250000)
except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
(a.out/'REPORT.json').write_text(json.dumps(dict(overview=row,metadata_frames=60,metadata_coverage_km2=float(coverage.sum()*.0025),missing_metadata_frames=20,source_admissions=0,limits=['Only locked retained frame identities are used; absent metadata is a coverage hold, not occlusion.']),indent=2)+'\n');print((a.out/'REPORT.json').read_text())
