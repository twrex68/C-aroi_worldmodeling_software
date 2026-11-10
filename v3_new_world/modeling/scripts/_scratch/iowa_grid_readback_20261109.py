"""Rebuild and read back the iowa_till grid at retained 25 m.
REUSE CHECK: the trio readback line (c1_dem_anchors_v9 source_grid under the
GIS pilot venv) and the round-2 acquisition payload. Numeric qualification
evidence only, no plates and no layout: grid sanity (finite, extent), relief
and texture statistics in the trio's measures, recorded beside the trio's
values for context. iowa is a new area with no prior approved context, so
there is no overlap delta; exclusion cuts, imagery screening and the author
confirm plate follow in the mask round. No eligibility, terrain or attempt.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'iowa_grid_readback_20261109';work=ev/'_w_igr_20261109';out.mkdir();work.mkdir()
os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):
 with Path(p).open('x',encoding='utf-8') as f:json.dump(j,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist());f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import c1_dem_anchors_v9 as A
 start=time.monotonic()
 # Round 2's 40 km payload cannot cover the 50 km view plus collar
 # (the first run's COMPARISON HOLD); round 3 is the 54 km trio footprint.
 rb=read(ev/'iowa_round3_acquisition_20261109/READBACK.json')
 assert rb['status']=='IOWA_ROUND3_ACQUIRED_NOT_QUALIFIED'
 assert sha(rb['dem_archive'])==rb['dem_archive_sha256']
 source=dict(id='iowa_till_dtm',format='gdal_average_geotiff_zip',
  path=rb['dem_archive'],sha256=rb['dem_archive_sha256'],
  centre_wgs84=[rb['centre_latlon'][0],rb['centre_latlon'][1]],
  members=[dict(member=rb['dem_member'],sha256=rb['dem_member_sha256'],crs='EPSG:4326',registration='Area')],
  vertical_datum=rb['vertical_datum'][0])
 SIZE=50.0;STEP=0.025;N=int(round(SIZE/STEP));cache={}
 z,geo=A.source_grid(source,SIZE,STEP,cache,collar_km=1.5)
 assert z.shape==(N,N) and np.isfinite(z).all()
 gx=np.diff(z,axis=1)/25.0;gy=np.diff(z,axis=0)/25.0
 tex=float(np.sqrt(np.mean(gx**2)+np.mean(gy**2)))
 # The trio's whole-view texture at the same measure, for context.
 trio=read(ev/'trio_widened_readback_20261109/READBACK.json')
 ctx={}
 for r in trio['references']:
  p=Path(r['saved_grid']);assert sha(p)==r['saved_grid_sha256']
  with np.load(p) as f:tz=f['height_m'].astype('float64')
  tgx=np.diff(tz,axis=1)/25.0;tgy=np.diff(tz,axis=0)/25.0
  ctx[r['id']]=dict(texture_slope_rms=float(np.sqrt(np.mean(tgx**2)+np.mean(tgy**2))),relief_range_m=float(tz.max()-tz.min()))
 p=out/'iowa_till.npz'
 with p.open('xb') as f:np.savez_compressed(f,height_m=z.astype('float32'));f.flush();os.fsync(f.fileno())
 with np.load(p) as f:assert np.array_equal(f['height_m'],z.astype('float32'))
 rec=dict(id='iowa_till',saved_grid=str(p),saved_grid_sha256=sha(p),view_km=SIZE,step_km=STEP,
  source=source,effective_export_m_per_px=rb['effective_export_m_per_px'],
  stats=dict(min_m=float(z.min()),max_m=float(z.max()),relief_range_m=float(z.max()-z.min()),
   relief_p5_m=float(np.percentile(z,5)),relief_p50_m=float(np.percentile(z,50)),relief_p95_m=float(np.percentile(z,95)),
   texture_slope_rms=tex),
  trio_context=ctx,sampler_sha256=sha(A.__file__),
  status='IOWA_GRID_READBACK_EVIDENCE_NOT_ELIGIBILITY',terrain_attempts=0,layouts=0,physical_steps=0,
  limitations=['iowa is a new area with no prior approved context, so there is no overlap delta; the trio values are context only, not a gate.','Exclusion cuts, imagery screening and the author confirm plate follow in the mask round; no eligibility here.','The 2020 Iowa LiDAR 1 m DTM projects remain recorded alternatives for the bare-earth preference.'])
 save(out/'READBACK.json',rec)
 print('iowa grid readback complete',tex,time.monotonic()-start,flush=True)
