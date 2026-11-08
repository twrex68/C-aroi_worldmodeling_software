"""Independent stencil/KKT readback plus exact backend recovery identity.
REUSE CHECK: saved F96 return vectors, F95/F96 checkpoint contract; no rerun
of the large fit, terrain generation, new dependency or relaxed residual.
"""
from pathlib import Path
import os,json,hashlib,contextlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'production_backend_readback_20261103';work=ev/'_w_pbread_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
import l3_plains_stage_v95 as P
import l3_plains_stage_v96 as F
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 n=8;yy,xx=np.indices((n,n));witness=100.-.01*(yy+xx);free=np.ones((n,n),bool);free[[0,-1]]=False;free[:,[0,-1]]=False;base=witness+.1*np.sin(xx/3.)*np.sin(yy/4.)*free
 p=np.flatnonzero(free);edges=np.column_stack((p,p+np.where((p//n+p%n)%2==0,1,n)));drops=np.full(len(edges),.001)
 args=(base,np.ones(base.shape,bool),~free,np.diff(base,axis=1),np.diff(base,axis=0),np.ones((n,n-1)),np.ones((n-1,n)))
 kw=dict(drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=1e-7,constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_solver_time_limit_s=20.,fixed_bank_guards=True)
 states=[];a,aq=P.join_earth_gradients(*args,**kw,constraint_checkpoint=states.append);old_state=states[-1]
 states=[];b,bq=F.join_earth_gradients(*args,**kw,constraint_checkpoint=states.append);new_default=states[-1];assert old_state['problem_sha256']==new_default['problem_sha256'] and np.array_equal(a,b)
 c,cq=F.join_earth_gradients(*args,**kw,constraint_resume=old_state);assert np.array_equal(a,c) and cq['downhill_constraints']['resumed_completed_certificate']
 states=[];d,dq=F.join_earth_gradients(*args,**kw,constraint_direct_solver='faer',constraint_checkpoint=states.append);faer=states[-1];assert faer['problem_sha256']!=old_state['problem_sha256']
 for name,state in [('qdldl',old_state),('faer',faer)]:
  arrays={k:v for k,v in state.items() if isinstance(v,np.ndarray)};meta={k:v for k,v in state.items() if k not in arrays}
  with (out/f'{name}_state.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
  (out/f'{name}_state.json').write_text(json.dumps(meta,indent=2))
 restored=dict(read(out/'faer_state.json'))
 with np.load(out/'faer_state.npz') as saved:restored.update({k:saved[k] for k in saved.files})
 e,eq=F.join_earth_gradients(*args,**kw,constraint_direct_solver='faer',constraint_resume=restored);assert np.array_equal(d,e) and eq['downhill_constraints']['resumed_completed_certificate']
 refused=False
 try:F.join_earth_gradients(*args,**kw,constraint_resume=restored)
 except ValueError as exc:refused='identity mismatch' in str(exc)
 assert refused
 src=ev/'production_frame_fit_20261103';receipt=read(src/'READBACK.json');frozen=read(src/'PREFLIGHT.json');y0,y1,x0,x1=frozen['free_box'];n=y1-y0;assert n==x1-x0
 with np.load(src/'solver_03.npz') as data:correction=data['correction'].reshape(n,n);multiplier=data['multipliers'].reshape(n,n)
 padded=np.pad(correction,1);stationarity=4*correction-padded[:-2,1:-1]-padded[2:,1:-1]-padded[1:-1,:-2]-padded[1:-1,2:]-multiplier
 even=(np.arange(n)[:,None]+np.arange(n)[None,:])%2==0
 stationarity[:,1:]+=np.where(even[:,:-1],multiplier[:,:-1],0.)
 stationarity[1:]+=np.where(~even[:-1],multiplier[:-1],0.)
 noise=np.pad(.1*np.sin(np.arange(n)[None,:]/3.)*np.sin(np.arange(n)[:,None]/4.),1)
 zcorr=noise+padded;slack=.01+zcorr[1:-1,1:-1]-np.where(even,zcorr[1:-1,2:],zcorr[2:,1:-1])-.001
 objective=.5*(float(np.sum(np.diff(padded,axis=0)**2))+float(np.sum(np.diff(padded,axis=1)**2)))
 primal=float(np.max(np.maximum(-slack,0.)));dual=float(np.max(np.maximum(-multiplier,0.)));station=float(np.max(abs(stationarity)));gap=abs(float(np.sum(multiplier*slack)))
 assert max(primal,dual,station)<=1e-7 and gap<=1e-7*(1+objective)
 assert np.isclose(objective,receipt['fit']['downhill_constraints']['objective'],rtol=1e-9,atol=1e-7)
 report=dict(status='INDEPENDENT_LARGE_STENCIL_AND_RECOVERY_PASS',legacy_state_identity_exact=True,legacy_state_resume_exact=True,faer_state_durable_resume_exact=True,wrong_backend_state_refused=True,
  independent_free_cells=n*n,stationarity_max=station,primal_violation_max=primal,negative_multiplier_max=dual,complementarity_gap=gap,objective=objective,
  large_return_sha256=sha(src/'solver_03.npz'),large_report_sha256=sha(src/'READBACK.json'),producer_sha256=sha(Path(F.__file__)),layouts=0,terrain_attempts=0,
  limitations=['Independent numerical optimum and recovery checks do not qualify terrain banks, cross-grid hydrology, morphological fidelity or final terrain.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(report),flush=True)
