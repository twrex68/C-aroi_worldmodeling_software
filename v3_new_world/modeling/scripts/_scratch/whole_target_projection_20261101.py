"""Actual-target scalar qualification in the existing F73 join; no candidate.
REUSE CHECK: F67 scalar-before-routing lesson, F70 fixture, same sparse join.
Keep all fixed heights/ports; save actual supported morphology diagnostics.
"""
import os,json,hashlib,contextlib
from pathlib import Path
import numpy as np
from scipy import ndimage
import l3_plains_stage_v73 as F
import cearoi_f5_metrics_v4 as M
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'whole_target_projection_20261101';work=ev/'_w_whole_target_projection_20261101';out.mkdir();work.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'whole_target_context_20261101_r3';r=json.loads((src/'READBACK.json').read_text());assert sha(src/'source_context.npz')==r['payload_sha256']
  with np.load(ev/'fine_nested_source_20261101/fine_source_support.npz') as d:base=d['baseline_m'];valid=d['valid'];floor=d['minimum_m']
  with np.load(ev/'all_terminal_guard_20261101/transfer_guard.npz') as d:free=d['allowed']
  with np.load(src/'source_context.npz') as d:gx=d['east_difference_m'];gy=d['south_difference_m'];owner=d['context_owner'];core=d['core_owner'];texture=d['source_texture_m']
  print('Starting actual-target scalar integration; no drainage/terrain admission',flush=True)
  proposal,fit=F.join_earth_gradients(base.astype(float),valid,~free,gx,gy,np.ones_like(gx),np.ones_like(gy),maxiter=6000)
  assert np.array_equal(proposal[~free],base[~free])
  payload=out/'projection.npz'
  with payload.open('xb') as f:np.savez_compressed(f,proposal=proposal);f.flush();os.fsync(f.fileno())
  with np.load(payload) as d:assert np.array_equal(d['proposal'],proposal)
  comparisons=[];crops={};bands=((.15,.3),(.3,.6),(.6,1.2))
  for p in r['placements'][:6]:
   uid=p['unit_id'];ident=p['reference_id'];y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1]
   same=owner[sl]==uid;region=core[sl]==uid;seed=texture[sl];increment=proposal[sl]-base[sl];terrain=proposal[sl]
   rows=[]
   for lo,hi in bands:
    radius=int(hi/.025+.5);safe=region&(ndimage.minimum_filter(same.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
    if not safe.any():rows.append(dict(band_km=[lo,hi],supported_cells=0,status='UNSUPPORTED'));continue
    key=f'{lo}-{hi}km';a=M.band_rms(seed,.025,[(lo,hi)],safe)[key];b=M.band_rms(increment,.025,[(lo,hi)],safe)[key];c=M.band_rms(terrain,.025,[(lo,hi)],safe)[key]
    rows.append(dict(band_km=[lo,hi],supported_cells=int(safe.sum()),source_std_m=a,increment_std_ratio=b/a,terrain_std_ratio=c/a))
   comparisons.append(dict(id=ident,unit_id=uid,bands=rows))
   crops[ident+'_source']=seed;crops[ident+'_increment']=increment;crops[ident+'_terrain']=terrain;crops[ident+'_baseline']=base[sl];crops[ident+'_owner']=same;crops[ident+'_core']=region
  with (out/'comparison_samples.npz').open('xb') as f:np.savez_compressed(f,**crops);f.flush();os.fsync(f.fileno())
  result=dict(status='TARGET_SCALAR_QUALIFICATION_NOT_TERRAIN',fit=fit,comparisons=comparisons,below_floor_cells=int(np.sum(free&(proposal<floor))),payload_sha256=sha(payload),comparison_sha256=sha(out/'comparison_samples.npz'),context_sha256=r['payload_sha256'],source_record_sha256=sha(src/'READBACK.json'),producer_sha256=sha(F.__file__),script_sha256=sha(__file__),terrain_attempts=0,layouts=0,limitations=['Actual drainage/fixed-neighbour constraints are not applied yet.','Repetition/novelty and final fidelity remain unqualified.','Only an independently checked scalar may guide routing; raw datum-shifted textures are prohibited.'])
  with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(result),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
