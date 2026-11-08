"""Non-terrain sparse-operator scaling diagnostic through the installed F95.
REUSE CHECK: join_earth_gradients, Clarabel installation and prior r7 fit; no
new solver, terrain recipe, GIS extraction or physical erosion. Analytic
fixtures probe connected forest constraints, not geographic quality/runtime.
"""
from pathlib import Path
import json,hashlib,os,contextlib,sys,time
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';n=int(sys.argv[1]);assert n in (512,1024)
out=ev/f'production_fit_faer_20261103_{n}';work=ev/f'_w_pff_20261103_{n}';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
import l3_plains_stage_v96 as F
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  yy,xx=np.indices((n,n));witness=100.-.01*(yy+xx);free=np.ones((n,n),bool);free[[0,-1]]=False;free[:,[0,-1]]=False
  base=witness+.1*np.sin(xx/3.)*np.sin(yy/4.)*free
  ids=np.arange(n*n).reshape(n,n);p=ids[1:-1,1:-1].ravel(); edges=np.column_stack((p,p+np.where(((p//n+p%n)%2)==0,1,n)))
  edges=edges[np.any(free.ravel()[edges],axis=1)];drops=np.full(len(edges),.001)
  assert np.all(witness.ravel()[edges[:,0]]-witness.ravel()[edges[:,1]]>drops)
  frozen=dict(shape=[n,n],cells=n*n,free_cells=int(free.sum()),constraint_edges=len(edges),source='analytic numerical fixture; not terrain',producer_sha256=hashlib.sha256(Path(F.__file__).read_bytes()).hexdigest(),
   initial_violations=int(np.sum(base.ravel()[edges[:,0]]-base.ravel()[edges[:,1]]<drops)),spacing_has_no_geographic_meaning=True)
  (out/'PREFLIGHT.json').write_text(json.dumps(frozen,indent=2))
  events=[]
  def observe(event):
   arrays={k:v for k,v in event.items() if isinstance(v,np.ndarray)};brief={k:v for k,v in event.items() if k not in arrays};events.append(brief)
   if arrays:
    with (out/f'solver_{len(events):02d}.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
   (out/f'solver_{len(events):02d}.json').write_text(json.dumps(brief,indent=2));print(json.dumps(brief),flush=True)
  start=time.perf_counter()
  result,fit=F.join_earth_gradients(base,np.ones(base.shape,bool),~free,np.diff(base,axis=1),np.diff(base,axis=0),np.ones((n,n-1)),np.ones((n-1,n)),
   drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=1e-7,constraint_quadratic_solver='clarabel',constraint_generation=True,
   constraint_all_rows=True,constraint_solver_time_limit_s=150.,constraint_observer=observe,fixed_bank_guards=True,constraint_direct_solver='faer')
  elapsed=time.perf_counter()-start;assert np.array_equal(result[~free],base[~free]) and np.isfinite(result).all()
  violation=float(np.max(drops-(result.ravel()[edges[:,0]]-result.ravel()[edges[:,1]])));assert violation<=1e-7
  with np.load(ev/f'production_fit_scaling_20261103_r2_{n}/solver_03.npz') as d:prior=d['correction']
  difference=float(np.max(abs((result-base)[free]-prior)));assert difference<1e-5
  report=dict(frozen,reference_all_row_max_difference_m=difference,status='NUMERICAL_SCALING_PASS_NOT_TERRAIN',elapsed_seconds=elapsed,fit=fit,maximum_violation_m=violation,held_exact=True,layouts=0,terrain_attempts=0,
   limitations=['2D Laplacian plus forest constraints exercise sparse factorization but do not predict a particular terrain active set.', 'No geographical joins, bank coverage, source fidelity or 39M-cell solve is certified.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException as exc:
  (out/'FAILURE.json').write_text(json.dumps(dict(error=repr(exc),terrain_attempts=0)));raise


