"""Read-only physical dependency audit, not a terrain/erosion attempt.
Reuse E7 Dinf and E4 substep formula; accepted r7 field remains unchanged.
Distinguish outlet topology, diffusion support and downstream coupling. Do not
declare arbitrary collars complete or silently turn a frame into geography.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'holistic_process_context_20261103';work=ev/'_w_hpctx_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
from numba import njit
import cearoi_erosion_v7 as E
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
@njit(cache=False)
def upstream(order,r1,r2,w1,w2,mask):
 up=mask.copy()
 for p in order:
  a,b=r1[p],r2[p]
  if (a>=0 and w1[p]>0 and up[a]) or (b>=0 and w2[p]>0 and up[b]):up[p]=True
 return up
@njit(cache=False)
def downstream(order,r1,r2,w1,w2,edge):
 ext=edge.copy()
 for p in order[::-1]:
  if ext[p]:
   if r1[p]>=0 and w1[p]>0:ext[r1[p]]=True
   if r2[p]>=0 and w2[p]>0:ext[r2[p]]=True
 return ext
@njit(cache=False)
def first_external(order,r1,r2,w1,w2,d1,d2,external):
 dist=np.full(len(r1),np.inf);steps=np.full(len(r1),2147483647,np.int32)
 for p in order:
  if external[p]:dist[p]=0.;steps[p]=0;continue
  for a,weight,d in ((r1[p],w1[p],d1[p]),(r2[p],w2[p],d2[p])):
   if a>=0 and weight>0 and np.isfinite(dist[a]):
    dist[p]=min(dist[p],d+dist[a]);steps[p]=min(steps[p],1+steps[a])
 return dist,steps
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['fine_connected_profile_review']['status']=='AUTHOR_ACCEPTED_DETAIL'
  src=ev/'holistic_fine_grade_fit_20261103_r7/diagnostic_surface.npz';assert sha(src)==ledger['fine_connected_profile_review']['surface_sha256']
  with np.load(src) as d:z=d['height_m']
  with np.load(ev/'holistic_fine_catchment_audit_20261102/support.npz') as d:analysis=d['candidate_2']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');h,w=z.shape;metric=G.sheet_geom('lp',frame=ar['frame']).geom_grid(np.arange(h),np.arange(w));anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape)
  sy=np.hypot(metric['gyy'],metric['gyx'])*1000;sx=np.hypot(metric['gxy'],metric['gxx'])*1000
  nsub=E.derive_diff_substeps(.002,1.,20000.,min(float(sy.min()),float(sx.min()))/1000)
  # Four-neighbour diffusion has at most nsub stencil hops in one step.
  hops=ndimage.distance_transform_cdt(~analysis,metric='taxicab');halo=hops<=nsub
  edge=np.zeros(z.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True;edge.ravel()[anchor]=False
  args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')];seeds=np.zeros(z.size,bool);seeds[anchor]=True
  rec=njit(cache=False)(E.dinf_receivers.py_func)(z.ravel(),seeds,*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX);order=np.argsort(z.ravel()).astype(np.int32)
  ext=downstream(order,*rec[:4],edge.ravel());up=upstream(order,*rec[:4],halo.ravel());dist,steps=first_external(order,*rec,ext)
  nearest=int(np.argmin(np.where(ext,hops.ravel(),np.iinfo(np.int32).max)));ny,nx=divmod(nearest,w)
  # These are input/routing inspections only. No filled values become terrain.
  boundary=np.zeros(z.shape,bool);boundary[[0,-1]]=True;boundary[:,[0,-1]]=True
  myy,mxy,myx,mxx=[float(a.mean()) for a in args];fac=np.array([np.hypot(dy*myy+dx*mxy,dy*myx+dx*mxx)/np.hypot(myy,mxy) for dy,dx in zip(E.D8_DY,E.D8_DX)])
  conditioned=njit(cache=False)(E.fill_epsilon.py_func)(z,boundary,1e-4,fac,False).reshape(z.shape);delta=conditioned-z
  first=dist[analysis.ravel()];finite=np.isfinite(first)
  report=dict(status='PHYSICAL_DEPENDENCY_DIAGNOSIS_NOT_PROCESS_ADMISSION',surface_sha256=sha(src),analysis_cells=int(analysis.sum()),frame_cells=z.size,parameters=dict(K=5e-7,illiriac_K_mult=.75,D_m2_per_year=.002,dt_years=20000,Sc=1.,routing='dinf'),diffusion_substeps=nsub,exact_stencil_halo_cells=int(halo.sum()),halo_reaches_frame=bool((halo&edge).any()),analysis_external_dependency_cells=int(np.sum(ext&analysis.ravel())),halo_external_dependency_cells=int(np.sum(ext&halo.ravel())),halo_upstream_outer_contacts=int(np.sum(up&edge.ravel())),nearest_external_influence=dict(yx=[ny,nx],stencil_hops=int(hops[ny,nx]),within_one_step_diffusion_support=bool(halo[ny,nx])),analysis_downstream_external_dependency=dict(cells_reaching_external_contribution=int(finite.sum()),minimum_path_m=float(first[finite].min()) if finite.any() else None,minimum_path_edges=int(steps[analysis.ravel()][finite].min()) if finite.any() else None),routing_conditioning=dict(boundary='all frame edge cells; provisional diagnostic, not approved physical outlets',analysis_max_m=float(delta[analysis].max()),halo_max_m=float(delta[halo].max()),frame_max_m=float(delta.max())),layouts=0,terrain_attempts=0,limitations=['An upstream-complete present-day catchment alone does not prove complete diffusion/implicit-incision context.','The outer-edge set represents unknown possible inflow; no inflow amount or new receiving-water identity is invented.','Finite stencil reach is conservative exact support, not a physical smoothing length.','No erode call or physical terrain alteration performed.'])
  with (out/'support.npz').open('xb') as f:np.savez_compressed(f,analysis=analysis,diffusion_halo=halo,external_dependency=ext.reshape(z.shape),halo_upstream=up.reshape(z.shape));f.flush();os.fsync(f.fileno())
  report['payload_sha256']=sha(out/'support.npz')
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
