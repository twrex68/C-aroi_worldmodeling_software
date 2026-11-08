"""Actual-target fitting permission field; no changed terrain or Earth test.
REUSE CHECK: accepted single-support26 field and F108 holistic seed's two-cell
numerical stencil. That stencil is not authored geography or a finished seam.
"""
from pathlib import Path
import json,hashlib,os,contextlib
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_fitting_support_20261106';work=ev/'_w_pfs_20261106';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['production_focused_plan_20261106']['layout_amendment']['approved']
 src=ev/'production_single_support_20261103';r=read(src/'READBACK.json');assert sha(src/'read_support.npz')==r['payload_sha256']
 pilot=ledger['profile_repair_review'];assert sha(root/pilot['surface'])==pilot['surface_sha256']
 with np.load(src/'read_support.npz') as f:
  valid=f['valid'];protected=f['authored_protected'];water=f['water'];locator=f['native_basin_locator'];anchor_height=float(f['baseline_m'][tuple(r['anchor_yx'])])
 assert valid.all() and not protected.any() and not water.any()
 assert anchor_height==r['retained_physical_anchor_height_m']
 guard=np.zeros(valid.shape,bool);guard[:2]=True;guard[-2:]=True;guard[:,:2]=True;guard[:,-2:]=True
 authored=protected.copy();authored[tuple(r['anchor_yx'])]=True
 allowed=valid&~guard&~authored
 assert not np.any(allowed&authored) and allowed.sum()>locator.sum()
 path=out/'fitting_support.npz'
 with path.open('xb') as f:np.savez_compressed(f,adaptation_allowed=allowed,authored_fixed=authored,numerical_read_stencil=guard);f.flush();os.fsync(f.fileno())
 with np.load(path) as f:assert np.array_equal(f['adaptation_allowed'],allowed) and np.array_equal(f['authored_fixed'],authored) and np.array_equal(f['numerical_read_stencil'],guard)
 report=dict(status='PROPOSED_ACTUAL_TARGET_FITTING_SUPPORT_REVIEW_PENDING',source_control=str(src),source_control_sha256=r['payload_sha256'],payload_sha256=sha(path),frame=r['frame'],anchor_yx=r['anchor_yx'],anchor_latlon=r['anchor_latlon'],anchor_height_m=anchor_height,accepted_pilot_sha256=pilot['surface_sha256'],adaptation_allowed_cells=int(allowed.sum()),allowed_outside_parent_locator=int(np.sum(allowed&~locator)),authored_fixed_cells=int(authored.sum()),numerical_stencil_cells=int(guard.sum()),total_frame_cells=valid.size,terrain_attempts=0,layouts=0,physical_steps=0,heights_changed=0,terrain_admitted=False,natural_banks_qualified=False,actual_fit_active_unknowns_qualified=False,limitations=['Permission/support is not a requirement to change every allowed cell or to solve the whole frame simultaneously.','No inherited coarse receiver, parent divide or placeholder height becomes an authored constraint.','The numerical outer stencil is not a natural boundary; no final seam or external drainage closure is approved.','New support field needs review before placement uses it; banks and receiving continuation must be demonstrated on the new landforms.','Actual solver state must satisfy32GiB; previous12.46M-active-node qualification does not qualify all47.4M as simultaneous unknowns.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(report),flush=True)
