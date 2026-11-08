"""One source-guided broad receiving-placement qualification, no erosion.
REUSE CHECK: F81/F89 affine placement preserves local second differences;
integrity9 hybrid is a diagnostic only, with same inherited limits. The
accepted GIS course bank supplies a conservative placement proposal, not a
universal river slope or a parameter sweep. Dense profile pins remain rejected.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_receiving_relief_20261102';work=ev/'_w_hrr_20261102';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import l3_plains_stage_v89 as F
import l3_drainage_integrity_v9 as I
import l3_source_support_v23 as S
import cearoi_s12_sheet_geom_v3 as G
import cearoi_route_v3 as R
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pack(name,data):
 with (out/name).open('xb') as f:np.savez_compressed(f,**data);f.flush();os.fsync(f.fileno())
 return sha(out/name)
@njit(cache=False)
def near_runs(order,recv,z,step):
 values=np.zeros(len(recv))
 for p in order[::-1]:
  q=recv[p]
  if q>=0 and 0<(z[p]-z[q])/step[p]<=2e-6:values[p]=step[p]+values[q]
 return values
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');assert sha(ev/'holistic_alignment_20261102/alignment.npz')==ar['payload_sha256']
  with np.load(ev/'holistic_alignment_20261102/alignment.npz') as d:z=d['aligned_m']
  seed=Path(ar['source_directory'])
  with np.load(seed/'seed.npz') as d:analysis=d['analysis']
  with np.load(seed/'support.npz') as d:floor=d['minimum_m'];valid=d['valid']
  h,w=z.shape;g=G.sheet_geom('lp',frame=ar['frame']);metric=g.geom_grid(np.arange(h),np.arange(w));anchor=tuple(ar['anchor_yx']);rootid=np.ravel_multi_index(anchor,z.shape)
  with np.load(ev/'holistic_guarded_morphology_20261102_r2/sections.npz') as d:path=d['flat_path_yx']
  dy,dx=np.diff(path,axis=0).T;p=path[:-1,0]*w+path[:-1,1];length=float(np.sum(1000*np.hypot(dy*metric['gyy'].ravel()[p]+dx*metric['gxy'].ravel()[p],dy*metric['gyx'].ravel()[p]+dx*metric['gxx'].ravel()[p])))
  profiles=read(ev/'holistic_profile_scale_check_20261102/READBACK.json');guide=min(profiles['references'],key=lambda q:q['mean_grade_m_per_km']);clearance=length/1000*guide['mean_grade_m_per_km']
  placed,placement=F.prepare_earth_receiving_alignment(z,analysis,np.zeros(z.shape,bool),anchor,float(z[anchor]),float(abs(metric['gxx'].mean())*1000),float(abs(metric['gyy'].mean())*1000),ar['reference_ids'],clearance_m=clearance)
  delta=placed-z;curvature=max(float(np.max(abs(np.diff(delta,n=2,axis=k)))) for k in (0,1));assert curvature<1e-10 and placed[anchor]==z[anchor]
  placement_sha=pack('regional_placement.npz',dict(height_m=placed))
  outlet=np.zeros(z.shape,np.uint8);outlet[anchor]=1;result=placed.copy()
  counts=I.hybrid_flood(result.ravel(),placed.ravel(),outlet.ravel(),outlet.ravel(),floor.ravel(),h,w,g.kernel_params(0,0),I.EPS_PER_KM/1000.,I.MAX_CUT_M,I.MAX_FILL_M,I.MAX_BREACH_KM*1000.,np.empty(I.PATH_MAX,np.int32),np.empty(I.PATH_MAX,float))
  raw=S.raw_drainage_transfer(result,valid,metric);recv=raw['receivers'].ravel();order,ok=njit(cache=False)(R.kahn_order.py_func)(recv,valid.ravel());assert ok
  p=np.arange(z.size);q=np.maximum(recv,0);dy=q//w-p//w;dx=q%w-p%w;step=1000*np.hypot(dy*metric['gyy'].ravel()+dx*metric['gxy'].ravel(),dy*metric['gyx'].ravel()+dx*metric['gxx'].ravel());step[recv<0]=1.
  near=near_runs(order,recv,result.ravel(),step);terms=raw['terminals'][analysis];sinks,counts1=np.unique(terms,return_counts=True)
  payload=pack('diagnostic_surface.npz',dict(height_m=result));pack('routing.npz',dict(raw_receivers=raw['receivers'],raw_terminals=raw['terminals']))
  report=dict(status='SOURCE_GUIDED_REGIONAL_CLEARANCE_DIAGNOSTIC',payload_sha256=payload,placement_sha256=placement_sha,frame=ar['frame'],source_directory=ar['source_directory'],alignment_directory=str(ev/'holistic_alignment_20261102'),placement=placement,
   guide_reference=guide,guide_role='Conservative pilot placement scale from lowest measured course mean, not a universal grade or final profile prescription.',measured_flat_reach_m=length,derived_clearance_m=clearance,correction_second_difference_max_m=curvature,
   hybrid_counts=list(map(int,counts)),analysis_cells=int(analysis.sum()),analysis_at_anchor=int(np.sum(terms==rootid)),remaining_sinks=[dict(yx=list(map(int,divmod(int(p),w))),count=int(c)) for p,c in zip(sinks,counts1) if p!=rootid],longest_analysis_connected_near_epsilon_m=float(near[analysis.ravel()].max()),layouts=0,terrain_attempts=0,
   limitations=['Affine placement is not actual hydrology or bank-shape acceptance.','No dense local source elevations pinned to mean profiles.','Same diagnostic hybrid widths/context remain subject to actual surface and morphology checks.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
