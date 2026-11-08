"""Qualify approved 8,992-cell ownership extension, not terrain shaping.
REUSE CHECK: S21/S22 support and full-terminal guards, approved scope census,
accepted candidate1, unchanged source contexts. No new scalar or GIS bank.
"""
import os,sys,json,hashlib,contextlib,subprocess
from pathlib import Path
import numpy as np
from scipy import ndimage
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'transition_support_repair_20261102';work=ev/'_w_transition_support_repair_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  subprocess.run([sys.executable,'-B','_s12_patchers/make_source_support_v22.py'],check=True,stdout=log,stderr=log)
  import l3_source_support_v21 as OLD
  import l3_source_support_v22 as S
  import cearoi_s12_sheet_geom_v3 as G
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['support_datum_author_reply'].startswith('Approve, with one clarification.')
  cfg=read(ev/'transition_retry_profile_20261102/profile.json');q=read(cfg['qualification'])
  with np.load(ev/'transition_support_20261102/native_support.npz') as d:native={k:d[k] for k in d.files}
  geom=G.sheet_geom('lp');old,oldq=OLD.prepare_fine_support(native,geom,q['frame'],12,6)
  default,defaultq=S.prepare_fine_support(native,geom,q['frame'],12,6)
  assert oldq==defaultq and all(np.array_equal(old[k],default[k],equal_nan=True) for k in old);del default
  touched,tq=S.prepare_fine_support(native,geom,q['frame'],12,6,basin_ownership='touch')
  assert all(np.array_equal(old[k],touched[k],equal_nan=True) for k in old if k not in ('editable','held'))
  with np.load(cfg['source']) as d:a={k:d[k] for k in d.files}
  with np.load(cfg['guard']) as d:before={k:d[k] for k in d.files}
  free=before['allowed'];base=a['baseline_m'];core=a['core_owner'];valid=a['valid']
  expected=touched['basin_touch']&~old['editable']&valid&~a['source_protected']&~a['water']&(core==0)
  collar=expected&touched['editable'];assert np.array_equal(expected,collar),'Native class/district/protection conflict in approved collar'
  h,w=base.shape;fine=G.sheet_geom('lp',frame=q['frame']);metric=fine.geom_grid(np.arange(h),np.arange(w))
  allowed,graph,guard=S.prepare_all_transfer_guards(base,valid,free|collar,metric)
  added=allowed&~free;assert int(added.sum())==8992 and np.array_equal(graph['terminals'],before['terminals'])
  assert not np.any(allowed&(core>0)) and not np.any(free&~allowed)
  a.update(editable=allowed,held=~allowed,neighbor=a['neighbor']|added,approved_edge_extension=added)
  graph['allowed']=allowed
  for name,data in [('support.npz',a),('guard.npz',graph)]:
   with (out/name).open('xb') as f:np.savez_compressed(f,**data,_meta=np.array('S22 approved conservative edge repair; accepted baseline unchanged; support review pending'));f.flush();os.fsync(f.fileno())
   with np.load(out/name) as d:assert all(np.array_equal(d[k],v,equal_nan=True) for k,v in data.items())
  # Exact receiving floors for each changed connected component, no adaptation.
  lab,n=ndimage.label(allowed,np.ones((3,3),bool));groups=[]
  for k in range(1,n+1):
   m=lab==k;term=np.unique(graph['terminals'][m]);assert len(term)==1
   edge=ndimage.binary_dilation(m,np.ones((3,3),bool))&~allowed&valid&(graph['terminals']==term[0])
   ids=np.flatnonzero(edge);lowest=int(ids[np.argmin(base.ravel()[ids])])
   groups.append(dict(component=k,cells=int(m.sum()),new_cells=int(np.sum(m&added)),terminal=int(term[0]),minimum_same_terminal_fixed_neighbor_m=float(base.ravel()[lowest]),receiver_yx=list(map(int,divmod(lowest,w)))))
  report=dict(status='APPROVED_SUPPORT_QUALIFIED_REVIEW_PENDING',frame=q['frame'],added_cells=int(added.sum()),total_mutable=int(allowed.sum()),null_exact=True,all_touched_native_class_district_match=True,accepted_baseline_sha256=sha(Path(cfg['accepted_base'])),support_sha256=sha(out/'support.npz'),guard_sha256=sha(out/'guard.npz'),producer_sha256=sha(S.__file__),prior_support_sha256=sha(cfg['source']),groups=groups,guard=guard,geometry=tq,terrain_attempts=0,layouts=0,limitation='No terrain height altered. Receiving heights are diagnostic bounds; source valley cuts and datum alignment still need qualification before placement.')
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in report.items() if k not in ('geometry','guard')}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
