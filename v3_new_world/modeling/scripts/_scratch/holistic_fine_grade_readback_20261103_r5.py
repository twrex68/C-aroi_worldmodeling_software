"""Independent actual-bed/source-detail checks; no conditioning applied.
REUSE CHECK: alignment readback, source23 raw graph, E7 Dinf, metrics4 bands.
No rendering until the saved full bed has been measured; no erosion attempt.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
src=ev/'holistic_fine_grade_recover_20261103';out=ev/'holistic_fine_grade_readback_20261103_r5';work=ev/'_w_hfgr_20261103_r5';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
from numba import njit
import cearoi_s12_sheet_geom_v3 as G
import cearoi_erosion_v7 as E
import l3_source_support_v23 as S
import cearoi_f5_metrics_v4 as M
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
@njit(cache=False)
def coverage(order,r1,r2,w1,w2,analysis,anchor):
 good=np.zeros(len(r1),np.bool_);good[anchor]=True;up=analysis.copy()
 for p in order:
  a,b=r1[p],r2[p];aa=a>=0 and w1[p]>0;bb=b>=0 and w2[p]>0
  if p!=anchor:good[p]=(aa or bb) and (not aa or good[a]) and (not bb or good[b])
  if (aa and up[a]) or (bb and up[b]):up[p]=True
 return good,up
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  r=read(src/'READBACK.json');ar0=read(ev/'holistic_alignment_20261102/READBACK.json');r.update(frame=ar0['frame'],source_directory=ar0['source_directory'],alignment_directory=str(ev/'holistic_alignment_20261102'));assert sha(src/'diagnostic_surface.npz')==r['payload_sha256']
  seed=Path(r['source_directory']);sr=read(seed/'READBACK.json');ctx=read(seed/'CONTEXT.json')
  with np.load(src/'diagnostic_surface.npz') as d:z=d['height_m']
  with np.load(ev/'holistic_fine_catchment_audit_20261102/support.npz') as d:analysis=d['candidate_2']
  with np.load(seed/'support.npz') as d:floor=d['minimum_m'];valid=d['valid']
  ar=read(Path(r['alignment_directory'])/'READBACK.json');assert sha(Path(r['alignment_directory'])/'alignment.npz')==ar['payload_sha256']
  with np.load(Path(r['alignment_directory'])/'alignment.npz') as d:old=d['aligned_m']
  anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape);assert z.ravel()[anchor]==old.ravel()[anchor]
  comparisons=[]
  with np.load(seed/'comparison_samples.npz') as d:
   for p0 in ctx['placements'][:6]:
    key=p0['reference_id'];y0,y1,x0,x1=p0['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];own=d[key+'_owner'];core=d[key+'_core'];bands=[]
    for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
     radius=int(hi/.025+.5);mask=core&(ndimage.minimum_filter(own.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
     if not mask.any():bands.append(dict(band_km=[lo,hi],status='UNSUPPORTED'));continue
     name=f'{lo}-{hi}km';ref=M.band_rms(d[key+'_source'],.025,[(lo,hi)],mask)[name];before=M.band_rms(old[sl],.025,[(lo,hi)],mask)[name];after=M.band_rms(z[sl],.025,[(lo,hi)],mask)[name]
     bands.append(dict(band_km=[lo,hi],source_std_m=ref,terrain_std_ratio=after/ref,before_std_ratio=before/ref,new_to_accepted_ratio=after/before,supported_cells=int(mask.sum())))
    comparisons.append(dict(id=key,bands=bands))
  h,w=z.shape;g=G.sheet_geom('lp',frame=r['frame']);metric=g.geom_grid(np.arange(h),np.arange(w))
  raw=S.raw_drainage_transfer(z,valid,metric);terms=raw['terminals'][analysis];edge=raw['edge'];at_edge=edge.ravel()[terms]
  args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')];seeds=np.zeros(z.size,bool);seeds[anchor]=True
  rec=njit(cache=False)(E.dinf_receivers.py_func)(z.ravel(),seeds,*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX);r1,r2,w1,w2=rec[:4]
  good,up=coverage(np.argsort(z.ravel()).astype(np.int32),r1,r2,w1,w2,analysis.ravel(),anchor)
  pit=(r1<0)&(r2<0);pit[anchor]=False;delta=z-old
  report=dict(status='SPARSE_PROFILE_INDEPENDENT_READBACK',payload_sha256=r['payload_sha256'],finite=bool(np.isfinite(z).all()),below_floor_cells=int(np.sum(z<floor)),receiver_exact=True,
   comparisons=comparisons,analysis_cells=int(analysis.sum()),actual_bed=dict(raw_d8_analysis_at_anchor=int(np.sum(terms==anchor)),raw_d8_analysis_at_other_edges=int(np.sum(at_edge&(terms!=anchor))),raw_d8_analysis_at_interior_pits=int((~at_edge).sum()),dinf_analysis_all_branches_at_anchor=int(np.sum(good&analysis.ravel())),dinf_analysis_pits=int(np.sum(pit&analysis.ravel())),dinf_upstream_outer_edge_cells=int(np.sum(up&edge.ravel()&~seeds))),
   analysis_change_m_percentiles=np.percentile(delta[analysis],[0,1,50,99,100]).tolist(),context_change_m_range=[float(delta.min()),float(delta.max())],layouts=0,terrain_attempts=0,
   limitations=['A profile graph is not actual-bed drainage.','Band variation is not longitudinal/lateral morphology, novelty or author acceptance.','All numerical profile locks must be released in later physical evolution.'])
  report['actual_draining_analysis_pass']=bool(report['actual_bed']['raw_d8_analysis_at_anchor']==analysis.sum() and report['actual_bed']['dinf_analysis_all_branches_at_anchor']==analysis.sum() and report['actual_bed']['dinf_upstream_outer_edge_cells']==0)
  terminals,counts=np.unique(terms,return_counts=True);rows=[]
  for sink,count in zip(terminals,counts):
   if sink==anchor:continue
   y,x=divmod(int(sink),w);rows.append(dict(yx=[y,x],analysis_cells=int(count),height_m=float(z[y,x]),accepted_height_m=float(old[y,x]),supplied_floor_m=float(floor[y,x]),edge=bool(edge[y,x])))
  report['remaining_raw_analysis_sinks']=rows
  with (out/'routing.npz').open('xb') as f:np.savez_compressed(f,dinf_good=good.reshape(z.shape),dinf_upstream=up.reshape(z.shape),raw_receivers=raw['receivers'],raw_terminals=raw['terminals']);f.flush();os.fsync(f.fileno())
  with np.load(seed/'source_context.npz') as d:owner=d['context_owner']
  local=[]
  for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
   radius=int(hi/.025+.5);mask=analysis&(owner>0)&(ndimage.minimum_filter(owner,size=2*radius+1,mode='constant',cval=0)==owner)&(ndimage.maximum_filter(owner,size=2*radius+1,mode='constant',cval=0)==owner)
   before=ndimage.gaussian_filter(old,lo/.025/4)-ndimage.gaussian_filter(old,hi/.025/4);after=ndimage.gaussian_filter(z,lo/.025/4)-ndimage.gaussian_filter(z,hi/.025/4)
   count=np.bincount(owner[mask]);s0=np.bincount(owner[mask],weights=before[mask]);s1=np.bincount(owner[mask],weights=after[mask]);ss0=np.bincount(owner[mask],weights=before[mask]**2);ss1=np.bincount(owner[mask],weights=after[mask]**2)
   for unit in np.flatnonzero(count>1):
    v0=max(0.,ss0[unit]/count[unit]-(s0[unit]/count[unit])**2);v1=max(0.,ss1[unit]/count[unit]-(s1[unit]/count[unit])**2)
    local.append(dict(unit_id=int(unit),band_km=[lo,hi],supported_analysis_cells=int(count[unit]),new_to_accepted_std_ratio=float(np.sqrt(v1/v0)) if v0>0 else None))
  report['all_analysis_source_units']=local
  report['sampling_note']='Every ownership-supported sample is reported; tiny sample sets are not representative. Ratios compare to accepted placement, not a universal realism score.'
  import l3_plains_stage_v92 as F
  rr=raw['receivers'].ravel();p=np.arange(z.size);q=np.maximum(rr,0);dy=q//w-p//w;dx=q%w-p%w
  step=1000*np.hypot(dy*metric['gyy'].ravel()+dx*metric['gxy'].ravel(),dy*metric['gyx'].ravel()+dx*metric['gxx'].ravel());step[rr<0]=1.
  selected=F._earth_receiver_path_union(rr,np.flatnonzero(analysis.ravel()),anchor) if np.all(terms==anchor) else analysis.ravel()
  drops=z.ravel()-z.ravel()[q];flat=selected&(rr>=0)&(drops>0)&(drops/step<=2e-6)
  report['artificial_flat_screen']=dict(analysis_edges=int(np.sum(flat&analysis.ravel())),receiving_only_edges=int(np.sum(flat&~analysis.ravel())),threshold_m_per_km=.002,not_morphology_acceptance=True)
  @njit(cache=False)
  def run_lengths(order,receivers,steps,selected_flat):
   lengths=np.zeros(len(receivers))
   for node in order:
    if selected_flat[node]:lengths[node]=steps[node]+lengths[receivers[node]]
   return lengths
  lengths=run_lengths(np.argsort(z.ravel()).astype(np.int32),rr,step,flat)
  report['artificial_flat_screen']['maximum_analysis_connected_m']=float(lengths[analysis.ravel()].max())
  source_flats=[]
  with np.load(ev/'holistic_profile_scale_check_20261102/profiles.npz') as profiles:
   for ref in ar0['reference_ids']:
    path=profiles[ref+'_path'];distance=np.diff(path[:,2]);flat_source=abs(np.diff(path[:,3]))<=distance*2e-6;current_run=0.;maximum=0.
    for ds,isflat in zip(distance,flat_source):
     current_run=current_run+ds if isflat else 0.;maximum=max(maximum,current_run)
    source_flats.append(dict(id=ref,longest_raw_near_flat_m=maximum,raw_flat_edges=int(flat_source.sum()),limitation='Native precision, water/DSM limitations and local reversals retained; not a universal physical threshold.'))
  report['source_raw_profile_flat_screens']=source_flats
  report['pilot_scope']='Author-approved candidate_2 complete fine catchment; old footprint retained in previous evidence'
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
