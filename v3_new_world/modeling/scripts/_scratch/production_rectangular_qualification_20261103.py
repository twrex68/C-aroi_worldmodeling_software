"""Exact-allocation qualification and existing-source connectivity census.
No new terrain, bank classification, extraction adoption or erosion.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,ast,runpy,time
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_rectangular_qualification_20261103';work=ev/'_w_prq_20261103'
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
 from scipy.sparse import diags,kron,eye
 from scipy.sparse.linalg import spsolve
 import l3_plains_stage_v96 as old
 import l3_source_support_v26 as S
 ledger=read(ev/'repair25_approved_cycle_20261101.json')
 assert ledger['production_receiving_plan']['single_grid_review']['status']=='AUTHOR_ACCEPTED_SOURCE_CONTROL_FIELD'
 assert ledger['new_execution_seconds_remaining']>=600
 for owner in ledger['owners']:
  r=read(owner['result']);assert r['accounting']['active_processes']==0
 runpy.run_path(str(root/'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v97.py'))
 import l3_plains_stage_v97 as new
 def functions(mod):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(Path(mod.__file__).read_text(encoding='utf-8')).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 before=functions(old);after=functions(new)
 unchanged=[k for k in before if k!='join_earth_gradients'];assert all(before[k]==after[k] for k in unchanged)
 rng=np.random.default_rng(78219);cases=[]
 for h,w,box in [(19,23,(1,18,1,22)),(38,31,(3,33,4,28)),(6,7,(2,3,2,3)),(5,8,(1,4,1,7))]:
  base=rng.normal(310,13,(h,w));v=np.ones((h,w),bool);held=np.ones_like(v)
  y0,y1,x0,x1=box;held[y0:y1,x0:x1]=False
  g=rng.normal(0,3,(h,w-1));s=rng.normal(0,3,(h-1,w));ce=np.ones_like(g);cs=np.ones_like(s)
  args=(base,v,held,g,s,ce,cs)
  legacy,q=old.join_earth_gradients(*args,rectangular_direct=True)
  default,qd=new.join_earth_gradients(*args,rectangular_direct=True)
  assert np.array_equal(legacy,default) and q==qd
  z,r=new.join_earth_gradients(*args,rectangular_direct=True,rectangular_bounded=True)
  assert np.array_equal(z[held],base[held]);delta=float(np.max(abs(z-legacy)));assert delta<1e-10
  # Independent scalar height system, not the correction RHS or FFT solver.
  nh,nw=y1-y0,x1-x0
  tx=diags([-np.ones(nw-1),2*np.ones(nw),-np.ones(nw-1)],[-1,0,1])
  ty=diags([-np.ones(nh-1),2*np.ones(nh),-np.ones(nh-1)],[-1,0,1])
  mat=(kron(eye(nh),tx)+kron(ty,eye(nw))).tocsr()
  rhs=np.empty((nh,nw))
  for yy in range(y0,y1):
   for xx in range(x0,x1):
    value=g[yy,xx-1]-g[yy,xx]+s[yy-1,xx]-s[yy,xx]
    for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)):
     if held[yy+dy,xx+dx]:value+=base[yy+dy,xx+dx]
    rhs[yy-y0,xx-x0]=value
  independent=spsolve(mat,rhs.ravel()).reshape(nh,nw)
  exacterr=float(np.max(abs(independent-z[y0:y1,x0:x1])));assert exacterr<1e-9
  cases.append(dict(shape=[h,w],free_box=box,legacy_max_difference_m=delta,independent_scalar_max_error_m=exacterr))
 # Invalid rectangles, coefficients and attempts to apply the optimization to
 # a drainage solve must be refused, never silently loosened.
 h=w=9;base=np.zeros((h,w));v=np.ones((h,w),bool);held=np.ones_like(v);held[1:-1,1:-1]=False
 g=np.zeros((h,w-1));s=np.zeros((h-1,w));ce=np.ones_like(g);cs=np.ones_like(s)
 rejects=[]
 for kind in ('hole','unanchored','invalid','nonunit','nan','drainage','mode'):
  vv=v.copy();hh=held.copy();gg=g.copy();cc=ce.copy();extra={}
  if kind=='hole':hh[4,4]=True
  if kind=='unanchored':hh[:]=False
  if kind=='invalid':vv[0,0]=False
  if kind=='nonunit':cc[2,3]=2
  if kind=='nan':gg[2,3]=np.nan
  if kind=='drainage':extra['drainage_edges']=np.array([[1,2]])
  if kind=='mode':extra['rectangular_direct']=False
  try:new.join_earth_gradients(base,vv,hh,gg,s,cc,cs,rectangular_bounded=True,**{'rectangular_direct':True,**extra})
  except ValueError:rejects.append(kind)
  else:raise AssertionError('Invalid input accepted: '+kind)
 write('FIXTURES.json',dict(status='PASS',cases=cases,rejections=rejects,inherited_functions_exact=len(unchanged),default_path_bit_exact=True,producer_sha256=sha(new.__file__)))
 print('small fixtures passed',flush=True)
 # Reuse the existing complete source trees; measure their full catchment
 # footprints, not a constant-width collar proclaimed to be a natural bank.
 src=ev/'source_extent_proposal_20261101_r2';receipt=read(src/'READBACK.json')
 assert sha(src/'source_context.npz')==receipt['payload_sha256']
 profile=read(ev/'holistic_reference_profiles_20261102/READBACK.json');rows=[]
 with np.load(src/'source_context.npz') as data:
  for ref in profile['references']:
   ident=ref['id'];height=data[ident+'_height_m'];eligible=data[ident+'_proposed'];valid=np.isfinite(height)
   metric={k:np.full(height.shape,val) for k,val in (('gyy',.025),('gxx',.025),('gxy',0.),('gyx',0.))}
   labels,graph,inv=S.complete_source_features(height,valid,eligible,metric,np.full(height.shape,.025**2),.09)
   assert len(inv['features'])==ref['inventory_features']
   chosen=[]
   for pr in ref['profiles']:
    f=next(f for f in inv['features'] if f['label']==pr['source_label'])
    assert abs(f['area_km2']-pr['area_km2'])<1e-10
    y0,y1,x0,x1=f['bbox_yxyx']
    chosen.append(dict(label=f['label'],area_km2=f['area_km2'],bounding_widths_m=[25*(y1-y0),25*(x1-x0)],course_length_m=pr['length_m'],complete_sampled_upstream=True))
   rows.append(dict(id=ident,eligible_area_km2=float(eligible.sum()*.025**2),complete_tree_count=len(inv['features']),
    complete_tree_covered_area_km2=float(inv['covered_cells']*.025**2),raw_eligible_pits=inv['raw_eligible_pits'],existing_three_profiles=chosen))
 write('SOURCE_CONNECTIVITY.json',dict(status='EXISTING_SOURCE_FOOTPRINT_CENSUS_NOT_BANK_ADMISSION',references=rows,
  source_sha256=receipt['payload_sha256'],terrain_changed=False,new_field_adopted=False,
  limitations=['Raw sampled D8 trees are not surveyed watersheds or a natural-bank classifier.',
   'Complete source tributary footprints do not prove the target trunk banks or confluence coverage.',
   'Existing long courses have outside-footprint donors; short complete trees cannot supply regional trunk grades.',
   'The six approved references remain mandatory; no new source extent or repetition waiver.']))
 print('source census passed',flush=True)
 # Actual proposed frame dimensions; analytic manufactured field, no terrain.
 support=read(ev/'production_single_support_20261103/READBACK.json')
 frame=read(ev/'production_single_grid_20261103_r3/READBACK.json')['candidate_frames']
 frame=next(x['frame'] for x in frame if x['id']=='parent_tributary')
 h,w=frame['H'],frame['W'];assert h*w<=ledger['cell_cap']
 y0,x0=2,2;y1,x1=h-2,w-2;rh,rw=y1-y0,x1-x0
 target=np.zeros((h,w),np.float64)
 fy=np.sin(np.pi*np.arange(1,rh+1)/(rh+1));fx=np.sin(3*np.pi*np.arange(1,rw+1)/(rw+1))
 for a in range(0,rh,64):target[y0+a:min(y0+a+64,y1),x0:x1]=37*fy[a:a+64,None]*fx[None,:]
 base=np.zeros_like(target);valid=np.ones((h,w),bool);held=np.ones_like(valid);held[y0:y1,x0:x1]=False
 east=np.diff(target,axis=1);south=np.diff(target,axis=0)
 unit_e=np.broadcast_to(np.array(1.),east.shape);unit_s=np.broadcast_to(np.array(1.),south.shape)
 started=time.perf_counter()
 result,q=new.join_earth_gradients(base,valid,held,east,south,unit_e,unit_s,rectangular_direct=True,rectangular_bounded=True)
 elapsed=time.perf_counter()-started;maxerr=0.;fixedok=True
 for a in range(0,h,64):
  maxerr=max(maxerr,float(np.max(abs(result[a:a+64]-target[a:a+64]))))
  fixedok=fixedok and np.array_equal(result[a:a+64][held[a:a+64]],base[a:a+64][held[a:a+64]])
 assert maxerr<1e-7 and fixedok
 write('READBACK.json',dict(status='FULL_FRAME_RECTANGULAR_ALLOCATION_QUALIFIED_NOT_TERRAIN',frame_shape=[h,w],frame_cells=h*w,
  free_cells=rh*rw,solve_seconds=elapsed,analytic_max_error_m=maxerr,held_exact=fixedok,solver=q,producer_sha256=sha(new.__file__),
  small_fixture_report='FIXTURES.json',source_census='SOURCE_CONNECTIVITY.json',layouts=0,terrain_attempts=0,
  actual_source_placement_qualified=False,actual_constrained_fit_qualified=False,natural_banks_qualified=False))
 print(json.dumps(dict(frame_cells=h*w,seconds=elapsed,maximum_error=maxerr)),flush=True)
