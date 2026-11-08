"""Read-only profile/bank qualification of author-approved fine catchment.
Reuse saved actual graph, metric, accepted GIS courses/sections and F91 path
union. Numerical-flat screens locate interventions, not realism thresholds.
No altered terrain, new source guidance, or physical erosion is produced.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']); ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_fine_profile_final_20261103_r6';work=ev/'_w_hfpf_20261103_r6';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
from numba import njit
import l3_plains_stage_v91 as F
import cearoi_route_v3 as R
import cearoi_erosion_v4 as E
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
@njit(cache=False)
def lengths(order,recv,step,flat):
 a=np.zeros(len(recv))
 for p in order[::-1]:
  if flat[p]:a[p]=step[p]+a[recv[p]]
 return a
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['fine_catchment_scope_review']['status']=='AUTHOR_APPROVED'
  src=ev/'holistic_fine_grade_fit_20261103_r6';assert sha(src/'diagnostic_surface.npz')==read(src/'READBACK.json')['payload_sha256']
  support=ev/'holistic_fine_catchment_audit_20261102/support.npz';assert sha(support)==ledger['fine_catchment_scope_review']['support_sha256']
  with np.load(src/'diagnostic_surface.npz') as d:z=d['height_m']
  with np.load(support) as d:analysis=d['candidate_2'];external=d['external_dependency']
  with np.load(ev/'holistic_fine_grade_readback_20261103_r6/routing.npz') as d:recv=d['raw_receivers'].ravel();good=d['dinf_good']
  with np.load(ev/'holistic_sparse_profile_20261102_r2/diagnostic_surface.npz') as d:desired=d['height_m']
  with np.load(ev/'holistic_alignment_20261102/alignment.npz') as d:aligned=d['aligned_m']
  assert read(ev/'holistic_fine_grade_readback_20261103_r6/READBACK.json')['actual_draining_analysis_pass'] and good[analysis].all()
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');seed=Path(ar['source_directory']);ctx=read(seed/'CONTEXT.json')
  with np.load(seed/'source_context.npz') as d:owner=d['context_owner']
  h,w=z.shape;metric=G.sheet_geom('lp',frame=ar['frame']).geom_grid(np.arange(h),np.arange(w));anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape)
  selected=F._earth_receiver_path_union(recv,np.flatnonzero(analysis.ravel()),anchor)
  order,ok=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool));assert ok
  ids=np.arange(z.size);q=np.maximum(recv,0);dy=q//w-ids//w;dx=q%w-ids%w
  step=1000*np.hypot(dy*metric['gyy'].ravel()+dx*metric['gxy'].ravel(),dy*metric['gyx'].ravel()+dx*metric['gxx'].ravel());step[recv<0]=1.
  drop=z.ravel()-z.ravel()[q];flat=selected&(recv>=0)&(drop>0)&(drop/step<=2e-6)
  length=lengths(order,recv,step,flat);acc=np.zeros(z.size);njit(cache=False)(E.accumulate_area.py_func)(order[::-1].copy(),recv,metric['area_km2'].ravel(),acc)
  arrays={};reaches=[];remaining=flat.copy();analysis_length_max=float(length[analysis.ravel()].max())
  for k in range(12):
   p=int(np.argmax(np.where(remaining,length,-1)))
   if not remaining[p]:break
   trace=[p]
   while flat[trace[-1]]:trace.append(int(recv[trace[-1]]))
   ii=np.array(trace);remaining[ii]=False;distance=np.r_[0.,np.cumsum(step[ii[:-1]])]
   arrays['reach_%02d'%k]=np.column_stack((ii//w,ii%w,distance,z.ravel()[ii],desired.ravel()[ii],aligned.ravel()[ii]))
   reaches.append(dict(key='reach_%02d'%k,start_yx=list(map(int,divmod(p,w))),end_yx=list(map(int,divmod(int(ii[-1]),w))),length_m=float(distance[-1]),drop_m=float(z.ravel()[ii[0]]-z.ravel()[ii[-1]]),in_analysis_cells=int(analysis.ravel()[ii].sum()),cells=len(ii),start_area_km2=float(acc[p]),end_area_km2=float(acc[ii[-1]])))
  sections=[];reference_rows=[];offset=np.arange(-1000.,1000.1,25.);delta=z-desired
  with np.load(ev/'valley_section_review_20261102_r2/sections.npz') as bank:
   for ref in ar['reference_ids']:
    srcbank=bank[ref+'_height_m'];srcdiff=np.diff(srcbank,axis=1)/25.;reference_rows.append(dict(id=ref,section_max_abs_grade=float(abs(srcdiff).max()),section_abs_grade_p95=float(np.percentile(abs(srcdiff),95))))
    units=[row['unit_id'] for row in ctx['placements'] if row['reference_id']==ref]
    mask=analysis&np.isin(owner,units);p=int(np.argmax(np.where(mask.ravel(),abs(delta).ravel(),-1)));path=[p];distance=0.
    while distance<500 and recv[path[-1]]>=0:
     distance+=step[path[-1]];path.append(int(recv[path[-1]]))
    py,px=divmod(p,w);ey,ex=divmod(path[-1],w)
    mat=1000*np.array([[metric['gyy'][py,px],metric['gxy'][py,px]],[metric['gyx'][py,px],metric['gxx'][py,px]]]);t=mat@np.array([ey-py,ex-px]);normal=np.array([-t[1],t[0]])/np.linalg.norm(t)
    coords=np.array([py,px])+offset[:,None]*(np.linalg.solve(mat,normal))[None,:]
    assert np.all(coords>=0) and np.all(coords[:,0]<h-1) and np.all(coords[:,1]<w-1)
    a=ndimage.map_coordinates(desired,coords.T,order=1,prefilter=False);b=ndimage.map_coordinates(z,coords.T,order=1,prefilter=False)
    arrays[ref+'_section']=np.column_stack((offset,a,b));grad=np.diff(b)/25.
    sections.append(dict(id=ref,yx=[py,px],max_local_change_m=float(abs(delta[py,px])),signed_change_m=float(delta[py,px]),area_km2=float(acc[p]),max_abs_grade=float(abs(grad).max()),abs_grade_p95=float(np.percentile(abs(grad),95)),source_max_abs_grade=reference_rows[-1]['section_max_abs_grade']))
  with (out/'profiles.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
  report=dict(maximum_analysis_connected_near_flat_m=analysis_length_max,status='READ_ONLY_FINE_PROFILE_BANK_DIAGNOSIS',surface_sha256=sha(src/'diagnostic_surface.npz'),payload_sha256=sha(out/'profiles.npz'),analysis_cells=int(analysis.sum()),area_km2=float(metric['area_km2'][analysis].sum()),selected_path_cells=int(selected.sum()),flat_cells_in_analysis=int(np.sum(flat&analysis.ravel())),flat_cells_receiving_only=int(np.sum(flat&~analysis.ravel())),reaches=reaches,target_sections=sections,source_section_screens=reference_rows,layouts=0,terrain_attempts=0,limitations=['Max-change cross-sections diagnose interventions; six sources and three sections each are not a universal slope envelope.','Near-numerical-grade length identifies algorithmic flat reaches; natural floodplains can also be low gradient.','All source and target heights retained unchanged; no new source extraction or shaping.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
