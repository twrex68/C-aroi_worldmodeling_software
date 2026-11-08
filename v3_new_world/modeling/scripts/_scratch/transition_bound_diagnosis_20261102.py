"""Read-only fixed-height bound attribution; no terrain solve or new layout.
REUSE CHECK: F78 forest ordering/headroom, same saved witness and F77 QP state.
Trace actual limiting fixed samples instead of inferring cause from roughness.
"""
import os,json
from pathlib import Path
import numpy as np
from scipy import ndimage
from numba import njit
import cearoi_route_v3 as R
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
cfg=read(ev/'transition_retry_profile_20261102/profile.json');out=ev/'transition_retry_audit_20261102'
with np.load(cfg['source']) as d:base=d['baseline_m'];valid=d['valid'];core=d['core_owner'];neighbor=d['neighbor'];interface=d['interface']
with np.load(cfg['guard']) as d:free=d['allowed']
with np.load(cfg['assembly']) as d:owner=d['context_owner']
with np.load(cfg['witness']) as d:recv=d['receivers'];required=d['required_drops'];edges=d['edges'];drops=d['drops']
with np.load(ev/'transition_projection_20261102/projection.npz') as d:pre=d['proposal']
with np.load(Path(cfg['output'])/'terrain_25m.npz') as d:post=d['height_m']
order,ok=njit(cache=False)(R.kahn_order.py_func)(recv.ravel(),valid.ravel());assert ok
@njit(cache=False)
def bounds(b,f,r,req,order):
 upper=np.full(b.size,np.inf);lower=np.full(b.size,-np.inf);up=np.full(b.size,-1,np.int64);lo=up.copy()
 for i in order:
  if not f[i]:upper[i]=b[i];up[i]=i
  q=r[i]
  if q>=0 and (f[i] or f[q]) and upper[i]-req[i]<upper[q]:upper[q]=upper[i]-req[i];up[q]=up[i]
 for j in range(len(order)-1,-1,-1):
  i=order[j]
  if not f[i]:lower[i]=b[i];lo[i]=i
  elif r[i]>=0:lower[i]=lower[r[i]]+req[i];lo[i]=lo[r[i]]
 return upper,lower,up,lo
upper,lower,up,lo=bounds(base.ravel(),free.ravel(),recv.ravel(),required.ravel(),order)
assert np.all(lower[free.ravel()]<=upper[free.ravel()]+1e-9)
rows=[];w=base.shape[1];delta=post-pre;raised=np.maximum(lower-pre.ravel(),0);lowered=np.maximum(pre.ravel()-upper,0)
for p in read(cfg['placement_readback'])['review_placements']:
 y0,y1,x0,x1=p['bbox_yxyx'];m=np.zeros(base.shape,bool);m[y0:y1,x0:x1]=owner[y0:y1,x0:x1]==p['unit_id'];m&=free;ids=np.flatnonzero(m.ravel());examples=[]
 for kind,need,limiter in [('raised',raised,lo),('lowered',lowered,up)]:
  if not len(ids):continue
  selected=ids[np.argsort(need[ids])[-3:][::-1]]
  for i in selected:
   fixed=int(limiter[i]);q=int(i);path=[]
   if kind=='raised':
    while q!=fixed and q>=0 and len(path)<base.size:path.append(q);q=int(recv.ravel()[q])
   examples.append(dict(kind=kind,cell_yx=list(map(int,divmod(int(i),w))),minimum_change_m=float(need[i]),actual_change_m=float(delta.ravel()[i]),held_limiter_yx=list(map(int,divmod(fixed,w))) if fixed>=0 else None,held_height_m=float(base.ravel()[fixed]) if fixed>=0 else None,held_core=int(core.ravel()[fixed]) if fixed>=0 else None,held_source_owner=int(owner.ravel()[fixed]) if fixed>=0 else None,path_edges=len(path) if kind=='raised' else None))
 vals={name:dict(cells=int(np.sum(v[ids]>1e-7)),max_m=float(v[ids].max()) if len(ids) else 0,rms_m=float(np.sqrt(np.mean(v[ids]**2))) if len(ids) else 0) for name,v in [('minimum_raise',raised),('minimum_lower',lowered)]}
 rows.append(dict(id=p['reference_id'],mutable_cells=len(ids),bounds=vals,examples=examples))
# Required fixed inlet edges quantify the legacy receiver constraint separately.
fixed_in=~free.ravel()[edges[:,0]]&free.ravel()[edges[:,1]];e=edges[fixed_in];conflict=np.maximum(pre.ravel()[e[:,1]]-base.ravel()[e[:,0]]+drops[fixed_in],0)
top=np.argsort(conflict)[-12:][::-1];inlets=[dict(fixed_yx=list(map(int,divmod(int(e[j,0]),w))),free_yx=list(map(int,divmod(int(e[j,1]),w))),source_owner=int(owner.ravel()[e[j,1]]),required_lower_m=float(conflict[j])) for j in top]
result=dict(status='READ_ONLY_FIXED_ORDER_BOUND_ATTRIBUTION',comparisons=rows,fixed_inlet_edges=len(e),conflicting_fixed_inlet_edges=int(np.sum(conflict>1e-7)),worst_inlets=inlets,layouts=0,terrain_attempts=0,limitation='Bounds apply to the imposed forest, not all possible destination-preserving forests. A positive bound alone does not prove physical inevitability.')
with (out/'BOUNDS.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print('Saved fixed-order bounds and limiting held sample identities',flush=True)
