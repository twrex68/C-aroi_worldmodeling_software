"""Qualify soft six-reference guidance without generating a terrain surface.
REUSE CHECK: saved F83 tree/witness, accepted valley extractions, F85 existing
Clarabel adapter and route3. No source resampling or different route engine.
"""
import os,json,hashlib,contextlib,subprocess,sys
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_guided_profile_check_20261102';work=ev/'_w_rgp';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
from numba import njit
import cearoi_s12_sheet_geom_v3 as G
import cearoi_route_v3 as R
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def save(name,data):
 with (out/name).open('x') as f:json.dump(data,f,indent=2);f.flush();os.fsync(f.fileno())
@njit(cache=False)
def blend(order,parent,local_grade,local_length,length):
 grade=local_grade.copy();support=local_length.copy()
 for i in range(len(order)-1,-1,-1):
  p=order[i];q=parent[p]
  if q>=0:
   alpha=np.exp(-length[p]/local_length[p]);grade[p]=alpha*grade[q]+(1-alpha)*local_grade[p];support[p]=alpha*support[q]+(1-alpha)*local_length[p]
 return grade,support
@njit(cache=False)
def longest_run(order,parent,near,length):
 runs=np.zeros(len(parent))
 for i in range(len(order)-1,-1,-1):
  p=order[i];q=parent[p]
  if q>=0 and near[p]:runs[p]=runs[q]+length[p]
 return runs.max()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['valley_course_review']['author_reply']=='Accept valley-course guidance; continue'
  subprocess.run([sys.executable,'-B','_s12_patchers/make_plains_stage_v85.py'],check=True,stdout=log,stderr=log)
  import l3_plains_stage_v85 as F
  src=ev/'holistic_connected_profile_20261102';pr=read(src/'READBACK.json');assert sha(src/'profile_inputs.npz')==pr['profile_sha256']
  with np.load(src/'profile_inputs.npz') as d:base=d['base_m'];desired=d['desired_m'];selected=d['held'];parent=d['parent'].astype(np.int64)
  seed=ev/'holistic_seed_20261102';sr=read(seed/'READBACK.json');ctx=read(seed/'CONTEXT.json');assert sha(seed/'source_context.npz')==sr['context_sha256']
  with np.load(seed/'source_context.npz') as d:owner=d['context_owner']
  refs=read(ev/'holistic_profile_scale_check_20261102/READBACK.json');assert refs['payload_sha256']==ledger['valley_course_review']['profile_sha256']
  known=owner>0;distance,index=ndimage.distance_transform_edt(~known,return_indices=True);owner=owner[tuple(index)];del index
  assignments={p['unit_id']:p['reference_id'] for p in ctx['placements']};data={r['id']:r for r in refs['references']}
  local_grade=np.zeros(base.size);local_length=np.zeros(base.size)
  for uid in np.unique(owner[selected]):
   key=assignments[int(uid)];r=data[key];m=(owner==uid)&selected
   local_grade[m.ravel()]=r['mean_grade_m_per_km']/1000;local_length[m.ravel()]=r['length_km']*1000
  h,w=base.shape;geom=G.sheet_geom('lp',frame=pr['frame']);metric=geom.geom_grid(np.arange(h),np.arange(w))
  p=np.flatnonzero(selected.ravel()&(parent>=0));q=parent[p];dy=q//w-p//w;dx=q%w-p%w
  length=np.zeros(base.size);length[p]=1000*np.hypot(dy*metric['gyy'].ravel()[p]+dx*metric['gyx'].ravel()[p],dy*metric['gxy'].ravel()[p]+dx*metric['gxx'].ravel()[p])
  restricted=np.where(selected.ravel(),parent,-1);order,ok=njit(cache=False)(R.kahn_order.py_func)(restricted,selected.ravel());assert ok
  grade,support=blend(order,restricted,local_grade,local_length,length)
  result,fit=F.fit_earth_receiving_profile(base,desired,selected,parent,metric,grade,support,list(data),seconds_limit=90.)
  flat=base.ravel().copy();flat[result['indices']]=result['height_m'];actual=(flat[p]-flat[q])/length[p]*1000;near=np.zeros(base.size,bool);near[p]=np.isclose(actual,.001,rtol=1e-4,atol=1e-8)
  change=result['height_m']-desired.ravel()[result['indices']]
  with (out/'profile.npz').open('xb') as f:np.savez_compressed(f,**result,guide_grade_m_per_m=grade[result['indices']],guide_support_m=support[result['indices']]);f.flush();os.fsync(f.fileno())
  report=dict(status='GUIDED_PROFILE_QUALIFICATION_NOT_TERRAIN',payload_sha256=sha(out/'profile.npz'),source_sha256=pr['profile_sha256'],producer_sha256=sha(F.__file__),fit=fit,
   numerical_grade_share=float(near.sum()/len(p)),longest_numeric_grade_run_km=float(longest_run(order,restricted,near,length)/1000),
   grade_percentiles_m_per_km=np.percentile(actual,[0,50,90,99,100]).tolist(),maximum_cut_m=float(max(0.,-change.min())),maximum_raise_m=float(max(0.,change.max())),
   guide_mean_extension_max_pixels=float(distance[selected].max()),guidance='Source-owner course mean slopes and observed lengths; exponential downstream blend over measured source-course length avoids tile-edge jumps in the soft objective. Not terrain smoothing.',
   layouts=0,terrain_attempts=0,limitations=['Only numerical profile checked; full surface/source fidelity and actual hydrology pending.','Source lengths weight numerical support, not a physical calibration or guaranteed full-basin transfer.'])
  save('READBACK.json',report);print(json.dumps(report),flush=True)
 except BaseException as exc:
  save('FAILURE.json',dict(error=repr(exc),terrain_attempts=0));import traceback;traceback.print_exc();raise
