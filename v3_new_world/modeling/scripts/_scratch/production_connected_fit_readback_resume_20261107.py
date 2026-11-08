"""Recover completed saved readback; do not repeat source/terrain computation.
The previous worker wrote every scientific result before final console JSON
encountered NumPy integers. Reproduce that reporting error and verify outputs.
"""
from pathlib import Path
import json,os,hashlib,traceback
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'production_connected_fit_readback_20261107';out=ev/'production_connected_fit_readback_resume_20261107';work=ev/'_w_pcfr_resume_20261107';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
r=read(src/'READBACK.json');assert sha(src/'comparisons.npz')==r['comparison_sha256']
assert sha(ev/'production_connected_fit_20261107/fitted.npz')==r['fit_sha256']
with np.load(src/'comparisons.npz') as f:
 z=f['fitted'];depth=f['spill_depth_m'];valid=f['valid'];owner=f['owner']
 assert float(depth.max())==r['maximum_spill_depth_m'] and int((depth>1e-7).sum())==r['cells_below_spill'] and np.isfinite(z[valid]).all()
 deepest=r['deepest_components'][0];deep=int(np.argmax(depth));coords=list(np.unravel_index(deep,z.shape));assert list(map(int,coords))==deepest['deepest_yx']
 try:json.dumps(dict(deepest_yx=coords))
 except TypeError as exc:
  assert 'int64' in str(exc)
  with (work/'reporting_error_reproduced.log').open('x') as f:traceback.print_exc(file=f)
 else:raise AssertionError('Prior final print failure was not reproduced')
 with np.load(ev/'production_connected_fit_20261107/fitted.npz') as original:assert np.array_equal(z,original['height_m'])
for row in r['references']:
 assert row['cells']==int((owner==[1,2,3,4,5,6][[x['id'] for x in r['references']].index(row['id'])]).sum())
report=dict(status='COMPLETED_SCIENTIFIC_READBACK_RECOVERED_REPORTING_FAILURE',source_readback=str(src/'READBACK.json'),source_readback_sha256=sha(src/'READBACK.json'),comparison_sha256=r['comparison_sha256'],original_failed_owner_preserved=True,diagnosis='NumPy int64 deepest_yx in final console print, after durable scientific outputs; reproduced exactly.',unchanged_saved_fit=True,no_recomputed_or_discarded_source_work=True,terrain_attempts=0,layouts=0)
with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(report),flush=True)
