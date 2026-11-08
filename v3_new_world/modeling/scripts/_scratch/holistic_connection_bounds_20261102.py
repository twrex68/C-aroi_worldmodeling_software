"""Read-only minimum cut envelope on the saved proposed connection tree.
REUSE CHECK: saved F81 basin tree and route3 topological ordering. Propagate
the elementary z_down <= z_up inequality; no new routing or actual terrain.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_connection_bounds_20261102';work=ev/'_w_hcb';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import cearoi_route_v3 as R
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
@njit(cache=False)
def cut_bound(order,parent,selected,z):
 cap=z.copy()
 for p in order:
  q=parent[p]
  if q>=0 and selected[p] and cap[q]>cap[p]:cap[q]=cap[p]
 return cap
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'holistic_connection_trace_20261102_r2';r=read(src/'READBACK.json');assert sha(src/'connections.npz')==r['payload_sha256']
  with np.load(src/'connections.npz') as d:parent=d['parent'].astype(np.int64);selected=d['selected']
  with np.load(ev/'holistic_alignment_20261102/alignment.npz') as d:z=d['aligned_m']
  with np.load(ev/'holistic_seed_20261102/seed.npz') as d:analysis=d['analysis']
  # Selected graph is downstream closed; excluded nodes remain independent.
  order,acyclic=njit(cache=False)(R.kahn_order.py_func)(parent,np.ones(z.size,bool));assert acyclic
  cap=cut_bound(order,parent,selected.ravel(),z.ravel());cut=(z.ravel()-cap).reshape(z.shape);affected=selected&(cut>1e-10)
  labels,counts=np.unique(np.where(analysis,1,2)[affected],return_counts=True)
  index=int(np.argmax(cut));y,x=divmod(index,z.shape[1]);paths=[];p=index
  for _ in range(z.size):
   if p<0:break
   yy,xx=divmod(int(p),z.shape[1]);paths.append([yy,xx,float(z[yy,xx]),float(cap[p])]);p=parent[p]
  else:raise ValueError('Cycle')
  report=dict(status='ZERO_SLOPE_CUT_LOWER_BOUND_NOT_TERRAIN',connections_sha256=r['payload_sha256'],alignment_sha256=r['alignment_sha256'],
   affected_cells=int(affected.sum()),affected_analysis_cells=int(np.sum(affected&analysis)),affected_context_cells=int(np.sum(affected&~analysis)),
   required_cut_m_percentiles=np.percentile(cut[affected],[0,50,90,99,100]).tolist(),worst_cell_yx=[y,x],
   minimum_proposed_profile_m=float(cap[selected.ravel()].min()),anchor_height_m=r['anchor_height_m'],
   worst_to_anchor_profile=paths,terrain_changed=False,layouts=0,terrain_attempts=0,
   limitations=['Zero-slope envelope is a LOWER bound; a real strictly draining profile requires positive grade.',
   'No lateral valley width or terrain change is represented. One-cell trenches are not qualified at 25 m.',
   'These cuts are specific to this graph; different natural connections or shared bed adjustments remain alternatives.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in report.items() if k!='worst_to_anchor_profile'}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
