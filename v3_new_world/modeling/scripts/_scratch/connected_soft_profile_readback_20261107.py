"""Verify saved connected guide against original GIS and registered geometry.
Reuse the completed arrays after the driver's final log serialization failure;
the failure remains recorded. No profile or terrain is recomputed here.
"""
from pathlib import Path
import json,hashlib,os,contextlib
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'connected_soft_profile_20261107';out=ev/'connected_soft_profile_readback_20261107';work=ev/'_w_cspr_20261107';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 rep=read(src/'READBACK.json');assert sha(src/'profile_guidance.npz')==rep['payload_sha256'];comp=read(ev/'production_receiving_arrangement_20261107/COMPOSITION.json');rows=[]
 with np.load(src/'profile_guidance.npz') as f:p={k:f[k] for k in f.files}
 with np.load(ev/'river_profile_qualification_20261107/profiles.npz') as f:o={k:f[k] for k in f.files}
 for u in comp['units']:
  key=u['reference_id'];expected=o[key+'_raw_m']+u['datum_shift_m'];actual=p[key+'_raw_m'];delta=actual-expected
  rows.append(dict(id=key,changed_registered_source_nodes=int((abs(delta)>1e-6).sum()),maximum_source_registration_change_m=float(abs(delta).max()),median_registration_difference_m=float(np.median(delta)),changed_indices=np.flatnonzero(abs(delta)>1e-6).tolist()))
 result=dict(status='SAVED_PROFILE_INPUT_IDENTITY_CHECK',source_report_sha256=sha(src/'READBACK.json'),references=rows,source_identity_pass=all(r['changed_registered_source_nodes']==0 for r in rows),original_failed_log_preserved=True,terrain_attempts=0,layouts=0)
 with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(result),flush=True)
