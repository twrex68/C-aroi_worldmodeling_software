"""Retain native municipal SAGIS DTMs, clipped to the approved Lungau window.
REUSE: verified Windows HTTPS, native ZIP retention, rasterio average warp.
No guessed CRS, no rendered terrain, no native-data extraction or alteration.
"""
from pathlib import Path
import json,hashlib,zipfile,re,time,traceback
import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import reproject
from rasterio.enums import Resampling
from pyproj import Transformer
from c1_etopo_windows_v10 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_lungau_samples_r2_20261110/out';O.mkdir();W=O.with_name('work');W.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
table=B/'district_salzburg_table_20261110/out/table.html';html=table.read_text(encoding='utf-8')
approved=next(r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows'] if r['id']=='lungau')
lat,lon=approved['centre_latlon'];epsg=32633;cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat);cx=round(cx/25)*25;cy=round(cy/25)*25;h=round(approved['approved_half_km']*1300/25)*25;n=round(2*h/25)
tr=from_origin(cx-h,cy+h,25,25);height=np.full((n,n),-9999,dtype='float32');owners=np.zeros((n,n),dtype='uint16');deadline=time.monotonic()+650;total=0
result=dict(id='lungau',bank='A5',provider='Land Salzburg SAGIS municipal ALS DGM 1 m, CC BY 4.0',qualified=False,table=str(table.relative_to(R)),table_sha256=sha(table),archives=[])
# Central municipalities in the existing approved context, clipped by actual georeferencing.
ids=['50513']
for ident in ids:
    if time.monotonic()+40>deadline or total>=896*2**20:break
    urls=re.findall(r'href="(https://static\.salzburg\.gv\.at/[^"<>]+/'+ident+r'_DGM_tif\.zip)"',html);assert len(set(urls))==1
    url=urls[0];a=dict(municipality=ident,url=url)
    try:
        receipt=read(B/'district_lungau_range_20261110/out/REPORT.json');assert receipt['status']=='NATIVE_ARCHIVE_RETAINED' and receipt['url']==url
        p=R/receipt['archive'];assert sha(p)==receipt['sha256'];total+=p.stat().st_size;a.update(archive=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size,reused_verified_range_archive=True)
        with zipfile.ZipFile(p) as z:
            members=z.infolist();a['members']=[dict(name=i.filename,bytes=i.file_size) for i in members]
            candidates=[i for i in members if i.filename.lower().endswith(('.tif','.tiff'))]
            assert candidates and sum(i.file_size for i in candidates)<=2*2**30
            a['metadata']={i.filename:z.read(i).decode('utf-8',errors='replace')[:10000] for i in members if i.file_size<100000 and i.filename.lower().endswith(('.prj','.txt','.tfw','.xml'))}
            sources=[]
            for i in candidates:
                with z.open(i) as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
                with rasterio.open('/vsizip/'+p.as_posix()+'/'+i.filename) as ds:
                    assert ds.count==1 and ds.crs and ds.nodata is not None,(ds.count,ds.crs,ds.nodata)
                    assert ds.res==(1,1),ds.res
                    assert ds.dtypes[0] not in ('uint8','int8'),'Rendered byte raster is not a numeric DTM'
                    a25=np.full_like(height,-9999);reproject(rasterio.band(ds,1),a25,dst_transform=tr,dst_crs=f'EPSG:{epsg}',dst_nodata=-9999,resampling=Resampling.average,num_threads=1,warp_mem_limit=256)
                    valid=a25!=-9999;assert not np.any(valid&(~np.isfinite(a25)|(a25<-1000)|(a25>5000)))
                    take=valid&(height==-9999);height[take]=a25[take];owners[take]=len(result['archives'])+1
                    sources.append(dict(member=i.filename,sha256=digest,crs=ds.crs.to_wkt(),transform=list(ds.transform),nodata=ds.nodata,dtype=ds.dtypes[0],shape=list(ds.shape),contributed_cells=int(take.sum())))
            a.update(status='NUMERIC_READ',sources=sources)
    except Exception as e:a.update(status='FAILED',failure=repr(e));(W/(ident+'_failure.txt')).write_text(traceback.format_exc(),encoding='utf-8')
    result['archives'].append(a)
    (O/'PROGRESS.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
good=height!=-9999
if good.any():
    p=O/'lungau.tif'
    with rasterio.open(p,'w',driver='GTiff',height=n,width=n,count=1,dtype='float32',crs=f'EPSG:{epsg}',transform=tr,nodata=-9999,compress='deflate',predictor=3,tiled=True) as ds:ds.write(height,1)
    with rasterio.open(p) as ds:assert np.array_equal(ds.read(1),height)
    np.savez_compressed(O/'lungau_support.npz',source_index=owners)
    result.update(status='NUMERIC_SAMPLE_RETAINED_NOT_QUALIFIED',grid=str(p.relative_to(R)),grid_sha256=sha(p),valid_cells=int(good.sum()),total_cells=n*n,source_native_spacing_m=1,spacing_m=25,approved_half_km=approved['approved_half_km'],context_half_km=h/1000,height_min=float(height[good].min()),height_max=float(height[good].max()))
else:result.update(status='FAILED_OR_NO_VALID_COVERAGE',valid_cells=0,total_cells=n*n)
result['complete_request_set']=len(result['archives'])==len(ids) and all(a['status']=='NUMERIC_READ' for a in result['archives'])
result['limitations']=['Selected municipalities are partial context coverage, not the full district window.','Native epochs and vertical datum still need qualification; no physical datum conversion.','No imagery, scientific exclusions, variety or author confirmation is implied.']
(O/'lungau.READBACK.json').write_text(json.dumps(result,indent=2),encoding='utf-8');(O/'REPORT.json').write_text(json.dumps(dict(results=[result],layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
