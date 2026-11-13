"""Bounded official structural and product metadata inside the approved view."""
import argparse,hashlib,json,time
from pathlib import Path
from urllib.parse import urlencode
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=read(a.root/'ChatGPT/world_model/evidence/sq13/metadata_r1/out/REPORT.json')
b=next(r for r in old['sources'] if r['id']=='canterbury_foothills')['study_bounds']['4326']
report=dict(responses=[],qualified=False);start=time.monotonic()
def request(ident,url,limit,seconds=10):
    row=dict(id=ident,url=url)
    try:
        folder=a.out/ident
        with verified_windows_response(url,limit,folder,request_seconds=seconds):pass
        p=folder/'response.bin';row.update(status='RETAINED',path=p.relative_to(a.root).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
    except Exception as exc:row.update(status='FAILED',failure=f'{type(exc).__name__}: {exc}')
    report['responses'].append(row);return row
for ident,typename in [('faults','gns:NZL_GNS_250K_faults'),('folds','gns:NZL_GNS_250K_folds'),('boundaries','gns:NZL-GNS_250K_geological_boundaries')]:
    url='https://maps.gns.cri.nz/geology/wfs?'+urlencode(dict(service='WFS',version='1.0.0',request='GetFeature',typeName=typename,
        outputFormat='application/json',srsName='EPSG:4326',bbox=','.join(map(str,b))+',EPSG:4326',maxFeatures=3000))
    row=request(ident,url,5000000)
    if row['status']=='RETAINED':
        obj=read(a.root/row['path']);row.update(feature_count=len(obj.get('features',[])),total_features=obj.get('totalFeatures'),
            fields=sorted({k for f in obj.get('features',[]) for k in f['properties']}),
            complete=obj.get('totalFeatures')==len(obj.get('features',[])))
request('national_dem_product','https://data.linz.govt.nz/layer/121859-new-zealand-lidar-1m-dem/',1000000)
request('ecan_fault_app','https://ecan.maps.arcgis.com/sharing/rest/content/items/b359d529bb9f40f49d870d5ee31d98fb/data?f=json',1000000)
report.update(seconds=time.monotonic()-start)
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
