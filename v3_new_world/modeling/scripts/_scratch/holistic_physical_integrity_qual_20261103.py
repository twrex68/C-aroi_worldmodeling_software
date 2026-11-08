"""Static qualification of existing integrity10 on the saved physical step.
REUSE CHECK: integrity10 hybrid_flood, geometry3 kernel_params, support23 raw
transfer and E7 Dinf. No new erosion, source recipe or production runner.
Bounds come from the actual accepted-before/physical-after envelope, not the
legacy 3m fill /150m cut recipe. Preserve diagnostics; do not declare adoption.
"""
import os,json,hashlib,contextlib,time
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';rf=root/'v3_new_world/modeling/intermediates/rf1';out=ev/'holistic_physical_integrity_qual_20261103';work=ev/'_w_hpiq_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
from scipy import ndimage
import l3_drainage_integrity_v10 as I
import l3_source_support_v23 as S
import cearoi_s12_sheet_geom_v3 as G
import cearoi_erosion_v7 as E
import cearoi_f5_metrics_v4 as M
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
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
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['physical_first_step_review']['author_reply']=='Accept detail; qualify drainage repair'
  cp=rf/'hp25_20261103_r2/step_001.npz';assert sha(cp)==ledger['physical_first_step_review']['surface_sha256']
  with np.load(cp) as d:z=d['height_m'];analysis=d['analysis'];locked=d['protected']
  with np.load(ev/'holistic_fine_grade_fit_20261103_r7/diagnostic_surface.npz') as d:before=d['height_m']
  with np.load(ev/'holistic_seed_20261102/support.npz') as d:sourcefloor=d['minimum_m'];valid=d['valid']
  floor=np.maximum(np.minimum(z,before),sourcefloor);upper=np.maximum(z,before);ar=read(ev/'holistic_alignment_20261102/READBACK.json');h,w=z.shape;g=G.sheet_geom('lp',frame=ar['frame']);geom=g.geom_grid(np.arange(h),np.arange(w));anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape);outlet=np.zeros(z.shape,np.uint8);outlet.ravel()[anchor]=1
  maxcut=float(np.maximum(z-before,0).max());maxfill=float(np.maximum(before-z,0).max())
  result=z.copy();t=time.perf_counter();counts=I.hybrid_flood(result.ravel(),z.ravel(),outlet.ravel(),locked.astype(np.uint8).ravel(),floor.ravel(),h,w,g.kernel_params(0,0),I.EPS_PER_KM/1000.,maxcut,maxfill,I.MAX_BREACH_KM*1000.,np.empty(I.PATH_MAX,np.int32),np.empty(I.PATH_MAX,float));elapsed=time.perf_counter()-t
  delta=result-z;raw=S.raw_drainage_transfer(result,valid,geom);terms=raw['terminals'][analysis];args=[np.ascontiguousarray(geom[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
  rec=njit(cache=False)(E.dinf_receivers.py_func)(result.ravel(),outlet.astype(bool).ravel(),*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX);good,up=coverage(np.argsort(result.ravel()).astype(np.int32),*rec[:4],analysis.ravel(),anchor)
  excess=result-upper;changed=delta!=0;over=excess>np.spacing(upper)*8;rows=[]
  with np.load(ev/'holistic_seed_20261102/source_context.npz') as d:owner=d['context_owner'];texture=d['source_texture_m']
  for q in read(ev/'holistic_physical_readback_20261103/READBACK.json')['comparisons']:
   y0,y1,x0,x1=q['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];mask=owner[sl]==q['unit_id'];inside=mask&analysis[sl];bands=[]
   for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
    radius=int(hi/.025+.5);m=inside&(ndimage.minimum_filter(mask.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
    if m.sum()>1:
     key=f'{lo}-{hi}km';v0=M.band_rms(texture[sl],.025,[(lo,hi)],m)[key];v1=M.band_rms(z[sl],.025,[(lo,hi)],m)[key];v2=M.band_rms(result[sl],.025,[(lo,hi)],m)[key];bands.append(dict(band_km=[lo,hi],source_ratio=v2/v0,physical_ratio=v2/v1,supported_cells=int(m.sum())))
   rows.append(dict(id=q['id'],unit_id=q['unit_id'],bbox_yxyx=q['bbox_yxyx'],bands=bands))
  output=out/'diagnostic_surface.npz'
  with output.open('xb') as f:np.savez_compressed(f,height_m=result,analysis=analysis,protected=locked);f.flush();os.fsync(f.fileno())
  report=dict(status='STATIC_INTEGRITY_QUALIFICATION_NOT_ADOPTED',source_sha256=sha(cp),payload_sha256=sha(output),kernel_seconds=elapsed,kernel_counts=dict(zip(('traces','raised_entries','cut_cells','abandoned','overlong'),map(int,counts))),measured_scalar_limits=dict(max_cut_m=maxcut,max_fill_m=maxfill),per_cell_lower_bound='maximum of source floor and minimum of accepted-preparation/physical heights',upper_envelope_checked=True,upper_excess_cells_analysis=int(np.sum(over&analysis)),upper_excess_cells_frame=int(over.sum()),max_upper_excess_m=float(np.maximum(excess,0).max()),below_lower_bound=int(np.sum(result<floor-1e-10)),locked_exact=bool(np.array_equal(result[locked],z[locked])),analysis_cells=int(analysis.sum()),actual_bed=dict(d8_at_anchor=int(np.sum(terms==anchor)),dinf_all_branches_at_anchor=int(np.sum(good&analysis.ravel())),outside_incoming=int(np.sum(up&raw['edge'].ravel()&~outlet.ravel().astype(bool)))),changed_cells_analysis=int(np.sum(changed&analysis)),changed_cells_frame=int(changed.sum()),analysis_change_range_m=[float(delta[analysis].min()),float(delta[analysis].max())],frame_change_range_m=[float(delta.min()),float(delta.max())],comparisons=rows,drainage_pass=bool(np.all(terms==anchor) and good[analysis.ravel()].all() and not (up&raw['edge'].ravel()&~outlet.ravel().astype(bool)).any()),layouts=0,erosion_attempts=0,limitations=['No copied terrain or new erosion; diagnostic preparation cannot silently become final candidate.','One-cell legacy breach width and connected epsilon runs must still be screened at25m, regardless of shallow corrections.','Upper-envelope exceedance is reported, not silently allowed.','The outside receiving terrain remains context, not regional sign-off.'])
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
  print(json.dumps({k:v for k,v in report.items() if k!='comparisons'}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
