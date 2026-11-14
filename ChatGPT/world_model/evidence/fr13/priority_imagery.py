"""Bounded dated imagery for the largest measured retained fan-support gap."""
import argparse,json,hashlib,sys,traceback,re
from pathlib import Path
from urllib.parse import urlencode
import numpy as np
from PIL import Image
from pyproj import Transformer
from c1_etopo_windows_v11 import verified_windows_response
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)))
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=read(R/'ChatGPT/world_model/evidence/fr13/source_r1/out/REPORT.json')
lead=source['priority_missing_image_components'][0];assert lead['component']==61
crs=read(R/'ChatGPT/world_model/evidence/dq13/masks_r1/out/REPORT.json')['crs']
tr=Transformer.from_crs(crs,3857,always_xy=True)
y0,y1=lead['row_bounds'];x0,x1=lead['column_bounds']
xx,yy=tr.transform([x0*50-25200,x1*50-24800,x0*50-25200,x1*50-24800],
                  [25200-y0*50,25200-y0*50,24800-y1*50,24800-y1*50])
bounds=[min(xx),min(yy),max(xx),max(yy)];bbox=','.join(map(str,bounds))
base=read(R/'ChatGPT/world_model/evidence/fd13/usda_r1/out/REPORT.json')['base']
query=dict(f='json',where='Category = 1',geometry=bbox,geometryType='esriGeometryEnvelope',inSR=3857,
 spatialRel='esriSpatialRelIntersects',outFields='OBJECTID,Name,year_ts,QQDATE',returnGeometry='false',resultRecordCount=1000)
with verified_windows_response(base+'/query?'+urlencode(query),1000000,a.out/'catalogue',request_seconds=8):pass
cat=read(a.out/'catalogue/response.bin');assert 'error' not in cat and not cat.get('exceededTransferLimit')
dated=[f['attributes'] for f in cat['features'] if re.search(r'_\d{8}$',f['attributes']['Name'])
       and (f['attributes'].get('year_ts') or 0)>=2024]
assert dated,'No retained post-2023 dated frame in this bounded query'
year=max(f['year_ts'] for f in dated);dated=[f for f in dated if f['year_ts']==year]
ids=[f['OBJECTID'] for f in dated]
width=1600;height=round(width*(bounds[3]-bounds[1])/(bounds[2]-bounds[0]));assert height<=4000
params=dict(f='json',bbox=bbox,bboxSR=3857,imageSR=3857,size=f'{width},{height}',format='png',
 transparent='true',bandIds='0,1,2',interpolation='RSP_BilinearInterpolation',
 mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=ids,mosaicOperation='MT_FIRST')))
with verified_windows_response(base+'/exportImage?'+urlencode(params),1000000,a.out/'metadata',request_seconds=8):pass
meta=read(a.out/'metadata/response.bin');assert 'error' not in meta and meta['width']==width and meta['height']==height
params['f']='image';url=base+'/exportImage?'+urlencode(params)
with verified_windows_response(url,14000000,a.out/'pixels',request_seconds=10):pass
file=a.out/'pixels/response.bin';Image.open(file).verify();arr=np.asarray(Image.open(file).convert('RGBA'))
assert arr.shape==(height,width,4)
view=Image.fromarray(arr);view.thumbnail((1600,1600));view.save(a.out/'RAW.png')
report=dict(passed=True,selection='Largest measured missing-image component, not a selected ideal fan',
 component=lead,locked_frames=dated,discarded_overview_or_older_count=len(cat['features'])-len(dated),
 returned_extent=meta['extent'],width=width,height=height,opaque_pixels=int((arr[:,:,3]==255).sum()),pixels=height*width,
 path=file.relative_to(R).as_posix(),sha256=sha(file),bytes=file.stat().st_size,url=url,
 new_layouts=0,source_admissions=0,new_elevation=False,limitation='Image acquisition only; exact roles, works, source dates and eligible measurements still need qualification.')
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:report[k] for k in ('width','height','opaque_pixels','pixels','bytes')}))
