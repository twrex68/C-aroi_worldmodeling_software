"""Fit accepted source-method assembly through the existing F106 solver.
REUSE CHECK: earth_branch_fit_check_20261101_v2's single-root source fixture,
source-guided witness and saved gradient objective; qualified Faer all-rows
path. No Cëaroi feature, erosion, new generator or changed reference bank.
"""
from pathlib import Path
import json,os,hashlib,contextlib,time,traceback
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_recomposition_fit_20261106';work=ev/'_w_srf_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist());f.flush();os.fsync(f.fileno())
def pack(name,data):
 with (out/name).open('xb') as f:np.savez_compressed(f,**data);f.flush();os.fsync(f.fileno())
 with np.load(out/name) as f:assert all(np.array_equal(f[k],v,equal_nan=True) for k,v in data.items())
 return sha(out/name)
with (work/'fit.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  import numpy as np
  from scipy.sparse import coo_matrix
  from scipy.sparse.csgraph import dijkstra
  import l3_plains_stage_v106 as F
  import l3_source_support_v27 as S
  src=ev/'source_context_repair_20261106';check=ev/'source_recomposition_readback_20261106_r2';ledger=read(ev/'repair25_approved_cycle_20261101.json');v=ledger['production_receiving_plan']['variety_repair'];assert v['initial_detail_accepted'] and v['proposed_layout_amendment']['approved']
  assert sha(check/'projection.npz')==v['field_surface_sha256'] and sha(src/'source_field.npz')==read(src/'READBACK.json')['source_field_sha256']
  with np.load(src/'source_field.npz') as f:data={k:f[k] for k in f.files}
  with np.load(check/'projection.npz') as f:proposal=f['height_m'];assert np.array_equal(f['valid'],data['valid'])
  valid=data['valid'];h,w=valid.shape;terminal=int(data['terminal']);free=valid.copy();free.ravel()[terminal]=False;ids=np.flatnonzero(valid);y,x=np.divmod(ids,w);rows=[];cols=[];cost=[]
  for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
   ok=(y+dy>=0)&(y+dy<h)&(x+dx>=0)&(x+dx<w);p=ids[ok];q=p+dy*w+dx;ok=valid.ravel()[q];p=p[ok];q=q[ok];rows.append(p);cols.append(q);cost.append(np.full(len(p),np.hypot(dy,dx)))
  dist=dijkstra(coo_matrix((np.concatenate(cost),(np.concatenate(rows),np.concatenate(cols))),shape=(valid.size,valid.size)).tocsr(),directed=True,indices=terminal);assert np.isfinite(dist[valid.ravel()]).all()
  base=np.where(valid,100.+.1*dist.reshape(h,w),100.);del rows,cols,cost,dist
  metric={k:np.full(base.shape,v,np.float32) for k,v in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()};baseline=S.raw_drainage_transfer(base,valid,metric);assert np.all(baseline['terminals'][valid]==terminal)
  witness,edges,drops,proof=F.source_guided_drainage_witness(base,proposal,valid,free,baseline,terminal,metric,routing_method='basin_spill',prescribed_edges=data['prescribed_edges'],receiving_pair=data['receiving_pair'])
  pre=pack('prefit.npz',dict(base=base,proposal=proposal,witness=witness,edges=edges,drops=drops,valid=valid,free=free));save('PREFIT.json',dict(source_sha256=sha(src/'source_field.npz'),accepted_projection_sha256=sha(check/'projection.npz'),payload_sha256=pre,witness=proof,producer_sha256=sha(F.__file__),baseline='Distance fixture for routing witness only; only terminal height is fixed, no geographic slopes imposed.',physical_steps=0,terrain_attempts=0));print('Prepared full source-context witness',len(edges),flush=True)
  events=[]
  def observe(event):
   arrays={k:v for k,v in event.items() if isinstance(v,np.ndarray)};brief={k:v for k,v in event.items() if k not in arrays};events.append(brief)
   if arrays:pack(f'solver_{len(events):02d}.npz',arrays)
   save(f'solver_{len(events):02d}.json',brief);print(json.dumps(brief),flush=True)
  gx=data['east_difference_m'];gy=data['south_difference_m'];started=time.perf_counter()
  fitted,fit=F.join_earth_gradients(base,valid,~free,gx,gy,np.ones_like(gx),np.ones_like(gy),drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=proof['suggested_constraint_tolerance_m'],constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_direct_solver='faer',constraint_solver_time_limit_s=240.,constraint_observer=observe)
  payload=pack('fitted.npz',dict(height_m=fitted,valid=valid,free=free,edges=edges,drops=drops));save('NUMERICS.json',fit)
  assert np.array_equal(fitted[~free],base[~free],equal_nan=True);violation=float(np.max(drops-(fitted.ravel()[edges[:,0]]-fitted.ravel()[edges[:,1]])));assert violation<=proof['suggested_constraint_tolerance_m']
  actual=S.raw_drainage_transfer(fitted,valid,metric);assert np.all(actual['terminals'][valid]==terminal)
  prescribed=data['prescribed_edges'];same=actual['receivers'].ravel()[prescribed[:,0]]==prescribed[:,1]
  save('READBACK.json',dict(status='CONSTRAINED_SOURCE_FIT_NUMERIC_PASS_MORPHOLOGY_PENDING',payload_sha256=payload,held_exact=True,all_cells_reach_terminal=True,valid_cells=int(valid.sum()),maximum_constraint_violation_m=violation,prescribed_edges=len(prescribed),actual_receiver_matches=int(same.sum()),fit_seconds=time.perf_counter()-started,physical_steps=0,terrain_attempts=0,layouts=0,limitations=['Single-root source-method fixture; no authored Cëaroi terrain affected.','Numerical drainage does not certify natural profiles, complete banks, retained detail or no-copy variety.']))
 except BaseException as e:
  save('FAILURE.json',dict(error=repr(e),physical_steps=0,terrain_attempts=0));traceback.print_exc();raise
