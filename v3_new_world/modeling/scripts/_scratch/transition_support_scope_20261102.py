"""Read-only scope/receiving-datum proof; no new terrain or admitted mask.
REUSE CHECK: S21 fine-support conservative footprint rule and guarded terminal
identities, F78 port census, existing accepted cores and source contexts.
"""
import os,json
from pathlib import Path
import numpy as np
from scipy import ndimage
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'transition_support_scope_20261102';work=ev/'_w_transition_support_scope_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
cfg=read(ev/'transition_retry_profile_20261102/profile.json')
with np.load(cfg['source']) as d:base=d['baseline_m'];valid=d['valid'];core=d['core_owner'];neighbor=d['neighbor'];touch=d['basin_touch'];protected=d['source_protected'];water=d['water']
with np.load(cfg['guard']) as d:free=d['allowed'];recv=d['receivers'];terminal=d['terminals']
with np.load(cfg['assembly']) as d:owner=d['context_owner']
with np.load(ev/'transition_projection_20261102/projection.npz') as d:pre=d['proposal']
with np.load(ev/'fine_nested_source_20261101/fine_source_support.npz') as d:oldedit=d['editable']
labels,n=ndimage.label(free,np.ones((3,3),bool));h,w=base.shape;results=[]
for label in range(1,n+1):
 mask=labels==label;ids=np.flatnonzero(mask.ravel());term=np.unique(terminal[mask]);assert len(term)==1
 yy,xx=np.divmod(ids,w);ports=[]
 for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
  ok=(yy+dy>=0)&(yy+dy<h)&(xx+dx>=0)&(xx+dx<w);p=ids[ok];q=p+dy*w+dx
  ok=valid.ravel()[q]&~free.ravel()[q]&(terminal.ravel()[q]==term[0]);ports.extend(q[ok])
 ports=np.unique(ports);minimum=float(base.ravel()[ports].min());premin=float(pre[mask].min());i=int(ids[np.argmin(pre.ravel()[ids])]);fixed=int(ports[np.argmin(base.ravel()[ports])])
 # This lower bound deliberately admits even re-entry ports. Restricting to
 # true exits can only raise it: no alternative internal tree defeats it.
 results.append(dict(component=label,cells=len(ids),source_units=np.unique(owner[mask]).tolist(),minimum_any_same_terminal_fixed_neighbor_m=minimum,minimum_placed_m=premin,unavoidable_raise_of_current_lowest_m=max(0,minimum-premin),lowest_yx=list(map(int,divmod(i,w))),lowest_fixed_yx=list(map(int,divmod(fixed,w))),fixed_core=int(core.ravel()[fixed]),fixed_source_owner=int(owner.ravel()[fixed]),all_fixed_neighbors=int(len(ports))))
# Pure footprint accounting: identify conservative all-four-corner omission.
# NOT permission to make the tested touched-footprint mask editable.
raw_union=oldedit|neighbor;collar=touch&~raw_union&valid&~protected&~water&(core==0)
expanded=free|collar;labs,nexpanded=ndimage.label(expanded,np.ones((3,3),bool))
rows=[]
for p in read(cfg['placement_readback'])['review_placements']:
 y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];same=(owner[sl]==p['unit_id'])&free[sl]
 rows.append(dict(id=p['reference_id'],components=np.unique(labels[sl][same]).tolist(),hypothetical_components=np.unique(labs[sl][same]).tolist()))
import l3_source_support_v21 as S
import cearoi_s12_sheet_geom_v3 as G
q=read(cfg['qualification']);g=G.sheet_geom('lp',frame=q['frame']);metric=g.geom_grid(np.arange(h),np.arange(w))
guarded,before,guard_proof=S.prepare_all_transfer_guards(base,valid,expanded,metric)
assert np.array_equal(before['terminals'],terminal) and not np.any(guarded&(core>0))
added=guarded&~free;coverage=np.zeros(base.shape,bool)
for p in read(cfg['context_record'])['placements']:
 y0,y1,x0,x1=p['bbox_yxyx'];coverage[y0:y1,x0:x1]=True
scope=dict(proposed_new_mutable_cells=int(added.sum()),proposed_total_mutable_cells=int(guarded.sum()),approx_added_km2=float(added.sum()*.025**2),core_cells_changed=0,uncovered_by_existing_context_bboxes=int(np.sum(added&~coverage)),guard=guard_proof,source_qualification='Bounding-box coverage is only a lead; actual sampled source support and datum alignment still require qualification.')
record=dict(scope=scope,status='READ_ONLY_SUPPORT_AND_DATUM_DIAGNOSIS',components=results,selected_source_components=rows,conservative_edge_collar_cells=int(collar.sum()),conservative_edge_collar_approx_km2=float(collar.sum()*.025**2),current_components=n,hypothetical_touch_components=nexpanded,hypothetical_editable_cells=int(expanded.sum()),hypothetical_mask_authorized=False,layouts=0,terrain_attempts=0,limitations=['Lowest fixed-neighbor bound applies to current footprint and placed datum; it is not an author-prescribed absolute Earth elevation.','Potential footprint collar is a diagnostic only; protected/core/water remain excluded.','Touching native support does not prove connected fine landforms, scientific source coverage or complete drainage support.'])
with (out/'READBACK.json').open('x') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(record),flush=True)

