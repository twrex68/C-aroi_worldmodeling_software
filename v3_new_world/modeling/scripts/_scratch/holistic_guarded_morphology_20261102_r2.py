"""Saved-field bank/profile diagnostics, all original analysis retained.
REUSE CHECK: metrics4 quarter-wavelength bands, accepted 18 source sections,
retained actual receivers and E4 area accumulation. No shaping or new source.
Correct prior all-unit diagnostic's Gaussian scales; six core metrics and
drainage checks already used the installed methods and remain valid.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_guarded_morphology_20261102_r2';work=ev/'_w_hgm_20261102_r2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
from numba import njit
import cearoi_erosion_v4 as E
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
@njit(cache=False)
def runs(order,recv,z,w):
 length=np.zeros(len(recv));following=np.full(len(recv),-1,np.int32)
 for p in order[::-1]:
  q=recv[p]
  if q>=0:
   step=25*np.hypot(q//w-p//w,q%w-p%w);grade=(z[p]-z[q])/step
   if 0<grade<=2e-6:length[p]=step+length[q];following[p]=q
 return length,following
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'holistic_guarded_port_fit_20261102';r=read(src/'READBACK.json');assert sha(src/'diagnostic_surface.npz')==r['payload_sha256']
  with np.load(src/'diagnostic_surface.npz') as d:z=d['height_m']
  with np.load(ev/'holistic_alignment_20261102/alignment.npz') as d:old=d['aligned_m']
  seed=ev/'holistic_seed_20261102';ctx=read(seed/'CONTEXT.json')
  with np.load(seed/'seed.npz') as d:analysis=d['analysis']
  with np.load(seed/'source_context.npz') as d:owner=d['context_owner']
  with np.load(ev/'holistic_guarded_port_readback_20261102/routing.npz') as d:recv=d['raw_receivers'].ravel();good=d['dinf_good'];up=d['dinf_upstream']
  h,w=z.shape;order,ok=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool));assert ok
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');metric=G.sheet_geom('lp',frame=ar['frame']).geom_grid(np.arange(h),np.arange(w));cell_area=abs(metric['gxx']*metric['gyy']-metric['gxy']*metric['gyx']).ravel()*1e6;acc=np.zeros(z.size);njit(cache=False)(E.accumulate_area.py_func)(order[::-1].copy(),recv,cell_area,acc)
  length,following=runs(order,recv,z.ravel(),w);p=int(np.flatnonzero(analysis.ravel())[np.argmax(length[analysis.ravel()])]);trace=[p]
  while following[trace[-1]]>=0:trace.append(int(following[trace[-1]]))
  ids=np.array(trace);flat=dict(longest_analysis_connected_near_epsilon_run_m=float(length[p]),start_yx=list(map(int,divmod(p,w))),path_cells=len(ids),threshold_m_per_km=.002,height_drop_m=float(z.ravel()[ids[0]]-z.ravel()[ids[-1]]))
  offsets=np.arange(-1000.,1000.1,25.);payload={'flat_path_yx':np.column_stack(np.divmod(ids,w))};rows=[];delta=z-old
  for ref in [p['reference_id'] for p in ctx['placements'][:6]]:
   units=[p['unit_id'] for p in ctx['placements'] if p['reference_id']==ref];mask=analysis&np.isin(owner,units);cut=np.where(mask,-delta,-np.inf);py,px=np.unravel_index(np.argmax(cut),z.shape);node=py*w+px;path=[node];distance=[0.]
   while distance[-1]<500 and recv[path[-1]]>=0:
    q=int(recv[path[-1]]);distance.append(distance[-1]+25*np.hypot(q//w-path[-1]//w,q%w-path[-1]%w));path.append(q)
   ty,tx=divmod(path[-1],w);vector=np.array([ty-py,tx-px],float);norm=np.linalg.norm(vector)
   if norm==0:raise ValueError('Section at terminal')
   normal=np.array([-vector[1],vector[0]])/norm;points=np.array([py,px])+offsets[:,None]/25*normal
   if np.any(points<0) or np.any(points[:,0]>=h-1) or np.any(points[:,1]>=w-1):raise ValueError('Incomplete target bank support')
   a=ndimage.map_coordinates(old,points.T,order=1,prefilter=False);b=ndimage.map_coordinates(z,points.T,order=1,prefilter=False)
   payload[ref+'_section_yx']=points;payload[ref+'_offset_m']=offsets;payload[ref+'_before_m']=a;payload[ref+'_after_m']=b
   rows.append(dict(id=ref,centre_yx=[int(py),int(px)],owner=int(owner[py,px]),maximum_analysis_cut_m=float(-delta[py,px]),drainage_area_proxy_km2=float(acc[node]/1e6),section_direction='normal to next 500m actual course; may include adjoining landforms'))
  local=[]
  for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
   radius=int(hi/.025+.5);mask=analysis&(owner>0)&(ndimage.minimum_filter(owner,size=2*radius+1,mode='constant',cval=0)==owner)&(ndimage.maximum_filter(owner,size=2*radius+1,mode='constant',cval=0)==owner)
   before=ndimage.gaussian_filter(old,lo/.025/4)-ndimage.gaussian_filter(old,hi/.025/4);after=ndimage.gaussian_filter(z,lo/.025/4)-ndimage.gaussian_filter(z,hi/.025/4)
   count=np.bincount(owner[mask]);s0=np.bincount(owner[mask],weights=before[mask]);s1=np.bincount(owner[mask],weights=after[mask]);ss0=np.bincount(owner[mask],weights=before[mask]**2);ss1=np.bincount(owner[mask],weights=after[mask]**2)
   for unit in np.flatnonzero(count>1):
    v0=max(0.,ss0[unit]/count[unit]-(s0[unit]/count[unit])**2);v1=max(0.,ss1[unit]/count[unit]-(s1[unit]/count[unit])**2)
    local.append(dict(unit_id=int(unit),band_km=[lo,hi],supported_analysis_cells=int(count[unit]),new_to_accepted_std_ratio=float(np.sqrt(v1/v0)) if v0>0 else None))
  with (out/'sections.npz').open('xb') as f:np.savez_compressed(f,**payload);f.flush();os.fsync(f.fileno())
  report=dict(status='BANK_AND_PROFILE_DIAGNOSTIC_NOT_ACCEPTANCE',surface_sha256=r['payload_sha256'],payload_sha256=sha(out/'sections.npz'),target_sections=rows,near_numeric_grade=flat,all_analysis_source_units=local,layouts=0,terrain_attempts=0,limitations=['Every supported source unit reported; small samples are not representative.','This corrects wavelength scaling of the prior all-unit diagnostic only; six direct GIS comparison metrics were already correct.','Maximum-cut sections expose worst interventions; they do not certify the complete regional boundary.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in report.items() if k!='all_analysis_source_units'}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
