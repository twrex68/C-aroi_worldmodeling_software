"""Read-only two-sided profile qualification using the installed QP adapter.
REUSE CHECK: F84 _downhill_gradient_fit (Clarabel/KKT), saved F83 profile,
route3 topology and previous scale audit. Identity mass objective is the
area-weighted least change to the original profile; no new routing engine,
physical slope calibration or full terrain field. Both cuts/raises allowed.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_balanced_profile_check_20261102';work=ev/'_w_rbp';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy.sparse import diags
from numba import njit
import l3_plains_stage_v84 as F
import cearoi_s12_sheet_geom_v3 as G
import cearoi_route_v3 as R
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def save(name,data):
 with (out/name).open('x') as f:json.dump(data,f,indent=2);f.flush();os.fsync(f.fileno())
@njit(cache=False)
def longest_run(order,parent,near,length):
 runs=np.zeros(len(parent))
 for i in range(len(order)-1,-1,-1):
  p=order[i];q=parent[p]
  if q>=0 and near[p]:runs[p]=runs[q]+length[p]
 return runs.max()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['holistic_alignment_review']['author_reply']=='Accept alignment detail; continue drainage preparation'
  src=ev/'holistic_connected_profile_20261102';report=read(src/'READBACK.json');assert sha(src/'profile_inputs.npz')==report['profile_sha256']
  with np.load(src/'profile_inputs.npz') as d:base=d['base_m'];desired=d['desired_m'];selected=d['held'];parent=d['parent'].astype(np.int64)
  h,w=base.shape;anchor=np.ravel_multi_index(report['anchor_yx'],base.shape)
  ids=np.flatnonzero(selected.ravel()&(parent>=0));edges=np.column_stack((ids,parent[ids]));free=selected.copy();free.ravel()[anchor]=False
  assert np.array_equal(ids,np.flatnonzero(free)) and np.all(selected.ravel()[edges])
  held=~free;valid=np.ones(base.shape,bool);lookup=np.full(base.size,-1,np.int64);lookup[ids]=np.arange(len(ids))
  g=G.sheet_geom('lp',frame=report['frame']);metric=g.geom_grid(np.arange(h),np.arange(w))
  p,q=edges.T;dy=q//w-p//w;dx=q%w-p%w
  length=np.zeros(base.size);length[p]=1000*np.hypot(dy*metric['gyy'].ravel()[p]+dx*metric['gyx'].ravel()[p],dy*metric['gxy'].ravel()[p]+dx*metric['gxx'].ravel()[p])
  area=abs(metric['gxx']*metric['gyy']-metric['gxy']*metric['gyx']).ravel()[ids];weights=area/np.mean(area)
  matrix=diags(weights,format='csr');rhs=weights*(desired.ravel()[ids]-base.ravel()[ids])
  original_drop=base.ravel()[p]-base.ravel()[q]
  drops=np.minimum(original_drop,length[p]*1e-6)*np.nextafter(1.,0.)
  last={}
  def observer(event):
   if event['phase']=='returned':last.update(event)
   print(event['phase'],event.get('info',''),flush=True)
  correction,fit=F._downhill_gradient_fit(matrix,rhs,np.zeros(len(ids)),base,valid,held,lookup,edges,drops,base,1e-7,2000,4000,
   quadratic_solver='clarabel',solver_time_limit_s=90.,observer=observer)
  values=base.ravel()[ids]+correction;flat=base.ravel().copy();flat[ids]=values;grade=(flat[p]-flat[q])/length[p]*1000
  assert np.all(flat[p]-flat[q]>=drops-1e-7) and flat[anchor]==base.ravel()[anchor]
  near=np.zeros(base.size,bool);near[p]=np.isclose(grade,.001,rtol=1e-4,atol=1e-8)
  restricted=np.where(selected.ravel(),parent,-1);order,ok=njit(cache=False)(R.kahn_order.py_func)(restricted,selected.ravel());assert ok
  change=values-desired.ravel()[ids];old_change=base.ravel()[ids]-desired.ravel()[ids]
  with (out/'profile.npz').open('xb') as f:np.savez_compressed(f,indices=ids,height_m=values);f.flush();os.fsync(f.fileno())
  result=dict(status='TWO_SIDED_PROFILE_DIAGNOSTIC_NOT_TERRAIN',source_sha256=report['profile_sha256'],payload_sha256=sha(out/'profile.npz'),fit=fit,
   numerical_grade_share=float(near.sum()/len(ids)),longest_numeric_grade_run_km=float(longest_run(order,restricted,near,length)/1000),
   grade_percentiles_m_per_km=np.percentile(grade,[0,50,90,99,100]).tolist(),maximum_cut_m=float(max(0.,-change.min())),maximum_raise_m=float(max(0.,change.max())),
   changed_nodes_raised=int(np.sum(change>1e-7)),changed_nodes_cut=int(np.sum(change<-1e-7)),weighted_height_error_before=float(np.dot(weights,old_change**2)),weighted_height_error_after=float(np.dot(weights,change**2)),
   receiver_exact=True,layouts=0,terrain_attempts=0,limitations=['Height least-squares and numerical descent are not source-profile fidelity.','No resulting profile is applied to terrain; real longitudinal/lateral morphology remains a gate.'])
  save('READBACK.json',result);print(json.dumps(result),flush=True)
 except BaseException as exc:
  if 'last' in locals() and 'correction' in last:
   with (out/'failed_iterate.npz').open('xb') as f:np.savez_compressed(f,correction=last['correction'],multipliers=last['multipliers']);f.flush();os.fsync(f.fileno())
  save('FAILURE.json',dict(error=repr(exc),terrain_attempts=0));import traceback;traceback.print_exc();raise
