"""Measure local adverse relief; summed uphill motion is not cut depth.
Reuse the saved known receiving course; no new terrain or guidance.
"""
from pathlib import Path
import json,hashlib,os
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'production_receiving_course_overlap_20261107';out=ev/'production_receiving_relief_audit_20261107';work=ev/'_w_prra_20261107';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
with (src/'known_course.npz').open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==read(src/'READBACK.json')['course_payload_sha256']
with np.load(src/'known_course.npz') as f:z=f['height_m'];d=f['distance_m'];native=f['source_yx']
comp=read(ev/'production_receiving_arrangement_20261107/COMPOSITION.json');assert np.array_equal(native,np.array(comp['receiving_context']['source_yx']))
downmin=np.minimum.accumulate(z);upmax=np.maximum.accumulate(z[::-1])[::-1];adverse=z-downmin;envelope=upmax-downmin
report=dict(status='RAW_RECEIVING_PROFILE_DIAGNOSTIC_NO_TERRAIN',course_nodes=len(z),course_length_m=float(d[-1]),net_fall_m=float(z[0]-z[-1]),summed_uphill_motion_m=float(np.maximum(np.diff(z),0).sum()),maximum_local_adverse_rise_m=float(adverse.max()),envelope_width_m_quantiles=np.quantile(envelope,[0,.5,.9,.95,1]).tolist(),largest_local_adverse_rise_distance_m=float(d[np.argmax(adverse)]),terrain_attempts=0,layouts=0,limitations=['Summed uphill motion is not maximum barrier height or a required terrain cut.','Monotonic envelopes are diagnostics only; raw bed undulations may be real or DEM artefacts.','No smoothing method, new interpretation of permitted sinks or water surface has been adopted.'])
with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(report),flush=True)
