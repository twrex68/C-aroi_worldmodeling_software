"""Read-only source-course attribution after fitted-field drainage failure.
Reuse saved physical graph registration and source receipts; diagnostic point
interpolation changes no retained terrain. No drainage route is newly imposed.
"""
from pathlib import Path
import os,json,hashlib
import numpy as np
from scipy.ndimage import map_coordinates
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'production_connected_adaptation_20261106_r3';fit=ev/'production_connected_fit_20261107';out=ev/'production_connected_course_diagnosis_20261107';work=ev/'_w_pccd_20261107';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
comp=read(src/'COMPOSITION.json');inp=read(src/'INPUTS.json');r=read(fit/'READBACK.json');assert sha(fit/'fitted.npz')==r['payload_sha256']
with np.load(fit/'fitted.npz') as f:z=f['height_m']
with np.load(src/'branch_graph.npz') as f:g={k:f[k] for k in f.files}
with np.load(ev/'production_connected_sampling_20261107/target_guidance.npz') as f:xy=f['graph_yx']
height=map_coordinates(z,xy.T,order=1,mode='constant',cval=np.nan,prefilter=False);assert np.isfinite(height).all()
original=np.full(len(height),np.nan);original[comp['terminal_index']]=inp['anchor_height_m'];refs=[]
for u in comp['units']:
 e=next(e for e in inp['references'] if e['id']==u['reference_id']);assert sha(e['grid'])==e['grid_sha256']
 with np.load(e['grid']) as f:source=f['height_m']
 use=g['unit_ids']==u['unit_id'];idx=g['source_indices'][use];original[use]=source.ravel()[idx]+u['datum_shift_m'];assert len(idx)==len(np.unique(idx))
 refs.append(dict(id=u['reference_id'],retained_graph_nodes=int(use.sum()),source_nodes_repeated_within_unit=0,source_window_used_once=True))
recv=g['receivers'];p=np.flatnonzero(recv>=0);q=recv[p];rawdrop=original[p]-original[q];fitteddrop=height[p]-height[q];same=g['unit_ids'][p]==g['unit_ids'][q];cross=~same
records=[]
for u in comp['units']:
 use=(g['unit_ids'][p]==u['unit_id']);records.append(dict(id=u['reference_id'],edges=int(use.sum()),raw_positive_edges=int((use&(rawdrop>0)).sum()),positive_source_edges_reversed_by_fit=int((use&(rawdrop>0)&(fitteddrop<=0)).sum()),source_nonpositive_edges=int((use&(rawdrop<=0)).sum()),fitted_nonpositive_edges=int((use&(fitteddrop<=0)).sum()),maximum_reversed_drop_m=float(max(0.,-fitteddrop[use].min()))))
report=dict(status='COURSE_AND_SOURCE_REUSE_DIAGNOSIS_NO_TERRAIN_CHANGE',fit_sha256=r['payload_sha256'],graph_sha256=sha(src/'branch_graph.npz'),all_proposed_links=len(p),same_source_links=int(same.sum()),cross_source_links=int(cross.sum()),cross_source_drops=[dict(source_unit=int(g['unit_ids'][i]),receiver_unit=int(g['unit_ids'][j]),before_m=float(a),fitted_m=float(b)) for i,j,a,b in zip(p[cross],q[cross],rawdrop[cross],fitteddrop[cross])],reference_course_changes=records,source_reuse=refs,raw_proposed_nodes_below_anchor=int((original<inp['anchor_height_m']).sum()),fitted_proposed_nodes_below_anchor=int((height<inp['anchor_height_m']).sum()),minimum_fitted_course_height_m=float(height.min()),anchor_height_m=inp['anchor_height_m'],no_duplicate_donor_identity_in_current_patch=True,regional_repeat_admission=False,terrain_attempts=0,layouts=0,limitations=['Original source routes include conditioned GIS cells and are guidance, not surveyed authored rivers.','Point-interpolated course signs are diagnostic; actual D8/Dinf field checks govern hydraulics.','No repeated donor identity in one patch does not establish regional uniqueness or absence of recognizable source copying.'])
with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(report),flush=True)
