"""Controlled context-routing ablation; not adopted terrain.
REUSE CHECK: existing branch_conditioned_check and F106 all-row solver.
Same objective, source graph, anchors and values; omit only auxiliary
context-route inequalities to isolate their effect. No source re-selection.
"""
from pathlib import Path
import json,os,hashlib,contextlib,time,traceback
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_context_release_20261106';work=ev/'_w_screl_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2,default=lambda v:v.item());f.flush();os.fsync(f.fileno())
def pack(name,d):
 with (out/name).open('xb') as f:np.savez_compressed(f,**d);f.flush();os.fsync(f.fileno())
 with np.load(out/name) as f:assert all(np.array_equal(f[k],v,equal_nan=True) for k,v in d.items())
 return sha(out/name)
with (work/'fit.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  import numpy as np
  import l3_plains_stage_v106 as F
  src=ev/'source_context_repair_20261106';prior=ev/'source_recomposition_fit_20261106';receipt=read(prior/'PREFIT.json');assert sha(prior/'prefit.npz')==receipt['payload_sha256']
  with np.load(src/'source_field.npz') as f:data={k:f[k] for k in f.files}
  with np.load(prior/'prefit.npz') as f:d={k:f[k] for k in f.files}
  lookup={tuple(e):i for i,e in enumerate(d['edges'])};selected=np.array([lookup[tuple(e)] for e in data['prescribed_edges']]);edges=d['edges'][selected];drops=d['drops'][selected];assert np.array_equal(edges,data['prescribed_edges']);base,valid,free=d['base'],d['valid'],d['free'];witness=d['witness'];gx,gy=data['east_difference_m'],data['south_difference_m'];events=[]
  def observe(event):
   arrays={k:v for k,v in event.items() if isinstance(v,np.ndarray)};brief={k:v for k,v in event.items() if k not in arrays};events.append(brief)
   if arrays:pack(f'solver_{len(events):02d}.npz',arrays)
   save(f'solver_{len(events):02d}.json',brief);print(json.dumps(brief),flush=True)
  pack('prefit.npz',dict(d,edges=edges,drops=drops));save('PREFIT.json',dict(receipt,scope='READ_ONLY_CAUSAL_COUNTERFACTUAL_NOT_ADOPTION',original_constraints=len(d['edges']),retained_constraints=len(edges),released_context_constraints=len(d['edges'])-len(edges)))
  start=time.perf_counter();result,fit=F.join_earth_gradients(base,valid,~free,gx,gy,np.ones_like(gx),np.ones_like(gy),drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=receipt['witness']['suggested_constraint_tolerance_m'],constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_direct_solver='faer',constraint_solver_time_limit_s=150.,constraint_observer=observe)
  payload=pack('fitted.npz',dict(height_m=result,valid=valid,free=free,edges=edges,drops=drops));save('NUMERICS.json',fit);assert np.array_equal(result[~free],base[~free]);assert np.all(result.ravel()[edges[:,0]]>result.ravel()[edges[:,1]])
  save('READBACK.json',dict(status='CONTEXT_ROUTING_ABLATION_NOT_ADOPTED_TERRAIN',payload_sha256=payload,prescribed_edges=len(edges),fit_seconds=time.perf_counter()-start,physical_steps=0,terrain_attempts=0,layouts=0))
 except BaseException as e:save('FAILURE.json',dict(error=repr(e)));traceback.print_exc();raise
