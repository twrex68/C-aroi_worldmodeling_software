"""Read-only diagnosis of actual target scalar and interfaces; no new fit.
REUSE CHECK: F59 fixed-neighbour competition diagnosis; S21 metric raw transfer;
F73 gradient residual groups. Classify held pilot edges separately from joins.
"""
import os,json,hashlib,contextlib
from pathlib import Path
import numpy as np
from scipy import ndimage
import l3_source_support_v21 as S
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'distinct_interface_diagnosis_20261101_r2';work=ev/'_w_distinct_interface_diagnosis_20261101_r2';out.mkdir();work.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  q=json.loads((ev/'fine_nested_source_20261101/QUALIFICATION.json').read_text());pr=json.loads((ev/'distinct_projection_20261101/READBACK.json').read_text());gr=json.loads((ev/'all_terminal_guard_20261101/READBACK.json').read_text())
  assert sha(ev/'distinct_projection_20261101/projection.npz')==pr['payload_sha256'];assert sha(ev/'all_terminal_guard_20261101/transfer_guard.npz')==gr['payload_sha256']
  with np.load(ev/'fine_nested_source_20261101/fine_source_support.npz') as d:base=d['baseline_m'];valid=d['valid'];floor=d['minimum_m']
  with np.load(ev/'distinct_projection_20261101/projection.npz') as d:z=d['proposal']
  with np.load(ev/'all_terminal_guard_20261101/transfer_guard.npz') as d:free=d['allowed'];term=d['terminals'];recv=d['receivers']
  with np.load(ev/'distinct_context_20261101/source_context.npz') as d:owner=d['context_owner'];gx=d['east_difference_m'];gy=d['south_difference_m']
  assert np.array_equal(z[~free],base[~free])
  h,w=z.shape;geom=G.sheet_geom('lp',frame=q['frame']);metric=geom.geom_grid(np.arange(h),np.arange(w));raw=S.raw_drainage_transfer(z,valid,metric)
  stats=lambda a:dict(count=int(a.size),rms=float(np.sqrt(np.mean(a*a))) if a.size else None,abs_percentiles=np.percentile(abs(a),[50,95,99,100]).tolist() if a.size else [])
  groups={}
  for name,a,b,f1,f2,target,actual,bed in [('east',owner[:,:-1],owner[:,1:],free[:,:-1],free[:,1:],gx,np.diff(z,axis=1),np.diff(base.astype(float),axis=1)),('south',owner[:-1],owner[1:],free[:-1],free[1:],gy,np.diff(z,axis=0),np.diff(base.astype(float),axis=0))]:
   for category,mask in [('within_source',f1&f2&(a==b)),('source_join',f1&f2&(a!=b)),('held_pilot_edge',f1^f2)]:
    groups[name+'_'+category]=dict(height_step_m=stats(actual[mask]),baseline_step_m=stats(bed[mask]),gradient_fit_error_m=stats((actual-target)[mask]))
  fixed=np.flatnonzero(valid.ravel()&~free.ravel()&(recv.ravel()>=0));fixed=fixed[free.ravel()[recv.ravel()[fixed]]]
  requirements=[];bf=base.ravel();zf=z.ravel();tf=term.ravel()
  for p in fixed:
   y,x=divmod(int(p),w);r=int(recv.ravel()[p]);ry,rx=divmod(r,w)
   def distance(dy,dx):return 1000*float(np.hypot(dy*metric['gyy'][y,x]+dx*metric['gyx'][y,x],dy*metric['gxy'][y,x]+dx*metric['gxx'][y,x]))
   length=distance(ry-y,rx-x);required=0.;competitor=-1
   for dy in (-1,0,1):
    for dx in (-1,0,1):
     yy,xx=y+dy,x+dx
     if not(dy or dx) or not(0<=yy<h and 0<=xx<w) or not valid[yy,xx]:continue
     n=yy*w+xx
     if tf[n]==tf[p] or bf[p]<=bf[n]:continue
     assert not free[yy,xx]
     demand=(bf[p]-bf[n])*length/distance(dy,dx)
     if demand>required:required=demand;competitor=n
   if competitor>=0:requirements.append(dict(p=int(p),receiver=r,competitor=int(competitor),required_drop_m=float(required),actual_drop_m=float(zf[p]-zf[r])))
  lab,nlab=ndimage.label(free,np.ones((3,3),bool));components=[]
  for label in range(1,nlab+1):
   mask=lab==label;terminals=np.unique(term[mask]);components.append(dict(label=label,cells=int(mask.sum()),terminals=terminals.tolist()));assert len(terminals)==1
  report=dict(status='INTERFACE_DIAGNOSIS_BEFORE_DRAINAGE_FIT',projection_sha256=pr['payload_sha256'],fixed_values_exact=True,below_floor_cells=int(np.sum(free&(z<floor))),components=components,raw_terminal_changes=int(np.sum(valid&(raw['terminals']!=term))),raw_editable_terminal_changes=int(np.sum(free&(raw['terminals']!=term))),raw_internal_terminal_cells=int(np.sum(free&~raw['edge'].ravel()[raw['terminals']])),groups=groups,fixed_incoming_cells=len(fixed),cross_terminal_competition=requirements,terrain_attempts=0,layouts=0,limitations=['Unconstrained scalar; drainage changes are prefit findings, not accepted hydrology.','Gradient statistics do not certify natural-looking joins.','Held coarse exterior is not newly generated terrain.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
