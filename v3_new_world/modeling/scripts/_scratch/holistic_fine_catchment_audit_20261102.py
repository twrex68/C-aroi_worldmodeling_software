"""Read-only complete fine-catchment scope audit; no mask is adopted.
REUSE CHECK: holistic_scope_preflight's complete-basin selection, E7 actual
Dinf and E4 accumulation, S23 retained D8, G3 metric. All original analysis
is still reported. A new test catchment requires author scope approval.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_fine_catchment_audit_20261102';work=ev/'_w_hfca_20261102';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import cearoi_erosion_v7 as E
import cearoi_erosion_v4 as E4
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
@njit(cache=False)
def propagate(order,r1,r2,w1,w2,edge,good,recv,bits):
 ext=edge.copy()
 for p in order:
  if ext[p]:
   if r1[p]>=0 and w1[p]>0:ext[r1[p]]=True
   if r2[p]>=0 and w2[p]>0:ext[r2[p]]=True
 closed=~ext&good
 for p in order:
  q=recv[p]
  if q>=0:closed[q]=closed[q] and closed[p];bits[q]|=bits[p]
 return ext,closed,bits
@njit(cache=False)
def upstream(order,recv,cut):
 a=np.zeros(len(recv),np.bool_);a[cut]=True
 for p in order[::-1]:
  if recv[p]>=0 and a[recv[p]]:a[p]=True
 return a
@njit(cache=False)
def longest(order,recv,z,step,mask):
 value=np.zeros(len(recv))
 for p in order[::-1]:
  q=recv[p]
  if q>=0 and 0<(z[p]-z[q])/step[p]<=2e-6:value[p]=step[p]+value[q]
 return value
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'holistic_sparse_capture_20261102_r2';sr=read(src/'READBACK.json');assert sha(src/'diagnostic_surface.npz')==sr['payload_sha256']
  with np.load(src/'diagnostic_surface.npz') as d:z=d['height_m']
  with np.load(ev/'holistic_sparse_capture_readback_20261102/routing.npz') as d:recv=d['raw_receivers'].ravel();good=d['dinf_good'].ravel();old_up=d['dinf_upstream']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');seed=Path(ar['source_directory']);ctx=read(seed/'CONTEXT.json')
  with np.load(seed/'seed.npz') as d:analysis=d['analysis']
  with np.load(seed/'source_context.npz') as d:owner=d['context_owner']
  h,w=z.shape;geom=G.sheet_geom('lp',frame=ar['frame']);metric=geom.geom_grid(np.arange(h),np.arange(w));area=metric['area_km2'].ravel();anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape)
  order,ok=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool));assert ok;acc=np.zeros(z.size);njit(cache=False)(E4.accumulate_area.py_func)(order[::-1].copy(),recv,area,acc)
  seeds=np.zeros(z.size,bool);seeds[anchor]=True;args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
  rec=njit(cache=False)(E.dinf_receivers.py_func)(z.ravel(),seeds,*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX)
  edge=np.zeros(z.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True;edge.ravel()[anchor]=False;refs=ar['reference_ids'];lookup=np.zeros(int(owner.max())+1,np.uint8)
  for row in ctx['placements']:lookup[row['unit_id']]=1<<refs.index(row['reference_id'])
  ext,closed,bits=propagate(np.argsort(z.ravel())[::-1].astype(np.int32),*rec[:4],edge.ravel(),good,recv,lookup[owner.ravel()])
  eligible=np.flatnonzero(closed&(bits==63)&(recv>=0));options=[];arrays={'old_analysis':analysis,'external_dependency':ext.reshape(z.shape),'old_upstream':old_up};target=float(area[analysis.ravel()].sum())
  for target_area in (target,200.,100.):
   if not len(eligible):break
   cut=int(eligible[np.argmin(abs(acc[eligible]-target_area))])
   if any(row['cut_id']==cut for row in options):continue
   a=upstream(order,recv,cut);assert not ext[a].any() and good[a].all();count=int(a.sum());py,px=divmod(cut,w);ys,xs=np.divmod(np.flatnonzero(a),w)
   record=dict(cut_id=cut,cut_yx=[py,px],fine_cells=count,area_km2=float(area[a].sum()),bbox_yxyx=[int(ys.min()),int(ys.max()+1),int(xs.min()),int(xs.max()+1)],all_six_reference_families=True,old_analysis_overlap_cells=int(np.sum(a&analysis.ravel())),outside_old_analysis_cells=int(np.sum(a&~analysis.ravel())),external_dinf_dependency_cells=0,all_positive_branches_at_retained_anchor=True)
   options.append(record);arrays['candidate_'+str(len(options))]=a.reshape(z.shape)
  p=np.arange(z.size);q=np.maximum(recv,0);dy=q//w-p//w;dx=q%w-p%w;step=1000*np.hypot(dy*metric['gyy'].ravel()+dx*metric['gxy'].ravel(),dy*metric['gyx'].ravel()+dx*metric['gxx'].ravel());step[recv<0]=1.
  runs=longest(order,recv,z.ravel(),step,analysis.ravel());peak=int(np.flatnonzero(analysis.ravel())[np.argmax(runs[analysis.ravel()])]);trace=[peak]
  while recv[trace[-1]]>=0 and runs[trace[-1]]>0:trace.append(int(recv[trace[-1]]))
  arrays['flat_path_yx']=np.column_stack(np.divmod(np.array(trace),w))
  for row in options:row['longest_connected_near_epsilon_m']=float(runs[arrays['candidate_'+str(options.index(row)+1)].ravel()].max())
  with (out/'support.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
  report=dict(status='FINE_CATCHMENT_OPTIONS_NOT_ADOPTED',surface_sha256=sr['payload_sha256'],payload_sha256=sha(out/'support.npz'),old_analysis_cells=int(analysis.sum()),old_area_km2=target,old_analysis_external_dependency_cells=int(np.sum(ext&analysis.ravel())),upstream_outer_contacts=int(np.sum(edge&old_up)),eligible_six_reference_cuts=len(eligible),options=options,original_longest_connected_near_epsilon_m=float(runs[analysis.ravel()].max()),original_flat_start_yx=list(map(int,divmod(peak,w))),layouts=0,terrain_attempts=0,
   limitations=['No new analysis mask or terrain is approved. Original failures remain reported.','Six ownership labels do not establish sufficient independent source support in each candidate; measure before proposing a new test.','Boundary closure and profile/morphology are separate gates; a smaller mask may not hide a defective receiving channel.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
