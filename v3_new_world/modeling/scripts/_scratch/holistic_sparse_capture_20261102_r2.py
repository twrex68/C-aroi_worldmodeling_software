"""Existing local guarded repair on the preserved sparse-profile diagnostic.
REUSE CHECK: F90 parameterizes the already tested F89 local guarded solve;
all inherited functions AST-exact; no new engine or source footprint.
"""
import os,json,hashlib,contextlib,subprocess,sys
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_sparse_capture_20261102_r2';work=ev/'_w_hsc_20261102_r2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,data):
 with (out/name).open('x') as f:json.dump(data,f,indent=2);f.flush();os.fsync(f.fileno())
def pack(name,data):
 with (out/name).open('xb') as f:np.savez_compressed(f,**data);f.flush();os.fsync(f.fileno())
 return sha(out/name)
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  subprocess.run([sys.executable,'-B','_s12_patchers/make_plains_stage_v91.py'],check=True,stdout=log,stderr=log)
  import l3_plains_stage_v91 as F
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');sr=read(ev/'holistic_sparse_local_20261102/READBACK.json');assert sha(ev/'holistic_sparse_local_20261102/diagnostic_surface.npz')==sr['payload_sha256']
  with np.load(ev/'holistic_sparse_local_20261102/diagnostic_surface.npz') as d:base=d['height_m']
  with np.load(ev/'holistic_sparse_profile_20261102_r2/diagnostic_surface.npz') as d:desired=d['height_m']
  with np.load(Path(ar['source_directory'])/'seed.npz') as d:analysis=d['analysis']
  sec=ev/'valley_section_review_20261102_r2/sections.npz';ledger=read(ev/'repair25_approved_cycle_20261101.json');assert sha(sec)==ledger['lateral_guidance_review']['sections_sha256']
  with np.load(sec) as d:span=max(float(np.ptp(d[k])) for k in d.files if k.endswith('_offset_m'))
  h,w=base.shape;metric=G.sheet_geom('lp',frame=ar['frame']).geom_grid(np.arange(h),np.arange(w));history=[]
  def observe(event):
   history.append(event);arrays={k:v for k,v in event.items() if isinstance(v,np.ndarray)};brief={k:v for k,v in event.items() if k not in arrays}
   if arrays:brief['arrays_sha256']=pack('solver_%02d.npz'%len(history),arrays)
   save('solver_%02d.json'%len(history),brief);print(str(brief),flush=True)
  closure=[]
  def checkpoint(arrays,report):
   closure.append(report)
   if arrays:report['fit_inputs_sha256']=pack('fit_inputs.npz',arrays)
   save('PREFLIGHT_%02d.json'%len(closure),report)
  result,report=F.fit_local_earth_receiving(base,desired,analysis,np.ones(base.shape,bool),metric,ar['anchor_yx'],ar['reference_ids'],span,checkpoint=checkpoint,observer=observe,support_closure_steps=8)
  report.update(payload_sha256=pack('diagnostic_surface.npz',dict(height_m=result)),source_sha256=sr['payload_sha256'],frame=ar['frame'],source_directory=ar['source_directory'],alignment_directory=str(ev/'holistic_alignment_20261102'),layouts=0,terrain_attempts=0)
  save('READBACK.json',report);print(json.dumps(report),flush=True)
 except BaseException as exc:
  save('FAILURE.json',dict(error=repr(exc),terrain_attempts=0));import traceback;traceback.print_exc();raise
