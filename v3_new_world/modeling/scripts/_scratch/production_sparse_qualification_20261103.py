"""Same constrained equations, direct CSR allocation; analytic fixtures only."""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,runpy,time,ast,ctypes
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_sparse_qualification_20261103';work=ev/'_w_psq_20261103'
out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(name,obj):
 with (out/name).open('x') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from scipy.sparse import coo_matrix
 import l3_plains_stage_v98 as old
 runpy.run_path(str(root/'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v99.py'))
 import l3_plains_stage_v99 as new
 def functions(mod):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(Path(mod.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
 aa=functions(old);bb=functions(new);same=[k for k in aa if k!='join_earth_gradients'];assert all(aa[k]==bb[k] for k in same)
 rng=np.random.default_rng(419);cases=[]
 for mode in ('rectangle','holes','disconnected','variable_weights'):
  h,w=26,32;witness=100.-.1*(np.arange(h)[:,None]+np.arange(w)[None,:]);base=witness.copy()
  valid=np.ones((h,w),bool);free=np.zeros_like(valid);free[2:-2,2:-2]=True
  if mode=='holes':free[8:12,10:14]=False
  if mode=='disconnected':valid[:,14:18]=False;free[:,13:19]=False;free&=valid
  base[free]+=rng.normal(0,.25,int(free.sum()))
  east=np.diff(base,axis=1)+rng.normal(0,.015,(h,w-1));south=np.diff(base,axis=0)+rng.normal(0,.015,(h-1,w));ce=np.ones_like(east);cs=np.ones_like(south)
  if mode=='variable_weights':ce+=rng.random(ce.shape);cs+=rng.random(cs.shape)
  nodes=np.flatnonzero(free);edges=np.column_stack((nodes,nodes+np.where((nodes//w+nodes%w)%2,1,w)));drops=np.full(len(nodes),.01)
  opts=dict(drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_direct_solver='faer',constraint_solver_time_limit_s=60.)
  a,qa=old.join_earth_gradients(base,valid,~free,east,south,ce,cs,**opts)
  d,qd=new.join_earth_gradients(base,valid,~free,east,south,ce,cs,**opts)
  assert np.array_equal(a,d) and qa.keys()==qd.keys()
  b,qb=new.join_earth_gradients(base,valid,~free,east,south,ce,cs,bounded_constraints=True,**opts)
  assert np.array_equal(b[~free],base[~free]);delta=float(np.max(abs(b-a)));assert delta<1e-7
  assert np.max(drops-(b.ravel()[edges[:,0]]-b.ravel()[edges[:,1]]))<=1e-7
  for key in ('edge_error_energy_before','edge_error_energy_after'):assert np.isclose(qa[key],qb[key],rtol=1e-8,atol=1e-9)
  # Independent full-edge sparse construction certifies CSR assembly itself.
  lookup=np.full(h*w,-1,np.int32);lookup[nodes]=np.arange(len(nodes),dtype=np.int32)
  ptr,ind,val,rhs=new._BOUNDED_JOIN_KERNEL(base,valid,nodes.astype(np.int32),lookup,east,south,ce,cs,h,w)
  rows=[];cols=[];vals=[];expected=np.zeros(len(nodes))
  for yy in range(h):
   for xx in range(w):
    if not valid[yy,xx]:continue
    p=yy*w+xx
    for dy,dx in ((0,1),(1,0)):
     y2,x2=yy+dy,xx+dx
     if y2>=h or x2>=w or not valid[y2,x2]:continue
     q=y2*w+x2;c=cs[yy,xx] if dy else ce[yy,xx];g=south[yy,xx] if dy else east[yy,xx]
     residual=g-(base[y2,x2]-base[yy,xx]);i,j=lookup[p],lookup[q]
     if i>=0:rows.append(i);cols.append(i);vals.append(c);expected[i]-=c*residual
     if j>=0:rows.append(j);cols.append(j);vals.append(c);expected[j]+=c*residual
     if i>=0 and j>=0:rows.extend((i,j));cols.extend((j,i));vals.extend((-c,-c))
  m=coo_matrix((vals,(rows,cols)),shape=(len(nodes),len(nodes))).tocsr()
  from scipy.sparse import csr_matrix
  fast=csr_matrix((val,ind,ptr),shape=m.shape)
  assert np.max(abs((fast-m).data),initial=0)<1e-13 and np.max(abs(rhs-expected),initial=0)<1e-13
  cases.append(dict(mode=mode,solution_max_delta_m=delta,independent_matrix_rhs=True,held_exact=True,default_exact=True))
 write('FIXTURES.json',dict(status='PASS',cases=cases,inherited_functions_exact=len(same),producer_sha256=sha(new.__file__)))
 print('independent CSR/objective/default fixtures passed',flush=True)
 frames=read(ev/'production_single_grid_20261103_r3/READBACK.json')['candidate_frames'];frame=next(x['frame'] for x in frames if x['id']=='parent_tributary')
 h,w=frame['H'],frame['W'];n=2048;y0,x0=(h-n)//2,(w-n)//2;y1,x1=y0+n,x0+n
 witness=100.-.01*(np.arange(h)[:,None]+np.arange(w)[None,:]);base=witness.copy();base[y0:y1,x0:x1]+=.1*np.sin(np.arange(n)[None,:]/3.)*np.sin(np.arange(n)[:,None]/4.)
 free=np.zeros((h,w),bool);free[y0:y1,x0:x1]=True;valid=np.ones_like(free)
 nodes=np.flatnonzero(free);edges=np.column_stack((nodes,nodes+np.where(((nodes//w-y0+nodes%w-x0)%2)==0,1,w)));drops=np.full(len(edges),.001);del nodes
 events=[]
 def observe(event):
  brief={k:v for k,v in event.items() if not isinstance(v,np.ndarray)};events.append(brief)
  write(f'event_{len(events):02d}.json',brief);print(json.dumps(brief),flush=True)
 started=time.perf_counter()
 result,q=new.join_earth_gradients(base,valid,~free,np.diff(base,axis=1),np.diff(base,axis=0),
  np.broadcast_to(np.array(1.),(h,w-1)),np.broadcast_to(np.array(1.),(h-1,w)),
  drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_quadratic_solver='clarabel',constraint_generation=True,
  constraint_all_rows=True,constraint_direct_solver='faer',constraint_solver_time_limit_s=540.,constraint_observer=observe,bounded_constraints=True)
 elapsed=time.perf_counter()-started
 assert np.array_equal(result[~free],base[~free]);violation=float(np.max(drops-(result.ravel()[edges[:,0]]-result.ravel()[edges[:,1]])));assert violation<=1e-7
 write('READBACK.json',dict(status='FULL_VALID_FRAME_CONSTRAINED_ALLOCATION_QUALIFIED_NOT_TERRAIN',frame_cells=h*w,free_cells=n*n,all_frame_cells_valid=True,
  elapsed_seconds=elapsed,fit=q,maximum_violation_m=violation,held_exact=True,layouts=0,terrain_attempts=0,
  producer_sha256=sha(new.__file__),limitations=['4.19M analytic adjustable cells; not the actual 12.46M parent fit.',
  'Full held-frame edge support is retained; no bank/context cells omitted to reduce allocation.',
  'Actual topology, morphology, profile/bank coverage and all-positive-Dinf checks remain gates.']))
 print(json.dumps(dict(seconds=elapsed,free_cells=n*n,violation=violation)),flush=True)
