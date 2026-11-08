"""Repair only artificial near-epsilon reaches, not the source valley network.
REUSE CHECK: saved guarded actual drainage, F89 path union and AMG gradient
fit, six accepted course measurements and source ownership. Earlier dense
mean-height pins are rejected. This new proposal pins only numerical-flat
edges and retains original GIS gradients elsewhere, with full readback next.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_sparse_profile_20261102_r2';work=ev/'_w_hsp_20261102_r2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
from numba import njit
import l3_plains_stage_v89 as F
import cearoi_s12_sheet_geom_v3 as G
import cearoi_route_v3 as R
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,data):
 with (out/name).open('x') as f:json.dump(data,f,indent=2);f.flush();os.fsync(f.fileno())
def pack(name,data):
 with (out/name).open('xb') as f:np.savez_compressed(f,**data);f.flush();os.fsync(f.fileno())
 return sha(out/name)
@njit(cache=False)
def sparse_correction(order,recv,selected,flat,grade,step,z):
 delta=np.zeros(len(recv))
 for p in order[::-1]:
  q=recv[p]
  if q>=0 and selected[p]:
   delta[p]=delta[q]
   if flat[p]:delta[p]+=max(0.,grade[p]*step[p]-(z[p]-z[q]))
 return delta
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');sr=read(ev/'holistic_guarded_port_fit_20261102/READBACK.json');assert sha(ev/'holistic_guarded_port_fit_20261102/diagnostic_surface.npz')==sr['payload_sha256']
  with np.load(ev/'holistic_guarded_port_fit_20261102/diagnostic_surface.npz') as d:z=d['height_m']
  with np.load(ev/'holistic_alignment_20261102/alignment.npz') as d:desired=d['aligned_m']
  seed=Path(ar['source_directory']);ctx=read(seed/'CONTEXT.json')
  with np.load(seed/'seed.npz') as d:analysis=d['analysis']
  with np.load(seed/'source_context.npz') as d:owner=d['context_owner']
  with np.load(ev/'holistic_guarded_port_readback_20261102/routing.npz') as d:recv=d['raw_receivers'].ravel()
  h,w=z.shape;anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape);selected=F._earth_receiver_path_union(recv,np.flatnonzero(analysis.ravel()),anchor);order,ok=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool));assert ok
  metric=G.sheet_geom('lp',frame=ar['frame']).geom_grid(np.arange(h),np.arange(w));p=np.arange(z.size);q=np.maximum(recv,0);dy=q//w-p//w;dx=q%w-p%w;step=1000*np.hypot(dy*metric['gyy'].ravel()+dx*metric['gxy'].ravel(),dy*metric['gyx'].ravel()+dx*metric['gxx'].ravel());step[recv<0]=1.
  drop=z.ravel()-z.ravel()[q];flat=selected&(recv>=0)&(drop>0)&(drop/step<=2e-6)
  guides=read(ev/'holistic_profile_scale_check_20261102/READBACK.json');byref={row['id']:row['mean_grade_m_per_km']/1000 for row in guides['references']};byowner=np.zeros(int(owner.max())+1)
  for row in ctx['placements']:byowner[row['unit_id']]=byref[row['reference_id']]
  distance,index=ndimage.distance_transform_edt(owner==0,return_indices=True);owner=owner[tuple(index)];del index;grade=byowner[owner.ravel()];assert (grade[flat]>0).all()
  delta=sparse_correction(order,recv,selected,flat,grade,step,z.ravel());held=flat.copy();held[recv[flat]]=True;held[anchor]=True;held=held.reshape(z.shape)
  target=desired.copy();target[held]=(z.ravel()+delta).reshape(z.shape)[held];core_shares=[]
  with np.load(seed/'comparison_samples.npz') as d:
   for row in ctx['placements'][:6]:
    key=row['reference_id'];y0,y1,x0,x1=row['bbox_yxyx'];core=d[key+'_core'];core_shares.append(dict(id=key,held_cells=int(held[y0:y1,x0:x1][core].sum()),core_cells=int(core.sum())))
  inputs=pack('profile.npz',dict(target_m=target,held=held,delta_m=delta.reshape(z.shape),artificial_flat=flat.reshape(z.shape)))
  report=dict(status='SPARSE_ARTIFICIAL_REACH_PROFILE_NOT_ACCEPTED',source_surface_sha256=sr['payload_sha256'],profile_sha256=inputs,guide_extension_max_pixels=float(distance.ravel()[flat].max()),held_cells=int(held.sum()),artificial_flat_edges=int(flat.sum()),core_shares=core_shares,profile_delta_m_range=[float(delta[selected].min()),float(delta[selected].max())],guide_by_reference_m_per_m=byref,frame=ar['frame'],source_directory=str(seed),alignment_directory=str(ev/'holistic_alignment_20261102'),layouts=0,terrain_attempts=0,limitations=['Measured course means guide only diagnosed numerical-flat initial reaches, not all valley heights or a universal minimum slope.','Dense regional-height profile is not reused; source gradients remain the objective.','Full actual surface, six-source morphology and natural bank profiles must pass independently.'])
  save('PROFILE.json',report);print(json.dumps(report),flush=True)
  result,fit=F.join_earth_gradients(target,np.ones(z.shape,bool),held,np.diff(desired,axis=1),np.diff(desired,axis=0),np.ones((h,w-1)),np.ones((h-1,w)),gradient_preconditioner='pyamg_5_3_0',gradient_observer=lambda e:print(str(e),flush=True))
  report.update(status='SPARSE_PROFILE_SURFACE_REQUIRES_READBACK',payload_sha256=pack('diagnostic_surface.npz',dict(height_m=result)),fit=fit);save('READBACK.json',report)
 except BaseException as exc:
  save('FAILURE.json',dict(error=repr(exc),terrain_attempts=0));import traceback;traceback.print_exc();raise
