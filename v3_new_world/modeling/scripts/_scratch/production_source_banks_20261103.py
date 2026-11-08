"""Review local lateral context without demanding whole source watersheds.
Existing approved GIS and valley courses; no altered heights or target field.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,runpy,subprocess,ast
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_source_banks_20261103';work=ev/'_w_psb_20261103'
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
 import l3_source_support_v26 as old
 import cearoi_erosion_v7 as E
 runpy.run_path(str(root/'v3_new_world/modeling/scripts/_s12_patchers/make_source_support_v27.py'))
 import l3_source_support_v27 as S
 def functions(mod):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(Path(mod.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
 aa=functions(old);bb=functions(S);assert all(aa[k]==bb[k] for k in aa)
 # Explicit mainstem with independent left/right tributaries; one deliberately
 # outside lateral donor must split eligibility, not be excused as mainstem.
 h,w=11,13;receiver=np.full((h,w),-1,np.int64)
 for y in range(1,10):
  for x in range(1,12):receiver[y,x]=y*w+x+(1 if x<6 else -1) if x!=6 else (y+1)*w+6
 receiver[0,6]=w+6;course=np.column_stack((np.arange(1,10),np.full(9,6)));valid=np.ones((h,w),bool)
 fixture=[]
 for missing_lateral in (False,True):
  r=receiver.copy()
  if missing_lateral:r[5,0]=5*w+1
  arrays,q=S.complete_source_reach_context(r,valid,valid,course,25.)
  expected=np.zeros_like(valid);expected[6 if missing_lateral else 2:10,1:12]=True
  assert np.array_equal(arrays['context'],expected)
  # Independent per-start walk to the declared exit, preserving one mainstem
  # inflow instead of marking it a sink. Every included cell must get there.
  exit_node=q['outgoing_flat_edges'][0][0]
  for start in np.flatnonzero(expected):
   node=int(start);seen=set()
   while node!=exit_node:
    assert node not in seen and expected.ravel()[node];seen.add(node);node=int(r.ravel()[node]);assert node>=0
  fixture.append(dict(missing_lateral=missing_lateral,exact_expected_context=True,course_nodes=q['course_nodes'],open_inflow_edges=q['incoming_flat_edges']))
 bad=receiver.copy();bad[5,0]=5*w+1;bad[5,1]=5*w
 try:S.complete_source_reach_context(bad,valid,valid,course,25.)
 except ValueError:pass
 else:raise AssertionError('Source cycle accepted')
 write('FIXTURES.json',dict(status='PASS',fixtures=fixture,cycle_refused=True,inherited_functions_exact=len(aa),producer_sha256=sha(S.__file__)))
 src=ev/'source_extent_proposal_20261101_r2';r=read(src/'READBACK.json');assert sha(src/'source_context.npz')==r['payload_sha256']
 prior=ev/'holistic_profile_scale_check_20261102';pr=read(prior/'READBACK.json');assert sha(prior/'profiles.npz')==pr['payload_sha256']
 assert pr['source_sha256']==r['payload_sha256']
 arrays={};reports=[]
 with np.load(src/'source_context.npz') as data,np.load(prior/'profiles.npz') as paths:
  for ref in pr['references']:
   key=ref['id'];height=data[key+'_height_m'];eligible=data[key+'_proposed'];valid=np.isfinite(height);h,w=height.shape
   boundary=~valid;boundary[[0,-1]]=True;boundary[:,[0,-1]]=True
   conditioned=E.fill_epsilon(height,boundary,1e-4,np.hypot(E.D8_DY,E.D8_DX),False).reshape(height.shape)
   metric={k:np.full(height.shape,val) for k,val in (('gyy',.025),('gxx',.025),('gxy',0.),('gyx',0.))}
   graph=S.raw_drainage_transfer(conditioned,valid,metric);saved=paths[key+'_path'];course=saved[:,:2].astype(np.int64)
   assert np.array_equal(height[course[:,0],course[:,1]],saved[:,3])
   assert np.array_equal(conditioned[course[:,0],course[:,1]]-saved[:,3],saved[:,4])
   context,q=S.complete_source_reach_context(graph['receivers'],valid,eligible,course,25.)
   selected=context['course'];raw=height[selected[:,0],selected[:,1]]
   q.update(id=key,source_course_length_m=float(saved[-1,2]),source_unchanged=True,
    selected_raw_uphill_edges=int(np.sum(np.diff(raw)>0)),selected_conditioning_max_m=float(np.max(conditioned[selected[:,0],selected[:,1]]-raw)),
    terrain_subclass='rolling_dendritically_dissected_plains',reference_source=next(x['source'] for x in r['references'] if x['id']==key))
   arrays.update({key+'_height_m':height,key+'_eligible':eligible,key+'_context':context['context'],key+'_read_support':context['read_support'],key+'_course':selected})
   reports.append(q);print(json.dumps({k:q[k] for k in ('id','length_m','context_area_km2','selected_conditioning_max_m')}),flush=True)
 path=out/'contexts.npz'
 with path.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
 with np.load(path) as data:assert set(data.files)==set(arrays) and all(np.array_equal(data[k],v,equal_nan=True) for k,v in arrays.items())
 write('READBACK.json',dict(status='SOURCE_LATERAL_CONTEXT_FIELDS_PENDING_REVIEW',payload_sha256=sha(path),references=reports,
  source_bank_sha256=r['payload_sha256'],saved_course_sha256=pr['payload_sha256'],producer_sha256=sha(S.__file__),
  layouts=0,terrain_attempts=0,target_bank_coverage_qualified=False,new_source_extent_adopted=False,
  limitations=['Reviewed source identities/footprints are unchanged; these new lateral-context masks need their field review.',
   'Open mainstem input is separated from missing lateral land; this does not claim whole source watersheds.',
   'Routing-only conditioning is disclosed; no source elevation or target terrain was edited.',
   'Actual target valley sides/divides, confluences and external continuation still require qualification.']))
 runpy.run_path(str(root/'v3_new_world/modeling/scripts/_s12_patchers/make_earth_source_inspection_v46.py'))
 subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v46','--source-reach-context',str(out),
  '--imagery',str(ev/'source_eligibility_20261031'),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
 print('source lateral context review ready',flush=True)
