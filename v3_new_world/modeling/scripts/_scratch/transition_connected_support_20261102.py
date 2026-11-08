"""Qualify/retain connected subset of approved edge extension; no shaping.
REUSE CHECK: measured S22 support, S23 all-terminal guards and accepted base.
232 isolated new-only edge slivers carry no previously editable cell.
"""
import os,sys,json,hashlib,subprocess,contextlib
from pathlib import Path
import numpy as np
from scipy import ndimage
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'transition_connected_support_20261102';work=ev/'_w_transition_connected_support_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  subprocess.run([sys.executable,'-B','_s12_patchers/make_source_support_v23.py'],check=True,stdout=log,stderr=log)
  import l3_source_support_v22 as OLD
  import l3_source_support_v23 as S
  import cearoi_s12_sheet_geom_v3 as G
  src=ev/'transition_support_repair_20261102';q=read(src/'READBACK.json');assert sha(src/'support.npz')==q['support_sha256'] and q['all_touched_native_class_district_match']
  with np.load(src/'support.npz') as d:a={k:d[k] for k in d.files if k!='_meta'}
  with np.load(ev/'transition_support_20261102/guard.npz') as d:oldfree=d['allowed'];expected=d['terminals']
  test=np.indices((9,9)).sum(axis=0).astype(float);v=np.ones_like(test,bool);e=np.zeros_like(v);e[3:6,3:6]=True
  metric={k:np.full(test.shape,val) for k,val in dict(gyy=.025,gxx=.025,gxy=0,gyx=0).items()}
  x=OLD.prepare_all_transfer_guards(test,v,e,metric);y=S.prepare_all_transfer_guards(test,v,e,metric)
  assert np.array_equal(x[0],y[0]) and all(np.array_equal(x[1][k],y[1][k]) for k in x[1]) and x[2]==y[2]
  base=a['baseline_m'];h,w=base.shape;g=G.sheet_geom('lp',frame=q['frame']);metric=g.geom_grid(np.arange(h),np.arange(w))
  allowed,graph,proof=S.prepare_all_transfer_guards(base,a['valid'],a['editable'],metric,retained_support=oldfree)
  added=allowed&~oldfree;removed=a['editable']&~allowed
  assert int(added.sum())<=8992 and not np.any(oldfree&~allowed) and not np.any(allowed&(a['core_owner']>0))
  assert np.array_equal(expected,graph['terminals']) and int(removed.sum())==232
  a.update(editable=allowed,held=~allowed,approved_edge_extension=added,neighbor=(a['neighbor']&~removed));graph['allowed']=allowed
  for name,data in [('support.npz',a),('guard.npz',graph)]:
   with (out/name).open('xb') as f:np.savez_compressed(f,**data,_meta=np.array('S23 connected approved edge subset; accepted baseline unchanged; visual review pending'));f.flush();os.fsync(f.fileno())
   with np.load(out/name) as d:assert all(np.array_equal(d[k],value,equal_nan=True) for k,value in data.items())
  lab,n=ndimage.label(allowed,np.ones((3,3),bool));assert n==2
  groups=[]
  for k in range(1,n+1):
   m=lab==k;t=np.unique(expected[m]);assert len(t)==1
   edge=ndimage.binary_dilation(m,np.ones((3,3),bool))&~allowed&a['valid']&(expected==t[0]);ids=np.flatnonzero(edge);low=int(ids[np.argmin(base.ravel()[ids])])
   groups.append(dict(component=k,cells=int(m.sum()),terminal=int(t[0]),new_cells=int((m&added).sum()),lowest_fixed_neighbor_m=float(base.ravel()[low]),receiver_yx=list(map(int,divmod(low,w)))))
  r=dict(status='CONNECTED_SUPPORT_QUALIFIED_REVIEW_PENDING',support_sha256=sha(out/'support.npz'),guard_sha256=sha(out/'guard.npz'),prior_sha256=q['support_sha256'],accepted_baseline_sha256=q['accepted_baseline_sha256'],frame=q['frame'],groups=groups,added_cells=int(added.sum()),total_mutable=int(allowed.sum()),new_only_slivers_left_held=int(removed.sum()),native_class_district_pass=True,null_exact=True,source_producer_sha256=sha(S.__file__),terrain_attempts=0,layouts=0,limitation='No heights changed. Source receiving datum and 1871 previously uncovered edge-cell source contexts still need qualification.')
  with (out/'READBACK.json').open('x') as f:json.dump(r,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(r),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
