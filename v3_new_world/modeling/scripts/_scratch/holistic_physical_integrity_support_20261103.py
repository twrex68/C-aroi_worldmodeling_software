"""Qualify only the saved integrity diagnostic's complete receiving support.
REUSE CHECK: integrity qualification's saved result, E7 Dinf, source23 raw
transfer and F92 receiver-path union. No repeated flood, new erosion or source
sampling. Keep every analysis cell and every receiving branch plus its complete
one-cell read stencil; independently reject any restored-context capture.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';rf=root/'v3_new_world/modeling/intermediates/rf1';out=ev/'holistic_physical_integrity_support_20261103';work=ev/'_w_hpis_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
from numba import njit
import cearoi_s12_sheet_geom_v3 as G
import cearoi_erosion_v7 as E
import l3_source_support_v23 as S
import l3_plains_stage_v93 as F
import cearoi_f5_metrics_v4 as M
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
@njit(cache=False)
def receiving(order,r1,r2,w1,w2,a):
 p=a.copy()
 for c in order[::-1]:
  if p[c]:
   if r1[c]>=0 and w1[c]>0:p[r1[c]]=True
   if r2[c]>=0 and w2[c]>0:p[r2[c]]=True
 return p
@njit(cache=False)
def coverage(order,r1,r2,w1,w2,analysis,anchor):
 good=np.zeros(len(r1),np.bool_);good[anchor]=True;up=analysis.copy()
 for p in order:
  a,b=r1[p],r2[p];aa=a>=0 and w1[p]>0;bb=b>=0 and w2[p]>0
  if p!=anchor:good[p]=(aa or bb) and (not aa or good[a]) and (not bb or good[b])
  if (aa and up[a]) or (bb and up[b]):up[p]=True
 return good,up
@njit(cache=False)
def lengths(order,rr,steps,flat):
 out=np.zeros(len(rr))
 for p in order:
  if flat[p]:out[p]=steps[p]+out[rr[p]]
 return out
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  previous=ev/'holistic_physical_integrity_qual_20261103';pr=read(previous/'READBACK.json');assert sha(previous/'diagnostic_surface.npz')==pr['payload_sha256'] and pr['drainage_pass']
  with np.load(previous/'diagnostic_surface.npz') as d:full=d['height_m']
  with np.load(rf/'hp25_20261103_r2/step_001.npz') as d:z=d['height_m'];analysis=d['analysis'];protected=d['protected']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');h,w=z.shape;g=G.sheet_geom('lp',frame=ar['frame']);geom=g.geom_grid(np.arange(h),np.arange(w));anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape);seed=np.zeros(z.size,bool);seed[anchor]=True;args=[np.ascontiguousarray(geom[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
  route=njit(cache=False)(E.dinf_receivers.py_func);rc=route(full.ravel(),seed,*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX);paths=receiving(np.argsort(full.ravel()).astype(np.int32),*rc[:4],analysis.ravel()).reshape(z.shape)
  support=ndimage.binary_dilation(paths,np.ones((3,3),bool));result=np.where(support,full,z);assert np.array_equal(result[analysis],full[analysis])
  raw=S.raw_drainage_transfer(result,np.ones(z.shape,bool),geom);terms=raw['terminals'][analysis];rr=route(result.ravel(),seed,*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX);order=np.argsort(result.ravel()).astype(np.int32);good,up=coverage(order,*rr[:4],analysis.ravel(),anchor)
  identical=all(np.array_equal(a[paths.ravel()],b[paths.ravel()]) for a,b in zip(rc,rr));assert identical
  delta=result-z;changed=delta!=0;rows=[]
  with np.load(ev/'holistic_seed_20261102/source_context.npz') as d:owner=d['context_owner'];texture=d['source_texture_m']
  for q in pr['comparisons']:
   y0,y1,x0,x1=q['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];mask=owner[sl]==q['unit_id'];inside=mask&analysis[sl];bands=[]
   for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
    radius=int(hi/.025+.5);m=inside&(ndimage.minimum_filter(mask.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
    if m.sum()>1:
     key=f'{lo}-{hi}km';a=M.band_rms(texture[sl],.025,[(lo,hi)],m)[key];b=M.band_rms(z[sl],.025,[(lo,hi)],m)[key];c=M.band_rms(result[sl],.025,[(lo,hi)],m)[key];bands.append(dict(band_km=[lo,hi],source_ratio=c/a,physical_ratio=c/b,supported_cells=int(m.sum())))
   rows.append(dict(id=q['id'],unit_id=q['unit_id'],bbox_yxyx=q['bbox_yxyx'],bands=bands))
  recv=raw['receivers'].ravel();p=np.arange(z.size);q=np.maximum(recv,0);dy=q//w-p//w;dx=q%w-p%w;step=1000*np.hypot(dy*geom['gyy'].ravel()+dx*geom['gyx'].ravel(),dy*geom['gxy'].ravel()+dx*geom['gxx'].ravel());step[recv<0]=1
  union=F._earth_receiver_path_union(recv,np.flatnonzero(analysis.ravel()),anchor);drop=result.ravel()-result.ravel()[q];flat=union&(recv>=0)&(drop>0)&(drop/step<=2e-6);run=lengths(order,recv,step,flat)
  with np.load(ev/'holistic_fine_grade_fit_20261103_r7/diagnostic_surface.npz') as d:before=d['height_m']
  floor=np.minimum(before,z);upper=np.maximum(before,z);over=(result-upper)>8*np.spacing(upper);pmax=int(np.argmax(abs(delta)));py,px=divmod(pmax,w)
  payload=out/'diagnostic_surface.npz'
  with payload.open('xb') as f:np.savez_compressed(f,height_m=result,analysis=analysis,protected=protected,receiving_paths=paths,support=support);f.flush();os.fsync(f.fileno())
  report=dict(status='SUPPORTED_STATIC_REPAIR_REQUIRES_REVIEW',source_sha256=pr['source_sha256'],payload_sha256=sha(payload),all_analysis_cells_retained=True,analysis_cells=int(analysis.sum()),receiving_path_cells=int(paths.sum()),complete_read_stencil_cells=int(support.sum()),receiving_graph_bitexact_to_full_diagnostic=identical,unchanged_outside_support=bool(np.array_equal(result[~support],z[~support])),protected_exact=bool(np.array_equal(result[protected],z[protected])),lower_envelope_preserved=bool(np.all(result>=floor-1e-10)),upper_excess_analysis_cells=int(np.sum(over&analysis)),upper_excess_context_cells=int(np.sum(over&~analysis)),max_upper_excess_m=float(np.maximum(result-upper,0).max()),actual_bed=dict(d8_at_anchor=int(np.sum(terms==anchor)),dinf_all_branches_at_anchor=int(np.sum(good&analysis.ravel())),outside_incoming=int(np.sum(up&raw['edge'].ravel()&~seed))),changed_cells_analysis=int(np.sum(changed&analysis)),changed_cells_receiving_context=int(np.sum(changed&~analysis)),analysis_change_range_m=[float(delta[analysis].min()),float(delta[analysis].max())],context_change_range_m=[float(delta[~analysis].min()),float(delta[~analysis].max())],largest_change_yx=[py,px],near_numeric_analysis_edges=int(np.sum(flat&analysis.ravel())),maximum_analysis_connected_near_flat_m=float(run[analysis.ravel()].max()),maximum_receiving_connected_near_flat_m=float(run.max()),comparisons=rows,drainage_pass=bool(np.all(terms==anchor) and good[analysis.ravel()].all() and not (up&raw['edge'].ravel()&~seed).any()),layouts=0,erosion_attempts=0,limitations=['Support follows all receiving branches with complete read stencils, not cropped failure masks.','Upper before/after envelope is a diagnostic comparison, not authored geography; measured exceedances need explicit morphological assessment.','Outside original receiving profiles remain unqualified regional terrain.','No additional physical step, new generation adoption or final acceptance.'])
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
  print(json.dumps({k:v for k,v in report.items() if k!='comparisons'}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
