"""Retain the approved Grande Terre frame from the original NC geodatabase.
REUSE: Lungau native archive/hash intake and average reproject operation.
OpenFileGDB materializes its native null mask as -32768; no guessed CRS,
height fitting, canopy correction or physical datum transformation.
"""
from pathlib import Path
import json,hashlib,zipfile,shutil,os,time
import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import reproject
from rasterio.enums import Resampling
from pyproj import Transformer
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_nc_samples_20261111/out';O.mkdir();W=O.with_name('work');W.mkdir();started=time.monotonic()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
receipt=read(B/'district_nc_archive_r2_20261111/out/REPORT.json');assert receipt['status']=='NATIVE_ARCHIVE_RETAINED' and receipt['zip_crc_passed']
archive=R/receipt['archive'];assert sha(archive)==receipt['sha256']
row=next(r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows'] if r['id']=='grande_terre_nc');assert row['centre_latlon']==[-21.5,165.5] and row['bank']=='medium-T'
native=[]
with zipfile.ZipFile(archive) as z:
 members=[i for i in z.infolist() if i.filename.startswith('BDALTI-NC.gdb/') and not i.is_dir()]
 assert members and sum(i.file_size for i in members)<640*2**20
 for i in members:
  target=(W/i.filename).resolve();target.relative_to(W.resolve());target.parent.mkdir(parents=True,exist_ok=True)
  with z.open(i) as src,target.open('xb') as dst:shutil.copyfileobj(src,dst,2**20)
  assert target.stat().st_size==i.file_size
  native.append(dict(member=i.filename,bytes=i.file_size,sha256=sha(target),retained_copy=str(target.relative_to(R))))
 for i in z.infolist():
  if i.filename.endswith('.pdf') and i.file_size<2**20:(O/Path(i.filename).name).write_bytes(z.read(i))
lat,lon=row['centre_latlon'];epsg=32758;half=20;h=26000;n=2080
cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat);cx,cy=round(cx/25)*25,round(cy/25)*25
tr=from_origin(cx-h,cy+h,25,25);height=np.full((n,n),-9999,dtype='float32')
result=dict(id=row['id'],bank=row['bank'],provider=row['provider'],actual_provider='Government of New Caledonia DITTT BDALTI-NC 10 m photogrammetric topographic DTM, not lidar',qualified=False,archive=receipt['archive'],archive_sha256=receipt['sha256'],native_members=native)
with rasterio.Env(GDAL_CACHEMAX=128*2**20):
 with rasterio.open(W/'BDALTI-NC.gdb',NODATA_OR_MASK='-32768') as ds:
  assert ds.count==1 and ds.crs.to_epsg()==3163 and ds.res==(10,10) and ds.dtypes==('int16',) and ds.nodata==-32768
  assert ds.scales==(1.0,) and ds.offsets==(0.0,)
  result['native_metadata']=dict(driver=ds.driver,crs=ds.crs.to_wkt(),transform=list(ds.transform),shape=list(ds.shape),nodata=ds.nodata,dtype=ds.dtypes[0],scales=ds.scales,offsets=ds.offsets,tags=ds.tags(),definition=ds.tags(ns='xml:definition'),documentation=ds.tags(ns='xml:documentation'),mask_flags=[[str(f) for f in b] for b in ds.mask_flag_enums],nodata_handling='GDAL OpenFileGDB NODATA_OR_MASK=-32768 maps the source null mask to an unused sentinel; no invalid-data inference')
  reproject(rasterio.band(ds,1),height,dst_transform=tr,dst_crs=f'EPSG:{epsg}',dst_nodata=-9999,resampling=Resampling.average,num_threads=1,warp_mem_limit=128)
good=height!=-9999;assert good.any() and np.all(np.isfinite(height[good])) and height[good].min()>-1000 and height[good].max()<3000
p=O/(row['id']+'.tif')
with rasterio.open(p,'w',driver='GTiff',height=n,width=n,count=1,dtype='float32',crs=f'EPSG:{epsg}',transform=tr,nodata=-9999,compress='deflate',predictor=3,tiled=True) as ds:ds.write(height,1)
with p.open('r+b') as f:f.flush();os.fsync(f.fileno())
with rasterio.open(p) as ds:assert ds.res==(25,25) and ds.crs.to_epsg()==epsg and np.array_equal(ds.read(1),height)
np.savez_compressed(O/(row['id']+'_support.npz'),source_index=good.astype('uint16'))
result.update(status='NUMERIC_SAMPLE_RETAINED_NOT_QUALIFIED',grid=str(p.relative_to(R)),grid_sha256=sha(p),epsg=epsg,shape=[n,n],source_native_spacing_m=10,spacing_m=25,approved_half_km=half,context_half_km=26,valid_cells=int(good.sum()),total_cells=n*n,height_min=float(height[good].min()),height_max=float(height[good].max()),complete_request_set=True,seconds=time.monotonic()-started,limitations=['Photogrammetric topographic DTM at 10 m posting; effective terrain detail and vegetation errors require qualification.','Native heights are Int16 whole metres; vertical datum and accuracy remain unverified.','The original geodatabase supplies its CRS and geotransform; unreferenced ASCII companion tiles were not substituted.','Native null masks are preserved; scientific shoreline, land-cover and eligibility masks remain pending.','No source admission, imagery/no-copy confirmation, terrain composition, height fit or canopy correction.'])
(O/(row['id']+'.READBACK.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
(O/'REPORT.json').write_text(json.dumps(dict(results=[result],layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
print(json.dumps({k:result[k] for k in ['id','status','valid_cells','total_cells','height_min','height_max','seconds']}))
