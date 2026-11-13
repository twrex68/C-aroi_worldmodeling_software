"""Bounded SIOSE population and four smaller raw imagery requests."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
b=read(R/'ChatGPT/world_model/evidence/gc13/guadix_r1/out/REPORT.json')['bounds'];left,bottom,right,top=b;mid_x=(left+right)/2;mid_y=(top+bottom)/2
svc='https://servicios.idee.es/wfs-inspire/ocupacion-suelo?'
base=dict(service='WFS',version='2.0.0',typeNames='lcv:LandCoverUnit',srsName='EPSG:25830',bbox=','.join(map(str,b))+',EPSG:25830')
req=[dict(id='landcover_hits',url=svc+urlencode(dict(base,request='GetFeature',resultType='hits')),limit=1000000,seconds=8),
     dict(id='landcover_units',url=svc+urlencode(dict(base,request='GetFeature',count=10000)),limit=17000000,seconds=12)]
for ident,bbox in [('nw',[left,mid_y,mid_x,top]),('ne',[mid_x,mid_y,right,top]),('sw',[left,bottom,mid_x,mid_y]),('se',[mid_x,bottom,right,mid_y])]:
    req.append(dict(id='image_'+ident,bounds=bbox,width=1950,height=1950,url='https://www.ign.es/wms-inspire/pnoa-ma?'+urlencode(dict(service='WMS',version='1.3.0',request='GetMap',layers='OI.OrthoimageCoverage',styles='',crs='EPSG:25830',bbox=','.join(map(str,bbox)),width=1950,height=1950,format='image/jpeg')),limit=7000000,seconds=10))
def fetch(row):
    row=dict(row)
    try:
        folder=a.out/row['id']
        with verified_windows_response(row['url'],row['limit'],folder,request_seconds=row['seconds']):pass
        p=folder/'response.bin';raw=p.read_bytes()
        if b'ServiceException' in raw[:1800] or b'ExceptionReport' in raw[:1800] or b'Internal Server Error' in raw[:1800]:raise ValueError('Service exception document')
        row.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
    except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
    return row
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(fetch,req))
(a.out/'REPORT.json').write_text(json.dumps(dict(responses=rows,bounds=b,crs='EPSG:25830',qualified=False),indent=2)+'\n',encoding='utf-8')
print(json.dumps([dict(id=x['id'],status=x['status'],bytes=x.get('bytes')) for x in rows]))
