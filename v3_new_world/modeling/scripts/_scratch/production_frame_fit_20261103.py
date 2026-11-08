"""Measure actual larger-frame storage with a connected numerical free domain.
REUSE CHECK: F96 equations/qualified Faer, saved parent frame dimensions.
Analytic fixture ONLY; outside validity is numerical test setup, not approval
to omit any real river bank or geographic dependency. No terrain generated.
"""
from pathlib import Path
import os,json,hashlib,contextlib,time
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'production_frame_fit_20261103';work=ev/'_w_pframefit_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
import l3_plains_stage_v96 as F
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['production_receiving_plan']['proposed_completion_allowance']['approved']
  scope=next(r for r in read(ev/'production_geography_inventory_20261103/READBACK.json')['scopes'] if r['id']=='parent_tributary');h,w=scope['fine_frame_geometry_only']['H'],scope['fine_frame_geometry_only']['W'];assert h*w<=ledger['cell_cap']
  n=3072;y0,x0=(h-n)//2,(w-n)//2;y1,x1=y0+n,x0+n
  frozen=dict(status='NUMERICAL_FRAME_FIT_PREFLIGHT',shape=[h,w],frame_cells=h*w,free_box=[y0,y1,x0,x1],free_cells=n*n,analytic_formula='witness=100-0.01*(row+col); base adds0.1*sin(local_col/3)*sin(local_row/4) on free box',
   producer_sha256=hashlib.sha256(Path(F.__file__).read_bytes()).hexdigest(),terrain_attempts=0,layouts=0,geography_qualified=False)
  (out/'PREFLIGHT.json').write_text(json.dumps(frozen,indent=2))
  witness=100.-.01*(np.arange(h)[:,None]+np.arange(w)[None,:]);base=witness.copy();base[y0:y1,x0:x1]+=.1*np.sin(np.arange(n)[None,:]/3.)*np.sin(np.arange(n)[:,None]/4.)
  free=np.zeros((h,w),bool);free[y0:y1,x0:x1]=True;valid=np.zeros_like(free);valid[y0-1:y1+1,x0-1:x1+1]=True
  p=np.flatnonzero(free);edges=np.column_stack((p,p+np.where(((p//w-y0+p%w-x0)%2)==0,1,w)));drops=np.full(len(edges),.001);del p
  events=[]
  def observe(event):
   arrays={k:v for k,v in event.items() if isinstance(v,np.ndarray)};brief={k:v for k,v in event.items() if k not in arrays};events.append(brief)
   if arrays:
    with (out/f'solver_{len(events):02d}.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
   (out/f'solver_{len(events):02d}.json').write_text(json.dumps(brief,indent=2));print(json.dumps(brief),flush=True)
  start=time.perf_counter()
  result,fit=F.join_earth_gradients(base,valid,~free,np.diff(base,axis=1),np.diff(base,axis=0),np.ones((h,w-1)),np.ones((h-1,w)),
   drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=1e-7,constraint_quadratic_solver='clarabel',constraint_generation=True,
   constraint_all_rows=True,constraint_solver_time_limit_s=1140.,constraint_observer=observe,fixed_bank_guards=True,constraint_direct_solver='faer')
  elapsed=time.perf_counter()-start;assert np.array_equal(result[~free],base[~free]) and np.isfinite(result).all()
  violation=float(np.max(drops-(result.ravel()[edges[:,0]]-result.ravel()[edges[:,1]])));assert violation<=1e-7
  report=dict(frozen,status='LARGE_FRAME_NUMERICAL_FIT_PASS_NOT_TERRAIN',elapsed_seconds=elapsed,fit=fit,held_exact=True,maximum_violation_m=violation,
   limitations=['Real target topology, bank extent, conditioning and source fidelity still require separate qualification.',
   'Frame size matches the parent planning rectangle; the square9.44Mfree domain is an analytic storage/factorization fixture. Its valid mask is not a proposed geographic mask.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 except BaseException as e:
  (out/'FAILURE.json').write_text(json.dumps(dict(error=repr(e),terrain_attempts=0)));raise
