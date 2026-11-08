"""One source-guided initial bed through the installed gradient fitter.
REUSE CHECK: accepted alignment/GIS course guidance, saved F83/F85 inputs,
F86 profile initializer and inherited gradient energy. No erosion candidate.
"""
import os,json,hashlib,contextlib,subprocess,sys
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_guided_bed_check_20261102';work=ev/'_w_rgb';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def save(name,data):
 with (out/name).open('x') as f:json.dump(data,f,indent=2);f.flush();os.fsync(f.fileno())
def pack(name,data):
 with (out/name).open('xb') as f:np.savez_compressed(f,**data);f.flush();os.fsync(f.fileno())
 return sha(out/name)
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['valley_course_review']['author_reply']=='Accept valley-course guidance; continue'
  subprocess.run([sys.executable,'-B','_s12_patchers/make_plains_stage_v86.py'],check=True,stdout=log,stderr=log)
  import l3_plains_stage_v86 as F
  import l3_plains_stage_v85 as old
  tz=np.arange(10,-1,-1,dtype=float)[None,:]*.025;tp=np.r_[np.arange(1,11),-1][None,:];tm=np.ones(tz.shape,bool)
  met={k:np.full(tz.shape,v) for k,v in (('gyy',.025),('gxx',.025),('gxy',0.),('gyx',0.))}
  args=(tz,tz,tm,tp,met,np.full(tz.shape,.001),np.full(tz.shape,1000.),list('abcdef'))
  before,_=old.fit_earth_receiving_profile(*args);after,_=F.fit_earth_receiving_profile(*args)
  assert all(np.array_equal(before[k],after[k]) for k in before)
  integrated,_=F.fit_earth_receiving_profile(*args,height_objective=False);assert np.allclose(integrated['height_m'],tz.ravel(),rtol=0,atol=1e-14)
  print('Default profile path bit-exact; reference integration analytic fixture passes',flush=True)
  src=ev/'holistic_connected_profile_20261102';pr=read(src/'READBACK.json');assert sha(src/'profile_inputs.npz')==pr['profile_sha256']
  with np.load(src/'profile_inputs.npz') as d:base=d['base_m'];desired=d['desired_m'];selected=d['held'];parent=d['parent'].astype(np.int64)
  guides=ev/'receiving_guided_profile_check_20261102';gr=read(guides/'READBACK.json');assert sha(guides/'profile.npz')==gr['payload_sha256']
  grade=np.zeros(base.size);support=np.zeros(base.size)
  with np.load(guides/'profile.npz') as d:grade[d['indices']]=d['guide_grade_m_per_m'];support[d['indices']]=d['guide_support_m']
  h,w=base.shape;geom=G.sheet_geom('lp',frame=pr['frame']);metric=geom.geom_grid(np.arange(h),np.arange(w))
  profile,report=F.fit_earth_receiving_profile(base,desired,selected,parent,metric,grade,support,pr['all_reference_ids'],height_objective=False)
  p=np.flatnonzero(selected.ravel()&(parent>=0));q=parent[p];proposal=desired.copy();proposal.ravel()[profile['indices']]=profile['height_m']
  assert np.all(proposal.ravel()[p]>proposal.ravel()[q])
  profile_sha=pack('profile.npz',profile);save('PROFILE.json',dict(report,payload_sha256=profile_sha,maximum_raise_m=float((proposal-desired)[selected].max()),maximum_cut_m=float(-(proposal-desired)[selected].min())))
  print('Profile checkpoint saved; source descent retained. Starting existing full-resolution gradient solve.',flush=True)
  del base,grade,support,parent,metric
  result,fit=F.join_earth_gradients(proposal,np.ones(proposal.shape,bool),selected,np.diff(desired,axis=1),np.diff(desired,axis=0),np.ones((h,w-1)),np.ones((h-1,w)),maxiter=4000)
  assert np.array_equal(result[selected],proposal[selected]) and np.isfinite(result).all()
  payload=pack('connected_bed.npz',dict(height_m=result,_meta=json.dumps(dict(producer='l3_plains_stage_v86',status='INITIAL_BED_REQUIRES_INDEPENDENT_CHECKS_AND_REVIEW',internal_profile_points_released_during_erosion=True))))
  with np.load(out/'connected_bed.npz') as d:assert np.array_equal(d['height_m'],result)
  report.update(payload_sha256=payload,profile_sha256=profile_sha,fit=fit,frame=pr['frame'],source_directory=pr['source_directory'],alignment_directory=pr['alignment_directory'],source_profile_sha256=pr['profile_sha256'],guidance_sha256=gr['payload_sha256'],producer_sha256=sha(F.__file__),layouts=0,terrain_attempts=0)
  save('READBACK.json',report);print(json.dumps(report),flush=True)
 except BaseException as exc:
  save('FAILURE.json',dict(error=repr(exc),terrain_attempts=0));import traceback;traceback.print_exc();raise
