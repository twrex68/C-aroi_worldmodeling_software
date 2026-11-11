"""Collect approved Japan windows from separately identified fine numeric tiles.
REUSE: verified_windows_response, GSI/GSJ signed-24-bit specification, the
259,002-cell bit-exact GSI comparison, and the existing average-warp convention.
Never use the mixed endpoint: it can substitute 30 m or bathymetric sources.
"""
from pathlib import Path
import hashlib,json,math,os,sys,time,io,traceback
import numpy as np
from PIL import Image
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import reproject,transform_bounds
from rasterio.enums import Resampling
from pyproj import Transformer
from c1_etopo_windows_v10 import verified_windows_response
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cfg=read(Path(sys.argv[1]));OUT=ROOT/cfg['campaign']/'out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
proof=read(B/'district_japan_trial_r2_20261110/out/REPORT.json');assert proof['max_error_m']==0 and proof['mask_equal'] and proof['common_cells']>250000
rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']}
deadline=time.monotonic()+cfg['worker_seconds'];results=[];cache={};total=0;step=40075016.68557849/(2**12*512);origin=20037508.342789244
def save(path,obj):
    with path.open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
for ident in cfg['ids']:
    row=rows[ident];started=time.monotonic();result=dict(id=ident,bank=row['bank'],provider=row['provider'],actual_provider='GSJ distribution of individually identified GSI or prefectural fine elevation',qualified=False,tiles=[])
    try:
        lat,lon=row['centre_latlon'];half=row['approved_half_km'] or (40 if row['bank'].startswith('small-') else 20);h=round(half*1300/25)*25;n=round(2*h/25)
        assert n*n<=18000000;epsg=32600+int((lon+180)//6)+1;cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat);cx=round(cx/25)*25;cy=round(cy/25)*25
        out_transform=from_origin(cx-h,cy+h,25,25);bb=transform_bounds(epsg,3857,cx-h,cy-h,cx+h,cy+h,densify_pts=21)
        x0=math.floor((bb[0]+origin)/(512*step));x1=math.floor((bb[2]+origin)/(512*step));y0=math.floor((origin-bb[3])/(512*step));y1=math.floor((origin-bb[1])/(512*step))
        shape=((y1-y0+1)*512,(x1-x0+1)*512);assert math.prod(shape)<=90_000_000
        source=np.full(shape,-9999,dtype='float32');support=np.zeros(shape,dtype='uint8');quarantine=np.zeros(shape,dtype='uint8');anomalies=[]
        provider=row['provider'].split()[0];products={'HYOGO':['hyogodem'],'SHIZUOKA':['shizuoka'],'GSI':['gsidem5a','gsidem5b','gsidem5c']}[provider]
        stopped=False
        for pi,product in enumerate(products,1):
            for y in range(y0,y1+1):
                for x in range(x0,x1+1):
                    ys=slice((y-y0)*512,(y-y0+1)*512);xs=slice((x-x0)*512,(x-x0+1)*512)
                    if np.all(support[ys,xs]!=0):continue
                    if time.monotonic()+45>deadline:stopped=True;break
                    key=f'{product}_12_{x}_{y}';url=f'https://tiles.gsj.jp/tiles/elev2/{product}/12/{x}/{y}.webp'
                    if key not in cache:
                        for prior in cfg.get('reuse_campaigns',[]):
                            old=ROOT/prior/'out'/(key+'.json')
                            if not old.exists():continue
                            rr=read(old)
                            if rr.get('status')!='RETAINED':continue
                            payload=ROOT/rr['payload_path'] if rr.get('payload_path') else old.parent/key/'response.bin'
                            assert hashlib.sha256(payload.read_bytes()).hexdigest()==rr['sha256']
                            cache[key]=dict(rr,payload_path=str(payload.relative_to(ROOT)),reused_record=str(old.relative_to(ROOT)),reused_record_sha256=hashlib.sha256(old.read_bytes()).hexdigest());save(OUT/(key+'.json'),cache[key]);break
                    if key not in cache:
                        record=dict(key=key,url=url,product=product)
                        try:
                            with verified_windows_response(url,4*2**20,OUT/key) as response:raw=response.read(4*2**20)
                            total+=len(raw);assert total<1500*2**20,'Bounded payload allocation'
                            record.update(status='RETAINED',bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
                        except Exception as exc:record.update(status='FAILED_OR_NO_TILE',failure=str(exc))
                        cache[key]=record;save(OUT/(key+'.json'),record);time.sleep(0.12)
                    record=cache[key];result['tiles'].append(record)
                    if record['status']!='RETAINED':continue
                    raw=(ROOT/record['payload_path'] if record.get('payload_path') else OUT/key/'response.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()==record['sha256']
                    image=Image.open(io.BytesIO(raw));a=np.asarray(image.convert('RGBA')).astype('int32');assert a.shape==(512,512,4)
                    q=a[:,:,0]*65536+a[:,:,1]*256+a[:,:,2];valid=(a[:,:,3]==255)&(q!=2**23);q[q>=2**23]-=2**24;z=q.astype('float32')*np.float32(.01)
                    bad=valid&((z<-1000)|(z>5000));assert int(bad.sum())<=64,'Large anomalous region requires separate investigation'
                    if np.any(bad):
                        anomalies.append(dict(key=key,pixels=[dict(row=int(r),col=int(c),height_m=float(z[r,c])) for r,c in np.argwhere(bad)]));quarantine[ys,xs][bad]=1;valid[bad]=False
                    take=valid&(support[ys,xs]==0);source[ys,xs][take]=z[take];support[ys,xs][take]=pi
                if stopped:break
            if stopped:break
        source_transform=from_origin(-origin+x0*512*step,origin-y0*512*step,step,step)
        height=np.full((n,n),-9999,dtype='float32');owners=np.zeros((n,n),dtype='uint8')
        reproject(source,height,src_transform=source_transform,src_crs='EPSG:3857',src_nodata=-9999,dst_transform=out_transform,dst_crs=f'EPSG:{epsg}',dst_nodata=-9999,resampling=Resampling.average,num_threads=1,warp_mem_limit=128)
        reproject(support,owners,src_transform=source_transform,src_crs='EPSG:3857',src_nodata=0,dst_transform=out_transform,dst_crs=f'EPSG:{epsg}',dst_nodata=0,resampling=Resampling.nearest,num_threads=1,warp_mem_limit=128)
        excluded=np.zeros((n,n),dtype='uint8')
        reproject(quarantine,excluded,src_transform=source_transform,src_crs='EPSG:3857',dst_transform=out_transform,dst_crs=f'EPSG:{epsg}',resampling=Resampling.max,num_threads=1,warp_mem_limit=128)
        height[excluded!=0]=-9999;owners[excluded!=0]=0
        valid=height!=-9999;assert np.any(valid),'No fine sample cells'
        result.update(anomalous_source_pixels=anomalies,quarantined_target_cells=int(np.count_nonzero(excluded)),quarantine_rule='Reject out-of-range pixels and any target cell touched by them; preserve raw bytes and explicit mask. This is an invalid-data quarantine, not scientific source admission.')
        dest=OUT/(ident+'.tif')
        with rasterio.open(dest,'w',driver='GTiff',width=n,height=n,count=1,dtype='float32',crs=f'EPSG:{epsg}',transform=out_transform,nodata=-9999,compress='deflate',predictor=3,tiled=True) as ds:ds.write(height,1)
        with rasterio.open(dest) as ds:assert np.array_equal(ds.read(1),height) and ds.res==(25,25)
        np.savez_compressed(OUT/(ident+'_support.npz'),product_index_nearest=owners,invalid_source_quarantine=excluded)
        result.update(status='NUMERIC_SAMPLE_RETAINED_NOT_QUALIFIED',grid=str(dest.relative_to(ROOT)),grid_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),epsg=epsg,spacing_m=25,shape=[n,n],valid_cells=int(valid.sum()),total_cells=n*n,approved_half_km=half,context_half_km=h/1000,product_order=products,tile_grid_spacing_projected_m=step,tile_grid_spacing_ground_centre_m=step*math.cos(math.radians(lat)),source_native_spacing_m={'hyogodem':1,'shizuoka':None,'gsidem5a':5,'gsidem5b':5,'gsidem5c':5},complete_request_set=not stopped,height_min=float(height[valid].min()),height_max=float(height[valid].max()),limitations=['Shizuoka native horizontal spacing is unverified; the older 0.5 m claim is corrected by this record.', 'GSJ lower-zoom downsampling is provider processing; no synthetic detail or coarse fallback.', 'GSI 5A is laser-based; 5B/5C photogrammetric confidence and vegetation need qualification.', '2025 height-revision compatibility is provider-reported; no physical datum conversion here.', 'Product-index mask uses nearest attribution; mixed product edge pixels need exclusion review.', 'Alpha/no-source remains nodata; imagery, complete land coverage and no-copy checks remain open.'])
    except Exception as exc:result.update(status='FAILED_OR_PARTIAL_SOURCE_READ',failure=str(exc));(WORK/(ident+'_failure.txt')).write_text(traceback.format_exc(),encoding='utf-8')
    result['seconds']=time.monotonic()-started;save(OUT/(ident+'.READBACK.json'),result);results.append(result)
    if time.monotonic()+80>deadline:break
save(OUT/'REPORT.json',dict(results=results,unattempted=[i for i in cfg['ids'] if i not in {r['id'] for r in results}],retained_download_bytes=total,layouts=0,terrain_attempts=0))
