"""Separate actual-grid sampling changes from fitting changes on saved courses.
Reuse the preceding course diagnostic and exact retained source cell means.
"""
from pathlib import Path
import json,os,hashlib
import numpy as np
from scipy.ndimage import map_coordinates
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'production_connected_adaptation_20261106_r3';samples=ev/'production_connected_sampling_20261107';out=ev/'production_connected_course_attribution_20261107';work=ev/'_w_pcca_20261107';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
comp=read(src/'COMPOSITION.json');inp=read(src/'INPUTS.json');prior=ev/'production_connected_course_diagnosis_20261107/READBACK.json'
with np.load(src/'branch_graph.npz') as f:recv=f['receivers'];uid=f['unit_ids']
with np.load(samples/'target_guidance.npz') as f:xy=f['graph_yx']
fit=ev/'production_connected_fit_20261107/fitted.npz';assert sha(fit)==read(prior)['fit_sha256']
with np.load(fit) as f:z=f['height_m']
after=map_coordinates(z,xy.T,order=1,prefilter=False);before=np.full(len(recv),np.nan);before[uid==0]=inp['anchor_height_m']
for u in comp['units']:
 p=samples/('source_%02d.npz'%u['unit_id']);assert sha(p)==read(p.with_suffix('.json'))['payload_sha256']
 with np.load(p) as f:q=f['sampled_m'][1:-1,1:-1]
 use=uid==u['unit_id'];before[use]=map_coordinates(q,xy[use].T,order=1,mode='constant',cval=np.nan,prefilter=False)+u['datum_shift_m']
assert np.isfinite(before).all()
p=np.flatnonzero(recv>=0);q=recv[p];a=before[p]-before[q];b=after[p]-after[q];reversed=(a>0)&(b<=0)
report=dict(status='SAMPLED_TO_FITTED_COURSE_CAUSE_SEPARATED',prior_diagnosis_sha256=sha(prior),fit_sha256=sha(fit),sampled_course_nodes_below_anchor=int((before<inp['anchor_height_m']).sum()),fitted_course_nodes_below_anchor=int((after<inp['anchor_height_m']).sum()),positive_sampled_edges_reversed_in_fit=int(reversed.sum()),per_reference=[dict(id=u['reference_id'],positive_sampled_edges_reversed_in_fit=int((reversed&(uid[p]==u['unit_id'])).sum())) for u in comp['units']],cross_source=[dict(unit=int(uid[i]),receiver_unit=int(uid[j]),sampled_drop_m=float(x),fitted_drop_m=float(y)) for i,j,x,y in zip(p[uid[p]!=uid[q]],q[uid[p]!=uid[q]],a[uid[p]!=uid[q]],b[uid[p]!=uid[q]])],terrain_attempts=0,layouts=0,limitations=['Point-interpolated courses diagnose mechanism; actual raw D8/Dinf determines hydraulic outcome.','Source proposal is guidance, not authored immutable route.'])
with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(report),flush=True)
