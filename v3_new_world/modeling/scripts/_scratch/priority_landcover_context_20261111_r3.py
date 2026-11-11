"""Bounded WorldCover context using existing COG crop and reprojection methods.
REUSE: district_nc_samples_20261111_r3.py native-crop custody and mask handling;
district_cog_samples_20261111_r8.py verified HTTPS GDAL setup. Classification
is a dated screening aid, not a ground-truth shoreline or DSM calibration.
"""
from pathlib import Path
import os,json,math,hashlib,time
os.environ['GDAL_CURL_CA_BUNDLE']='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem'
import numpy as np
import rasterio
from rasterio.windows import Window,from_bounds,transform as window_transform
from rasterio.warp import reproject,transform_bounds
from rasterio.enums import Resampling
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'district_priority_landcover_r3_20261111/out';O.mkdir();O.with_name('work').mkdir()
import sys
sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));results=[];deadline=time.monotonic()+170
for row in read(B/'priority_source_plan_20261111/contexts.json')['rows']:
 prior=B/'district_priority_landcover_r2_20261111/out'/(row['id']+'.json')
 if prior.exists():
  item=read(prior);assert hashlib.sha256((R/item['path']).read_bytes()).hexdigest()==item['sha256']
  for old in item['sources']:assert hashlib.sha256((R/old['native_crop']).read_bytes()).hexdigest()==old['sha256']
  with np.load(R/item['path']) as retained:assert all(retained[k].shape==(2600,2600) for k in ['cover','water','built','wetland'])
  results.append(item);continue
 with rasterio.open(R/row['grid']) as dst:shape=dst.shape;tr=dst.transform;crs=dst.crs;bounds=dst.bounds
 bb=row['bbox_wgs84'];cover=np.zeros(shape,'uint8');water=np.zeros(shape,'uint8');built=np.zeros(shape,'uint8');wet=np.zeros(shape,'uint8');sources=[]
 for lat in range(math.floor(bb[1]/3)*3,math.floor(bb[3]/3)*3+1,3):
  for lon in range(math.floor(bb[0]/3)*3,math.floor(bb[2]/3)*3+1,3):
   assert time.monotonic()+15<deadline,'Land-cover request budget exhausted'
   tile=f'{"N" if lat>=0 else "S"}{abs(lat):02d}{"E" if lon>=0 else "W"}{abs(lon):03d}'
   url=f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif'
   with rasterio.Env(GDAL_CACHEMAX=128*2**20,GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='20',GDAL_HTTP_CONNECTTIMEOUT='10',GDAL_HTTP_MAX_RETRY='0'):
    with rasterio.open('/vsicurl/'+url) as src:
     assert src.crs.to_epsg()==4326 and src.count==1 and src.dtypes==('uint8',) and max(src.res)*111320<12
     raw=from_bounds(*transform_bounds(crs,src.crs,*bounds,densify_pts=101),transform=src.transform)
     x0=max(0,math.floor(raw.col_off)-3);y0=max(0,math.floor(raw.row_off)-3);x1=min(src.width,math.ceil(raw.col_off+raw.width)+3);y1=min(src.height,math.ceil(raw.row_off+raw.height)+3)
     win=Window(x0,y0,x1-x0,y1-y0);assert 0<win.width*win.height<70_000_000
     nt=window_transform(win,src.transform);prior_crop=B/'district_priority_landcover_r2_20261111/out'/f'{row["id"]}_{tile}_native.npz'
     if prior_crop.exists():
      with np.load(prior_crop) as cached:a=cached['classes'];assert np.array_equal(cached['transform'],np.array(nt)) and a.shape==(int(win.height),int(win.width))
     else:a=src.read(1,window=win)
     assert set(np.unique(a))<=set([0,10,20,30,40,50,60,70,80,90,95,100])
     p=prior_crop if prior_crop.exists() else O/f'{row["id"]}_{tile}_native.npz'
     if not p.exists():np.savez_compressed(p,classes=a,transform=np.array(nt))
     digest=hashlib.sha256(p.read_bytes()).hexdigest()
     temp=np.zeros(shape,'uint8');reproject(a,temp,src_transform=nt,src_crs=src.crs,src_nodata=0,dst_transform=tr,dst_crs=crs,dst_nodata=0,resampling=Resampling.nearest,num_threads=1)
     cover[temp!=0]=temp[temp!=0]
     for codes,out in [([80],water),([50],built),([90,95],wet)]:
      temp.fill(0);reproject(np.isin(a,codes).astype('uint8'),temp,src_transform=nt,src_crs=src.crs,dst_transform=tr,dst_crs=crs,resampling=Resampling.max,num_threads=1);out|=temp
     sources.append(dict(url=url,tile=tile,native_crs=src.crs.to_wkt(),native_transform=list(src.transform),crop_window=[x0,y0,win.width,win.height],crop_transform=list(nt),native_crop=str(p.relative_to(R)),sha256=digest))
 p=O/(row['id']+'.npz');np.savez_compressed(p,cover=cover,water=water.astype(bool),built=built.astype(bool),wetland=wet.astype(bool))
 counts={str(int(c)):int((cover==c).sum()) for c in np.unique(cover)}
 results.append(dict(id=row['id'],path=str(p.relative_to(R)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),sources=sources,class_cells=counts,water_any_cells=int(water.sum()),built_any_cells=int(built.sum()),wetland_any_cells=int(wet.sum()),native_year=2021,product='ESA WorldCover 2021 v200, nominal 10 m',licence='CC BY 4.0',purpose='Dated screening classifications only; no calibrated uncertainty or scientific admission',resampling='nearest for descriptive class; maximum of native one-hot indicators for any water/built/wetland'))
 (O/(row['id']+'.json')).write_text(json.dumps(results[-1],indent=2),encoding='utf-8')
(O/'REPORT.json').write_text(json.dumps(dict(results=results,layouts=0,terrain_attempts=0,physical_steps=0),indent=2),encoding='utf-8')
print(json.dumps([{k:r[k] for k in ['id','class_cells','water_any_cells','built_any_cells']} for r in results]))
