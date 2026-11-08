"""Independent readback of saved receiving geometry; no new field/terrain.
Reuse saved sections and F125 accepted profile. Correctly distinguish a
dry section centre from evidence of two wet banks on the same surface.
"""
from pathlib import Path
import json,os,hashlib,contextlib
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'receiving_continuation_readback_20261107';work=ev/'_w_rcr_20261107';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 prior=read(ev/'receiving_bank_continuation_20261107/READBACK.json');comp=read(ev/'production_receiving_arrangement_20261107/COMPOSITION.json');unit=next(u for u in comp['units'] if u['parent_unit']<0)
 with np.load(ev/'connected_soft_profile_20261107_r2/profile_guidance.npz') as f:raw=f['receiving_raw_m'];soft=f['receiving_soft_m']
 with np.load(ev/'connected_bank_water_inventory_20261107/receiving_bank_observations.npz') as f:z=f['height_m']+unit['datum_shift_m'];known=f['known'];offset=f['offset_m']
 rows=[]
 for name,bed in [('raw_source',raw),('accepted_soft_guide',soft)]:
  head=np.array([max(bed[i:]) for i in range(len(bed))]);saved=next(x for x in prior['profile_geometry'] if x['profile']==name);assert float((head-bed).max())==saved['maximum_known_sill_head_m'];mid=len(offset)//2;dry=z[:,mid]>head;wet=~dry;closed=0;censored=0
  for i in np.flatnonzero(wet):
   ok=True
   for direction in (-1,1):
    q=mid
    while 0<=q<len(offset) and known[i,q] and z[i,q]<=head[i]:q+=direction
    ok &= bool(0<=q<len(offset) and known[i,q])
   closed+=int(ok);censored+=int(not ok)
  rows.append(dict(profile=name,maximum_known_sill_head_m=float((head-bed).max()),anchor_known_sill_head_m=float(head[0]-bed[0]),source_section_dry_centres=int(dry.sum()),wet_source_sections_bounded_on_both_sides=closed,wet_source_sections_censored=censored,one_consistent_bed=name=='raw_source',actual_hydraulic_admission=False))
 ledger=read(ev/'repair25_approved_cycle_20261101.json');accepted=ledger['profile_repair_review'];paths=[(root/accepted['surface'],accepted['surface_sha256']),(ev/'connected_soft_profile_20261107_r2/profile_guidance.npz',prior['accepted_profile_sha256']),(ev/'production_connected_fit_20261107/fitted.npz','8c7a77ce12e51c8995958afd32b0eee9d9dfc25fd5bd066cf42e795e3279301d')]
 for path,want in paths:
  with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==want
 r=dict(status='RECEIVING_DIAGNOSIS_READBACK_PASS_HYDRAULIC_GATE_OPEN',profiles=rows,accepted_profile_pilot_and_prior_fit_unchanged=True,source_crop_not_water_causes_stop=prior['source_end']['stencil_water_cells']==0 and prior['source_end']['stencil_outside_eligibility_cells']==3,placeholder_receiving_conflict_m=prior['target_context']['placeholder_minus_guide_at_end_m'],only_anchor_fixed_on_course=True,terrain_attempts=0,layouts=0,correction_to_initial_report='Initial section_closure_count includes dry centre cases; it must not be used as a bank pass. Soft profile and original lateral sections are different surfaces. No interpolated cross-section or new terrain was created.',next_production_action='Prepare a connected Cearoi receiving join using approved dry contexts; do not continue the Earth path outside its approved footprint or freeze the 18.63m higher placeholder. F126 can carry accepted profile evidence softly; actual two-dimensional banks and water need the resulting bed and independent checks.')
 with (out/'READBACK.json').open('x') as f:json.dump(r,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(r),flush=True)
