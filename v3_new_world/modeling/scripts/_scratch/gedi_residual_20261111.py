"""Papua diagnostic only: existing 25 m source versus independent GEDI shots.
REUSE: retained DEMNAS/WorldCover arrays and GIS rasterio/pyproj environment.
No correction, admission, fitting or uncertainty weights are produced.
"""
from pathlib import Path
import sys, json, hashlib
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'gedi_residual_20261111/out'
O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1);O.mkdir()
import numpy as np
import rasterio
from pyproj import Transformer
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
intake=B/'gedi_intake_r4_20261111/out';ir=read(intake/'REPORT.json');assert ir['status']=='VALID_CORE_WITH_OPTIONAL_GAP'
assert sha(intake/'shots.npz')==ir['extracted_sha256']
with np.load(intake/'shots.npz') as f:d={k:f[k] for k in f.files}
dem=B/'district_demnas_recovery_20261111/out/papua_mamberamo_hills.tif';assert sha(dem)=='016f7d4c0b5001a8fc3135f2fa18d0ce063d16fb2367399c156cef621d4139e3'
lc=next(x for x in read(B/'district_priority_landcover_r3_20261111/out/REPORT.json')['results'] if x['id']=='papua_mamberamo_hills');assert sha(R/lc['path'])==lc['sha256']
with rasterio.open(dem) as ds:z=ds.read(1);v=ds.read_masks(1)!=0;t=ds.transform;crs=ds.crs
with np.load(R/lc['path']) as f:cover=f['cover'];water=f['water'];built=f['built'];wet=f['wetland']
assert z.shape==cover.shape==(2600,2600) and t.a==25 and t.e==-25
x,y=Transformer.from_crs(4326,crs,always_xy=True).transform(d['lon_lowestmode'],d['lat_lowestmode']);cf,rf=(~t)*(x,y);c=np.floor(cf).astype(int);r=np.floor(rf).astype(int)
interior=(r>=1)&(r<z.shape[0]-1)&(c>=1)&(c<z.shape[1]-1);ri=np.clip(r,1,z.shape[0]-2);ci=np.clip(c,1,z.shape[1]-2)
hood=np.stack([z[ri+dy,ci+dx] for dy in [-1,0,1] for dx in [-1,0,1]])
complete=interior & np.logical_and.reduce([v[ri+dy,ci+dx] for dy in [-1,0,1] for dx in [-1,0,1]])
nearest=z[ri,ci].astype(float);nearest[~complete]=np.nan
u=cf-.5;w=rf-.5;c0=np.clip(np.floor(u).astype(int),0,z.shape[1]-2);r0=np.clip(np.floor(w).astype(int),0,z.shape[0]-2);fx=u-c0;fy=w-r0
bilinear=(1-fy)*((1-fx)*z[r0,c0]+fx*z[r0,c0+1])+fy*((1-fx)*z[r0+1,c0]+fx*z[r0+1,c0+1]);bilinear[~complete]=np.nan
gx=(hood[2]+2*hood[5]+hood[8]-hood[0]-2*hood[3]-hood[6])/200;gy=(hood[6]+2*hood[7]+hood[8]-hood[0]-2*hood[1]-hood[2])/200
slope=np.degrees(np.arctan(np.hypot(gx,gy)));spread=np.ptp(hood,axis=0);classes=cover[ri,ci]
ground=d['elev_lowestmode'].astype(float)-d['geophys_corr__geoid'].astype(float);res=bilinear-ground
physical=(d['elev_lowestmode']>-1000)&(d['elev_lowestmode']<25000)&(d['geophys_corr__geoid']>=-107)&(d['geophys_corr__geoid']<=86)&(d['sensitivity']>0)&(d['sensitivity']<1)
checks=[('in_frame_complete_3x3_dem',complete),('finite_physical',physical&np.isfinite(ground)),('release3_quality',d['l2a_quality_flag_rel3']==1),('not_degraded',d['degrade_flag']==0),('no_elevation_bias_flag',d['elevation_bias_flag']==0),('surface_with_modes',(d['surface_flag']==1)&(d['num_detectedmodes']>0)),('mapped_land',~water[ri,ci]&~built[ri,ci]&~wet[ri,ci]&(classes!=0))]
keep=np.ones(len(ground),bool);counts={}
for name,mask in checks:keep &= mask;counts[name]=int(keep.sum())
power=keep&d['power_beam'];night=power&(d['solar_elevation']<0);strict=night&(d['sensitivity']>.98);holdout=(d['orbit']%5)==0
def stats(mask):
 a=res[mask];med=float(np.median(a)) if len(a) else None
 return dict(shots=len(a),orbits=len(np.unique(d['orbit'][mask])),median_m=med,p05_m=float(np.percentile(a,5)) if len(a) else None,p95_m=float(np.percentile(a,95)) if len(a) else None,nmad_m=float(1.4826*np.median(np.abs(a-med))) if len(a) else None,rmse_m=float(np.sqrt(np.mean(a*a))) if len(a) else None,p95_abs_m=float(np.percentile(abs(a),95)) if len(a) else None)
