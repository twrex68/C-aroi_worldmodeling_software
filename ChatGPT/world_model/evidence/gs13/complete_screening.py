"""Bounded missing-quarter imagery and existing WorldCover COG crop method.

Reuses priority_landcover_context_20261111_r3.py custody/HTTPS pattern and
verified_windows_response. Retains native classifications, not an admission.
"""
import argparse,hashlib,json,math,os,sys,traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode
os.environ['GDAL_CURL_CA_BUNDLE']='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem'
os.environ['GDAL_NUM_THREADS']='1'
import numpy as np,rasterio
from rasterio.windows import Window,from_bounds,transform as window_transform
from rasterio.warp import transform_bounds
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
frame=read(R/'ChatGPT/world_model/evidence/gc13/guadix_r1/out/REPORT.json')['bounds']
requests=[]
for tile in ('N36W006','N36W003'):
    requests.append(dict(id=tile,kind='cover',url=f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif'))
left,bottom,right,top=495575,4103100,515075,4122600;mx=(left+right)/2;my=(bottom+top)/2
for ident,b in [('nw',[left,my,mx,top]),('ne',[mx,my,right,top]),('sw',[left,bottom,mx,my]),('se',[mx,bottom,right,my])]:
    requests.append(dict(id='se_'+ident,kind='image',bounds=b,width=975,height=975,url='https://www.ign.es/wms-inspire/pnoa-ma?'+urlencode(dict(service='WMS',version='1.3.0',request='GetMap',layers='OI.OrthoimageCoverage',styles='',crs='EPSG:25830',bbox=','.join(map(str,b)),width=975,height=975,format='image/jpeg'))))
env=dict(GDAL_CACHEMAX=16*2**20,GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='5',GDAL_HTTP_CONNECTTIMEOUT='3',GDAL_HTTP_MAX_RETRY='0',GDAL_NUM_THREADS='1')
def fetch(row):
    row=dict(row)
    try:
        if row['kind']=='image':
            folder=a.out/row['id']
            with verified_windows_response(row['url'],2000000,folder,request_seconds=7):pass
            p=folder/'response.bin'
            assert p.read_bytes()[:2]==b'\xff\xd8'
        else:
            with rasterio.Env(**env),rasterio.open('/vsicurl/'+row['url'],sharing=False) as ds:
                assert ds.crs.to_epsg()==4326 and ds.dtypes==('uint8',) and max(ds.res)*111320<12
                q=from_bounds(*transform_bounds(25830,4326,*frame,densify_pts=101),transform=ds.transform)
                x=max(0,math.floor(q.col_off)-3);y=max(0,math.floor(q.row_off)-3)
                x1=min(ds.width,math.ceil(q.col_off+q.width)+3);y1=min(ds.height,math.ceil(q.row_off+q.height)+3)
                win=Window(x,y,x1-x,y1-y);assert 0<win.width*win.height<30000000
                tr=window_transform(win,ds.transform);v=ds.read(1,window=win)
                assert set(np.unique(v))<=set([0,10,20,30,40,50,60,70,80,90,95,100])
                p=a.out/(row['id']+'_native.npz');np.savez_compressed(p,classes=v,transform=np.array(tr))
                row.update(crs='EPSG:4326',shape=list(v.shape),transform=list(tr)[:6],window=list(win.flatten()),native_year=2021,product='WorldCover v200',global_product_accuracy_not_local_error=True)
        row.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
    except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
    return row
with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(fetch,requests))
(a.out/'REPORT.json').write_text(json.dumps(dict(responses=rows,frame=frame,qualified=False,product_manual='https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PUM_V2.0.pdf',limits=['Dated ancillary screening only; no local classification guarantee or height calibration.','Native crop hashes do not certify unseen full COG bytes.']),indent=2)+'\n',encoding='utf-8')
print(json.dumps([dict(id=x['id'],status=x['status'],bytes=x.get('bytes'),failure=x.get('failure')) for x in rows]))
