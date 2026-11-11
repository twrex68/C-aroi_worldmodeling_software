"""Read Grande Terre with the actual OpenFileGDB null mask.
REUSE: original verified archive and already-extracted native files; Lungau
average reprojection. The installed driver exposes a mask even when asked
for a numeric nodata value, so materialize that mask in a bounded native crop.
"""
from pathlib import Path
import json,hashlib,zipfile,os,time,traceback,math
import numpy as np
import rasterio
from rasterio.windows import Window,from_bounds,transform as window_transform
from rasterio.transform import from_origin
from rasterio.warp import reproject,transform_bounds
from rasterio.enums import Resampling,MaskFlags
from pyproj import Transformer
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_nc_samples_r2_20261111/out';O.mkdir();W=O.with_name('work');W.mkdir();started=time.monotonic()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
 receipt=read(B/'district_nc_archive_r2_20261111/out/REPORT.json');assert receipt['status']=='NATIVE_ARCHIVE_RETAINED' and receipt['zip_crc_passed']
 archive=R/receipt['archive'];assert sha(archive)==receipt['sha256'];native_root=B/'district_nc_samples_20261111/work';members=[]
 with zipfile.ZipFile(archive) as z:
  for i in z.infolist():
   if not i.filename.startswith('BDALTI-NC.gdb/') or i.is_dir():continue
   p=native_root/i.filename;assert p.stat().st_size==i.file_size
   with z.open(i) as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
   assert sha(p)==digest
   members.append(dict(member=i.filename,bytes=i.file_size,sha256=digest,retained_copy=str(p.relative_to(R))))
 row=next(r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows'] if r['id']=='grande_terre_nc');assert row['centre_latlon']==[-21.5,165.5] and row['bank']=='medium-T'
 lat,lon=row['centre_latlon'];epsg=32758;h=26000;n=2080
 cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat);cx,cy=round(cx/25)*25,round(cy/25)*25
 bounds=[cx-h,cy-h,cx+h,cy+h];tr=from_origin(cx-h,cy+h,25,25);height=np.full((n,n),-9999,dtype='float32')
 result=dict(id=row['id'],bank=row['bank'],provider=row['provider'],actual_provider='Government of New Caledonia DITTT BDALTI-NC 10 m photogrammetric topographic DTM, not lidar',qualified=False,archive=receipt['archive'],archive_sha256=receipt['sha256'],native_members=members)
 with rasterio.Env(GDAL_CACHEMAX=128*2**20):
  with rasterio.open(native_root/'BDALTI-NC.gdb') as ds:
   assert ds.count==1 and ds.crs.to_epsg()==3163 and ds.res==(10,10) and ds.dtypes==('int16',)
   assert ds.scales==(1.0,) and ds.offsets==(0.0,) and ds.nodata is None and MaskFlags.per_dataset in ds.mask_flag_enums[0]
   bb=transform_bounds(epsg,ds.crs,*bounds,densify_pts=101);raw=from_bounds(*bb,transform=ds.transform)
   x0=max(0,math.floor(raw.col_off)-3);y0=max(0,math.floor(raw.row_off)-3);x1=min(ds.width,math.ceil(raw.col_off+raw.width)+3);y1=min(ds.height,math.ceil(raw.row_off+raw.height)+3)
   win=Window(x0,y0,x1-x0,y1-y0);assert 0<win.width*win.height<40_000_000
   a=ds.read(1,window=win,masked=True);valid=~np.ma.getmaskarray(a);assert valid.any() and a.min()>-1000 and a.max()<3000
   native_transform=window_transform(win,ds.transform);np.savez_compressed(O/'grande_terre_native_window.npz',height=a.data,valid=valid,transform=np.array(native_transform),epsg=np.array(3163))
   result['native_metadata']=dict(driver=ds.driver,crs=ds.crs.to_wkt(),transform=list(ds.transform),shape=list(ds.shape),nodata=None,dtype=ds.dtypes[0],tags=ds.tags(),definition=ds.tags(ns='xml:definition'),mask_flags=[[str(f) for f in b] for b in ds.mask_flag_enums],window=[x0,y0,win.width,win.height],window_transform=list(native_transform),valid_native_cells=int(valid.sum()),total_native_cells=int(valid.size),native_crop=str((O/'grande_terre_native_window.npz').relative_to(R)),native_crop_sha256=sha(O/'grande_terre_native_window.npz'),nodata_handling='Original per-dataset null mask explicitly applied to native Int16 crop; invalid cells filled -32768 for reprojection only')
   source=a.filled(-32768)
   reproject(source,height,src_transform=native_transform,src_crs=ds.crs,src_nodata=-32768,dst_transform=tr,dst_crs=f'EPSG:{epsg}',dst_nodata=-9999,resampling=Resampling.average,num_threads=1,warp_mem_limit=128)
 good=height!=-9999;assert good.any() and np.all(np.isfinite(height[good])) and height[good].min()>-1000 and height[good].max()<3000
 p=O/(row['id']+'.tif')
 with rasterio.open(p,'w',driver='GTiff',height=n,width=n,count=1,dtype='float32',crs=f'EPSG:{epsg}',transform=tr,nodata=-9999,compress='deflate',predictor=3,tiled=True) as ds:ds.write(height,1)
 with p.open('r+b') as f:f.flush();os.fsync(f.fileno())
 with rasterio.open(p) as ds:assert ds.res==(25,25) and ds.crs.to_epsg()==epsg and np.array_equal(ds.read(1),height)
 np.savez_compressed(O/(row['id']+'_support.npz'),source_index=good.astype('uint16'))
 result.update(status='NUMERIC_SAMPLE_RETAINED_NOT_QUALIFIED',grid=str(p.relative_to(R)),grid_sha256=sha(p),epsg=epsg,shape=[n,n],source_native_spacing_m=10,spacing_m=25,approved_half_km=20,context_half_km=26,valid_cells=int(good.sum()),total_cells=n*n,height_min=float(height[good].min()),height_max=float(height[good].max()),complete_request_set=True,seconds=time.monotonic()-started,limitations=['Photogrammetric topographic DTM at 10 m posting; effective terrain detail and vegetation errors require qualification.','Native heights are Int16 whole metres; vertical datum and accuracy remain unverified.','Original geodatabase CRS/transform and per-dataset null mask retained, including a native crop; no inferred ASCII projection.','Native crop covers the densified target envelope plus three native pixels; no finer-than-native detail is created.','No source admission, scientific shoreline mask, imagery/no-copy confirmation, terrain composition, height fit or canopy correction.'])
 (O/(row['id']+'.READBACK.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');(O/'REPORT.json').write_text(json.dumps(dict(results=[result],layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
 print(json.dumps({k:result[k] for k in ['id','status','valid_cells','total_cells','height_min','height_max','seconds']}))
try:run()
except Exception:
 (W/'failure.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
