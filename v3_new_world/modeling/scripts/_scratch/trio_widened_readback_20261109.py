"""Rebuild and qualify the widened trio grids at retained 25 m.
REUSE CHECK: the 5 Nov readback line (c1_dem_anchors_v9 source_grid, the v8 sampler
with only its capacity constant raised for 50 km views by patcher,
the saved reference records and approved boxes); the new 54 km payloads from
trio_widened_acquisition_20261109_r2. Numeric qualification only, no plates
and no layout: grid identity against the saved 5 Nov context (overlap delta
and texture ratio under the coarser 13.18 m/px export support), plus the
first border-context statistics for the adjacency law (the ring beyond the
previously approved footprint). Discovery/qualification evidence; no
eligibility, mask adoption, terrain or attempt.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,copy,time
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'trio_widened_readback_20261109';work=ev/'_w_twr4_20261109';out.mkdir();work.mkdir()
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
 acq=ev/'trio_widened_acquisition_20261109_r2';arep=read(acq/'READBACK.json')
 assert sha(acq/'SOURCES.json')==arep['source_manifest_sha256']
 new=read(acq/'SOURCES.json')['sources']
 prior=read(ev/'source_variety_readback_20261105_r2/READBACK.json')
 prop=read(ev/'source_variety_proposal_20261105/READBACK.json')
 approved_boxes={r['id']:r['boxes_km'] for r in prop['references']}
 SIZE=50.0;STEP=0.025;N=int(round(SIZE/STEP));rows=[];cache={}
 for row in new:
  ident=row['id'];base=next(x for x in prior['references'] if x['id']==ident)
  source=copy.deepcopy(base['source'])
  source.update(path=row['raw_archive'],sha256=row['archive_sha256'],
   members=[dict(member=row['member'],sha256=row['member_sha256'],crs=row['crs'],registration='Area')])
  z,geo=A.source_grid(source,SIZE,STEP,cache,collar_km=1.5)
  assert z.shape==(N,N) and np.isfinite(z).all()
  # Identity against the saved 5 Nov 38 km context: same physical centres,
  # different export support (9.77 then, 13.18 m/px now); deltas recorded.
  op=Path(base['saved_grid']);assert sha(op)==base['saved_grid_sha256']
  with np.load(op) as f:oldz=f['height_m'].astype('float64');oldappr=f['previous_approved']
  margin=(N-oldz.shape[0])//2
  ov=z[margin:margin+oldz.shape[0],margin:margin+oldz.shape[1]]
  diff=ov-oldz
  gx_new=np.diff(ov,axis=1);gx_old=np.diff(oldz,axis=1)
  gy_new=np.diff(ov,axis=0);gy_old=np.diff(oldz,axis=0)
  tex_ratio=float(np.sqrt(np.mean(gx_new**2)+np.mean(gy_new**2))/np.sqrt(np.mean(gx_old**2)+np.mean(gy_old**2)))
  # Masks in the new 50 km frame: the approved 5 Nov boxes and the roster's
  # +-25 km box (the whole view; exclusion cuts come in the mask round).
  from rasterio.transform import Affine
  t=Affine(*geo['target_transform'][:6])
  yy,xx=np.indices(z.shape);east=(t.c+(xx+.5)*t.a)/1000;north=(t.f+(yy+.5)*t.e)/1000
  appr=np.zeros(z.shape,bool)
  for x0,y0,x1,y1 in approved_boxes[ident]:appr|=(east>=x0)&(east<x1)&(north>=y0)&(north<y1)
  ring=~appr
  # Border-context statistics for the adjacency law: the new territory
  # around the previously approved footprint, at retained 25 m.
  rz=z[ring]
  gmag=np.sqrt(((np.diff(z,axis=1)[:, :]/25.0)**2)[ring[:,1:]].mean()+((np.diff(z,axis=0)/25.0)**2)[ring[1:,:]].mean())
  border=dict(ring_cells=int(ring.sum()),relief_p5_m=float(np.percentile(rz,5)),relief_p50_m=float(np.percentile(rz,50)),relief_p95_m=float(np.percentile(rz,95)),relief_range_m=float(rz.max()-rz.min()),slope_rms=float(gmag),note='statistics only; the categorical natural-border set is assigned in the register-informed categorization round')
  p=out/(ident+'.npz')
  with p.open('xb') as f:np.savez_compressed(f,height_m=z.astype('float32'),previous_approved=appr,old_overlap_delta_rms=np.float64(np.sqrt(np.mean(diff**2))));f.flush();os.fsync(f.fileno())
  with np.load(p) as f:assert np.array_equal(f['height_m'],z.astype('float32'))
  rec=dict(id=ident,saved_grid=str(p),saved_grid_sha256=sha(p),view_km=SIZE,
   old_overlap=dict(max_m=float(np.abs(diff).max()),rms_m=float(np.sqrt(np.mean(diff**2))),texture_ratio_new_over_old=tex_ratio),
   effective_export_m_per_px=row['effective_export_m_per_px'],border_context=border,
   status='WIDENED_GRID_QUALIFICATION_EVIDENCE_NOT_ELIGIBILITY')
  rows.append(rec);save(out/(ident+'_READBACK.json'),rec)
  print(ident,'rms',rec['old_overlap']['rms_m'],'tex',tex_ratio,time.monotonic()-start,flush=True)
 save(out/'READBACK.json',dict(status='TRIO_WIDENED_READBACK_COMPLETE_NOT_ELIGIBILITY',references=rows,sampler_sha256=sha(A.__file__),terrain_attempts=0,layouts=0,physical_steps=0,
  limitations=['The widened export support is 13.18 m per pixel against 9.77 previously; the texture ratio on the 38 km overlap quantifies the change, and acceptance of it belongs to the qualification review, not this readback.','Border-context values are statistics; the categorical natural-border sets are produced in the register-informed categorization round.','Exclusion cuts, imagery screening and the author confirm plate follow in the mask round; no new eligibility here.']))
 print('widened readback complete',time.monotonic()-start,flush=True)
