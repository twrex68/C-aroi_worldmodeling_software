"""Native GLO-30/WorldCover crops and 50 m diagnostics in approved GEDI box.
REUSE: priority_landcover_context_r3 native crop custody, district_cog_samples_r8
GDAL source masks/average warp, and gedi_residual_20261111 comparison semantics.
"""
from pathlib import Path
import os,sys,json,hashlib,math,time,traceback
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'feedback_calibration_crops_r2_20261111/out';O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1);O.mkdir()
assert os.environ.get('GDAL_CURL_CA_BUNDLE')
import numpy as np
from world_model.gedi_calibration import shot_membership
import rasterio
from rasterio.merge import merge
from contextlib import ExitStack
from rasterio.windows import Window,from_bounds,transform as wt
from rasterio.transform import from_origin
from rasterio.warp import reproject
from rasterio.enums import Resampling
from scipy.ndimage import map_coordinates
from pyproj import Transformer,Geod
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));plan=read(B/'feedback_calibration_plan_r3_20261111/out/PLAN.json');results=[];deadline=time.monotonic()+110
with np.load(plan['source']) as f:d={k:f[k] for k in f.files}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(Path(plan['source']))==plan['source_sha256']
cached={}
def index(value):
 if isinstance(value,dict):
  if all(k in value for k in ('path','sha256','transform','role')):cached[Path(value['path']).name]=value
  for v in value.values():index(v)
 elif isinstance(value,list):
  for v in value:index(v)
index(read(B/'feedback_calibration_crops_20261111/out/REPORT.json'))
def crop(url,bb,p,role):
 if p.name in cached:
  meta=cached[p.name];assert sha(Path(meta['path']))==meta['sha256'] and meta['url']==url
  with rasterio.open(meta['path']) as ds:return ds.read(1),ds.read_masks(1)!=0,ds.transform,meta
 with rasterio.Env(GDAL_CACHEMAX=64*2**20,GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='15',GDAL_HTTP_CONNECTTIMEOUT='8',GDAL_HTTP_MAX_RETRY='0'):
  with rasterio.open('/vsicurl/'+url) as ds:
   assert ds.crs.to_epsg()==4326 and ds.count==1
   raw=from_bounds(*bb,transform=ds.transform);x0=max(0,math.floor(raw.col_off)-4);y0=max(0,math.floor(raw.row_off)-4);x1=min(ds.width,math.ceil(raw.col_off+raw.width)+4);y1=min(ds.height,math.ceil(raw.row_off+raw.height)+4);win=Window(x0,y0,x1-x0,y1-y0);assert 0<win.width*win.height<2_000_000
   a=ds.read(1,window=win);valid=ds.read_masks(1,window=win)!=0;tr=wt(win,ds.transform);assert a.shape==(int(win.height),int(win.width));profile=dict(driver='GTiff',width=a.shape[1],height=a.shape[0],count=1,dtype=a.dtype,crs=ds.crs,transform=tr,compress='deflate',nodata=ds.nodata)
   lat=(bb[1]+bb[3])/2;lon=(bb[0]+bb[2])/2;geod=Geod(ellps='WGS84');spacing=[geod.inv(lon,lat,lon+ds.res[0],lat)[2],geod.inv(lon,lat,lon,lat+ds.res[1])[2]]
   assert max(spacing)<=50 if role=='elevation' else max(spacing)<12
   meta=dict(url=url,role=role,original_shape=list(ds.shape),original_transform=list(ds.transform),crop_window=[x0,y0,int(win.width),int(win.height)],native_spacing_m=spacing,native_overviews=ds.overviews(1),read_support='Native window with no out_shape or decimation',registration=ds.tags().get('AREA_OR_POINT'),source_tags=ds.tags(),scales=list(ds.scales),offsets=list(ds.offsets),nodata=ds.nodata)
 with rasterio.open(p,'w',**profile) as dst:dst.write(a,1);dst.write_mask(valid.astype('uint8')*255)
 with rasterio.open(p) as ds:assert np.array_equal(ds.read(1),a) and np.array_equal(ds.read_masks(1)!=0,valid) and ds.transform==tr
 meta.update(path=str(p),sha256=sha(p),shape=list(a.shape),transform=list(tr));return a,valid,tr,meta
