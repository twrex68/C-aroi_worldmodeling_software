"""Existing hybrid-breach numerical diagnostic, NOT a qualified 25m valley.
REUSE CHECK: integrity9 hybrid_flood, geometry3 kernel_params, accepted alignment.
The legacy one-cell-width assumption is explicitly unqualified at this spacing.
Inherited 150m/80km bounds are diagnostic limits, not new class calibration.
"""
import os,json,hashlib,contextlib,time
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_sparse_local_20261102';work=ev/'_w_hsl_20261102';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
import l3_drainage_integrity_v9 as I
import cearoi_s12_sheet_geom_v3 as G
import cearoi_f5_metrics_v4 as M
import l3_source_support_v23 as S
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'holistic_sparse_profile_20261102_r2';r=read(src/'READBACK.json');assert sha(src/'diagnostic_surface.npz')==r['payload_sha256']
  with np.load(src/'diagnostic_surface.npz') as d:z=d['height_m']
  seed=Path(r['source_directory']);ctx=read(seed/'CONTEXT.json')
  with np.load(seed/'seed.npz') as d:analysis=d['analysis']
  with np.load(seed/'support.npz') as d:floor=d['minimum_m'];valid=d['valid']
  h,w=z.shape;g=G.sheet_geom('lp',frame=r['frame']);geo=g.kernel_params(0,0);anchor=tuple(read(ev/'holistic_alignment_20261102/READBACK.json')['anchor_yx']);outlet=np.zeros(z.shape,np.uint8);outlet[anchor]=1
  result=z.copy();print('Starting inherited hybrid diagnostic; no target or source edits',flush=True);started=time.perf_counter()
  counts=I.hybrid_flood(result.ravel(),z.ravel(),outlet.ravel(),outlet.ravel(),floor.ravel(),h,w,geo,I.EPS_PER_KM/1000.,I.MAX_CUT_M,I.MAX_FILL_M,I.MAX_BREACH_KM*1000.,np.empty(I.PATH_MAX,np.int32),np.empty(I.PATH_MAX,float))
  seconds=time.perf_counter()-started;assert result[anchor]==z[anchor] and np.isfinite(result).all()
  delta=result-z;metric=g.geom_grid(np.arange(h),np.arange(w));graph=S.raw_drainage_transfer(result,valid,metric);terms=graph['terminals'][analysis];rootid=np.ravel_multi_index(anchor,z.shape)
  rows=[]
  with np.load(seed/'comparison_samples.npz') as data:
   for p in ctx['placements'][:6]:
    key=p['reference_id'];y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];own=data[key+'_owner'];core=data[key+'_core'];bands=[]
    for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
     radius=int(hi/.025+.5);mask=core&(ndimage.minimum_filter(own.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
     if not mask.any():bands.append(dict(band_km=[lo,hi],status='UNSUPPORTED'));continue
     name=f'{lo}-{hi}km';ref=M.band_rms(data[key+'_source'],.025,[(lo,hi)],mask)[name];after=M.band_rms(result[sl],.025,[(lo,hi)],mask)[name]
     bands.append(dict(band_km=[lo,hi],terrain_std_ratio=after/ref))
    rows.append(dict(id=key,bands=bands,changed_core_cells=int(np.sum(core&(abs(delta[sl])>1e-6))),core_change_m_range=[float(delta[sl][core].min()),float(delta[sl][core].max())]))
  payload=out/'diagnostic_surface.npz'
  with payload.open('xb') as f:np.savez_compressed(f,height_m=result,_meta=json.dumps(dict(status='UNQUALIFIED_NARROW_BREACH_DIAGNOSTIC',source_sha256=r['payload_sha256'])));f.flush();os.fsync(f.fileno())
  report=dict(status='LEGACY_HYBRID_DIAGNOSTIC_NOT_TERRAIN_ADMISSION',source_sha256=r['payload_sha256'],payload_sha256=sha(payload),kernel_seconds=seconds,kernel_counts=dict(zip(('traces','raised_entries','cut_cells','abandoned','overlong'),map(int,counts))),
   limits=dict(max_cut_m=I.MAX_CUT_M,max_fill_m=I.MAX_FILL_M,max_breach_km=I.MAX_BREACH_KM,numerical_grade_m_per_km=I.EPS_PER_KM),
   analysis_change_m_percentiles=np.percentile(delta[analysis],[0,1,50,99,100]).tolist(),context_change_m_range=[float(delta.min()),float(delta.max())],raw_analysis_at_anchor=int(np.sum(terms==rootid)),analysis_cells=int(analysis.sum()),remaining_analysis_terminals=len(np.unique(terms)),
   comparisons=rows,receiver_exact=True,below_supplied_floor_cells=int(np.sum(result<floor)),layouts=0,terrain_attempts=0,
   limitations=['Old one-cell breach width is not a qualified fine valley cross-section.','Numerical descent, inherited magnitude limits and band statistics do not establish natural geography.','No erosion step or source/accepted terrain overwrite; diagnostic must not advance unchanged.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
