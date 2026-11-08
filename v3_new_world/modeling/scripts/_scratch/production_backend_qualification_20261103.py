"""Qualify installed alternate factorization; no terrain or package changes.
REUSE CHECK: F95/F96, saved numerical QDLDL result, existing Clarabel binary.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,subprocess,time,ast
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'production_backend_qualification_20261103';work=ev/'_w_pbq_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  subprocess.run([sys.executable,'-B','_s12_patchers/make_plains_stage_v96.py'],check=True,stdout=log,stderr=log)
  import l3_plains_stage_v95 as P
  import l3_plains_stage_v96 as F
  functions=lambda m:{n.name:ast.dump(n) for n in ast.parse(Path(m.__file__).read_text()).body if isinstance(n,ast.FunctionDef)}
  before,after=functions(P),functions(F);changed={k for k in before if before[k]!=after[k]};assert changed=={'join_earth_gradients','_downhill_gradient_fit'}
  rows=[]
  for n in (16,64,512):
   yy,xx=np.indices((n,n));witness=100.-.01*(yy+xx);free=np.ones((n,n),bool);free[[0,-1]]=False;free[:,[0,-1]]=False;base=witness+.1*np.sin(xx/3.)*np.sin(yy/4.)*free
   ids=np.arange(n*n).reshape(n,n);p=ids[1:-1,1:-1].ravel();edges=np.column_stack((p,p+np.where((p//n+p%n)%2==0,1,n)));drops=np.full(len(edges),.001)
   args=(base,np.ones(base.shape,bool),~free,np.diff(base,axis=1),np.diff(base,axis=0),np.ones((n,n-1)),np.ones((n-1,n)))
   kw=dict(drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=1e-7,constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_solver_time_limit_s=120.,fixed_bank_guards=True)
   if n==16:
    old,oq=P.join_earth_gradients(*args);new,nq=F.join_earth_gradients(*args);assert np.array_equal(old,new) and oq==nq
    old,oq=P.join_earth_gradients(*args,**kw);new,nq=F.join_earth_gradients(*args,**kw);assert np.array_equal(old,new)
    default_exact=True
   if n<512:reference,rq=P.join_earth_gradients(*args,**kw)
   else:
    with np.load(ev/'production_fit_scaling_20261103_r2_512/solver_03.npz') as d:reference=base.copy();reference[free]+=d['correction']
   start=time.perf_counter();result,fit=F.join_earth_gradients(*args,**kw,constraint_direct_solver='faer');elapsed=time.perf_counter()-start
   assert np.array_equal(result[~free],base[~free]);violation=float(np.max(drops-(result.ravel()[edges[:,0]]-result.ravel()[edges[:,1]])));assert violation<=1e-7
   difference=float(abs(result-reference).max());assert difference<1e-5
   with (out/f'return_{n}.npz').open('xb') as f:np.savez_compressed(f,correction=(result-base)[free]);f.flush();os.fsync(f.fileno())
   row=dict(n=n,free_cells=int(free.sum()),seconds=elapsed,maximum_difference_from_qdldl_m=difference,maximum_violation_m=violation,fit=fit);rows.append(row);print(json.dumps(row),flush=True)
  report=dict(status='INSTALLED_FAER_BACKEND_QUALIFIED_ON_BOUNDED_FIXTURES',default_unconstrained_array_and_report_exact=True,default_qdldl_array_exact=default_exact,unchanged_functions=len(before)-len(changed),fixtures=rows,
   producer_sha256=hashlib.sha256(Path(F.__file__).read_bytes()).hexdigest(),layouts=0,terrain_attempts=0,limitations=['Not a larger-domain memory proof, terrain admission, bank coverage or alternate-grid interface proof.','No dependency was installed; same Clarabel0.11.1binary, equations and KKT gates.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 except BaseException as e:
  (out/'FAILURE.json').write_text(json.dumps(dict(error=repr(e),terrain_attempts=0)));raise
