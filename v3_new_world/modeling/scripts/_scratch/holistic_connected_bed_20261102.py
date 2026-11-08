"""One bounded connected-bed preparation through F82, before erosion.
REUSE CHECK: accepted alignment/source bank, F81/F82, existing owned runner.
Save exact profile/gradient inputs before the existing CG solve. No retries
inside this script, no source resampling, no terrain acceptance on solver exit.
"""
import os,json,hashlib,contextlib,subprocess,sys,ast
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_connected_bed_20261102';work=ev/'_w_hcbp';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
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
 path=out/name
 with path.open('xb') as f:np.savez_compressed(f,**data);f.flush();os.fsync(f.fileno())
 with np.load(path) as q:assert all(np.array_equal(q[k],v,equal_nan=True) for k,v in data.items() if np.asarray(v).dtype.kind!='U')
 return sha(path)
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['holistic_alignment_review']['author_reply']=='Accept alignment detail; continue drainage preparation'
  subprocess.run([sys.executable,'-B','_s12_patchers/make_plains_stage_v82.py'],check=True,stdout=log,stderr=log)
  import l3_plains_stage_v82 as F
  functions=lambda p:{n.name:ast.dump(n) for n in ast.parse(Path(p).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
  old=functions(Path(F.__file__).with_name('l3_plains_stage_v81.py'));new=functions(F.__file__);assert all(new[k]==v for k,v in old.items())
  src=ev/'holistic_alignment_20261102';r=read(src/'READBACK.json');seed=Path(r['source_directory']);sr=read(seed/'READBACK.json')
  assert sha(src/'alignment.npz')==r['payload_sha256'] and sha(seed/'seed.npz')==r['source_seed_sha256']
  with np.load(src/'alignment.npz') as d:z=d['aligned_m']
  with np.load(seed/'seed.npz') as d:analysis=d['analysis']
  with np.load(seed/'support.npz') as d:floor=d['minimum_m']
  controls=read(ev/'holistic_receiving_qualification_20261102/READBACK.json')['interpolation_stencil_controls']
  for k in ('protect','source_design_fixed','source_fixed_bank','source_valley_active','pass_col','canyon_trunk'):assert set(controls[k])=={'False'}
  g=G.sheet_geom('lp',frame=r['frame']);metric=g.geom_grid(np.arange(z.shape[0]),np.arange(z.shape[1]));checkpoint_hash={}
  def checkpoint(arrays,report):
   arrays['_meta']=json.dumps(dict(producer='l3_plains_stage_v82',status='NUMERICAL_PROFILE_INPUT_NOT_TERRAIN',source_sha256=r['payload_sha256']))
   checkpoint_hash['sha256']=pack('profile_inputs.npz',arrays);save('PROFILE.json',dict(report,checkpoint_sha256=checkpoint_hash['sha256']))
   print('Durable profile inputs saved; starting existing gradient solve',flush=True)
  result,report=F.prepare_earth_connected_bed(z,analysis,np.zeros(z.shape,bool),r['anchor_yx'],metric,r['reference_ids'],checkpoint=checkpoint,maxiter=4000)
  assert np.isfinite(result).all() and result[tuple(r['anchor_yx'])]==z[tuple(r['anchor_yx'])]
  digest=pack('connected_bed.npz',dict(height_m=result,_meta=json.dumps(dict(producer='l3_plains_stage_v82',source_sha256=r['payload_sha256'],status='REQUIRES_INDEPENDENT_CHECKS_AND_REVIEW'))))
  report.update(payload_sha256=digest,frame=r['frame'],source_directory=str(seed),alignment_directory=str(src),alignment_sha256=r['payload_sha256'],profile_sha256=checkpoint_hash['sha256'],producer_sha256=sha(F.__file__),below_floor_cells=int(np.sum(result<floor)),layouts=0,terrain_attempts=0)
  save('READBACK.json',report);print(json.dumps(report),flush=True)
 except BaseException as exc:
  import traceback;traceback.print_exc();save('FAILURE.json',dict(error=repr(exc),terrain_attempts=0));raise
