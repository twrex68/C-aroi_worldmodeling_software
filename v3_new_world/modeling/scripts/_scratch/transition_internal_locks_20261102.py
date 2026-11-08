"""Measure numerical locks inside approved native union; no changed heights.
REUSE CHECK: S21 conservative support, S23 approved edge subset, unchanged
native union and accepted cores. New author policy distinguishes internal
fitting locks from authored features; no new tributary/corridor is adopted.
"""
import os,json,hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage
import l3_source_support_v23 as S
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'transition_internal_locks_20261102';work=ev/'_w_transition_internal_locks_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
q=read(ev/'transition_connected_support_20261102/READBACK.json')
with np.load(ev/'transition_support_20261102/native_support.npz') as d:native={k:d[k] for k in d.files}
with np.load(ev/'transition_connected_support_20261102/support.npz') as d:a={k:d[k] for k in d.files}
conservative,cq=S.prepare_fine_support(native,G.sheet_geom('lp'),q['frame'],12,6)
eligible=(conservative['editable']|a['approved_edge_extension'])&a['valid']&~a['source_protected']&~a['water']&(a['core_owner']==0)
released=eligible&~a['editable'];assert not np.any(a['editable']&~eligible)
assert not np.any(released&~conservative['editable'])
groups={}
for name,mask in [('current',a['editable']),('whole_native_union',eligible)]:
 lab,n=ndimage.label(mask,np.ones((3,3),bool));_,four=ndimage.label(mask)
 distance=ndimage.distance_transform_edt(mask)*25
 groups[name]=dict(cells=int(mask.sum()),components_eight=n,components_four=four,distance_to_held_m_percentiles=np.percentile(distance[mask],[0,10,50,90,100]).tolist())
source=ev/'transition_feature_binding_20261102/READBACK.json';field=root/'v3_new_world/modeling/intermediates/rf1/uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz'
fg=G.sheet_geom('lp',frame=q['frame']);ng=G.sheet_geom('lp');y,x=np.nonzero(released);la,lo=fg.latlon(y,x);ny,nx=ng.inverse(la,lo);iy=np.floor(ny).astype(int);ix=np.floor(nx).astype(int)
points=np.unique(np.concatenate([np.column_stack((iy+dy,ix+dx)) for dy in (0,1) for dx in (0,1)]),axis=0);fields={}
with np.load(field) as z:
 for key in ('source_cls','protect','outlets','source_design_fixed','source_fixed_bank','source_valley_active','source_selected_water','source_water_feature_id','pass_col','canyon_trunk','region_id','lone_target'):
  v,c=np.unique(z[key][points[:,0],points[:,1]],return_counts=True);fields[key]={str(k.item()):int(n) for k,n in zip(v,c)}
with np.load(root/'v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz') as z:
 for key in ('valley_id','corridor_id','lake_id'):
  v,c=np.unique(z[key][points[:,0],points[:,1]],return_counts=True);fields[key]={str(k.item()):int(n) for k,n in zip(v,c)}
result=dict(status='NUMERICAL_INTERIOR_LOCK_CENSUS_NOT_RELEASE_OR_SHAPING',groups=groups,additional_interior_cells=int(released.sum()),new_edge_cells_beyond_approved_subset=0,unchanged_edge_subset_cells=int(a['approved_edge_extension'].sum()),native_union_cells=int(native['basin'].sum()),released_native_points=len(points),fields=fields,frame_cells=int(eligible.size),accepted_core_cells=int((a['core_owner']>0).sum()),layouts=0,terrain_attempts=0,limitations=['Read-only census, no support or height fields saved or adopted.','Full source-context coverage and reviewed support still required before a fit.'])
with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result),flush=True)
