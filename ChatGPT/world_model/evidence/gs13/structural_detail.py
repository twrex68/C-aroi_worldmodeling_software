"""One bounded raw image detail, reusing ci13/canterbury_cogs_r3.py.

Reuse check: existing reader supplies verified STAC identities, overview choice,
separate GDAL handles and exact-grid composition. This scratch diagnostic crops
configured retained structural targets. The closed cf13 reader is immutable; this
successor parameterizes its inputs. No styled layout or new DEM.
"""
import argparse,hashlib,json,math,os,sys,time,traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
CA='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem'
os.environ['GDAL_CURL_CA_BUNDLE']=os.environ['PROJ_CURL_CA_BUNDLE']=CA
os.environ['GDAL_NUM_THREADS']='1'
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.shutil import copy as raster_copy
from affine import Affine
from pyproj import Transformer
ap=argparse.ArgumentParser()
for k in ('root','work','out','manifest'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();(a.out/'tiles').mkdir()
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
R=a.root
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
cfg=read(a.manifest);sr=read(R/cfg['source_report']);grid=Affine(*sr['transform'])
fans=[x for x in read(R/cfg['target_table']) if x['objectid'] in cfg['target_ids']]
assert len(fans)==len(cfg['target_ids']);margin=cfg['margin_cells']
boxes=[f['grid_bbox'] for f in fans];x0=min(b[0] for b in boxes)-margin;y0=min(b[1] for b in boxes)-margin
x1=max(b[2] for b in boxes)+margin;y1=max(b[3] for b in boxes)+margin
tx=Transformer.from_crs(sr['crs'],2193,always_xy=True)
xy=[tx.transform(*(grid*(x,y))) for x,y in ((x0,y0),(x0,y1),(x1,y0),(x1,y1))]
left=math.floor(min(p[0] for p in xy)/4)*4;right=math.ceil(max(p[0] for p in xy)/4)*4
bottom=math.floor(min(p[1] for p in xy)/4)*4;top=math.ceil(max(p[1] for p in xy)/4)*4
w,h=(right-left)//4,(top-bottom)//4;assert w*h<cfg['max_pixels']
tr=Affine(4,0,left,0,-4,top);rgb=np.zeros((3,h,w),np.uint8);owner=np.zeros((h,w),np.uint16)
prior_path=R/cfg['image_catalog'];prior=read(prior_path)
requests=[]
for m in prior['metadata']:
    west,south,east,north=m['inferred_bbox']
    if west<right and east>left and south<top and north>bottom:
        assert m['status']=='VERIFIED' and sha(R/m['metadata_path'])==m['metadata_sha256']
        requests.append(m)
assert 0<len(requests)<=cfg['max_tiles']
env=dict(GDAL_CACHEMAX=32*2**20,GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='5',GDAL_HTTP_CONNECTTIMEOUT='3',GDAL_HTTP_MAX_RETRY='0',GDAL_NUM_THREADS='1',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif,.tiff')
def tile(m):
    r=dict(id=m['id'],metadata_path=m['metadata_path'],metadata_sha256=m['metadata_sha256'],url=m['url'])
    try:
        with rasterio.Env(**env):
            u='/vsicurl/'+m['url']
            with rasterio.open(u,sharing=False) as ds:
                assert ds.crs.to_epsg()==2193 and abs(ds.res[0]-.2)<1e-6
                assert max(abs(x-y) for x,y in zip(ds.bounds,m['inferred_bbox']))<1
                oi,factor=[(i,v) for i,v in enumerate(ds.overviews(1)) if v*.2<=4][-1]
            with rasterio.open(u,sharing=False,overview_level=oi) as ds:
                data=ds.read((1,2,3),out_shape=(3,900,600),resampling=Resampling.average)
                valid=ds.read_masks(1,out_shape=(900,600),resampling=Resampling.nearest)>0
        p=a.out/'tiles'/(m['id']+'.npz');np.savez_compressed(p,rgb=data,valid=valid)
        r.update(status='READ',tile_path=p.relative_to(R).as_posix(),tile_sha256=sha(p),bbox=m['inferred_bbox'],overview_factor=factor,input_resolution_m=.2*factor)
        return r,data,valid
    except Exception as e:return dict(r,status='FAILED',failure=f'{type(e).__name__}: {e}'),None,None
rows=[]
with rasterio.Env(**env),ThreadPoolExecutor(max_workers=4) as pool:
    for i,(m,(r,data,valid)) in enumerate(zip(requests,pool.map(tile,requests)),1):
        rows.append(r)
        if data is None:continue
        west,south,east,north=m['inferred_bbox'];c0=(west-left)//4;r0=(top-north)//4
        r1=max(0,r0);c1=max(0,c0);r2=min(h,r0+900);c2=min(w,c0+600)
        dest=(slice(r1,r2),slice(c1,c2));src=(slice(r1-r0,r2-r0),slice(c1-c0,c2-c0));take=valid[src]&(owner[dest]==0)
        rgb[:,dest[0],dest[1]][:,take]=data[:,src[0],src[1]][:,take];owner[dest][take]=i
rgba=np.concatenate([rgb,(owner>0)[None].astype(np.uint8)*255]);p=a.out/'structural_detail.tif'
with rasterio.open(p,'w',driver='GTiff',height=h,width=w,count=4,dtype='uint8',crs=2193,transform=tr,compress='deflate') as ds:ds.write(rgba)
png=a.out/'structural_detail_raw.png';raster_copy(p,png,driver='PNG')
np.savez_compressed(a.out/'image_owner.npz',owner=owner)
with rasterio.open(png) as ds:assert np.array_equal(ds.read(),rgba)
report=dict(manifest_sha256=sha(a.manifest),target_table_sha256=sha(R/cfg['target_table']),source_report_sha256=sha(R/cfg['source_report']),qualified=False,new_layouts=0,terrain_attempts=0,target_ids=[f['objectid'] for f in fans],source_grid_bbox=[x0,y0,x1,y1],
 prior_report_sha256=sha(prior_path),image_path=p.relative_to(R).as_posix(),image_sha256=sha(p),raw_png_path=png.relative_to(R).as_posix(),raw_png_sha256=sha(png),
 shape=[h,w],transform=list(tr)[:6],crs='EPSG:2193',output_resolution_m=4,covered_pixels=int((owner>0).sum()),total_pixels=h*w,tiles=rows,
 limitation='Raw 2024 imagery detail, not a review layout or eligibility mask; full native-file hashes and small works completeness remain unverified.')
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
