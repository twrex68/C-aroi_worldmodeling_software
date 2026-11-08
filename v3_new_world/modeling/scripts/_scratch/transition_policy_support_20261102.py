"""Apply author join policy inside the existing approved tributary footprint.
REUSE CHECK: S23 native eligibility and receiving guards; no new basin, source,
terrain solver or runner. Interior numerical locks yield to ordinary fitting;
accepted cores, explicit source protections and approved edge extent remain.
"""
import os,sys,json,hashlib,subprocess,contextlib
from pathlib import Path
import numpy as np
import l3_source_support_v23 as S
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'transition_policy_support_20261102';work=ev/'_w_transition_policy_support_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 q=read(ev/'transition_connected_support_20261102/READBACK.json')
 with np.load(ev/'transition_connected_support_20261102/support.npz') as d:a={k:d[k] for k in d.files if k!='_meta'}
 with np.load(ev/'transition_support_20261102/native_support.npz') as d:native={k:d[k] for k in d.files}
 with np.load(ev/'transition_connected_support_20261102/guard.npz') as d:expected=d['terminals']
 conservative,cq=S.prepare_fine_support(native,G.sheet_geom('lp'),q['frame'],12,6)
 old=a['editable'].copy();extra=a['approved_edge_extension'].copy()
 eligible=(conservative['editable']|extra)&a['valid']&~a['source_protected']&~a['water']&(a['core_owner']==0)
 h,w=old.shape;g=G.sheet_geom('lp',frame=q['frame']);metric=g.geom_grid(np.arange(h),np.arange(w))
 allowed,graph,proof=S.prepare_all_transfer_guards(a['baseline_m'],a['valid'],eligible,metric,retained_support=old)
 released=allowed&~old;assert not np.any(old&~allowed) and not np.any(released&~conservative['editable'])
 assert np.array_equal(graph['terminals'],expected) and not np.any(allowed&(a['core_owner']>0))
 assert np.array_equal(extra,a['approved_edge_extension']) and int(extra.sum())==8760 and int(native['basin'].sum())==125
 a.update(editable=allowed,held=~allowed,interior_released=released);graph['allowed']=allowed
 for name,data in [('support.npz',a),('guard.npz',graph)]:
  with (out/name).open('xb') as f:np.savez_compressed(f,**data,_meta=np.array('Author join policy; numerical interior locks released, no height changes; visual review pending'));f.flush();os.fsync(f.fileno())
  with np.load(out/name) as z:assert all(np.array_equal(z[k],v,equal_nan=True) for k,v in data.items())
 result=dict(status='JOIN_POLICY_SUPPORT_QUALIFIED_VISUAL_REVIEW_PENDING',frame=q['frame'],support_sha256=sha(out/'support.npz'),guard_sha256=sha(out/'guard.npz'),prior_support_sha256=q['support_sha256'],added_cells=int(extra.sum()),released_interior_cells=int(released.sum()),total_mutable=int(allowed.sum()),native_union_cells=125,frame_cells=h*w,accepted_baseline_sha256=q['accepted_baseline_sha256'],baseline_unchanged=True,accepted_cores_exact=True,prior_receiving_directions_exact=True,guard=proof,layouts=0,terrain_attempts=0,limitations=['No terrain heights changed; no complete source-context or receiving-height solution claimed.','Only numerical locks inside approved native union reconsidered; no new tributary or downstream corridor.'])
 with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
 census=read(ev/'transition_feature_binding_20261102/READBACK.json');extra_audit=read(ev/'transition_internal_locks_20261102/READBACK.json')
 census.update(support_sha256=result['support_sha256'],interior_census=extra_audit,original_census_sha256=sha(ev/'transition_feature_binding_20261102/READBACK.json'))
 with (out/'CONTROLS.json').open('x') as f:json.dump(census,f,indent=2);f.flush();os.fsync(f.fileno())
 subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v29.py'],check=True,stdout=log,stderr=log)
 subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v29','--support-constraints',str(out),'--prior',str(ev/'transition_support_20261102'),'--placement',str(ev/'transition_projection_20261102/projection.npz'),'--source-controls',str(out/'CONTROLS.json'),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
 print(json.dumps(result),flush=True)
