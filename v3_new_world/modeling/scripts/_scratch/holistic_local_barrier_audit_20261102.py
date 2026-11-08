"""Read-only actual-receiver basin audit; no fill is applied as terrain.
REUSE CHECK: holistic depression/alignment diagnostics, E7 priority flood,
S23 raw descent and metric geometry. Old integrity one-cell widths are not
qualified at 25m; diagnose first, retaining accepted source heights unchanged.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_local_barrier_audit_20261102';work=ev/'_w_hlba';out.mkdir();work.mkdir()
import numpy as np
from scipy import ndimage
import cearoi_erosion_v7 as E
import cearoi_s12_sheet_geom_v3 as G
import l3_source_support_v23 as S
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'holistic_alignment_20261102';r=read(src/'READBACK.json');assert sha(src/'alignment.npz')==r['payload_sha256']
  with np.load(src/'alignment.npz') as d:z=d['aligned_m']
  seed=Path(r['source_directory']);ctx=read(seed/'CONTEXT.json')
  with np.load(seed/'seed.npz') as d:analysis=d['analysis']
  with np.load(seed/'source_context.npz') as d:owner=d['context_owner']
  h,w=z.shape;anchor=tuple(r['anchor_yx']);seeds=np.zeros(z.shape,bool);seeds[anchor]=True
  g=G.sheet_geom('lp',frame=r['frame']);metric=g.geom_grid(np.arange(h),np.arange(w));gyy,gxy,gyx,gxx=[float(metric[k].mean()) for k in ('gyy','gxy','gyx','gxx')]
  factors=np.array([np.hypot(dy*gyy+dx*gyx,dy*gxy+dx*gxx)/np.hypot(gyy,gxy) for dy,dx in zip(E.D8_DY,E.D8_DX)])
  filled=E.fill_epsilon(z,seeds,1e-4,factors,False).reshape(z.shape);delta=filled-z
  raw=S.raw_drainage_transfer(z,np.ones(z.shape,bool),metric);sinks,counts=np.unique(raw['terminals'][analysis],return_counts=True)
  contacts=np.zeros(z.shape,bool);contacts[:,:-1]|=owner[:,:-1]!=owner[:,1:];contacts[:-1]|=owner[:-1]!=owner[1:]
  distance=ndimage.distance_transform_edt(~contacts)*25.
  rows=[];rank=np.argsort(counts)[::-1]
  for i in rank[:20]:
   p=int(sinks[i]);y,x=divmod(p,w);rows.append(dict(yx=[y,x],analysis_cells=int(counts[i]),original_height_m=float(z[y,x]),spill_raise_m=float(delta[y,x]),distance_to_source_contact_m=float(distance[y,x]),source_owner=int(owner[y,x])))
  comparisons=[]
  with np.load(seed/'comparison_samples.npz') as samples:
   for p in ctx['placements'][:6]:
    y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];core=samples[p['reference_id']+'_core'];values=delta[sl][core]
    comparisons.append(dict(id=p['reference_id'],core_cells=int(core.sum()),routing_only_raise_m_percentiles=np.percentile(values,[0,50,90,99,100]).tolist(),affected_cells=int(np.sum(values>1e-3))))
  payload=out/'routing_only.npz'
  with payload.open('xb') as f:np.savez_compressed(f,filled_m=filled,raw_receivers=raw['receivers'],raw_terminals=raw['terminals'],_meta=json.dumps(dict(status='ROUTING_DIAGNOSTIC_NOT_TERRAIN',source_sha256=r['payload_sha256'])));f.flush();os.fsync(f.fileno())
  report=dict(status='ACTUAL_RECEIVER_LOCAL_BARRIER_AUDIT_NOT_TERRAIN',source_sha256=r['payload_sha256'],payload_sha256=sha(payload),anchor_yx=list(anchor),analysis_cells=int(analysis.sum()),raw_analysis_basins=len(sinks),
   analysis_raise_m_percentiles=np.percentile(delta[analysis],[0,50,90,99,100]).tolist(),context_raise_m_percentiles=np.percentile(delta,[0,50,90,99,100]).tolist(),analysis_affected_cells=int(np.sum(analysis&(delta>1e-3))),
   raw_sink_contact_distance_m_percentiles=np.percentile(distance.ravel()[sinks],[0,25,50,75,100]).tolist(),largest_analysis_basins=rows,comparisons=comparisons,terrain_changed=False,layouts=0,terrain_attempts=0,
   limitations=['Flooded heights are routing-only and must not replace the accepted bed.','Raising volume is a barrier diagnostic, not a prescription to flatten basins.','Full actual receiver is used; no unintended edge becomes an outlet.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
