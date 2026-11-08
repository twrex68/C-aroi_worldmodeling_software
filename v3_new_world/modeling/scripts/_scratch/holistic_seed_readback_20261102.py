"""Independent saved seed/boundary readback and existing-inspector rendering.
REUSE CHECK: E7 actual-bed D-inf, E4 conditioning/local minima, inspector31;
no independent router or modified heights. Report limits, not a drainage pass.
"""
import os,json,hashlib,contextlib,sys,subprocess
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_seed_readback_20261102';work=ev/'_w_holistic_seed_readback_20261102'
out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'numba_cache')
import numpy as np
from numba import njit
import cearoi_erosion_v7 as E
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
@njit(cache=False)
def ancestors(order,r1,r2,w1,w2,analysis):
 result=analysis.copy()
 for p in order:
  a,b=r1[p],r2[p]
  if (a>=0 and w1[p]>0 and result[a]) or (b>=0 and w2[p]>0 and result[b]):result[p]=True
 return result
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'holistic_seed_20261102';r=read(src/'READBACK.json')
  assert sha(src/'seed.npz')==r['seed_sha256'] and sha(src/'support.npz')==r['support_sha256']
  with np.load(src/'seed.npz') as d:z=d['seed_m'];mutable=d['mutable'];analysis=d['analysis']
  with np.load(src/'support.npz') as d:base=d['baseline_m'];floor=d['minimum_m'];valid=d['valid']
  assert z.shape==base.shape and np.isfinite(z).all() and np.array_equal(z[~mutable],base[~mutable])
  assert not np.any(analysis&~mutable) and valid.all()
  h,w=z.shape;g=G.sheet_geom('lp',frame=r['frame']);metric=g.geom_grid(np.arange(h),np.arange(w))
  yy,xx=g.nt.step_km(g.latlon(np.arange(h),np.zeros(h))[0]);assert max(float(np.max(yy)),float(np.max(xx)))<=.025*(1+1e-9)
  args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
  rec=njit(cache=False)(E.dinf_receivers.py_func)(z.ravel(),np.zeros(z.size,bool),*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX)
  r1,r2,w1,w2=rec[:4]
  up=ancestors(np.argsort(z.ravel()).astype(np.int32),r1,r2,w1,w2,analysis.ravel())
  physical_edge=np.zeros(z.shape,bool);physical_edge[[0,-1],:]=True;physical_edge[:,[0,-1]]=True
  pit=(r1<0)&(r2<0)&mutable.ravel()
  # Independent estimate of what the installed process conditions for routing.
  # This is not applied to the actual bed and is not a drainage repair.
  myy,mxy,myx,mxx=[float(v.mean()) for v in args];length=np.hypot(myy,mxy)
  factors=np.array([np.hypot(dy*myy+dx*myx,dy*mxy+dx*mxx)/max(length,1e-12) for dy,dx in zip(E.D8_DY,E.D8_DX)])
  filled=E.fill_epsilon(z,~mutable,1e-4,factors,False).reshape(z.shape)
  delta=filled-z
  seams={}
  with np.load(src/'source_context.npz') as d:owner=d['context_owner']
  for name,diff,contact,mask in [
    ('east',np.diff(z,axis=1),owner[:,:-1]!=owner[:,1:],analysis[:,:-1]&analysis[:,1:]),
    ('south',np.diff(z,axis=0),owner[:-1]!=owner[1:],analysis[:-1]&analysis[1:])]:
   row={}
   for key,sel in [('source_contact',contact&mask),('within_source',~contact&mask)]:
    row[key]=dict(edges=int(sel.sum()),absolute_drop_m_percentiles=np.percentile(abs(diff[sel]),[50,95,99,100]).tolist())
   seams[name]=row
  report=dict(status='INDEPENDENT_SEED_READBACK_NOT_PROCESS_ADMISSION',seed_sha256=r['seed_sha256'],
    exact_numerical_boundary=True,finite=True,frame_cells=z.size,below_floor_cells=int(np.sum(z<floor)),
    actual_bed=dict(analysis_pits=int(np.sum(pit&analysis.ravel())),context_pits=int(pit.sum()),
      raw_dinf_analysis_ancestor_cells=int(up.sum()),analysis_ancestors_on_outer_edge=int(np.sum(up&physical_edge.ravel())),
      analysis_ancestors_in_numerical_ring=int(np.sum(up&~mutable.ravel()))),
    conditioning=dict(analysis_affected_cells=int(np.sum(analysis&(delta>1e-6))),analysis_raise_m_percentiles=np.percentile(delta[analysis],[50,90,99,100]).tolist(),
      context_max_raise_m=float(delta.max()),applied_to_bed=False),source_contacts=seams,
    comparisons=r['comparisons'],terrain_attempts=0,layouts=0,
    limitations=['Raw versus conditioned routing are distinct; a conditioned path cannot certify bed drainage.',
      'Any analysis ancestry on the frame edge needs receiving/inflow context resolution before carving.',
      'No first-step execution, final drainage, source novelty or terrain acceptance.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v31.py'],check=True,stdout=log,stderr=log)
  subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v31','--holistic-seed',str(src),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
