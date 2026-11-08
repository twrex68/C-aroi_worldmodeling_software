"""Actual-target read-only continuation of production_bank_coverage_20261103.
REUSE CHECK: saved native/control inventories, geometry3, interface census.
No Earth-gap matching, terrain modification, bank-width rule or new router.
"""
from pathlib import Path
import json, hashlib, os, contextlib
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_bank_coverage_20261106';work=ev/'_w_pbc_20261106';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['production_focused_plan_20261106']['layout_amendment']['approved']
 src=ev/'production_geography_review_20261103';receipt=read(src/'READBACK.json');assert sha(src/'native_inventory.npz')==receipt['inventory_sha256']
 control=ev/'production_single_support_20261103';cr=read(control/'READBACK.json');assert sha(control/'read_support.npz')==cr['payload_sha256']
 with np.load(src/'native_inventory.npz') as d:a={k:d[k] for k in d.files}
 z=a['height_m'];oy,ox=map(int,a['origin_yx']);h,w=z.shape;g=G.sheet_geom('lp');frame=cr['frame'];fg=G.sheet_geom('lp',frame=frame)
 yy,xx=np.indices(z.shape);lat,lon=g.latlon(yy+oy,xx+ox);fy,fx=fg.inverse(lat,lon);inside=(fy>=-.5)&(fy<frame['H']-.5)&(fx>=-.5)&(fx<frame['W']-.5)
 corners=np.array([[-.5,-.5],[-.5,frame['W']-.5],[frame['H']-.5,frame['W']-.5],[frame['H']-.5,-.5]])
 la,lo=fg.latlon(corners[:,0],corners[:,1]);native_corners=np.column_stack(g.inverse(la,lo))
 interfaces=read(ev/'production_receiving_interfaces_20261103/READBACK.json');rows=interfaces['all_receivers'];pi=interfaces['parent_index'];route=np.array([r['native_yx'] for r in rows],int)
 parent=rows[pi];confluence=interfaces['first_confluences_after_parent'][0];metric=g.geom_grid(np.arange(oy,oy+h),np.arange(ox,ox+w))
 r=a['receivers'].ravel();ids=np.flatnonzero(inside);dest=r[ids];send=ids[(dest>=0)&~inside.ravel()[np.maximum(dest,0)]]
 incoming=np.flatnonzero((~inside).ravel()&(r>=0)&inside.ravel()[np.maximum(r,0)])
 controls={k:{str(v.item()):int(n) for v,n in zip(*np.unique(a[k][inside],return_counts=True))} for k in ('protect','source_cls','source_design_fixed','source_selected_water','source_fixed_bank','source_valley_active','source_bank_active','pass_col','canyon_trunk','lone_target','region_id','partition_lake_id','partition_valley_id','partition_corridor_id','legacy_protection_bits','district','instance')}
 profiles=[]
 # Full saved native row/column profiles: no invented bank width or detected divide.
 for role,row in [('parent_cut',parent),('first_receiving_confluence',confluence)]:
  y,x=np.array(row['native_yx'])-[oy,ox]
  for axis in ('east_west','north_south'):
   py=np.full(w,y) if axis=='east_west' else np.arange(h);px=np.arange(w) if axis=='east_west' else np.full(h,x)
   steps=np.hypot(metric['gxy'][py,px],metric['gxx'][py,px]) if axis=='east_west' else np.hypot(metric['gyy'][py,px],metric['gyx'][py,px])
   dist=np.r_[0,np.cumsum(.5*(steps[1:]+steps[:-1]))];centre=x if axis=='east_west' else y;dist-=dist[centre]
   profiles.append(dict(role=role,axis=axis,native_yx=np.column_stack((py+oy,px+ox)).tolist(),distance_km=dist.tolist(),height_m=z[py,px].tolist(),inside_frame=inside[py,px].tolist(),protected=a['protect'][py,px].tolist()))
 qy,qx=(route-[oy,ox]).T;route_inside=inside[qy,qx];first_out=next((rows[i] for i in range(pi,len(rows)) if not route_inside[i]),None)
 np.savez_compressed(out/'coverage.npz',native_frame_mask=inside,native_frame_corners_yx=native_corners,receiving_route_yx=route,origin_yx=a['origin_yx'])
 report=dict(status='ACTUAL_TARGET_COVERAGE_DIAGNOSTIC_NOT_EDITABLE_SUPPORT_APPROVAL',source_hashes={str(src/'native_inventory.npz'):receipt['inventory_sha256'],str(control/'read_support.npz'):cr['payload_sha256']},frame=frame,native_frame_corners_yx=native_corners.tolist(),controls=controls,parent_cut=parent,first_receiving_confluence=confluence,receiving_route_first_outside_frame=first_out,route_nodes_inside_frame=int(route_inside.sum()),native_outgoing_contacts=len(send),native_incoming_contacts=len(incoming),outgoing_native_yx=(np.column_stack(np.divmod(send,w))+[oy,ox]).tolist(),incoming_native_yx=(np.column_stack(np.divmod(incoming,w))+[oy,ox]).tolist(),profiles=profiles,coverage_sha256=sha(out/'coverage.npz'),terrain_attempts=0,layouts=0,physical_steps=0,limitations=['Native profiles describe the inherited coarse control, not fine banks or authored channel geometry.','Full incoming catchment regeneration is not required merely to supply an external flow dependency.','A frame edge or pit count cannot certify natural receiving terrain.','Do not promote interpolated coarse flatness or receiver paths to fixed production geography.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps({k:v for k,v in report.items() if k not in ('profiles','outgoing_native_yx','incoming_native_yx')}),flush=True)
