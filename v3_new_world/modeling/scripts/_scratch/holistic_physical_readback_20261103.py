"""Independent retained physical-step readback; never repairs the result.
REUSE CHECK: source-support23 raw transfers, E7 Dinf and E4 conditioning,
metrics4 and inspector38's actual-pilot source windows. No alternate process.
Read every saved fine cell and retain failed hydrology/detail evidence.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';rf=root/'v3_new_world/modeling/intermediates/rf1';src=rf/'hp25_20261103_r2';out=ev/'holistic_physical_readback_20261103';work=ev/'_w_hpread_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
from numba import njit
import cearoi_erosion_v7 as E
import cearoi_s12_sheet_geom_v3 as G
import l3_source_support_v23 as S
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
  r=read(src/'report.json');cp=src/'step_001.npz';assert sha(cp)==r['checkpoints'][0]['sha256']
  with np.load(cp) as d:z=d['height_m'];analysis=d['analysis'];protected=d['protected']
  assert z.dtype==np.float64
  with np.load(ev/'holistic_fine_grade_fit_20261103_r7/diagnostic_surface.npz') as d:before=d['height_m']
  with np.load(ev/'holistic_fine_catchment_audit_20261102/support.npz') as d:assert np.array_equal(analysis,d['candidate_2'])
  with np.load(ev/'holistic_seed_20261102/support.npz') as d:floor=d['minimum_m'];valid=d['valid']
  with np.load(ev/'holistic_seed_20261102/source_context.npz') as d:owner=d['context_owner'];texture=d['source_texture_m']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');h,w=z.shape;geom=G.sheet_geom('lp',frame=ar['frame']).geom_grid(np.arange(h),np.arange(w));anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape)
  args=[np.ascontiguousarray(geom[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')];seed=np.zeros(z.shape,bool);seed.ravel()[anchor]=True
  raw=S.raw_drainage_transfer(z,valid,geom);terms=raw['terminals'][analysis];edge=raw['edge'];rec=njit(cache=False)(E.dinf_receivers.py_func)(z.ravel(),seed.ravel(),*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX)
  good,up=coverage(np.argsort(z.ravel()).astype(np.int32),*rec[:4],analysis.ravel(),anchor)
  pits=(rec[0]<0)&(rec[1]<0)&~seed.ravel()
  myy,mxy,myx,mxx=[float(a.mean()) for a in args];fac=np.array([np.hypot(dy*myy+dx*myx,dy*mxy+dx*mxx)/np.hypot(myy,mxy) for dy,dx in zip(E.D8_DY,E.D8_DX)])
  conditioned=njit(cache=False)(E.fill_epsilon.py_func)(z,seed,1e-4,fac,False).reshape(z.shape);lift=conditioned-z
  cr=njit(cache=False)(E.dinf_receivers.py_func)(conditioned.ravel(),seed.ravel(),*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX);cg,cu=coverage(np.argsort(conditioned.ravel()).astype(np.int32),*cr[:4],analysis.ravel(),anchor)
  delta=z-before;fullvol=float(np.sum(delta*geom['area_km2']));pilotvol=float(np.sum(delta[analysis]*geom['area_km2'][analysis]));comparisons=[]
  oldplate=read(ev/'holistic_fine_morphology_view_20261103_r7/visual/READBACK.json');samples={}
  for q in oldplate['comparisons']:
   ref=q['id'];y0,y1,x0,x1=q['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];mask=owner[sl]==q['unit_id'];inside=mask&analysis[sl];bands=[]
   for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
    radius=int(hi/.025+.5);m=inside&(ndimage.minimum_filter(mask.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
    if m.sum()>1:
     key=f'{lo}-{hi}km';v0=M.band_rms(texture[sl],.025,[(lo,hi)],m)[key];v1=M.band_rms(before[sl],.025,[(lo,hi)],m)[key];v2=M.band_rms(z[sl],.025,[(lo,hi)],m)[key];bands.append(dict(band_km=[lo,hi],source_std_m=v0,before_ratio=v1/v0,after_ratio=v2/v0,after_to_before=v2/v1,supported_cells=int(m.sum())))
   comparisons.append(dict(id=ref,unit_id=q['unit_id'],bbox_yxyx=q['bbox_yxyx'],bands=bands));samples[ref+'_source']=texture[sl];samples[ref+'_before']=before[sl];samples[ref+'_after']=z[sl];samples[ref+'_owner']=mask;samples[ref+'_analysis']=analysis[sl]
  pitids=np.flatnonzero(pits&analysis.ravel());badterms,counts=np.unique(terms[terms!=anchor],return_counts=True);basins=[]
  for p,n in sorted(zip(badterms,counts),key=lambda t:-t[1])[:12]:
   y,x=divmod(int(p),w);basins.append(dict(pit_yx=[y,x],affected_pilot_cells=int(n),height_m=float(z[y,x]),before_m=float(before[y,x]),fill_lift_m=float(lift[y,x])))
  bad=analysis&~good.reshape(z.shape)
  report=dict(status='PHYSICAL_FIRST_STEP_INDEPENDENT_READBACK',surface_sha256=sha(cp),analysis_cells=int(analysis.sum()),all_frame_cells=z.size,dtype=str(z.dtype),finite=bool(np.isfinite(z).all()),protected_exact=bool(np.array_equal(z[protected],before[protected])),anchor_exact=bool(z.ravel()[anchor]==before.ravel()[anchor]),below_floor_analysis=int(np.sum((z<floor)&analysis)),below_floor_frame=int(np.sum(z<floor)),actual_bed=dict(d8_at_anchor=int(np.sum(terms==anchor)),dinf_all_branches_at_anchor=int(np.sum(good&analysis.ravel())),analysis_pits=int(len(pitids)),outside_incoming=int(np.sum(up&edge.ravel()&~seed.ravel()))),conditioned=dict(analysis_at_anchor=int(np.sum(cg&analysis.ravel())),outside_incoming=int(np.sum(cu&edge.ravel()&~seed.ravel())),analysis_lift_percentiles_m=np.percentile(lift[analysis],[0,50,95,99,100]).tolist(),analysis_lift_over_1mm=int(np.sum((lift>.001)&analysis))),height_change_percentiles_m=np.percentile(delta[analysis],[0,1,50,99,100]).tolist(),full_volume_change_m_km2=fullvol,analysis_volume_change_m_km2=pilotvol,engine_step=r['engine']['steps'][0],comparisons=comparisons,largest_blocked_basins=basins,drainage_pass=bool(np.all(terms==anchor) and np.all(good[analysis.ravel()]) and not (up&edge.ravel()&~seed.ravel()).any()),layouts=0,physical_steps_completed=1,limitations=['Conditioning is a routing diagnostic, never substituted for actual retained bed.','Whole-frame process terrain is context, not approved regional terrain.','Source band ratios are not overall realism or novelty scores.','No further erosion step or changed fit is authorized by this readback.'])
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
  with (out/'comparison_samples.npz').open('xb') as f:np.savez_compressed(f,**samples)
  with (out/'routing.npz').open('xb') as f:np.savez_compressed(f,failed_dinf=bad,analysis_pits=(pits.reshape(z.shape)&analysis),conditioning_lift_m=lift,raw_terminals=raw['terminals'])
  print(json.dumps({k:v for k,v in report.items() if k!='comparisons'}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
