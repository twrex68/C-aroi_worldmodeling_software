"""Minimal discriminating diagnostic for the clarabel AlmostSolved stall.
REUSE CHECK: the probe crop, the r2 constraints payload and v126's constrained
join. Attempt-7 r3 (weight 10) and r4 (weight 1) both stalled at AlmostSolved
with primal residual about 2e-17 and dual about 2e-9 after about 35 iterations.
This solves the corridor CROP with crop-internal course constraints, once with
the soft profile and once without, under both all-rows and generation modes.
Four bounded solves locate the stall (profile block, constraint mode, or the
problem itself). Crop solves are diagnostics, not terrain or a candidate.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'receiving_join_stall_diagnosis_20261108';work=ev/'_w_rjd_20261108';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist());f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import l3_plains_stage_v126 as F
 src=ev/'receiving_join_sampling_20261108_r2';inp=read(src/'INPUTS.json')
 with np.load(src/'target_guidance.npz') as f:d={k:f[k] for k in f.files}
 cq=ev/'receiving_join_constraints_20261108_r2'
 with np.load(cq/'constraint_proof.npz') as f:edges=f['edges'];drops=f['minimum_drop_m'];witness=f['witness_m']
 pp=ev/'connected_soft_profile_20261107_r2/profile_guidance.npz'
 with np.load(pp) as f:soft=f['receiving_soft_m']
 with np.load(ev/'connected_bank_water_inventory_20261107/receiving_bank_observations.npz') as f:course_yx=np.rint(f['target_local_yx']).astype(int)
 valid=d['valid'];fixed=d['authored_fixed'];seed=d['seed'];W=valid.shape[1]
 base=d['baseline_m'].astype(float);base[valid]=seed[valid];ay,ax=inp['anchor_yx'];base[ay,ax]=inp['anchor_height_m']
 m=30;y0=max(0,course_yx[:,0].min()-m);y1=min(valid.shape[0],course_yx[:,0].max()+m);x0=max(0,course_yx[:,1].min()-m);x1=min(valid.shape[1],course_yx[:,1].max()+m)
 cw=np.s_[y0:y1,x0:x1];cb=base[cw].copy();cv=valid[cw].copy();cf=fixed[cw].copy();cwit=witness[cw].copy()
 ring=np.zeros_like(cv);ring[0,:]=ring[-1,:]=ring[:,0]=ring[:,-1]=True;held=cf|~cv|(ring&cv)
 cgx=d['east_difference_m'][y0:y1,x0:x1-1];cgy=d['south_difference_m'][y0:y1-1,x0:x1]
 ey,ex=edges//W,edges%W
 inside=((ey>=y0+1)&(ey<y1-1)&(ex>=x0+1)&(ex<x1-1)).all(1)
 ce=( (ey[inside]-y0)*(x1-x0)+(ex[inside]-x0) ).astype(np.int64);cd=drops[inside]
 # The witness must match held heights on the crop: force it on held cells.
 cwit[held]=cb[held]
 ok=cwit.ravel()[ce[:,0]]-cwit.ravel()[ce[:,1]]>=cd
 ce=ce[ok];cd2=cd[ok]
 cy=course_yx[:,0]-y0;cx=course_yx[:,1]-x0
 PG=np.zeros_like(cb);PW1=np.zeros_like(cb);PG[cy,cx]=soft;PW1[cy,cx]=1.0
 tol=min(1e-7,float(cd2[cd2>0].min())/4 if (cd2>0).any() else 1e-7)
 rows=[]
 for label,all_rows,use_profile in (('all_rows_no_profile',True,False),('all_rows_profile1',True,True),('generation_no_profile',False,False),('generation_profile1',False,True)):
  kw=dict(drainage_edges=ce,minimum_drop_m=cd2,drainage_witness_m=cwit,constraint_tol_m=tol,
          constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_solver_time_limit_s=300.)
  if all_rows:kw['constraint_all_rows']=True
  if use_profile:kw['profile_guide_m']=PG;kw['profile_weight']=PW1
  t0=time.perf_counter()
  try:
   z,rep=F.join_earth_gradients(cb,cv,held,cgx,cgy,np.ones_like(cgx),np.ones_like(cgy),**kw)
   rows.append(dict(case=label,outcome='SOLVED',seconds=time.perf_counter()-t0,
    constraint_status=rep.get('downhill_constraints',{}).get('status'),
    rounds=len(rep.get('downhill_constraints',{}).get('constraint_rounds',[]))))
  except Exception as e:
   rows.append(dict(case=label,outcome='REFUSED',error=str(e)[:400],seconds=time.perf_counter()-t0))
  print(json.dumps(rows[-1]),flush=True)
 save('READBACK.json',dict(status='STALL_DIAGNOSIS_CROP_ONLY_NOT_TERRAIN',sampling_sha256=sha(src/'READBACK.json'),constraints_sha256=sha(cq/'constraint_proof.npz'),producer_sha256=sha(F.__file__),crop_yxyx=[int(y0),int(y1),int(x0),int(x1)],crop_edges=int(len(ce)),cases=rows,terrain_attempts=0,layouts=0,limitations=['Held-ring crop diagnostics only; no terrain, drainage acceptance or candidate output.','Edge subset and forced held witness are crop artifacts; the full-window witness is unchanged on disk.']))
 print('done',flush=True)
