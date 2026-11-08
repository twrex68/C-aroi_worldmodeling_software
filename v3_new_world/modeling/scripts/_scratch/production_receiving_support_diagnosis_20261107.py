"""Reuse saved exact-cell samples to locate unsupported source stencils.
Read-only diagnosis; no recompute, reconstruction or altered acceptance gate.
"""
from pathlib import Path
import json,hashlib,os
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
src=ev/'production_receiving_sampling_20261107';proposal=ev/'production_receiving_arrangement_20261107';out=ev/'production_receiving_support_diagnosis_20261107';work=ev/'_w_prsd_20261107';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
comp=read(proposal/'COMPOSITION.json');inp=read(src/'INPUTS.json');report=read(src/'READBACK.json');assert sha(src/'target_guidance.npz')==report['payload_sha256']
with np.load(src/'target_guidance.npz') as f:d={k:f[k] for k in f.files}
missing=d['required']&~d['valid'];boundary=d['required']&~ndimage.binary_erosion(d['required'],np.ones((3,3),bool));components,n=ndimage.label(missing,np.ones((3,3),bool))
xy=d['target_xy_m'];points=np.column_stack(np.nonzero(missing));graphmask=np.zeros(missing.shape,bool);g=np.rint(d['graph_yx']).astype(int);graphmask[g[:,0],g[:,1]]=True;graphdistance=ndimage.distance_transform_edt(~graphmask,sampling=25.)
rows=[]
for y,x in points:
 support=[]
 for u in comp['units']:
  uid=u['unit_id']
  with np.load(src/('source_%02d.npz'%uid)) as f:sample=f['sampled_m']
  centre=sample[y+1,x+1];cross=np.array([centre,sample[y+1,x],sample[y+1,x+2],sample[y,x+1],sample[y+2,x+1]])
  support.append(dict(id=u['reference_id'],centre_finite=bool(np.isfinite(centre)),finite_cross_samples=int(np.isfinite(cross).sum())))
 rows.append(dict(yx=[int(y),int(x)],global_yx=[int(y+inp['window_yxyx'][0]),int(x+inp['window_yxyx'][2])],on_required_outer_margin=bool(boundary[y,x]),distance_to_selected_graph_m=float(graphdistance[y,x]),sources=support))
summary=dict(status='SAVED_SAMPLE_SUPPORT_DIAGNOSIS',source_sha256=report['payload_sha256'],missing_cells=int(missing.sum()),missing_components=n,missing_on_required_outer_margin=int((missing&boundary).sum()),all_missing_centres_have_a_measured_sample=all(any(v['centre_finite'] for v in r['sources']) for r in rows),cells=rows,terrain_attempts=0,layouts=0)
with (out/'READBACK.json').open('x') as f:json.dump(summary,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps({k:v for k,v in summary.items() if k!='cells'}),flush=True)
