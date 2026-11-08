"""Prepare the proposed single-grid source/control field, not terrain.
REUSE CHECK: source26 uses source23's bounded fine-support reader unchanged;
the existing complete parent native support and single-grid receipt provide
geometry, source controls and floor provenance. No pilot resampling, GIS
selection, erosion, seed shaping or invented bank-width classifier.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_single_support_20261103';work=ev/'_w_psupport_20261103'
out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
import numpy as np
import l3_source_support_v26 as S
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 ledger=read(ev/'repair25_approved_cycle_20261101.json')
 assert ledger['production_receiving_plan']['exact_pilot_embedding_required'] is False
 src=ev/'tributary_inventory_20261031_v3';receipt=read(src/'TRIBUTARY.json')
 assert sha(src/'native_support.npz')==receipt['payload_sha256']
 grid=read(ev/'production_single_grid_20261103_r3/READBACK.json')
 chosen=next(r for r in grid['candidate_frames'] if r['id']=='parent_tributary')
 frame=chosen['frame'];assert frame['H']*frame['W']<=ledger['cell_cap']
 with np.load(src/'native_support.npz') as d:native={k:d[k] for k in d.files}
 support,q=S.prepare_fine_support(native,G.sheet_geom('lp'),frame,12,6,chunk_rows=48)
 assert support['valid'].all() and not support['source_protected'].any() and not support['water'].any()
 assert q['complete_native_basin_cells']==receipt['native_basin_cells']
 # A coarse basin is an analysis locator, never a new immutable boundary.
 # Deliberately omit inherited 'held'/'editable' arrays from this proposal.
 saved=dict(baseline_m=support['baseline_m'],minimum_m=support['minimum_m'],valid=support['valid'],
            native_basin_locator=support['basin_touch'],authored_protected=support['source_protected'],water=support['water'])
 path=out/'read_support.npz'
 with path.open('xb') as f:np.savez_compressed(f,**saved);f.flush();os.fsync(f.fileno())
 with np.load(path) as d:
  assert set(d.files)==set(saved)
  for key,value in saved.items():assert np.array_equal(d[key],value,equal_nan=True)
 ay,ax=frame['anchor_yx'];accepted=ledger['profile_repair_review'];surface=root/accepted['surface']
 assert sha(surface)==accepted['surface_sha256']
 q.update(status='PROPOSED_SINGLE_GRID_CONTROL_FIELD_REVIEW_PENDING',payload_sha256=sha(path),
  parent_native_payload_sha256=receipt['payload_sha256'],parent_native_area_km2=receipt['area_km2'],
  native_basin_is_locator_not_frozen_boundary=True,held_or_editable_mask_published=False,
  anchor_latlon=grid['anchor_latlon'],anchor_yx=frame['anchor_yx'],retained_physical_anchor_height_m=grid['anchor_height_m'],
  interpolated_baseline_anchor_height_m=float(support['baseline_m'][ay,ax]),
  anchor_height_not_applied=True,accepted_pilot_sha256=accepted['surface_sha256'],
  native_read_controls=chosen['native_read_controls'],
  natural_banks_complete=False,editable_extent_approved=False,terrain_admitted=False,
  source_producer_sha256=sha(S.__file__),layouts=0,terrain_attempts=0,
  limitations=['This coarse interpolation carries controls only; it is not fine terrain or an accepted smooth seed.',
   'Two native samples around the bounds are numerical read support, not a prescribed or proven geomorphic bank width.',
   'All six accepted GIS references and matched final morphology/novelty checks remain mandatory.',
   'Actual bank extent, cross-section continuation, editable polygon and actual-target fitting still require qualification.',
   'The accepted pilot is immutable evidence; old sample values are not pasted into this grid.'])
 with (out/'READBACK.json').open('x') as f:json.dump(q,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(q),flush=True)
