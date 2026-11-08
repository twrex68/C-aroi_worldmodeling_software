"""Read-only next-transition sizing; no terrain or source selection committed.
REUSE CHECK: fine_pilot_capacity_plan_20261101 (same native raw closure),
S21 nested_source_support and geometry3; accepted F75 retained candidate.
Enumerate complete adjacent native branches inside existing fine support.
This is scope evidence, not a fine-watershed or geomorphic acceptance proof.
"""
import os,json,hashlib,time
from pathlib import Path
import numpy as np
from scipy import ndimage
from numba import njit
import cearoi_erosion_v4 as E
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'transition_scope_plan_20261102';out.mkdir();started=time.perf_counter()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
src=ev/'tributary_inventory_20261031_v3';nr=read(src/'TRIBUTARY.json')
assert hashlib.sha256((src/'native_support.npz').read_bytes()).hexdigest()==nr['payload_sha256']
with np.load(src/'native_support.npz') as d:a={k:d[k] for k in d.files}
with np.load(ev/'fine_nested_source_20261101/native_support.npz') as d:old=d['basin'];assert np.array_equal(d['origin_yx'],a['origin_yx'])
q=read(ev/'fine_nested_source_20261101/QUALIFICATION.json');box=q['frame']['source_bounds_yxyx']
z=a['height'];h,w=z.shape;oy,ox=map(int,a['origin_yx']);g=G.sheet_geom('lp',7572,8192)
metric=g.geom_grid(np.arange(h)+oy,np.arange(w)+ox)
recv,_=njit(cache=False)(E.steepest_receivers.py_func)(z.astype(float).ravel(),np.zeros(z.size,bool),*[metric[k].ravel() for k in ('gyy','gxy','gyx','gxx')],h,w,False)
order,acyclic=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool));assert acyclic
ids=np.flatnonzero(a['basin']);bf=a['basin'].ravel();parents={int(i):[] for i in ids}
for p in ids:
 r=int(recv[p])
 if r in parents:parents[r].append(int(p))
near=ndimage.binary_dilation(old,np.ones((3,3),bool))&~old;opts=[]
for p in ids:
 if old.ravel()[p]:continue
 stack=[int(p)];found=[]
 while stack:
  u=stack.pop();found.append(u);stack.extend(parents[u])
 mask=np.zeros(z.shape,bool);mask.ravel()[found]=True
 if np.any(mask&old) or not np.any(mask&near):continue
 yy,xx=np.nonzero(mask)
 # Keep a native interpolation-stencil cell around the entire proposed branch.
 if yy.min()+oy<box[0]+1 or yy.max()+oy>=box[1]-1 or xx.min()+ox<box[2]+1 or xx.max()+ox>=box[3]-1:continue
 if np.any(mask&(a['held']|a['water']|(a['source_cls']!=12)|(a['district']!=6))):continue
 # Re-prove upstream closure against ALL retained native context, not just parent IDs.
 rr=np.flatnonzero(recv>=0)
 if np.any(~mask.ravel()[rr]&mask.ravel()[recv[rr]]):continue
 contacts=int(np.sum(mask[:-1]&old[1:])+np.sum(old[:-1]&mask[1:])+np.sum(mask[:,:-1]&old[:,1:])+np.sum(old[:,:-1]&mask[:,1:]))
 if not contacts:continue
 route=[];u=int(p);parent_cut=int(a['cut_yx'][0]*w+a['cut_yx'][1])
 while u!=parent_cut:
  assert u not in route and bf[u];route.append(u);u=int(recv[u])
 route.append(parent_cut)
 opts.append(dict(cut_yx=[int(p//w+oy),int(p%w+ox)],native_cells=len(found),area_km2=float(metric['area_km2'][mask].sum()),shared_native_cardinal_edges=contacts,bbox_yxyx=[int(yy.min()+oy),int(yy.max()+oy+1),int(xx.min()+ox),int(xx.max()+ox+1)],path_to_parent_cut_yx=[[int(v//w+oy),int(v%w+ox)] for v in route]))
opts.sort(key=lambda x:(-x['shared_native_cardinal_edges'],-x['area_km2']))
result=dict(status='READ_ONLY_ADJACENT_BRANCH_OPTIONS_NOT_AUTHORIZED',existing_frame=q['frame'],existing_basin_cells=int(old.sum()),options_count=len(opts),ranked_options=opts,selection_basis='Most shared native boundary first, then complete area; geometric enumeration, not terrain parameter tuning.',limitations=['Native topology only; actual 25m source coverage, fine divide/interface and complete route obligations require qualification.','No held context released, source footprint extended, field rendered, terrain attempt or new geological class.','An adjacent branch tests one shared boundary, not the entire stepped pilot perimeter.','Inherited fine frame fits 10M cells but solver work depends on unknowns and topology, not just frame size.'],seconds=time.perf_counter()-started,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),parent_payload_sha256=nr['payload_sha256'])
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(dict(status=result['status'],options=len(opts),top=opts[:3],seconds=result['seconds'])),flush=True)
