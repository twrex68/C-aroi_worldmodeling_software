"""Parameterize the r2 FileGDB native-crop and mask-first average read.
REUSE: district_nc_samples_20261111_r2.py, unchanged native crop geometry,
explicit mask, average reproject and saved-grid equality. This next version
accepts an author-recovered local raster and retains its native crop identity.
"""
from pathlib import Path
import json,hashlib,os,time,traceback,math,sys
import numpy as np
import rasterio
from rasterio.windows import Window,from_bounds,transform as window_transform
from rasterio.transform import from_origin
from rasterio.warp import reproject,transform_bounds
from rasterio.enums import Resampling
from pyproj import Transformer
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cfg=read(Path(sys.argv[1]));O=R/cfg['campaign']/'out';O.mkdir();W=O.with_name('work');W.mkdir();started=time.monotonic()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
 row=next(r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows'] if r['id']==cfg['id'])
 lat,lon=row['centre_latlon'];epsg=(32600 if lat>=0 else 32700)+int((lon+180)//6)+1
 half=row['approved_half_km'] or (40 if row['bank'].startswith('small-') else 20);h=round(half*1300/25)*25;n=round(2*h/25);assert n*n<=18_000_000
 cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat);cx,cy=round(cx/25)*25,round(cy/25)*25
 bounds=[cx-h,cy-h,cx+h,cy+h];tr=from_origin(cx-h,cy+h,25,25);height=np.full((n,n),-9999,dtype='float32')
 result=dict(id=row['id'],bank=row['bank'],provider=row['provider'],actual_provider=cfg['actual_provider'],qualified=False,source=cfg['source'],raster_name=cfg['raster_name'],product_metadata=cfg['product_metadata'])
 source_path=Path(cfg['source']);files=[p for p in source_path.iterdir() if p.is_file() and p.suffix.lower()!='.lock']
 members=[dict(path=str(p),bytes=p.stat().st_size,mtime_ns=p.stat().st_mtime_ns,sha256=sha(p)) for p in sorted(files)]
 with rasterio.Env(GDAL_CACHEMAX=128*2**20):
  with rasterio.open(f'OpenFileGDB:"{source_path}":{cfg["raster_name"]}') as ds:
   assert ds.count==1 and ds.crs.to_epsg()==cfg['expected_epsg'] and ds.dtypes==(cfg['expected_dtype'],)
   assert np.allclose(ds.res,(cfg['expected_native_step'],)*2,rtol=0,atol=1e-8)
   assert ds.scales==(1.0,) and ds.offsets==(0.0,) and ds.nodata==cfg['expected_nodata']
   bb=transform_bounds(epsg,ds.crs,*bounds,densify_pts=101);raw=from_bounds(*bb,transform=ds.transform)
   x0=max(0,math.floor(raw.col_off)-3);y0=max(0,math.floor(raw.row_off)-3);x1=min(ds.width,math.ceil(raw.col_off+raw.width)+3);y1=min(ds.height,math.ceil(raw.row_off+raw.height)+3)
   win=Window(x0,y0,x1-x0,y1-y0);assert 0<win.width*win.height<=cfg['max_native_cells']
   a=ds.read(1,window=win,masked=True);valid=~np.ma.getmaskarray(a)&np.isfinite(a.data);assert valid.any() and a[valid].min()>-1000 and a[valid].max()<9000
   native_transform=window_transform(win,ds.transform);native=O/'source_native_window.npz'
   np.savez_compressed(native,height=a.data,valid=valid,transform=np.array(native_transform),epsg=np.array(cfg['expected_epsg']))
   with native.open('r+b') as f:f.flush();os.fsync(f.fileno())
   result['native_metadata']=dict(driver=ds.driver,crs=ds.crs.to_wkt(),transform=list(ds.transform),shape=list(ds.shape),nodata=ds.nodata,dtype=ds.dtypes[0],mask_flags=[[str(f) for f in b] for b in ds.mask_flag_enums],window=[x0,y0,win.width,win.height],window_transform=list(native_transform),valid_native_cells=int(valid.sum()),total_native_cells=int(valid.size),native_crop=str(native.relative_to(R)),native_crop_sha256=sha(native),nodata_handling='Original null mask and nonfinite values excluded; -9999 sentinel for average reprojection only')
   source=np.where(valid,a.data,-9999).astype('float32',copy=False)
   reproject(source,height,src_transform=native_transform,src_crs=ds.crs,src_nodata=-9999,dst_transform=tr,dst_crs=f'EPSG:{epsg}',dst_nodata=-9999,resampling=Resampling.average,num_threads=1,warp_mem_limit=128)
 for m in members:
  p=Path(m['path']);assert p.stat().st_size==m['bytes'] and p.stat().st_mtime_ns==m['mtime_ns'] and sha(p)==m['sha256'],'Source geodatabase changed during extraction'
 result['source_inventory']=members;result['source_inventory_bytes']=sum(m['bytes'] for m in members)
 good=height!=-9999;assert good.any() and np.all(np.isfinite(height[good])) and height[good].min()>-1000 and height[good].max()<9000
 p=O/(row['id']+'.tif')
 with rasterio.open(p,'w',driver='GTiff',height=n,width=n,count=1,dtype='float32',crs=f'EPSG:{epsg}',transform=tr,nodata=-9999,compress='deflate',predictor=3,tiled=True) as ds:ds.write(height,1)
 with p.open('r+b') as f:f.flush();os.fsync(f.fileno())
 with rasterio.open(p) as ds:assert ds.res==(25,25) and ds.crs.to_epsg()==epsg and np.array_equal(ds.read(1),height)
 np.savez_compressed(O/(row['id']+'_support.npz'),source_index=good.astype('uint16'))
 result.update(status='NUMERIC_SAMPLE_RETAINED_NOT_QUALIFIED',grid=str(p.relative_to(R)),grid_sha256=sha(p),epsg=epsg,shape=[n,n],spacing_m=25,approved_half_km=half,context_half_km=h/1000,valid_cells=int(good.sum()),total_cells=n*n,height_min=float(height[good].min()),height_max=float(height[good].max()),complete_request_set=True,seconds=time.monotonic()-started,limitations=['Author-recovered ArcGIS mosaic, not verified original per-tile payloads; original mosaic processing history is unqualified.','Mixed radar/stereo product has vegetation effects; published EGM2008 datum is product-level evidence, not a tested conversion.','Native crop preserves observed posting, values and null mask; neither posting nor full numeric coverage establishes effective accuracy or dry-land admission.','Reuse terms, units, imagery, source seams, no-copy variety and calibration remain qualification gates. No composition or fitting.'])
 (O/(row['id']+'.READBACK.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');(O/'REPORT.json').write_text(json.dumps(dict(results=[result],layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
 print(json.dumps({k:result[k] for k in ['id','status','valid_cells','total_cells','height_min','height_max','seconds']}))
try:run()
except Exception:
 (W/'failure.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
