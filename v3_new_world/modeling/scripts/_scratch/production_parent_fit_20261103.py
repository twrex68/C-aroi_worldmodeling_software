"""Actual parent locator topology, analytic objective: capacity only.
The locator is NOT adopted as a held geographic boundary. Actual banks may
require different support, whose connected fit remains an admission gate.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,runpy,time
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_parent_fit_20261103';work=ev/'_w_ppf_20261103'
out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def write(name,obj):
 with (out/name).open('x') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 import l3_plains_stage_v99 as old
 assert read(ev/'production_sparse_qualification_20261103/READBACK.json')['status']=='FULL_VALID_FRAME_CONSTRAINED_ALLOCATION_QUALIFIED_NOT_TERRAIN'
 runpy.run_path(str(root/'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v100.py'))
 import l3_plains_stage_v100 as F
 from scipy.sparse import csr_matrix,coo_matrix
 checks=[]
 for dtype in (np.float32,np.float64):
  h,w=39,43;y=np.arange(h)[:,None];x=np.arange(w)[None,:]
  witness=(300.-.1*(y+x)).astype(dtype);base=witness.copy();free=np.zeros((h,w),bool);free[2:-2,2:-2]=True
  base[free]+=(.2*np.sin(x/3)*np.sin(y/4))[free];valid=np.ones_like(free)
  p=np.flatnonzero(free);edges=np.column_stack((p,p+1));drops=np.full(len(p),.01)
  gx=np.diff(base.astype(float),axis=1)+.01;gy=np.diff(base.astype(float),axis=0)-.02;cx=np.ones_like(gx);cy=np.ones_like(gy)
  opts=dict(drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_direct_solver='faer',constraint_solver_time_limit_s=60.)
  a,qa=old.join_earth_gradients(base,valid,~free,gx,gy,cx,cy,**opts)
  b,qb=F.join_earth_gradients(base,valid,~free,gx,gy,cx,cy,bounded_constraints=True,**opts)
  delta=float(np.max(abs(a-b)));assert delta<1e-7 and np.array_equal(b[~free],base[~free])
  # A completed numerical checkpoint must resume exactly with full KKT check.
  state=[]
  c,qc=F.join_earth_gradients(base,valid,~free,gx,gy,cx,cy,bounded_constraints=True,constraint_checkpoint=state.append,**opts)
  assert len(state)==1
  restored,qr=F.join_earth_gradients(base,valid,~free,gx,gy,cx,cy,bounded_constraints=True,constraint_resume=state[0],**opts)
  assert np.array_equal(restored,c) and qr['downhill_constraints']['resumed_completed_certificate']
  bad=dict(state[0],problem_sha256='wrong')
  try:F.join_earth_gradients(base,valid,~free,gx,gy,cx,cy,bounded_constraints=True,constraint_resume=bad,**opts)
  except ValueError:pass
  else:raise AssertionError('Wrong problem checkpoint accepted')
  checks.append(dict(dtype=np.dtype(dtype).name,legacy_delta_m=delta,held_exact=True,exact_completed_resume=True,wrong_problem_refused=True))
 write('FIXTURES.json',dict(status='PASS',checks=checks,producer_sha256=sha(F.__file__)))
 print('dtype/recovery checks passed',flush=True)
 src=ev/'production_single_support_20261103';r=read(src/'READBACK.json');assert sha(src/'read_support.npz')==r['payload_sha256']
 with np.load(src/'read_support.npz') as data:free=data['native_basin_locator'];valid=data['valid']
 h,w=free.shape;assert valid.all() and not free[[0,-1]].any() and not free[:,[0,-1]].any()
 witness=100.-.01*(np.arange(h)[:,None]+np.arange(w)[None,:]);base=witness.copy()
 for a in range(0,h,64):
  b=min(a+64,h);sl=base[a:b];perturb=.1*np.sin(np.arange(w)[None,:]/3.)*np.sin(np.arange(a,b)[:,None]/4.);sl[free[a:b]]+=perturb[free[a:b]]
 p=np.flatnonzero(free);edges=np.column_stack((p,p+np.where((p//w+p%w)%2,1,w)));drops=np.full(len(p),.001);del p
 assert len(edges)==12464963
 write('PREFLIGHT.json',dict(status='ANALYTIC_ACTUAL_MASK_CAPACITY_ONLY',frame_shape=[h,w],free_cells=len(edges),frame_cells=h*w,
  source_locator_sha256=r['payload_sha256'],producer_sha256=sha(F.__file__),formula='witness=100-.01*(row+column); base adds .1*sin(column/3)*sin(row/4) inside locator',
  geographic_boundary_adopted=False,physical_erosion_steps=0,terrain_attempts=0,layouts=0))
 events=[]
 def observe(event):
  brief={k:v for k,v in event.items() if not isinstance(v,np.ndarray)};events.append(brief)
  write(f'event_{len(events):02d}.json',brief);print(json.dumps(brief),flush=True)
  arrays={k:v for k,v in event.items() if isinstance(v,np.ndarray)}
  if arrays:
   with (out/f'event_{len(events):02d}.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
 started=time.perf_counter()
 result,q=F.join_earth_gradients(base,valid,~free,np.diff(base,axis=1),np.diff(base,axis=0),
  np.broadcast_to(np.array(1.),(h,w-1)),np.broadcast_to(np.array(1.),(h-1,w)),
  drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_quadratic_solver='clarabel',constraint_generation=True,
  constraint_all_rows=True,constraint_direct_solver='faer',constraint_solver_time_limit_s=1800.,constraint_observer=observe,bounded_constraints=True)
 elapsed=time.perf_counter()-started
 held_exact=True
 for a in range(0,h,64):held_exact&=np.array_equal(result[a:a+64][~free[a:a+64]],base[a:a+64][~free[a:a+64]])
 violation=float(np.max(drops-(result.ravel()[edges[:,0]]-result.ravel()[edges[:,1]])))
 assert held_exact and violation<=1e-7
 write('READBACK.json',dict(status='PARENT_MASK_NUMERICAL_CAPACITY_PASS_NOT_TERRAIN',frame_cells=h*w,free_cells=len(edges),elapsed_seconds=elapsed,
  fit=q,held_exact=bool(held_exact),maximum_violation_m=violation,source_locator_sha256=r['payload_sha256'],producer_sha256=sha(F.__file__),
  layouts=0,terrain_attempts=0,geographic_boundary_adopted=False,
  limitations=['Actual source-guided gradients/receiver constraints, natural banks and conditioning remain unqualified.',
  'The catchment locator is a numerical topology fixture, not an imposed fitting edge.',
  'No source detail, physical outlet or accepted pilot was altered.']))
 print(json.dumps(dict(elapsed_seconds=elapsed,free_cells=len(edges),maximum_violation_m=violation)),flush=True)
