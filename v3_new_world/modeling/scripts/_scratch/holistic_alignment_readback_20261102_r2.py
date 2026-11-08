"""Independent aligned-bed detail/drainage checks and inherited inspector.
REUSE CHECK: S23 actual-bed transfer, E7 Dinf and E4 priority flood (routing
diagnosis only), metrics4 full-stencil bands and inspector32/RD2. No shaping.
"""
import os,json,hashlib,contextlib,subprocess,sys
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
aligned=ev/'holistic_alignment_20261102';out=ev/'holistic_alignment_readback_20261102_r2';work=ev/'_w_har2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
from numba import njit
import cearoi_erosion_v7 as E
import cearoi_s12_sheet_geom_v3 as G
import cearoi_f5_metrics_v4 as M
import l3_source_support_v23 as S
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
@njit(cache=False)
def ancestors(order,r1,r2,w1,w2,analysis):
 result=analysis.copy()
 for p in order:
  a,b=r1[p],r2[p]
  if (a>=0 and w1[p]>0 and result[a]) or (b>=0 and w2[p]>0 and result[b]):result[p]=True
 return result
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ar=read(aligned/'READBACK.json');src=Path(ar['source_directory']);r=read(src/'READBACK.json');ctx=read(src/'CONTEXT.json')
  assert sha(aligned/'alignment.npz')==ar['payload_sha256'] and sha(src/'seed.npz')==ar['source_seed_sha256']
  with np.load(aligned/'alignment.npz') as d:z=d['aligned_m']
  with np.load(src/'seed.npz') as d:old=d['seed_m'];analysis=d['analysis'];mutable=d['mutable']
  with np.load(src/'support.npz') as d:floor=d['minimum_m'];valid=d['valid']
  anchor=tuple(ar['anchor_yx']);assert z[anchor]==old[anchor] and not (z<floor).any()
  delta=z-old;curvature=max(float(np.max(abs(np.diff(delta,n=2,axis=k)))) for k in (0,1));assert curvature<1e-10
  comparisons=[]
  with np.load(src/'comparison_samples.npz') as d:
   for p in ctx['placements'][:6]:
    ident=p['reference_id'];y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];same=d[ident+'_owner'];core=d[ident+'_core'];rows=[]
    for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
     radius=int(hi/.025+.5);mask=core&(ndimage.minimum_filter(same.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
     if not mask.any():rows.append(dict(band_km=[lo,hi],status='UNSUPPORTED'));continue
     key=f'{lo}-{hi}km';source=M.band_rms(d[ident+'_source'],.025,[(lo,hi)],mask)[key];before=M.band_rms(old[sl],.025,[(lo,hi)],mask)[key];after=M.band_rms(z[sl],.025,[(lo,hi)],mask)[key]
     rows.append(dict(band_km=[lo,hi],source_std_m=source,terrain_std_ratio=after/source,before_std_ratio=before/source,aligned_to_seed_ratio=after/before,supported_cells=int(mask.sum())))
    comparisons.append(dict(id=ident,bands=rows))
  h,w=z.shape;g=G.sheet_geom('lp',frame=r['frame']);metric=g.geom_grid(np.arange(h),np.arange(w));args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
  rec=njit(cache=False)(E.dinf_receivers.py_func)(z.ravel(),np.zeros(z.size,bool),*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX);r1,r2,w1,w2=rec[:4]
  up=ancestors(np.argsort(z.ravel()).astype(np.int32),r1,r2,w1,w2,analysis.ravel());pit=(r1<0)&(r2<0)&mutable.ravel()
  graph=S.raw_drainage_transfer(z,valid,metric);terms=graph['terminals'][analysis];edge=graph['edge'];at_edge=edge.ravel()[terms]
  # Actual Dinf and raw D8 are diagnostics, not filled-routing acceptance.
  myy,mxy,myx,mxx=[float(v.mean()) for v in args];length=np.hypot(myy,mxy);factors=np.array([np.hypot(dy*myy+dx*myx,dy*mxy+dx*mxx)/length for dy,dx in zip(E.D8_DY,E.D8_DX)])
  filled=E.fill_epsilon(z,~mutable,1e-4,factors,False).reshape(z.shape);raise_m=filled-z
  report=dict(status='ALIGNMENT_DETAIL_CHECKED_DRAINAGE_STILL_BLOCKED',payload_sha256=ar['payload_sha256'],source_seed_sha256=r['seed_sha256'],exact_receiving_anchor=True,below_floor_cells=0,finite=bool(np.isfinite(z).all()),max_correction_second_difference_m=curvature,comparisons=comparisons,
   actual_bed=dict(analysis_pits=int(np.sum(pit&analysis.ravel())),context_pits=int(pit.sum()),raw_dinf_analysis_ancestor_cells=int(up.sum()),analysis_ancestors_on_outer_edge=int(np.sum(up&edge.ravel())),raw_d8_analysis_cells_at_selected_anchor=int(np.sum(terms==np.ravel_multi_index(anchor,z.shape))),raw_d8_analysis_cells_at_other_edge=int(at_edge.sum()-np.sum(terms==np.ravel_multi_index(anchor,z.shape))),raw_d8_analysis_cells_at_interior_pits=int((~at_edge).sum())),
   routing_only_conditioning=dict(analysis_affected_cells=int(np.sum(analysis&(raise_m>1e-6))),analysis_raise_m_percentiles=np.percentile(raise_m[analysis],[50,90,99,100]).tolist(),context_max_raise_m=float(raise_m.max()),applied_to_bed=False),
   limitations=['Changed numerical edges require new continuation checks.','Raw destinations and conditioned paths are not prescribed water identities.','Curvature and band fidelity do not establish drainage, novelty or natural regional joining.'],terrain_attempts=0,layouts=0)
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v32.py'],check=True,stdout=log,stderr=log)
  subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v32','--receiving-alignment',str(aligned),'--alignment-check',str(out),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
