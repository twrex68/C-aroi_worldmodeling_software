"""Trace saved routing-only flood dependencies, retaining original elevations.
REUSE CHECK: preceding audit payload, S23 raw graph, F87 path union and route3.
This tests required context; it is neither new terrain nor a carve recipe.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_barrier_closure_20261102';work=ev/'_w_hbc';out.mkdir();work.mkdir()
import numpy as np
from numba import njit
import l3_plains_stage_v87 as F
import l3_source_support_v23 as S
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'holistic_local_barrier_audit_20261102';r=read(src/'READBACK.json');assert sha(src/'routing_only.npz')==r['payload_sha256']
  with np.load(src/'routing_only.npz') as d:filled=d['filled_m'];oldterm=d['raw_terminals']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json')
  with np.load(ev/'holistic_alignment_20261102/alignment.npz') as d:z=d['aligned_m']
  with np.load(Path(ar['source_directory'])/'seed.npz') as d:analysis=d['analysis']
  h,w=z.shape;anchor=int(np.ravel_multi_index(ar['anchor_yx'],z.shape));geom=G.sheet_geom('lp',frame=ar['frame']);metric=geom.geom_grid(np.arange(h),np.arange(w))
  graph=S.raw_drainage_transfer(filled,np.ones(z.shape,bool),metric);parent=graph['receivers'].ravel();assert np.all(graph['terminals']==anchor)
  roots=np.unique(oldterm[analysis]);selected=F._earth_receiver_path_union(parent,roots,anchor)
  order,ok=njit(cache=False)(R.kahn_order.py_func)(parent,np.ones(z.size,bool));assert ok
  args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
  distance,step=F._earth_receiver_profile(order,parent,selected,z.ravel(),*args,w,0.)
  context=selected&~analysis.ravel();depth=(filled-z).ravel();nodes=np.flatnonzero(selected);worst=nodes[np.argmax(depth[nodes])]
  edge=graph['edge'].ravel().copy();edge[anchor]=False
  report=dict(status='ROUTING_ONLY_DEPENDENCY_DIAGNOSIS',source_sha256=ar['payload_sha256'],all_conditioned_graph_nodes_reach_anchor=True,selected_connection_cells=int(selected.sum()),context_connection_cells=int(context.sum()),
   root_path_km_percentiles=(np.percentile(distance[roots],[0,50,95,100])/1000).tolist(),required_context_raise_m_percentiles=np.percentile(depth[context],[0,50,90,99,100]).tolist(),
   context_below_receiver_cells=int(np.sum(context&(z.ravel()<z.ravel()[anchor]))),other_boundary_connection_cells=int(np.sum(selected&edge)),worst_raise_yx=list(map(int,divmod(worst,w))),
   worst_raise_original_height_m=float(z.ravel()[worst]),worst_raise_routing_height_m=float(filled.ravel()[worst]),layouts=0,terrain_attempts=0,
   limitations=['Physical source remains unchanged.','Raw downhill source geometry, local barriers and external receiving context must be handled separately.','This routing graph is not permission for epsilon trenches or filling these volumes.'])
  with (out/'connections.npz').open('xb') as f:np.savez_compressed(f,parent=parent.astype(np.int32),selected=selected.reshape(z.shape));f.flush();os.fsync(f.fileno())
  report['payload_sha256']=sha(out/'connections.npz')
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
