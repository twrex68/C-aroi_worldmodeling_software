"""Verify retained Guadix pixels and bounded official mapping/imagery.

Reuse cq13/context_sources verified Windows transport and retained WCS readback.
Raw provider imagery is a diagnostic, not a styled review layout or admission.
"""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
from urllib.parse import urlencode
import numpy as np,rasterio
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
rp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/district_spain_samples_20261110/out/guadix_glacis.READBACK.json'
old=read(rp);p=R/old['grid'];assert sha(p)=='a2f5c33da677ce72ce7e74af63b4c25fa4c4ec9a8548a9a64e440e779ffa0995'
with rasterio.open(p) as ds:
    z=ds.read(1);valid=(ds.read_masks(1)>0)&np.isfinite(z);bounds=list(ds.bounds);t=list(ds.transform)[:6]
    assert z.shape==(1560,1560) and ds.res==(25,25) and ds.crs.to_epsg()==25830
    complete=valid.reshape(780,2,780,2).all(axis=(1,3))
np.savez_compressed(a.out/'NUMERIC_SUPPORT.npz',native_valid=valid,complete_50m_numeric=complete)
report=dict(status='RETAINED_SOURCE_CHECK_ONLY',source_path=p.relative_to(R).as_posix(),source_sha256=sha(p),readback_sha256=sha(rp),
    shape=list(z.shape),transform=t,bounds=bounds,crs='EPSG:25830',native_valid_cells=int(valid.sum()),numeric_area_km2=float(valid.sum()*625/1e6),
    complete_50m_cells=int(complete.sum()),support_sha256=sha(a.out/'NUMERIC_SUPPORT.npz'),qualified=False,admitted_area_km2=0,responses=[])
def fetch(ident,url,limit=3000000,seconds=8):
    row=dict(id=ident,url=url)
    try:
        folder=a.out/ident
        with verified_windows_response(url,limit,folder,request_seconds=seconds):pass
        p=folder/'response.bin';row.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
    except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
    report['responses'].append(row);save(a.out/'REPORT.json',report);return row
wms='https://www.ign.es/wms-inspire/pnoa-ma?'
base=dict(service='WMS',version='1.1.1',layers='OI.OrthoimageCoverage',styles='',srs='EPSG:25830',bbox=','.join(map(str,bounds)),width=1560,height=1560,format='image/png')
im=fetch('pnoa_overview',wms+urlencode(dict(base,request='GetMap')),12000000,12)
if im['status']=='RETAINED':
    with Image.open(R/im['path']) as img:
        img.load();assert img.size==(1560,1560)
        img.save(a.out/'guadix_pnoa_raw.png')
        report['image']=dict(path=(a.out/'guadix_pnoa_raw.png').relative_to(R).as_posix(),sha256=sha(a.out/'guadix_pnoa_raw.png'),shape=[1560,1560],nominal_pixel_m=25,coverage_qualified=False)
for name,x,y in [('centre',780,780),('northwest',100,100),('southeast',1460,1460)]:
    fetch('pnoa_date_'+name,wms+urlencode(dict(base,request='GetFeatureInfo',query_layers='OI.OrthoimageCoverage',info_format='text/html',x=x,y=y,feature_count=10)),500000)
svc='https://mapas.igme.es/gis/rest/services/Cartografia_Geologica/IGME_MAGNA_50/MapServer'
fetch('magna_layer',svc+'/11?f=pjson',2000000)
query=dict(geometry=','.join(map(str,bounds)),geometryType='esriGeometryEnvelope',inSR=25830,spatialRel='esriSpatialRelIntersects',where='1=1')
ids=fetch('magna_ids',svc+'/11/query?'+urlencode(dict(query,f='json',returnIdsOnly='true')),1000000)
features=fetch('magna_units',svc+'/11/query?'+urlencode(dict(query,f='geojson',outSR=25830,outFields='*',returnGeometry='true',resultRecordCount=5000)),24000000,15)
if ids['status']==features['status']=='RETAINED':
    ij=read(R/ids['path']);fj=read(R/features['path']);fs=fj.get('features',[]);key=ij.get('objectIdFieldName')
    actual=[f['properties'].get(key) for f in fs]
    report['geology']=dict(features=len(fs),id_field=key,expected=len(ij.get('objectIds',[])),
        exact_id_set=bool(key) and set(actual)==set(ij.get('objectIds',[])) and len(actual)==len(set(actual)),
        exceeded_transfer_limit=fj.get('exceededTransferLimit',False),declared_crs=fj.get('crs'),
        example_properties=[f['properties'] for f in fs[:3]],errors=[ij.get('error'),fj.get('error')])
save(a.out/'REPORT.json',report)
print(json.dumps({k:report[k] for k in ('native_valid_cells','numeric_area_km2','complete_50m_cells','qualified')},indent=2))
