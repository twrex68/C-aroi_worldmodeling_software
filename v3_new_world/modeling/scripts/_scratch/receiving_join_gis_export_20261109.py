"""GIS export and independent readback of the accepted unit-1 fitted window.
REUSE CHECK: the GIS pilot v3 building blocks (crs_adapter_v2 geographic CRS,
frozen grid_and_datum, the pilot venv with rasterio/pyproj) and the
production frame geometry (cearoi_s12_sheet_geom_v3). The window frame is
exactly affine in lat/lon (uniform per-row latitude and per-column longitude
steps), so the export carries an exact affine transform; cells outside the
fitted valid mask export as nodata, never as owned terrain. Lifecycle
evidence for the chain slice: retained values and georeferencing verified by
reopening the saved raster; no terrain change, no acceptance, no attempt.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,subprocess
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_join_gis_export_20261109';work=ev/'_w_rjge2_20261109';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x',encoding='utf-8') as f:json.dump(j,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist());f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import cearoi_s12_sheet_geom_v3 as G
 fit=ev/'receiving_join_fit_20261108_r5';fr=read(fit/'READBACK.json');fi=read(fit/'INPUTS.json')
 assert sha(fit/'fitted.npz')==fr['payload_sha256']=='02e819419b86caad7d6c95c260283fc82a65ce50deb54a1292ae3e63cd31e2b7'
 with np.load(fit/'fitted.npz') as f:z=f['height_m'].astype(np.float64);valid=f['valid']
 y0,y1,x0,x1=fi['window_yxyx'];H,W=z.shape;assert (H,W)==(y1-y0,x1-x0)
 frame=read(ev/'production_single_support_20261103/READBACK.json')['frame']
 geom=G.sheet_geom('lp',frame=frame)
 yy,xx=np.meshgrid(np.arange(y0,y1,dtype=float),np.arange(x0,x1,dtype=float),indexing='ij')
 lat,lon,_=geom.forward_cells(yy.ravel(),xx.ravel());lat=lat.reshape(z.shape);lon=lon.reshape(z.shape)
 # Exact affine derivation from the extreme cells; residual checked everywhere.
 lat0=float(lat[0,0]);latN=float(lat[-1,0]);lon0=float(lon[0,0]);lonN=float(lon[0,-1])
 dlat=(latN-lat0)/(H-1);dlon=(lonN-lon0)/(W-1)
 rlat=np.abs(lat-(lat0+dlat*np.arange(H)[:,None])).max()
 rlon=np.abs(lon-(lon0+dlon*np.arange(W)[None,:])).max()
 assert rlat<1e-9 and rlon<1e-9,(rlat,rlon)
 assert np.ptp(lat,axis=1).max()==0.0 and np.ptp(lon,axis=0).max()==0.0
 band=np.where(valid,z,np.nan)
 with (work/'export_input.npz').open('xb') as f:np.savez_compressed(f,band=band,valid=valid,lat=lat,lon=lon);f.flush();os.fsync(f.fileno())
 geometry=dict(window_yxyx=[y0,y1,x0,x1],lat0=lat0,dlat=dlat,lon0=lon0,dlon=dlon,affine_residual_deg=[float(rlat),float(rlon)],frame_source=str(ev/'production_single_support_20261103/READBACK.json'))
 with (work/'geometry.json').open('x',encoding='utf-8') as f:json.dump(geometry,f,indent=2);f.flush();os.fsync(f.fileno())
 pilot=root/'ChatGPT/gis_conversion_pilot_20261002_v1'
 venv=pilot/'.venv/Scripts/python.exe';grid=pilot/'prepared_inputs_v1/records/grid_and_datum.json'
 cmd=[str(venv),'-B',str(root/'v3_new_world/modeling/scripts/_scratch/receiving_join_gis_export_tiff_20261109.py'),
  '--pilot-dir',str(pilot),'--grid',str(grid),'--input',str(work/'export_input.npz'),
  '--geometry',str(work/'geometry.json'),'--out',str(out/'raster')]
 result=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
 assert result.returncode==0,'venv export/readback failed; see check.log'
 rb=read(out/'raster/EXPORT_READBACK.json')
 assert rb['values_exact'] is True and rb['crs_matches'] is True and rb['transform_exact'] is True
 assert rb['max_center_lat_delta_deg']<1e-9 and rb['max_center_lon_delta_deg']<1e-9
 report=dict(status='UNIT1_WINDOW_GIS_EXPORT_READBACK_SAVED_NOT_ACCEPTANCE',
  source_payload_sha256=fr['payload_sha256'],geotiff_sha256=rb['geotiff_sha256'],
  valid_cells=int(valid.sum()),nodata_cells=int((~valid).sum()),
  retained_spacing='the window affine carries the production frame steps exactly; values are the accepted attempt-7 heights bit for bit on valid cells, nodata elsewhere',
  geometry=geometry,export_readback=rb,terrain_attempts=0,layouts=0,
  limitations=['A single fitted window exported and read back; whole-unit and whole-sheet GIS export remain open.','Cells outside the fitted valid mask are nodata by construction; the surrounding terrain is not represented.','Lifecycle evidence only: no terrain, pond, drainage or morphology acceptance.'])
 save('READBACK.json',report)
 print(json.dumps({k:report[k] for k in ('status','geotiff_sha256','valid_cells','nodata_cells')}),flush=True)
