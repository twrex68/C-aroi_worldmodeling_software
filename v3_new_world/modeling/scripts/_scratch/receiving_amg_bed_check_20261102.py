"""Replay the exact saved initial profile using qualified optional F87 AMG.
REUSE CHECK: F86 saved profile/F83 desired surface; no source resampling.
No erosion attempt. Internal profile holds are released in physical evolution.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_amg_bed_check_20261102';work=ev/'_w_ramb';out.mkdir();work.mkdir()
import numpy as np
import l3_plains_stage_v87 as F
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
  qualification=read(ev/'amg_install_qualification_20261102/READBACK.json')
  assert qualification['status']=='APPROVED_INSTALLATION_AND_REAL_AMG_QUALIFICATION_PASS'
  src=ev/'holistic_connected_profile_20261102';pr=read(src/'READBACK.json');source_sha=sha(src/'profile_inputs.npz')
  assert source_sha==pr['profile_sha256']=='7be3ff4c6b5a24a2bf67c3e1175b5172bc9fa4118e2c9f5d8be837c03a4a6879'
  with np.load(src/'profile_inputs.npz') as d:desired=d['desired_m'];selected=d['held']
  previous=ev/'receiving_guided_bed_check_20261102';report=read(previous/'PROFILE.json');profile_sha=sha(previous/'profile.npz')
  assert profile_sha==report['payload_sha256']=='1da6a32f77731453b441ca26b2590a7ff97774dd79433dcdd6a21ee8c4639b07'
  proposal=desired.copy()
  with np.load(previous/'profile.npz') as d:
   assert np.array_equal(d['indices'],np.flatnonzero(selected));proposal.ravel()[d['indices']]=d['height_m']
  frozen=dict(source_profile_sha256=source_sha,integrated_profile_sha256=profile_sha,producer_sha256=sha(F.__file__),shape=list(desired.shape),preconditioner='pyamg_5_3_0')
  save('FROZEN_INPUTS.json',frozen)
  def observe(event):
   if event['phase']=='returned':
    payload=pack('returned_iterate.npz',dict(correction=event.pop('correction'),free_indices=event.pop('free_indices'),_meta=json.dumps(frozen)))
    save('RETURNED_ITERATE.json',dict(event,payload_sha256=payload,terrain_admitted=False))
   print(json.dumps(event),flush=True)
  h,w=desired.shape
  result,fit=F.join_earth_gradients(proposal,np.ones(proposal.shape,bool),selected,np.diff(desired,axis=1),np.diff(desired,axis=0),np.ones((h,w-1)),np.ones((h-1,w)),maxiter=4000,gradient_preconditioner='pyamg_5_3_0',gradient_observer=observe)
  assert np.array_equal(result[selected],proposal[selected]) and np.isfinite(result).all()
  payload=pack('connected_bed.npz',dict(height_m=result,_meta=json.dumps(dict(producer='l3_plains_stage_v87',status='INITIAL_BED_REQUIRES_INDEPENDENT_CHECKS_AND_REVIEW',internal_profile_points_released_during_erosion=True))))
  with np.load(out/'connected_bed.npz') as d:assert np.array_equal(d['height_m'],result)
  report.update(payload_sha256=payload,profile_sha256=profile_sha,fit=fit,frame=pr['frame'],source_directory=pr['source_directory'],alignment_directory=pr['alignment_directory'],source_profile_sha256=source_sha,producer_sha256=sha(F.__file__),layouts=0,terrain_attempts=0)
  save('READBACK.json',report);print(json.dumps(report),flush=True)
 except BaseException as exc:
  save('FAILURE.json',dict(error=repr(exc),terrain_attempts=0));import traceback;traceback.print_exc();raise
