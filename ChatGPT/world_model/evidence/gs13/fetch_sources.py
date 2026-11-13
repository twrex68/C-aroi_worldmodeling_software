"""Bounded public metadata and imagery; reuse the existing verified transport."""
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
g=read(R/'ChatGPT/world_model/evidence/gc13/guadix_r1/out/REPORT.json');bounds=g['bounds']
wms='https://www.ign.es/wms-inspire/pnoa-ma?'
base=dict(service='WMS',version='1.3.0',styles='',crs='EPSG:25830',bbox=','.join(map(str,bounds)),width=3900,height=3900,format='image/jpeg')
requests=[
 dict(id='pnoa_10m',url=wms+urlencode(dict(base,request='GetMap',layers='OI.OrthoimageCoverage')),limit=18000000,seconds=18),
 dict(id='landcover_capabilities',url='https://servicios.idee.es/wfs-inspire/ocupacion-suelo?service=WFS&version=2.0.0&request=GetCapabilities',limit=4000000,seconds=10),
 dict(id='mdt_coverage',url='https://servicios.idee.es/wcs-inspire/mdt?'+urlencode(dict(service='WCS',version='2.0.1',request='DescribeCoverage',coverageId='Elevacion25830_5')),limit=4000000,seconds=10),
 dict(id='mdt05_metadata',url='https://www.idee.es/csw-codsi-idee/srv/api/records/spaignMDT05/formatters/xml',limit=3000000,seconds=10),
 dict(id='mdt_catalogue',url='https://centrodedescargas.cnig.es/CentroDescargas/modelo-digital-terreno-mdt05-primera-cobertura',limit=2000000,seconds=10)]
for label,x,y in [('nw',100,100),('ne',3800,100),('sw',100,3800),('se',3800,3800)]:
    requests.append(dict(id='date_'+label,url=wms+urlencode(dict(base,request='GetFeatureInfo',layers='OI.MosaicElement',query_layers='OI.MosaicElement',info_format='application/json',i=x,j=y,feature_count=10)),limit=300000,seconds=6))
def fetch(row):
    row=dict(row)
    try:
        folder=a.out/row['id']
        with verified_windows_response(row['url'],row['limit'],folder,request_seconds=row['seconds']):pass
        p=folder/'response.bin';raw=p.read_bytes()
        if b'ServiceException' in raw[:1800] or b'ExceptionReport' in raw[:1800] or b'Internal Server Error' in raw[:1800]:raise ValueError('Exception document, not requested data')
        row.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
    except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
    return row
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(fetch,requests))
out=dict(source_report_sha256=sha(R/'ChatGPT/world_model/evidence/gc13/guadix_r1/out/REPORT.json'),bounds=bounds,crs='EPSG:25830',responses=rows,qualified=False)
(a.out/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps([dict(id=v['id'],status=v['status'],bytes=v.get('bytes'),failure=v.get('failure')) for v in rows],indent=2))
