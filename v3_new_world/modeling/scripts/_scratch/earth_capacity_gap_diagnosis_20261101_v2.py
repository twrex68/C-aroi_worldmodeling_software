"""Separate authored capacity from capacity consumed by greedy grafts.
REUSE CHECK: F59 exact forest bounds, saved S19 domain and F65 source duties.
No terrain solve, render, discarded payload or change to author controls.
"""
import os,json,time
from pathlib import Path
import numpy as np
from numba import njit
import l3_plains_stage_v65 as F
import cearoi_route_v3 as R
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'capacity_gap_diagnosis_20261101_r2';out.mkdir();start=time.perf_counter()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));cfg=read(ev/'all_rows_profile_20261101/profile.json');src=ev/'target_source_relief_20261101_r4'
with np.load(cfg['source']) as d:b=d['baseline_m'].astype(float);valid=d['valid']
with np.load(cfg['guard']) as d:free=d['allowed'];r0=d['receivers']
with np.load(src/'placement/placement.npz') as d:r1=d['prescribed_target_receivers'];required=d['required_source_drops_m'];owners=d['node_owner']
with np.load(src/'assembly/source_context.npz') as d:covered=d['context_owner']>0;proposal=b+d['source_texture_m']
missing=free&~covered;req0=np.where(free,0,required)
@njit(cache=False)
def lower_bound(base,free,receiver,order,drop):
 low=base.copy()
 for j in range(len(order)-1,-1,-1):
  i=order[j]
  if free[i]:low[i]=low[receiver[i]]+drop[i]
 return low
records=[];capacities=[]
for name,r,req in [('authored_before_grafts',r0,req0),('after_reserved_source_relief',r1,required)]:
 order,ok=njit(cache=False)(R.kahn_order.py_func)(r.ravel(),valid.ravel());assert ok
 upper,headroom,worst,depth=F._earth_forest_bounds(b.ravel(),free.ravel(),r.ravel(),order,0.,req.ravel());lower=lower_bound(b.ravel(),free.ravel(),r.ravel(),order,req.ravel());cap=(upper-lower).reshape(b.shape);capacities.append(cap)
 records.append(dict(case=name,fixed_headroom_m=float(headroom),worst_fixed_node=int(worst),maximum_free_path_edges=int(depth),missing_capacity_percentiles_m=np.percentile(cap[missing],[0,5,50,95,100]).tolist(),missing_cells_below_1m=int(np.sum(missing&(cap<1.))),missing_cells_below_10m=int(np.sum(missing&(cap<10.)))))
try:z,e,d,proof=F.prescribed_forest_witness(b,proposal,valid,free,r1,minimum_edge_drop_m=required)
except ValueError as error:z=None;proof=dict(status='WITNESS_REJECTED',error=str(error))
ids=np.flatnonzero(missing);y,x=np.divmod(ids,b.shape[1]);remaining=capacities[1][missing];before=capacities[0][missing]
result=dict(status='GREEDY_CAPACITY_GAP_DIAGNOSIS_NOT_TERRAIN',missing_cells=int(missing.sum()),missing_share=float(missing.sum()/free.sum()),missing_bbox_yxyx=[int(y.min()),int(y.max()+1),int(x.min()),int(x.max()+1)],capacity_cases=records,median_capacity_consumed_m=float(np.median(before-remaining)),forest_proof=proof,feasible_witness_available=z is not None,seconds=time.perf_counter()-start,interpretation='Missing donor support is not evidence that authored geography is impossible; compare pre-graft and post-graft headroom. Retained source constraints are an algorithmic allocation, not new canon.')
if z is not None:
 assert np.array_equal(z[~free],b[~free],equal_nan=True)
 with (out/'witness.npz').open('xb') as f:np.savez_compressed(f,witness=z,edges=e,drops=d);f.flush();os.fsync(f.fileno())
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result),flush=True)
