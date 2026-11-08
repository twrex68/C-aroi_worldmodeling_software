"""Qualify one diagnosed topology correction, not a terrain candidate.
REUSE CHECK: retained alignment and integrity9 full hybrid diagnostic; v10
keeps default semantics and isolates failed receiving branches only on opt-in.
Six GIS comparisons and actual raw routes remain required, widths unresolved.
"""
import os,json,hashlib,contextlib,subprocess,sys
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_abandon_isolation_20261102';work=ev/'_w_hai_local_20261102';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
import l3_drainage_integrity_v9 as old
import cearoi_s12_sheet_geom_v3 as G
import l3_source_support_v23 as S
import cearoi_f5_metrics_v4 as M
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  subprocess.run([sys.executable,'-B','_s12_patchers/make_drainage_integrity_v10.py'],check=True,stdout=log,stderr=log)
  import l3_drainage_integrity_v10 as I
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');assert sha(ev/'holistic_alignment_20261102/alignment.npz')==ar['payload_sha256']
  with np.load(ev/'holistic_alignment_20261102/alignment.npz') as d:z=d['aligned_m']
  seed=Path(ar['source_directory']);ctx=read(seed/'CONTEXT.json')
  with np.load(seed/'seed.npz') as d:analysis=d['analysis']
  with np.load(seed/'support.npz') as d:floor=d['minimum_m'];valid=d['valid']
  h,w=z.shape;anchor=tuple(ar['anchor_yx']);g=G.sheet_geom('lp',frame=ar['frame']);geo=g.kernel_params(0,0);outlet=np.zeros(z.shape,np.uint8);outlet[anchor]=1
  args=(z.ravel(),outlet.ravel(),outlet.ravel(),floor.ravel(),h,w,geo,I.EPS_PER_KM/1000.,I.MAX_CUT_M,I.MAX_FILL_M,I.MAX_BREACH_KM*1000.)
  base=z.copy();counts0=I.hybrid_flood(base.ravel(),*args,np.empty(I.PATH_MAX,np.int32),np.empty(I.PATH_MAX,float))
  with np.load(ev/'holistic_local_breach_diagnostic_20261102/diagnostic_surface.npz') as d:assert np.array_equal(base,d['height_m'])
  result=z.copy();counts=I.hybrid_flood(result.ravel(),*args,np.empty(I.PATH_MAX,np.int32),np.empty(I.PATH_MAX,float),isolate_abandoned=True)
  assert result[anchor]==z[anchor] and np.isfinite(result).all();delta=result-z
  metric=g.geom_grid(np.arange(h),np.arange(w));raw=S.raw_drainage_transfer(result,valid,metric);terms=raw['terminals'][analysis];rootid=np.ravel_multi_index(anchor,z.shape);rows=[]
  with np.load(seed/'comparison_samples.npz') as data:
   for p in ctx['placements'][:6]:
    key=p['reference_id'];y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];own=data[key+'_owner'];core=data[key+'_core'];bands=[]
    for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
     radius=int(hi/.025+.5);mask=core&(ndimage.minimum_filter(own.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
     if not mask.any():continue
     name=f'{lo}-{hi}km';ref=M.band_rms(data[key+'_source'],.025,[(lo,hi)],mask)[name];after=M.band_rms(result[sl],.025,[(lo,hi)],mask)[name];bands.append(dict(band_km=[lo,hi],ratio=after/ref))
    rows.append(dict(id=key,bands=bands))
  with (out/'diagnostic_surface.npz').open('xb') as f:np.savez_compressed(f,height_m=result);f.flush();os.fsync(f.fileno())
  sinks,counts1=np.unique(terms,return_counts=True)
  report=dict(status='ABANDONED_BRANCH_ISOLATION_DIAGNOSTIC_NOT_TERRAIN',source_sha256=ar['payload_sha256'],payload_sha256=sha(out/'diagnostic_surface.npz'),default_full_frame_bit_exact=True,legacy_counts=list(map(int,counts0)),isolated_counts=list(map(int,counts)),analysis_cells=int(analysis.sum()),analysis_at_anchor=int(np.sum(terms==rootid)),other_sinks=[dict(yx=list(map(int,divmod(int(p),w))),count=int(c)) for p,c in zip(sinks,counts1) if p!=rootid],comparisons=rows,analysis_change_m_percentiles=np.percentile(delta[analysis],[0,1,50,99,100]).tolist(),context_change_m_range=[float(delta.min()),float(delta.max())],layouts=0,terrain_attempts=0,limitations=['Source-guided lateral widths and receiving context remain unqualified.','Isolated failed cells stay physically present; no acceptance from a routing-tree certificate.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
