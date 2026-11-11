"""Co-located native overlap checks, next step of qualification_native_20261111.
REUSE: district_alternatives_probe_20261111 native crop custody and r8 numeric
source reader. These are source disagreement checks, not absolute accuracy or
canopy calibration. No co-registration, height fitting or terrain edits.
"""
from pathlib import Path
import os,json,sys,math,time,hashlib
os.environ['GDAL_CURL_CA_BUNDLE']='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem'
import numpy as np
import rasterio
from rasterio.windows import Window,from_bounds,transform as window_transform
from rasterio.warp import reproject,transform_bounds,Resampling
from rasterio.transform import Affine
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'district_qualification_witness_r2_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));prior=read(B/'district_uruguay_lomadas_expanded_20261110/out/uruguay_lomadas_expanded.READBACK.json')
with rasterio.open(R/prior['grid']) as ds:tr=ds.transform;crs=ds.crs
with np.load(B/'district_uruguay_lomadas_expanded_20261110/out/uruguay_lomadas_expanded_support.npz') as f:owner=f['source_index']
mask=(owner[:,:-1]>0)&(owner[:,1:]>0)&(owner[:,:-1]!=owner[:,1:]);yy,xx=np.where(mask);codes=owner[:,:-1][mask].astype('int64')*1000+owner[:,1:][mask];values,counts=np.unique(codes,return_counts=True);chosen=values[np.argsort(counts)[-1:]];results=[];deadline=time.monotonic()+195
for code in chosen:
 inds=np.flatnonzero(codes==code);k=inds[len(inds)//2];row,col=int(yy[k]),int(xx[k]);aidx,bidx=divmod(int(code),1000);target=tr*Affine.translation(col-10,row-10);bounds=(target.c,target.f-500,target.c+500,target.f);record=dict(source_indices=[aidx,bidx],target_transform=list(target),target_crs=crs.to_wkt(),shape=[20,20],source_tiles=[]);grids=[];payload={}
 try:
  for tag,idx in [('a',aidx),('b',bidx)]:
   assert time.monotonic()+95<deadline,'Native witness budget';source=prior['source_files'][idx-1];url=source['url'];assert source['used_overview_factor']==1
   native_path=O/(source['tile_id']+'_native')
   if not (native_path/'response.bin').exists():
    with verified_windows_response(url,30_000_000,native_path,request_seconds=90):pass
   native_file=native_path/'response.bin';native_hash=hashlib.sha256(native_file.read_bytes()).hexdigest()
   with rasterio.Env(GDAL_CACHEMAX=64*2**20,GTIFF_POINT_GEO_IGNORE='FALSE'):
    with rasterio.open(native_file) as src:
     bb=transform_bounds(crs,src.crs,*bounds,densify_pts=21);w=from_bounds(*bb,transform=src.transform);x0=max(0,math.floor(w.col_off)-4);y0=max(0,math.floor(w.row_off)-4);x1=min(src.width,math.ceil(w.col_off+w.width)+4);y1=min(src.height,math.ceil(w.row_off+w.height)+4);win=Window(x0,y0,x1-x0,y1-y0);assert 0<win.width*win.height<1_000_000
     a=src.read(1,window=win,masked=True).astype('float32').filled(np.nan);nt=window_transform(win,src.transform);out=np.full((20,20),np.nan,'float32');reproject(a,out,src_transform=nt,src_crs=src.crs,src_nodata=np.nan,dst_transform=target,dst_crs=crs,dst_nodata=np.nan,resampling=Resampling.average,num_threads=1)
     payload[tag+'_native']=a;payload[tag+'_native_transform']=np.array(nt);payload[tag+'_25m']=out;grids.append(out);record['source_tiles'].append(dict(id=source['tile_id'],url=url,native_file=str(native_file.relative_to(R)),native_sha256=native_hash,native_crs=src.crs.to_wkt(),native_transform=list(src.transform),crop_window=[x0,y0,win.width,win.height],native_res=list(src.res),tags=src.tags(),overview_used=False))
  good=np.isfinite(grids[0])&np.isfinite(grids[1]);assert good.sum()>=20,'Insufficient shared numeric support';delta=grids[0][good]-grids[1][good];p=O/f'overlap_{aidx}_{bidx}.npz';np.savez_compressed(p,**payload)
  record.update(status='COLOCATED_NATIVE_WITNESS',shared_cells=int(good.sum()),bias_median_m=float(np.median(delta)),absolute_difference_percentiles_m=np.percentile(np.abs(delta),[50,95,99,100]).tolist(),rms_difference_m=float(np.sqrt(np.mean(delta**2))),path=str(p.relative_to(R)),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
 except Exception as e:record.update(status='WITNESS_INCOMPLETE',failure=repr(e))
 results.append(record);(O/f'overlap_{aidx}_{bidx}.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
(O/'REPORT.json').write_text(json.dumps(dict(results=results,layouts=0,terrain_attempts=0,absolute_accuracy_established=False,calibrated_DSM_weights=False),indent=2),encoding='utf-8');print([{k:r.get(k) for k in ['status','source_indices','shared_cells','bias_median_m','absolute_difference_percentiles_m','failure']} for r in results])
