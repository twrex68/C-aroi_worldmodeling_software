"""Bounded profile-weight qualification on the receiving-course corridor crop (r2).
r2: r1 stopped at import because this host session sees the real Roaming user
site while the approved 2 Nov pyamg/clarabel installation lives in the Codex
container redirected user site; all 134 recorded installed files verified
bit-exact today, and the launcher adds that site to PYTHONPATH. No new install.
REUSE CHECK: v126's qualified soft-profile join equations (7 Nov PASS, weights
unselected); the r2 receiving-aware sampling; the accepted soft profile r2.
This binds attempt 6's diagnosed course failure and answers one production
decision (the profile weight) on a crop, per the unit 1 preflight. A crop probe
is not a terrain attempt, terrain, drainage acceptance or novelty evidence.
Spec: ChatGPT/world_model/LP_RECEIVING_JOIN_SPEC_2026-11-08.md step 4.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'receiving_join_weight_probe_20261108_r2';work=ev/'_w_rjw_20261108_r2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist());f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 ledger=read(ev/'repair25_approved_cycle_20261101.json');plan=ledger['production_focused_plan_20261106']
 rc=plan['connected_adaptation']['receiving_correction'];assert rc['review']['approved'] and rc['review_reconfirmed_20261108']['author_reply']=='Yes, continue'
 assert plan['allowance_replacement_20261108']['status']=='APPROVED_REPLACEMENT_ACTIVE'
 import l3_plains_stage_v126 as F
 assert sha(F.__file__)=='60d8afd696b50c960a3643e1af8c35ae5d25a03893545ba41742278307ea5851','v126 identity differs from the qualified join equations'
 src=ev/'receiving_join_sampling_20261108_r2';sr=read(src/'READBACK.json');inp=read(src/'INPUTS.json')
 assert sha(src/'target_guidance.npz')==sr['payload_sha256']
 with np.load(src/'target_guidance.npz') as f:d={k:f[k] for k in f.files}
 pp=ev/'connected_soft_profile_20261107_r2/profile_guidance.npz'
 assert sha(pp)==rc['bank_water_qualification']['profile_payload_sha256']
 with np.load(pp) as f:soft=f['receiving_soft_m'];pwin=f['window_yxyx']
 assert list(map(int,pwin))==list(inp['window_yxyx']),'profile window differs from sampling window'
 with np.load(ev/'connected_bank_water_inventory_20261107/receiving_bank_observations.npz') as f:course_yx=np.rint(f['target_local_yx']).astype(int)
 valid=d['valid'];fixed=d['authored_fixed'];seed=d['seed'];gx=d['east_difference_m'];gy=d['south_difference_m']
 base=d['baseline_m'].astype(float);base[valid]=seed[valid];ay,ax=inp['anchor_yx'];base[ay,ax]=inp['anchor_height_m']
 assert (course_yx[0]==[ay,ax]).all() and valid[course_yx[:,0],course_yx[:,1]].all()
 # Crop: the receiving-course corridor plus margin; the ring boundary is held
 # at the registered guidance so the probe isolates the weight decision only.
 m=30;y0=max(0,course_yx[:,0].min()-m);y1=min(valid.shape[0],course_yx[:,0].max()+m);x0=max(0,course_yx[:,1].min()-m);x1=min(valid.shape[1],course_yx[:,1].max()+m)
 cw=np.s_[y0:y1,x0:x1];cb=base[cw].copy();cv=valid[cw].copy();cf=(fixed[cw]).copy()
 ring=np.zeros_like(cv);ring[0,:]=ring[-1,:]=ring[:,0]=ring[:,-1]=True;held=cf|~cv|(ring&cv)
 cgx=gx[y0:y1,x0:x1-1];cgy=gy[y0:y1-1,x0:x1]
 guide=np.full(cb.shape,np.nan);wmask=np.zeros(cb.shape,bool)
 cy=course_yx[:,0]-y0;cx=course_yx[:,1]-x0;guide[cy,cx]=soft;wmask[cy,cx]=True
 wmask&=cv;guide[~wmask]=np.nan
 texture_cells=cv&~wmask&~held
 results=[];t0=time.perf_counter()
 for w in (0.1,1.0,10.0):
  pw=np.where(wmask,w,0.0);pg=np.where(wmask,guide,0.0)
  z,report=F.join_earth_gradients(cb,cv,held,cgx,cgy,np.ones_like(cgx),np.ones_like(cgy),gradient_preconditioner='pyamg_5_3_0',profile_guide_m=pg,profile_weight=pw)
  zc=z[cy,cx];gdrop=np.diff(soft);fdrop=np.diff(zc)
  reversed_edges=int(np.sum((gdrop<0)&(fdrop>=0)));below_anchor=int(np.sum(zc>z[course_yx[0,0]-y0,course_yx[0,1]-x0]))
  sgx=np.diff(cb,axis=1);fgx=np.diff(z,axis=1);mx=texture_cells[:,:-1]&texture_cells[:,1:]
  sgy=np.diff(cb,axis=0);fgy=np.diff(z,axis=0);my=texture_cells[:-1]&texture_cells[1:]
  srel=np.r_[sgx[mx],sgy[my]];frel=np.r_[fgx[mx],fgy[my]]
  texture_ratio=float(np.sqrt(np.mean(frel**2))/np.sqrt(np.mean(srel**2)))
  grad_corr=float(np.corrcoef(srel,frel)[0,1])
  results.append(dict(profile_weight=w,course_rms_to_guide_m=float(np.sqrt(np.mean((zc-soft)**2))),course_guide_descents_reversed=reversed_edges,course_nodes_above_start=below_anchor,off_course_relief_ratio=texture_ratio,off_course_gradient_correlation=grad_corr,solver=dict(report)))
  print(json.dumps(results[-1]|{'solver':None}),flush=True)
 save('READBACK.json',dict(status='PROFILE_WEIGHT_PROBE_CROP_ONLY_NOT_TERRAIN',sampling_sha256=sr['payload_sha256'],profile_sha256=sha(pp),producer_sha256=sha(F.__file__),crop_yxyx=[int(y0),int(y1),int(x0),int(x1)],crop_cells=int(cv.sum()),course_cells=int(wmask.sum()),candidates=results,elapsed_seconds=time.perf_counter()-t0,terrain_attempts=0,layouts=0,limitations=['A held-ring crop probe is not the unit fit, terrain, drainage or novelty evidence.','The selected weight must be verified on the full constrained fit readback.','Course constraints are absent here by design; the probe isolates the weight choice.']))
 print('done',flush=True)
