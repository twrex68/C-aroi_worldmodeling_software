"""Diagnosed 502 recovery in smaller immutable ID batches; one frozen overview."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
from urllib.parse import urlencode
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer';rows=[];features=[]
def get(ident,url,cap,secs):
 row=dict(id=ident,url=url);folder=a.out/ident
 try:
  with verified_windows_response(url,cap,folder,request_seconds=secs):pass
  p=folder/'response.bin';row.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
 except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 rows.append(row);return row
for row in read(D/'acquire_r1/out/REPORT.json')['requests']:
 if row['kind']!='imagery':continue
 if row['status']=='RETAINED':features.extend(read(R/row['path'])['features']);continue
 assert '502' in row['failure']
 for i in range(0,len(row['ids']),10):
  ids=row['ids'][i:i+10];p=dict(f='json',objectIds=','.join(map(str,ids)),outFields='*',returnGeometry='true',outSR=4326)
  out=get('missing_'+str(i),base+'/query?'+urlencode(p),1500000,12)
  if out['status']=='RETAINED':
   v=read(R/out['path']);assert 'error' not in v and not v.get('exceededTransferLimit',False);assert sorted(x['attributes']['OBJECTID'] for x in v['features'])==sorted(ids);features.extend(v['features'])
expected=read(D/'quality_r1/out/imagery_ids/response.bin')['objectIds'];complete=sorted(x['attributes']['OBJECTID'] for x in features)==sorted(expected)
if complete:
 assert {x['attributes']['Year'] for x in features}=={2022}
 crs='+proj=aeqd +lat_0=36.2 +lon_0=-116.95 +datum=WGS84 +units=m'
 from pyproj import CRS
 sr=json.dumps({'wkt':CRS.from_user_input(crs).to_wkt(version='WKT1_ESRI')})
 params=dict(f='image',bbox='-25000,-25000,25000,25000',bboxSR=sr,imageSR=sr,size='2500,2500',format='png',transparent='true',bandIds='0,1,2',interpolation='RSP_BilinearInterpolation',mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=sorted(expected),mosaicOperation='MT_FIRST')))
 get('overview',base+'/exportImage?'+urlencode(params),20000000,25)
(a.out/'FEATURES.json').write_text(json.dumps(features,separators=(',',':'))+'\n')
(a.out/'REPORT.json').write_text(json.dumps(dict(requests=rows,metadata_complete=complete,items=len(features),overview_pixel_m=20,dates=sorted({x['attributes']['acquisition_date'] for x in features}),source_admissions=0),indent=2)+'\n');print((a.out/'REPORT.json').read_text())