for row in plan['windows']:
 if time.monotonic()+25>deadline:break
 sid=row['id'];res=dict(id=sid,centre_latlon=row['centre_latlon'],bounds_utm=row['bounds_utm'],qualified=False)
 try:
  lat,lon=row['centre_latlon'];la=math.floor(lat);lo=math.floor(lon);tile=f'Copernicus_DSM_COG_10_{"N" if la>=0 else "S"}{abs(la):02d}_00_E{lo:03d}_00_DEM';url=f'https://copernicus-dem-30m.s3.amazonaws.com/{tile}/{tile}.tif';z,zv,zt,zm=crop(url,row['bbox_wgs84'],O/(sid+'_glo30_native.tif'),'elevation')
  if math.floor(row['bbox_wgs84'][0]) != math.floor(row['bbox_wgs84'][2]):
   lo=math.floor(row['bbox_wgs84'][0]);la=math.floor(lat);tile=f'Copernicus_DSM_COG_10_{"N" if la>=0 else "S"}{abs(la):02d}_00_E{lo:03d}_00_DEM'
   partial=O/(sid+'_glo30_west_native.tif');_,_,_,west=crop(f'https://copernicus-dem-30m.s3.amazonaws.com/{tile}/{tile}.tif',row['bbox_wgs84'],partial,'elevation')
   east=zm; merged=O/(sid+'_glo30_mosaic_native.tif')
   with ExitStack() as stack:
    parts=[stack.enter_context(rasterio.open(x)) for x in [Path(west['path']),Path(east['path'])]]
    zz,zt=merge(parts);z=zz[0];zv=np.isfinite(z)&(z!=parts[0].nodata);profile=parts[0].profile.copy();profile.update(width=z.shape[1],height=z.shape[0],transform=zt)
    with rasterio.open(merged,'w',**profile) as dst:dst.write(z,1);dst.write_mask(zv.astype('uint8')*255)
   zm=dict(path=str(merged),sha256=sha(merged),shape=list(z.shape),transform=list(zt),parts=[west,east],read_support='Exact native aligned mosaic, no resampling')
  la=math.floor(lat/3)*3;lo=math.floor(lon/3)*3;tile=f'{"N" if la>=0 else "S"}{abs(la):02d}E{lo:03d}';url=f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif';lc,lv,lt,lm=crop(url,row['bbox_wgs84'],O/(sid+'_worldcover_native.tif'),'landcover');assert set(np.unique(lc))<=set([0,10,20,30,40,50,60,70,80,90,95,100])
  if math.floor(row['bbox_wgs84'][0]/3) != math.floor(row['bbox_wgs84'][2]/3):
   lo=math.floor(row['bbox_wgs84'][0]/3)*3;la=math.floor(lat/3)*3;tile=f'{"N" if la>=0 else "S"}{abs(la):02d}E{lo:03d}'
   partial=O/(sid+'_worldcover_west_native.tif');_,_,_,west=crop(f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif',row['bbox_wgs84'],partial,'landcover')
   east=lm;merged=O/(sid+'_worldcover_mosaic_native.tif')
   with ExitStack() as stack:
    parts=[stack.enter_context(rasterio.open(x)) for x in [Path(west['path']),Path(east['path'])]]
    ll,lt=merge(parts);lc=ll[0];lv=lc!=0;profile=parts[0].profile.copy();profile.update(width=lc.shape[1],height=lc.shape[0],transform=lt)
    with rasterio.open(merged,'w',**profile) as dst:dst.write(lc,1);dst.write_mask(lv.astype('uint8')*255)
   lm=dict(path=str(merged),sha256=sha(merged),shape=list(lc.shape),transform=list(lt),parts=[west,east],read_support='Exact native aligned mosaic, no resampling')
  bb=row['bounds_utm'];t=from_origin(bb[0],bb[3],50,50);grid=np.full((200,200),-9999,np.float32);reproject(np.where(zv,z,-9999),grid,src_transform=zt,src_crs=4326,src_nodata=-9999,dst_transform=t,dst_crs=row['epsg'],dst_nodata=-9999,resampling=Resampling.average,num_threads=1)
  gp=O/(sid+'_50m.tif')
  with rasterio.open(gp,'w',driver='GTiff',height=200,width=200,count=1,dtype='float32',crs=row['epsg'],transform=t,nodata=-9999,compress='deflate') as dst:dst.write(grid,1)
  with rasterio.open(gp) as ds:assert ds.res==(50,50) and np.array_equal(ds.read(1),grid)
  q=shot_membership(d['shot_number'],row['shot_numbers']);slon=d['lon_lowestmode'][q];slat=d['lat_lowestmode'][q];sc,sr=(~zt)*(slon,slat);nr=np.floor(sr).astype(int);nc=np.floor(sc).astype(int);assert (nr>=1).all() and (nc>=1).all() and (nr<z.shape[0]-1).all() and (nc<z.shape[1]-1).all();full=np.logical_and.reduce([zv[nr+dy,nc+dx] for dy in [-1,0,1] for dx in [-1,0,1]])
  native=map_coordinates(z.astype(float),np.vstack([sr-.5,sc-.5]),order=1,prefilter=False);cc,rr=(~lt)*(slon,slat);cr=np.floor(rr).astype(int);cl=np.floor(cc).astype(int);assert (cr>=1).all() and (cl>=1).all() and (cr<lc.shape[0]-1).all() and (cl<lc.shape[1]-1).all();classes=lc[cr,cl];exclude=np.logical_or.reduce([np.isin(lc[cr+dy,cl+dx],[0,50,80]) for dy in [-1,0,1] for dx in [-1,0,1]])
  keep=full&~exclude;ground=d['ground_egm2008_tidefree'][q];residual=native-ground;ox,oy=Transformer.from_crs(4326,row['epsg'],always_xy=True).transform(slon,slat);oc,orr=(~t)*(ox,oy);coarse=map_coordinates(grid.astype(float),np.vstack([orr-.5,oc-.5]),order=1,prefilter=False,mode='constant',cval=np.nan);orbit=d['orbit'][q];holdout=orbit%5==0
  def stats(mask):
   a=residual[mask];med=float(np.median(a)) if len(a) else None
   return dict(shots=len(a),orbits=len(np.unique(orbit[mask])),median_m=med,p95_abs_m=float(np.percentile(abs(a),95)) if len(a) else None,nmad_m=float(1.4826*np.median(abs(a-med))) if len(a) else None)
  dev=keep&~holdout;val=keep&holdout
  bias=float(np.median(residual[dev])) if dev.any() else None
  radius=float(np.percentile(abs(residual[dev]-bias),95)) if dev.any() else None
  frozen=dict(bias_m=bias,development_95_abs_radius_m=radius,development_shots=[int(x) for x in d['shot_number'][q][dev]],method='Development median only; no validation residual participates')
  fp=O/(sid+'_frozen_fit.json');fp.write_text(json.dumps(frozen,indent=2)+'\n',encoding='utf-8')
  def diagnostic(mask):
   a=residual[mask]; corrected=a-bias if bias is not None else a; med=float(np.median(corrected)) if len(a) else None
   return dict(raw=stats(mask),corrected_median_m=med,corrected_nmad_m=float(1.4826*np.median(abs(corrected-med))) if len(a) else None,corrected_p95_abs_m=float(np.percentile(abs(corrected),95)) if len(a) else None,empirical_95_interval_coverage=float(np.mean(abs(corrected)<=radius)) if len(a) and radius is not None else None)
  res.update(frozen_fit=str(fp),frozen_fit_sha256=sha(fp),validation=diagnostic(val),by_orbit={str(int(c)):diagnostic(keep&(orbit==c)) for c in np.unique(orbit[keep])},validation_by_cover={str(int(c)):diagnostic(val&(classes==c)) for c in np.unique(classes[val])},support_screen_pass=bool(len(np.unique(orbit[dev]))>=3 and len(np.unique(orbit[val]))>=2))
  pp=O/(sid+'_pairs.npz');np.savez_compressed(pp,shot_number=d['shot_number'][q],lon=slon,lat=slat,orbit=orbit,ground=ground,native_surface=native,surface_50m=coarse,landcover=classes,kept=keep,holdout=holdout,residual=residual)
  res.update(status='HELDOUT_DIAGNOSTIC_NOT_QUALIFIED',native_source=zm,landcover_source=lm,grid_50m=str(gp),grid_50m_sha256=sha(gp),pairs=str(pp),pairs_sha256=sha(pp),selected_shots=int(q.sum()),kept=stats(keep),development=stats(keep&~holdout),holdout=stats(keep&holdout),by_cover={str(int(c)):stats(keep&(classes==c)) for c in np.unique(classes[keep])},cover_pixel_counts={str(int(c)):int((lc==c).sum()) for c in np.unique(lc)},source_height_range_m=[float(z[zv].min()),float(z[zv].max())],retained_spacing_m=50,source_policy='Author permits representative sources of 50 m or finer',limits=['Copernicus DSM, not bare earth','EGM2008 named datum; tide convention/local datum not independently verified','Different source acquisition years','Product infill/editing masks not yet available here','Approximate footprint support; no waveform geolocation correction','Constant development bias checked on reserved orbits; no weights or admission'])
 except Exception as exc:res.update(status='FAILED_OR_PARTIAL',error=str(exc));(O.with_name('work')/(sid+'.txt')).write_text(traceback.format_exc(),encoding='utf-8')
 results.append(res);(O/'REPORT.json').write_text(json.dumps(dict(results=results,unattempted=[r['id'] for r in plan['windows'] if r['id'] not in [x['id'] for x in results]],layouts=0,terrain_attempts=0),indent=2)+'\n',encoding='utf-8')
