"""Read-only causal audit of rejected profile interpolation; no new terrain.
REUSE CHECK: saved F83/F86/F87 inputs, S23 raw drainage, existing metrics/owner.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_amg_failure_diagnosis_20261102';work=ev/'_w_ramfd';out.mkdir();work.mkdir()
import numpy as np
from scipy import ndimage
import l3_source_support_v23 as S
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'receiving_amg_bed_check_20261102';r=read(src/'READBACK.json');assert sha(src/'connected_bed.npz')==r['payload_sha256']
  with np.load(src/'connected_bed.npz') as d:z=d['height_m']
  inputs=ev/'holistic_connected_profile_20261102';assert sha(inputs/'profile_inputs.npz')==r['source_profile_sha256']
  with np.load(inputs/'profile_inputs.npz') as d:desired=d['desired_m'];selected=d['held'];parent=d['parent'].ravel()
  seed=Path(r['source_directory']);ctx=read(seed/'CONTEXT.json')
  with np.load(seed/'seed.npz') as d:analysis=d['analysis']
  with np.load(seed/'source_context.npz') as d:owners=d['context_owner']
  h,w=z.shape;rootid=int(np.flatnonzero(selected.ravel()&(parent<0))[0]);nodes=np.flatnonzero(selected.ravel()&(parent>=0));down=parent[nodes]
  assert selected.ravel()[down].all();drops=z.ravel()[nodes]-z.ravel()[down];assert (drops>0).all()
  geom=G.sheet_geom('lp',frame=r['frame']);metric=geom.geom_grid(np.arange(h),np.arange(w));valid=np.ones(z.shape,bool)
  raw=S.raw_drainage_transfer(z,valid,metric);rec=raw['receivers'].ravel();term=raw['terminals'].ravel();dest=term[analysis.ravel()]
  sinks,counts=np.unique(dest,return_counts=True);rank=np.argsort(counts)[::-1];distance=ndimage.distance_transform_edt(~selected)*25.
  sinkrows=[]
  for i in rank[:12]:
   p=int(sinks[i]);y,x=divmod(p,w)
   sinkrows.append(dict(yx=[y,x],analysis_cells=int(counts[i]),height_m=float(z[y,x]),prior_desired_height_m=float(desired[y,x]),distance_to_prescribed_profile_m=float(distance[y,x]),source_owner=int(owners[y,x]),on_prescribed_profile=bool(selected[y,x])))
  source_rows=[];delta=z-desired
  for p in ctx['placements'][:6]:
   key=p['reference_id'];y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1]
   with np.load(seed/'comparison_samples.npz') as d:core=d[key+'_core']
   contact=selected[sl]&core;residual=desired[sl]-ndimage.gaussian_filter(desired[sl],12,mode='reflect');adjust=delta[sl]-ndimage.gaussian_filter(delta[sl],12,mode='reflect')
   source_rows.append(dict(id=key,core_cells=int(core.sum()),profile_held_cells=int(contact.sum()),held_share=float(contact.sum()/core.sum()),detail_correction_correlation=float(np.corrcoef(residual[core],adjust[core])[0,1]),core_delta_m=np.percentile(delta[sl][core],[0,50,100]).tolist(),profile_edge_desired_drop_m=np.percentile((desired.ravel()[nodes]-desired.ravel()[down])[((nodes//w>=y0)&(nodes//w<y1)&(nodes%w>=x0)&(nodes%w<x1))],[0,50,100]).tolist()))
  selected_nonroot=np.flatnonzero(selected.ravel());selected_nonroot=selected_nonroot[selected_nonroot!=rootid];nextids=rec[selected_nonroot];ok=nextids>=0
  report=dict(status='REJECTED_BED_CAUSAL_DIAGNOSIS',payload_sha256=r['payload_sha256'],profile_edge_count=len(nodes),profile_edges_all_strictly_downhill=True,minimum_prescribed_drop_m=float(drops.min()),
   prescribed_cells_whose_actual_path_reaches_anchor=int(np.sum(term[selected_nonroot]==rootid)),prescribed_cells_whose_actual_receiver_leaves_profile=int(np.sum(ok&~selected.ravel()[np.maximum(nextids,0)])),
   actual_analysis_sink_count=len(sinks),largest_sinks=sinkrows,context_minimum_m=float(z.min()),receiver_height_m=float(z.ravel()[rootid]),context_cells_below_receiver=int(np.sum(z<z.ravel()[rootid])),analysis_cells_below_receiver=int(np.sum(analysis&(z<z.ravel()[rootid]))),
   source_windows=source_rows,layouts=0,terrain_attempts=0,interpretation=['Strict descent along prescribed edges is insufficient: water selects actual neighbouring slopes and can leave those edges.', 'A regional mean-slope guide fixed at many profile points can oppose the original local valley relief; negative detail/correction correlation measures cancellation, not a terrain quality score.', 'Successful numerical convergence does not make the prescribed longitudinal model morphologically valid. No additional full field should reuse it unchanged.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