groups={name:stats(m) for name,m in [('screened_all_beams',keep),('screened_power',power),('screened_power_night',night),('strict_power_night_sensitivity_gt098',strict),('strict_development_orbits',strict&~holdout),('strict_holdout_orbits',strict&holdout)]}
bycover={str(int(k)):stats(strict&(classes==k)) for k in np.unique(classes[strict])}
byslope={f'{lo}-{hi}':stats(strict&(slope>=lo)&(slope<hi)) for lo,hi in [(0,5),(5,15),(15,30),(30,90)]}
np.savez_compressed(O/'diagnostic.npz',shot_number=d['shot_number'],orbit=d['orbit'],lat=d['lat_lowestmode'],lon=d['lon_lowestmode'],row=r,col=c,ground_egm2008_tidefree=ground,dem_cell=nearest,dem_bilinear=bilinear,residual=res,landcover=classes,slope_proxy_deg=slope,local_75m_range_m=spread,screened=keep,strict=strict,holdout=holdout,rh98=d['rh'][:,98])
report=dict(status='DIAGNOSTIC_ONLY_NO_FITTED_WEIGHTS',input_shots=len(ground),sources=dict(intake=str(intake/'REPORT.json'),intake_sha256=sha(intake/'REPORT.json'),shots_sha256=ir['extracted_sha256'],dem=str(dem),dem_sha256=sha(dem),landcover=str(R/lc['path']),landcover_sha256=lc['sha256']),sequential_counts=counts,groups=groups,strict_by_landcover=bycover,strict_by_slope_proxy=byslope,holdout_rule='orbit modulo five equals zero, assigned before residual inspection',strict_orbits=[int(k) for k in np.unique(d['orbit'][strict])],strict_occupied_5km_blocks=len(set(zip((x[strict]//5000).astype(int),(y[strict]//5000).astype(int)))),p95_abs_cell_vs_bilinear_m=float(np.percentile(abs(nearest[strict]-bilinear[strict]),95)) if strict.any() else None,strict_median_rh98_m=float(np.median(d['rh'][strict,98])) if strict.any() else None,output_sha256=sha(O/'diagnostic.npz'),limits=['DEMNAS tide convention unresolved','No exact waveform/footprint convolution','Slope is a DEMNAS surface proxy','Missing V3 additional geolocation outlier fields','Orbit splits may repeat spatial tracks','No independent absolute calibration of GEDI ground detection','Selected-mode diagnostic absent for coverage beam 0010','Not representative calibration of other providers or vegetation tiers'])
(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
assert len(d['shot_number'])==len(np.unique(d['shot_number'])) and np.isfinite(res[strict]).all()
