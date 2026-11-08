"""Read-only source-valley connection dependency diagnosis.
REUSE CHECK: F81 inherited Cordonnier-style basin spill/path reversal (F31),
route3 Kahn order/destinations, G3 metric. No new router or terrain changes.
The graph only proposes connections; no graph path certifies a real valley.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_connection_trace_20261102_r2';work=ev/'_w_hct2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import l3_plains_stage_v81 as F
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
@njit(cache=False)
def dependencies(order,parent,analysis,gyy,gxy,gyx,gxx,w):
 selected=analysis.copy();distance=np.zeros(len(parent))
 for p in order:
  q=parent[p]
  if q>=0 and selected[p]:selected[q]=True
 for i in range(len(order)-1,-1,-1):
  p=order[i];q=parent[p]
  if q>=0:
   dy=q//w-p//w;dx=q%w-p%w
   distance[p]=distance[q]+1000*np.hypot(dy*gyy[p]+dx*gyx[p],dy*gxy[p]+dx*gxx[p])
 return selected,distance
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['holistic_alignment_review']['author_reply']=='Accept alignment detail; continue drainage preparation'
  src=ev/'holistic_alignment_20261102';r=read(src/'READBACK.json');assert sha(src/'alignment.npz')==r['payload_sha256']
  with np.load(src/'alignment.npz') as d:z=d['aligned_m']
  with np.load(Path(r['source_directory'])/'seed.npz') as d:analysis=d['analysis']
  h,w=z.shape;n=z.size;root_id=int(np.ravel_multi_index(tuple(r['anchor_yx']),z.shape));valid=np.ones(z.shape,bool)
  from scipy import ndimage
  valid=z>=z.ravel()[root_id];valid[[0,-1]]=False;valid[:,[0,-1]]=False;valid.ravel()[root_id]=True
  labels,count=ndimage.label(valid,np.ones((3,3),bool));valid=labels==labels.ravel()[root_id]
  assert valid[analysis].all(),'Analysis excluded by receiving-feasible interior component'
  ids=np.flatnonzero(valid).astype(np.int32);lookup=np.full(n,-1,np.int32);lookup[ids]=np.arange(len(ids),dtype=np.int32);grid=np.arange(n,dtype=np.int32).reshape(z.shape);pairs=[]
  for dy,dx in ((0,1),(1,-1),(1,0),(1,1)):
   ys=slice(0,h-dy);xs=slice(max(0,-dx),min(w,w-dx));a=grid[ys,xs].ravel();b=a+dy*w+dx;keep=valid.ravel()[a]&valid.ravel()[b];pairs.append((a[keep],b[keep],dy,dx))
  g=G.sheet_geom('lp',frame=r['frame']);metric=g.geom_grid(np.arange(h),np.arange(w))
  local,basins=F._earth_basin_spill_tree(z,valid,metric,ids,lookup,int(lookup[root_id]),pairs)
  parents=np.full(n,-1,np.int64);linked=local>=0;parents[ids[linked]]=ids[local[linked]]
  order,acyclic=njit(cache=False)(R.kahn_order.py_func)(parents,valid.ravel());assert acyclic and len(order)==len(ids)
  seeds=np.zeros(n,bool);seeds[root_id]=True
  terminals=njit(cache=False)(R.destinations.py_func)(order,parents,seeds);assert np.all(terminals[valid.ravel()]==root_id)
  selected,distance=dependencies(order,parents,analysis.ravel(),*[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')],w)
  linked=np.flatnonzero(selected&(parents>=0));down=parents[linked];uphill=z.ravel()[down]-z.ravel()[linked]
  edge=np.zeros(z.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True;nonanchor=edge.ravel().copy();nonanchor[root_id]=False
  below=selected&(z.ravel()<z.ravel()[root_id]);context=selected&~analysis.ravel()
  report=dict(status='CONNECTION_GRAPH_ONLY_NOT_BED_DRAINAGE',alignment_sha256=r['payload_sha256'],basin_connections=basins,
   all_graph_nodes_reach_anchor=True,graph_cells=int(valid.sum()),excluded_context_cells=int((~valid).sum()),graph_constraint='Interior connected component at or above measured receiver; diagnostic only, not a wall or a terrain edit',analysis_to_anchor_path_km_percentiles=(np.percentile(distance[analysis.ravel()],[0,50,95,100])/1000).tolist(),
   analysis_cells=int(analysis.sum()),selected_dependency_cells=int(selected.sum()),additional_context_path_cells=int(context.sum()),
   dependency_cells_on_other_outer_edges=int(np.sum(selected&nonanchor)),uphill_connection_edges=int(np.sum(uphill>0)),max_uphill_edge_m=float(uphill.max()),
   dependency_cells_below_receiving_height=int(below.sum()),minimum_dependency_height_m=float(z.ravel()[selected].min()),anchor_height_m=float(z.ravel()[root_id]),
   terrain_changed=False,terrain_attempts=0,layouts=0,
   limitations=['The basin-spill tree preserves raw branches except reversed spill connections; it is a proposed graph, not authored hydrology.',
    'Below-receiver dependency terrain and boundary contacts must be resolved; do not fill a large basin or adopt an unqualified trench.',
    'Lengths are actual graph distances, unlike the preceding straight-line proposal span.'])
  payload=out/'connections.npz'
  with payload.open('xb') as f:np.savez_compressed(f,parent=parents.astype(np.int32),selected=selected.reshape(z.shape),_meta=json.dumps(dict(producer='l3_plains_stage_v81 inherited basin spill',status=report['status'],source_sha256=r['payload_sha256'])));f.flush();os.fsync(f.fileno())
  report['payload_sha256']=sha(payload)
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
