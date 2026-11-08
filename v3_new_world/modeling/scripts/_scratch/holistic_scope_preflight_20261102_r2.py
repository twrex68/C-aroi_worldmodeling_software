"""Read-only compact complete-basin options; no carving or allocation.
REUSE CHECK: fine_pilot_capacity_plan's native closure, existing E4/route3,
support23 geometry. No imported scratch, new routing kernel or implicit halo.
"""
import os,json,hashlib
from pathlib import Path
import numpy as np
from numba import njit
import cearoi_erosion_v4 as E
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
import l3_source_support_v23 as S
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'tributary_inventory_20261031_v3';out=ev/'holistic_scope_preflight_20261102_r2';work=ev/'_w_holistic_scope_preflight_20261102_r2';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
record=read(src/'TRIBUTARY.json');assert sha(src/'native_support.npz')==record['payload_sha256']
with np.load(src/'native_support.npz') as d:a={k:d[k] for k in d.files}
z=a['height'];basin=a['basin'];h,w=z.shape;oy,ox=map(int,a['origin_yx']);g=G.sheet_geom('lp');geom=g.geom_grid(np.arange(h)+oy,np.arange(w)+ox)
recv,_=njit(cache=False)(E.steepest_receivers.py_func)(z.astype(float).ravel(),np.zeros(z.size,bool),*[geom[k].ravel() for k in ('gyy','gxy','gyx','gxx')],h,w,False)
order,acyclic=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool));assert acyclic
ids=np.flatnonzero(basin);bf=basin.ravel();cut=int(a['cut_yx'][0]*w+a['cut_yx'][1]);count=bf.astype(np.int64);area=np.where(basin,geom['area_km2'],0).ravel().copy()
yy,xx=np.indices(z.shape);ymin=yy.ravel().copy();ymax=ymin.copy();xmin=xx.ravel().copy();xmax=xmin.copy()
for p in order:
 q=recv[p]
 if bf[p] and q>=0 and bf[q]:
  count[q]+=count[p];area[q]+=area[p];ymin[q]=min(ymin[q],ymin[p]);ymax[q]=max(ymax[q],ymax[p]);xmin[q]=min(xmin[q],xmin[p]);xmax[q]=max(xmax[q],xmax[p])
assert count[cut]==record['native_basin_cells'];options=[]
for p in ids:
 if count[p]<2:continue
 py,px=divmod(int(p),w);dy,dx=g.step_at(py+oy,px+ox);box=[int(ymin[p]+oy),int(ymax[p]+oy+1),int(xmin[p]+ox),int(xmax[p]+ox+1)];frames={}
 for halo in (0.,2.,5.,15.):
  hy,hx=[int(np.ceil(halo/v)) for v in (dy,dx)];b=[box[0]-hy,box[1]+hy,box[2]-hx,box[3]+hx]
  if b[0]<oy or b[1]>oy+h or b[2]<ox or b[3]>ox+w:continue
  f=S.plan_fine_frame(g,b,.025,100_000_000);frames[str(halo)]=dict(cells=f['H']*f['W'],frame=f)
 if '0.0' not in frames:continue
 occupancy=area[p]/(.025**2*frames['0.0']['cells'])
 options.append(dict(cut_yx=[py+oy,px+ox],native_cells=int(count[p]),area_km2=float(area[p]),approx_bbox_occupancy=float(occupancy),bbox=box,halo_scenarios=frames))
# Report a Pareto frontier, not an adopted best physical boundary/halo.
eligible=[r for r in options if '5.0' in r['halo_scenarios'] and r['halo_scenarios']['5.0']['cells']<=10_000_000]
frontier=[];best=-1.
for r in sorted(eligible,key=lambda r:-r['area_km2']):
 if r['approx_bbox_occupancy']>best:frontier.append(r);best=r['approx_bbox_occupancy']
selected=[]
for minimum in (100.,200.,300.):
 choices=[r for r in eligible if r['area_km2']>=minimum]
 if choices:
  chosen=max(choices,key=lambda r:(r['approx_bbox_occupancy'],r['area_km2']))
  if chosen not in selected:selected.append(chosen)
selected.append(max(eligible,key=lambda r:r['area_km2']))
for r in selected:
 py,px=r['cut_yx'];p=(py-oy)*w+px-ox;found={p}
 for node in order[::-1]:
  if int(recv[node]) in found and bf[node]:found.add(int(node))
 assert len(found)==r['native_cells'];r['independent_upstream_cells']=len(found);path=[];node=p
 while node!=cut:
  assert node not in path and bf[node];path.append(node);node=int(recv[node])
 path.append(cut);r['route_to_parent_cut_yx']=[[int(n//w+oy),int(n%w+ox)] for n in path]
stats=[dict(D_m2_per_year=d,dt_years=20000,step_m=spacing,substeps=E.derive_diff_substeps(d,1.,20000,spacing/1000)) for d in (.002,.008) for spacing in (2000.,250.,25.)]
result=dict(status='HOLISTIC_SCOPE_METADATA_NOT_BOUNDARY_OR_PROCESS_APPROVAL',parent_area_km2=record['area_km2'],options_count=len(options),eligible_with_5km_scenario=len(eligible),pareto_options=selected,frontier_summary=[{k:r[k] for k in ('cut_yx','area_km2','approx_bbox_occupancy')} for r in frontier],diffusion_stability_screen=stats,source_native_sha256=record['payload_sha256'],existing_engine='cearoi_erosion_v7 delegates stability to v4',layouts=0,terrain_attempts=0,limitations=['5km is a reported sizing scenario only, not a selected halo or process context proof.','Existing raw drainage defines analysis basins, not prescribed fine channels or a final newly carved divide.','New boundary policy must include upstream support and receiving obligations; no frozen old source-demo core squares.','Substep counts predict workload structure, not measured runtime or physical parameter suitability.'])
with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(dict(options=len(options),frontier=[{k:r[k] for k in ('cut_yx','area_km2','approx_bbox_occupancy')} for r in selected],stability=stats)),flush=True)
