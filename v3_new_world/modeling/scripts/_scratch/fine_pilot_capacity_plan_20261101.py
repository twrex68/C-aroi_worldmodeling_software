"""Read-only nested complete-tributary sizing; no fine terrain allocated.
REUSE CHECK: saved v3 whole-parent proof; E4 receivers/route-v3 order; source
support v19 plan_fine_frame and geometry v3. Existing parent/outlet unchanged.
"""
import os,json,hashlib,time
from pathlib import Path
import numpy as np
from numba import njit
import cearoi_erosion_v4 as E
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
import l3_source_support_v19 as S
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'tributary_inventory_20261031_v3';out=ev/'fine_pilot_capacity_plan_20261101';out.mkdir();started=time.perf_counter()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
record=json.loads((src/'TRIBUTARY.json').read_text());assert sha(src/'native_support.npz')==record['payload_sha256']
with np.load(src/'native_support.npz') as d:a={k:d[k] for k in d.files}
z=a['height'];basin=a['basin'];h,w=z.shape;oy,ox=a['origin_yx'];g=G.sheet_geom('lp',7572,8192)
geom=g.geom_grid(np.arange(h)+oy,np.arange(w)+ox);seed=np.zeros(z.shape,bool)
recv,_=njit(cache=False)(E.steepest_receivers.py_func)(z.astype(float).ravel(),seed.ravel(),*[geom[k].ravel() for k in ('gyy','gxy','gyx','gxx')],h,w,False)
order,acyclic=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool));assert acyclic
ids=np.flatnonzero(basin);cut=int(a['cut_yx'][0]*w+a['cut_yx'][1]);bf=basin.ravel();p=np.flatnonzero(recv>=0)
assert not np.any((~bf[p])&bf[recv[p]])
assert np.array_equal(ids[~bf[recv[ids]]],np.array([cut])) and np.all(recv[ids]>=0)
# Incoming completeness follows from the retained whole-parent proof. Every
# nested group is an upstream closure in the identical raw local stencil.
count=bf.astype(np.int64);area=np.where(basin,geom['area_km2'],0).ravel().copy()
yy,xx=np.indices(z.shape);ymin=yy.ravel().copy();ymax=ymin.copy();xmin=xx.ravel().copy();xmax=xmin.copy()
for p in order:
 q=recv[p]
 if bf[p] and q>=0 and bf[q]:
  count[q]+=count[p];area[q]+=area[p];ymin[q]=min(ymin[q],ymin[p]);ymax[q]=max(ymax[q],ymax[p]);xmin[q]=min(xmin[q],xmin[p]);xmax[q]=max(xmax[q],xmax[p])
assert count[cut]==record['native_basin_cells']
candidates=[]
for p in ids:
 if count[p]<2:continue
 py,px=divmod(int(p),w);dy,dx=g.step_at(py+int(oy),px+int(ox));hy,hx=[int(np.ceil(15/v))+2 for v in (dy,dx)]
 box=[int(ymin[p]+oy-hy),int(ymax[p]+oy+hy+1),int(xmin[p]+ox-hx),int(xmax[p]+ox+hx+1)]
 acquired=box[0]>=oy and box[1]<=oy+h and box[2]>=ox and box[3]<=ox+w
 if not acquired:continue
 frame=S.plan_fine_frame(g,box,.025,100_000_000) # metadata only; not a raised execution cap
 candidates.append(dict(cut_yx=[py+int(oy),px+int(ox)],native_cells=int(count[p]),area_km2=float(area[p]),frame=frame,frame_cells=frame['H']*frame['W'],estimated_basin_cells_25m=float(area[p]/.025**2)))
selected=[]
for cap in (10_000_000,12_000_000,16_000_000):
 choices=[c for c in candidates if c['frame_cells']<=cap]
 if not choices:continue
 best=max(choices,key=lambda c:(c['area_km2'],-c['frame_cells']));py,px=best['cut_yx'];p=(py-int(oy))*w+px-int(ox)
 # Independent reverse graph traversal for each proposed group, plus its
 # exact untouched continuation to the original parent cut.
 upstream={int(i):[] for i in ids}
 for i in ids:
  q=int(recv[i])
  if q in upstream:upstream[q].append(int(i))
 found=set();queue=[int(p)]
 while queue:
  i=queue.pop();assert i not in found;found.add(i);queue.extend(upstream[i])
 assert len(found)==best['native_cells'];path=[];i=int(p)
 while i!=cut:
  assert i not in path and bf[i];path.append(i);i=int(recv[i])
 path.append(cut)
 selected.append(dict(planning_cap=cap,**best,independent_upstream_cells=len(found),unchanged_path_to_parent_cut_yx=[[int(i//w+oy),int(i%w+ox)] for i in path]))
parent=S.plan_fine_frame(g,record['native_support_bbox'],.025,100_000_000)
result=dict(status='READ_ONLY_DOMAIN_CAPACITY_PLAN_NOT_SELECTED_TERRAIN',parent_frame=parent,parent_frame_cells=parent['H']*parent['W'],whole_parent_cells=int(basin.sum()),candidates_count=len(candidates),options=selected,parent_record_sha256=sha(src/'TRIBUTARY.json'),parent_payload_sha256=record['payload_sha256'],script_sha256=sha(Path(__file__)),seconds=time.perf_counter()-started,limitations=['Coarse raw topology only; actual 25m ownership/transfer/support must qualify before shaping.','15km inherited collar retained for sizing, not claimed sufficient for a global solver.','No source placement, target array, full parent rebuild or changed accepted outlet.','Metadata sizing to 100M cells is not execution authority.'])
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result),flush=True)
