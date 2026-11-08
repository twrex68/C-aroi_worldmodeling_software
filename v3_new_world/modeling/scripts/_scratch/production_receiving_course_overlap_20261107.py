"""Read known downstream source context at the accepted physical cut.
Reuse F119 root identity, approved larger bank/routing/masks and actual mapped
grid. Diagnostic only: missing Earth observations stay unavailable, not rebuilt.
"""
from pathlib import Path
import json,hashlib,os
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'production_connected_adaptation_20261106_r3';out=ev/'production_receiving_course_overlap_20261107';work=ev/'_w_prco_20261107';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
comp=read(src/'COMPOSITION.json');inp=read(src/'INPUTS.json');u=next(u for u in comp['units'] if u['parent_unit']<0);e=next(e for e in inp['references'] if e['id']==u['reference_id'])
for key in ('grid','binding','routing'):assert sha(e[key])==e[key+'_sha256']
with np.load(e['grid']) as f:z=f['height_m']
with np.load(e['binding']) as f:eligible=f['eligible']
with np.load(e['routing']) as f:recv=f['receivers']
with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:wet=f[u['reference_id']+'_mapped_water']
safe=ndimage.binary_erosion(eligible&~wet,np.ones((3,3),bool));rotation=np.array(u['rotation']);shift=np.array(u['shift_yx']);root_native=(-shift)@rotation;cur=int(root_native[0]*z.shape[1]+root_native[1]);trail=[];seen=set();length=0.;lengths=[];reason=''
while cur>=0:
 if cur in seen:raise ValueError('Source routing cycle')
 seen.add(cur);y,x=divmod(cur,z.shape[1])
 if not safe[y,x]:reason='FIRST_UNAVAILABLE_DERIVATIVE_STENCIL';break
 trail.append(cur);lengths.append(length);q=int(recv.ravel()[cur])
 if q<0:reason='SOURCE_ROUTING_TERMINAL';break
 dy,dx=divmod(q,z.shape[1]);length+=25*np.hypot(dy-y,dx-x);cur=q
native=np.column_stack(np.divmod(np.array(trail),z.shape[1]));local=native@rotation.T+shift
sampling=ev/'production_connected_sampling_20261107';si=read(sampling/'INPUTS.json');y0,y1,x0,x1=si['window_yxyx'];ay,ax=inp['anchor_yx']
with np.load(sampling/'target_guidance.npz') as f:valid=f['valid'];target_xy=f['target_xy_m']
# Invert the same actual row geometry from the retained coordinate map.
row_y=target_xy[:,0,1];row_dx=np.diff(target_xy[:,:,0],axis=1).mean(1);dy=abs(float(np.diff(row_y).mean()));gy=ay+local[:,0]*25/dy;gx=ax+local[:,1]*25/np.interp(gy-y0,np.arange(len(row_dx)),row_dx)
iy,ix=np.rint(gy-y0).astype(int),np.rint(gx-x0).astype(int);inside=(iy>=0)&(ix>=0)&(iy<valid.shape[0])&(ix<valid.shape[1]);present=np.zeros(len(trail),bool);present[inside]=valid[iy[inside],ix[inside]]
first=np.flatnonzero(~present);first_missing=int(first[0]) if len(first) else None;known_height=z.ravel()[trail]+u['datum_shift_m'];bounds=[int(np.floor(gy.min())),int(np.ceil(gy.max()))+1,int(np.floor(gx.min())),int(np.ceil(gx.max()))+1]
report=dict(status='ROOT_RECEIVING_CONTEXT_DIAGNOSIS_NO_TERRAIN',reference_id=u['reference_id'],native_start_yx=root_native.tolist(),known_source_nodes=len(trail),known_source_course_length_m=float(lengths[-1]),stop_reason=reason,first_unavailable_source_index=cur if reason.startswith('FIRST') else None,first_missing_target_support_node=first_missing,known_course_before_target_support_ends_m=float(lengths[first_missing]) if first_missing is not None else None,known_height_at_anchor_m=float(known_height[0]),last_known_height_m=float(known_height[-1]),minimum_known_height_m=float(known_height.min()),full_known_course_target_bbox_yxyx=bounds,within_existing_approved_frame=bool(min(bounds)>=2 and bounds[1]<inp['frame']['H']-2 and bounds[3]<inp['frame']['W']-2),terrain_attempts=0,layouts=0,limitations=['The source course is guidance, not an authored required Cëaroi receiver route.','Raw source height/conditioned routing disagreements remain explicit; no missing water bed reconstructed.','Line coverage is not complete banks or a finished downstream receiving extent.'])
with np.load(src/'branch_graph.npz') as f:upstream_points=f['coordinates_yx'];upstream_units=f['unit_ids']
lookup={tuple(point):(i,int(uid)) for i,(point,uid) in enumerate(zip(upstream_points,upstream_units))}
overlaps=[dict(receiving_node=k,upstream_node=lookup[tuple(point)][0],upstream_unit=lookup[tuple(point)][1],distance_below_anchor_m=float(lengths[k])) for k,point in enumerate(local) if k and tuple(point) in lookup]
report['downstream_course_overlaps_proposed_upstream_nodes']=overlaps
report['downstream_course_overlap_count']=len(overlaps)
report['source_owner_along_known_receiving']=[]
with np.load(sampling/'target_guidance.npz') as f:own=f['owner']
for uid in np.unique(own[iy[present],ix[present]]):report['source_owner_along_known_receiving'].append(dict(unit_id=int(uid),cells=int(np.sum(own[iy[present],ix[present]]==uid))))
with (out/'known_course.npz').open('xb') as f:np.savez_compressed(f,source_yx=native,compound_yx=local,target_yx=np.column_stack((gy,gx)),distance_m=np.array(lengths),height_m=known_height);f.flush();os.fsync(f.fileno())
report['course_payload_sha256']=sha(out/'known_course.npz')
with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(report),flush=True)
