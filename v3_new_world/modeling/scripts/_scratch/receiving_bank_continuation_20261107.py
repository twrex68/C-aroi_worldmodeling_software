"""Read-only continuation of connected_bank_water_inventory_20261107.
REUSE CHECK: F125 accepted soft profiles, saved measured bank sections,
F122 course endpoints and source26 target geometry; no new routing model.
Only diagnose source coverage and geometry. No Earth reconstruction or bed.
"""
from pathlib import Path
import json, os, hashlib, contextlib
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_bank_continuation_20261107';work=ev/'_w_rbc_20261107';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 ledger=read(ev/'repair25_approved_cycle_20261101.json');step=ledger['production_focused_plan_20261106']['connected_adaptation']['receiving_correction']['bank_water_qualification'];assert step['profile_review']['approved']
 prop=ev/'production_receiving_arrangement_20261107';comp=read(prop/'COMPOSITION.json');inputs=read(prop/'INPUTS.json');course=comp['receiving_context'];unit=next(u for u in comp['units'] if u['parent_unit']<0);entry=next(e for e in inputs['references'] if e['id']==unit['reference_id'])
 for k in ('grid','binding','routing'):assert sha(entry[k])==entry[k+'_sha256']
 with np.load(entry['grid']) as f:z=f['height_m']
 with np.load(entry['binding']) as f:eligible=f['eligible']
 with np.load(entry['routing']) as f:receivers=f['receivers']
 with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:water=f[unit['reference_id']+'_mapped_water']
 known=eligible&~water&np.isfinite(z);safe=ndimage.binary_erosion(known,np.ones((3,3),bool));path=np.asarray(course['source_yx']);end=np.array(divmod(course['first_unavailable_source_index'],z.shape[1]));window=np.s_[end[0]-1:end[0]+2,end[1]-1:end[1]+2]
 route=[];node=int(course['first_unavailable_source_index']);seen=set()
 while node>=0 and node not in seen:
  seen.add(node);yy,xx=divmod(node,z.shape[1]);route.append([yy,xx,bool(known[yy,xx]),bool(safe[yy,xx]),bool(water[yy,xx]),bool(eligible[yy,xx])]);node=int(receivers.ravel()[node])
 # Endpoint continuation is ONLY a source inventory, not authorization to
 # sample water surfaces or reconstruct unseen beds along that route.
 pp=ev/'connected_soft_profile_20261107_r2/profile_guidance.npz';assert sha(pp)==step['profile_payload_sha256']
 with np.load(pp) as f:raw=f['receiving_raw_m'];soft=f['receiving_soft_m'];dist=f['receiving_distance_m']
 with np.load(ev/'connected_bank_water_inventory_20261107/receiving_bank_observations.npz') as f:sections=f['height_m']+unit['datum_shift_m'];observed=f['known'];offset=f['offset_m'];target=f['target_local_yx'];tw=f['target_window_yxyx']
 assert len(raw)==len(path)==len(sections)
 # Reverse running maxima give a zero-flow geometric lower bound to cross
 # known downstream sills. This is neither water depth nor a terrain edit;
 # an unknown downstream stage can raise it, while lateral bypass can lower it.
 reports=[]
 for name,bed in [('raw_source',raw),('accepted_soft_guide',soft)]:
  head=np.maximum.accumulate(bed[::-1])[::-1];depth=head-bed;closed=[];unknown=[];widths=[]
  for i,h in enumerate(head):
   mid=len(offset)//2;ends=[];missing=False
   for direction in (-1,1):
    q=mid
    while 0<=q<len(offset) and observed[i,q] and sections[i,q]<=h:q+=direction
    if not 0<=q<len(offset) or not observed[i,q]:missing=True
    ends.append(q)
   if missing:unknown.append(i)
   else:closed.append(i);widths.append(float(offset[ends[1]]-offset[ends[0]]))
  reports.append(dict(profile=name,maximum_known_sill_head_m=float(depth.max()),anchor_known_sill_head_m=float(depth[0]),nodes_below_downstream_sill=int((depth>1e-7).sum()),section_closure_count=len(closed),section_censored_indices=unknown,section_width_m_quantiles=np.quantile(widths,[0,.5,1]).tolist() if widths else [],actual_water_routed=False))
 obs=ev/'production_receiving_observations_20261107/target_guidance.npz'
 with np.load(obs) as f:base=f['baseline_m'];valid=f['valid'];fixed=f['authored_fixed'];allowed=f['adaptation_allowed']
 baseline=ndimage.map_coordinates(base,target.T,order=1,mode='nearest',prefilter=False);centre=np.rint(target).astype(int);course_fixed=fixed[tuple(centre.T)]
 r=dict(status='RECEIVING_SOURCE_END_AND_BANK_DIAGNOSIS_NOT_HYDRAULIC_PASS',accepted_profile_sha256=sha(pp),source_end=dict(last_known_yx=path[-1].tolist(),first_unavailable_yx=end.tolist(),first_unavailable_centre_known=bool(known[tuple(end)]),stencil_unknown_cells=int((~known[window]).sum()),stencil_water_cells=int(water[window].sum()),stencil_outside_eligibility_cells=int((~eligible[window]).sum()),first_censoring_distance_m=float(dist[-1]),remaining_source_route_nodes=len(route),remaining_known_centres=sum(r[2] for r in route),remaining_mapped_water_centres=sum(r[4] for r in route),remaining_outside_eligibility_centres=sum(not r[5] for r in route),route_ends_cycle=node>=0),profile_geometry=reports,target_context=dict(window_yxyx=tw.tolist(),physical_anchor_local_yx=centre[0].tolist(),last_observed_course_global_yx=(target[-1]+[tw[0],tw[2]]).tolist(),placeholder_minus_guide_range_m=[float((baseline-soft).min()),float((baseline-soft).max())],placeholder_minus_guide_at_end_m=float(baseline[-1]-soft[-1]),authored_fixed_course_nodes=int(course_fixed.sum()),all_course_editable_except_anchor=bool(np.all((allowed|fixed)[tuple(centre.T)]))),terrain_attempts=0,layouts=0,limitations=['Static sill envelope is a geometric screening bound, not water quantity, hydraulic stage, pond approval or whole-valley closure.','Cross-section closure is not two-dimensional connected-bank containment.','Existing measured lateral sections are not a new fitted Cëaroi surface.','Placeholder endpoint heights and source-route continuation are not authored obligations.','Actual water/forcing/geometry must be assessed on the corrected terrain; it cannot be certified on unintegrated gradients.'])
 with (out/'READBACK.json').open('x') as f:json.dump(r,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(r),flush=True)
