"""Independent saved-array checks; reuse S23/E7, metrics4 and accepted samples.
No shaping, erosion replay, source extraction or acceptance from producer flags.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';rf=root/'v3_new_world/modeling/intermediates/rf1';tag=os.environ.get('CEAROI_REPAIR_TAG','_r5');src=ev/('holistic_profile_integrity_20261103'+tag);out=ev/('holistic_profile_readback_20261103'+tag);work=ev/('_w_hprb_20261103'+tag);out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
from scipy import ndimage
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
@njit(cache=False)
def lengths(order,rr,steps,flat):
 result=np.zeros(len(rr))
 for p in order:
  if flat[p]:result[p]=steps[p]+result[rr[p]]
 return result
@njit(cache=False)
def receiving_paths(order,rr,required):
 result=required.copy()
 for p in order[::-1]:
  if result[p] and rr[p]>=0:result[rr[p]]=True
 return result
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  report=read(src/'READBACK.json');payload=src/'diagnostic_surface.npz';assert sha(payload)==report['payload_sha256']
  with np.load(payload) as d:z=d['height_m'];analysis=d['analysis'];held=d['protected']
  cp=rf/'hp25_20261103_r2/step_001.npz';assert sha(cp)==report['source_sha256']
  with np.load(cp) as d:physical=d['height_m'];assert np.array_equal(analysis,d['analysis']) and np.array_equal(held,d['protected'])
  with np.load(ev/'holistic_fine_grade_fit_20261103_r7/diagnostic_surface.npz') as d:before=d['height_m']
  with np.load(ev/'holistic_seed_20261102/support.npz') as d:floor=d['minimum_m'];valid=d['valid']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');h,w=z.shape;geom=G.sheet_geom('lp',frame=ar['frame']).geom_grid(np.arange(h),np.arange(w));anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape);seed=np.zeros(z.size,bool);seed[anchor]=True
  raw=S.raw_drainage_transfer(z,valid,geom);args=[np.ascontiguousarray(geom[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')];rec=njit(cache=False)(E.dinf_receivers.py_func)(z.ravel(),seed,*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX)
  order=np.argsort(z.ravel()).astype(np.int32);good,up=coverage(order,*rec[:4],analysis.ravel(),anchor);delta=z-physical;changed=delta!=0
  rr=raw['receivers'].ravel();p=np.arange(z.size);q=np.maximum(rr,0);dy=q//w-p//w;dx=q%w-p%w;step=1000*np.hypot(dy*geom['gyy'].ravel()+dx*geom['gyx'].ravel(),dy*geom['gxy'].ravel()+dx*geom['gxx'].ravel());step[rr<0]=1
  union=receiving_paths(order,rr,analysis.ravel());drop=z.ravel()-z.ravel()[q];flat=union&(rr>=0)&(drop>0)&(drop/step<=2e-6);runs=lengths(order,rr,step,flat)
  reference=read(ev/'holistic_physical_readback_20261103/READBACK.json');rows=[];samples={}
  with np.load(ev/'holistic_physical_readback_20261103/comparison_samples.npz') as old:
   for item in reference['comparisons']:
    ref=item['id'];y0,y1,x0,x1=item['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];mask=old[ref+'_owner'];inside=mask&old[ref+'_analysis'];bands=[]
    for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
     radius=int(hi/.025+.5);m=inside&(ndimage.minimum_filter(mask.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
     if m.sum()>1:
      key=f'{lo}-{hi}km';vals=[M.band_rms(a,.025,[(lo,hi)],m)[key] for a in (old[ref+'_source'],before[sl],physical[sl],z[sl])];bands.append(dict(band_km=[lo,hi],source_ratio=vals[3]/vals[0],prepared_ratio=vals[3]/vals[1],physical_ratio=vals[3]/vals[2],supported_cells=int(m.sum())))
    rows.append(dict(id=ref,unit_id=item['unit_id'],bbox_yxyx=item['bbox_yxyx'],bands=bands))
    for key in ('source','before','after','owner','analysis'):samples[ref+'_'+key]=old[ref+'_'+key]
    samples[ref+'_repaired']=z[sl]
  bad=analysis&~good.reshape(z.shape);terms=raw['terminals'][analysis];outside=int(np.sum(up&raw['edge'].ravel()&~seed));pmax=int(np.argmax(np.where(analysis,abs(delta),-1)));py,px=divmod(pmax,w)
  result=dict(status='INDEPENDENT_SAVED_PROFILE_REPAIR_READBACK',surface=str(payload),surface_sha256=sha(payload),source_sha256=sha(cp),analysis_cells=int(analysis.sum()),actual_bed=dict(d8_at_anchor=int(np.sum(terms==anchor)),dinf_all_branches_at_anchor=int(np.sum(good&analysis.ravel())),outside_incoming=outside),drainage_pass=bool(np.all(terms==anchor) and good[analysis.ravel()].all() and outside==0),protected_exact=bool(np.array_equal(z[held],physical[held])),below_floor_cells=int(np.sum(z<floor)),finite=bool(np.isfinite(z).all()),changed_cells_analysis=int(np.sum(changed&analysis)),changed_cells_context=int(np.sum(changed&~analysis)),analysis_change_range_m=[float(delta[analysis].min()),float(delta[analysis].max())],context_change_range_m=[float(delta[~analysis].min()),float(delta[~analysis].max())],geometric_removed_m_km2=float(-np.sum(delta*geom['area_km2'])),near_numeric_analysis_edges=int(np.sum(flat&analysis.ravel())),maximum_analysis_connected_near_flat_m=float(runs[analysis.ravel()].max()),maximum_receiving_connected_near_flat_m=float(runs.max()),maximum_analysis_cut_yx=[py,px],comparisons=rows,layouts=0,erosion_steps=0,limitations=['Routing and band checks do not certify morphology or final novelty.','Outside receiving terrain remains context, not accepted regional terrain.','Cut volume is geometric reconciliation, not a physical sediment-export claim.'])
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
  with (out/'comparison_samples.npz').open('xb') as f:np.savez_compressed(f,**samples)
  with (out/'routing.npz').open('xb') as f:np.savez_compressed(f,failed_dinf=bad,changed=changed,near_numeric_edges=(flat.reshape(z.shape)&analysis))
  print(json.dumps({k:v for k,v in result.items() if k!='comparisons'}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
