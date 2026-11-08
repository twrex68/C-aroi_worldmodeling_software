"""Approved transition: qualify exact masks against retained accepted terrain.
REUSE CHECK: nested/source-support21, full raw-transfer guard, F74 context
ownership and F75 saved float64 candidate. No source/terrain shaping here.
All affected subclasses still need the six qualified before/after references.
"""
import os,json,hashlib,contextlib
from pathlib import Path
import numpy as np
import l3_source_support_v21 as S
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'transition_support_20261102';work=ev/'_w_transition_support_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def pack(name,values):
 p=out/name
 with p.open('xb') as f:np.savez_compressed(f,**values);f.flush();os.fsync(f.fileno())
 with np.load(p) as d:assert all(np.array_equal(d[k],v,equal_nan=True) for k,v in values.items())
 return sha(p)
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['transition_author_reply']=='Approve the bounded transition plan'
  parent=ev/'tributary_inventory_20261031_v3';pr=read(parent/'TRIBUTARY.json');assert sha(parent/'native_support.npz')==pr['payload_sha256']
  with np.load(parent/'native_support.npz') as d:native={k:d[k] for k in d.files}
  old=ev/'fine_nested_source_20261101';q=read(old/'QUALIFICATION.json')
  with np.load(old/'native_support.npz') as d:oldbasin=d['basin']
  g=G.sheet_geom('lp');branch,closure=S.nested_source_support(native,g,ledger['transition_cut_yx'])
  assert closure['native_basin_cells']==27 and not np.any(branch['basin']&oldbasin)
  union=dict(native);union['basin']=oldbasin|branch['basin'];assert union['basin'].sum()==125
  arrays,geomcheck=S.prepare_fine_support(union,g,q['frame'],12,6)
  with np.load(old/'fine_source_support.npz') as d:oldedit=d['editable'];oldbed=d['baseline_m'];assert np.array_equal(arrays['baseline_m'],oldbed)
  candidate=Path(ledger['candidate_generation'])/'terrain_25m.npz'
  assert sha(candidate)=='9bc350c8590dc0400f0e8660d3aca8e480818bdf848cb9516601f2561bfd6c9a'
  with np.load(candidate) as d:base=d['height_m']
  assert base.dtype==np.float64 and base.shape==oldbed.shape
  ctx=ev/'distinct_context_20261101';cr=read(ctx/'READBACK.json');assert sha(ctx/'source_context.npz')==cr['payload_sha256']
  with np.load(ctx/'source_context.npz') as d:owner=d['context_owner'];core=d['core_owner']
  added=arrays['editable']&~oldedit;coverage=np.zeros(base.shape,bool);interface=np.zeros(base.shape,bool);units=[]
  for p in cr['placements']:
   y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];n=int(added[sl].sum())
   if n:
    coverage[sl]|=added[sl];interface|=(owner==p['unit_id'])&(core==0)
    units.append(dict(unit_id=p['unit_id'],reference_id=p['reference_id'],new_cells_in_acquired_context=n,complete_core=p['complete_core']))
  potential=(added|interface)&arrays['editable']&(core==0)
  fine=G.sheet_geom('lp',frame=q['frame']);h,w=base.shape;metric=fine.geom_grid(np.arange(h),np.arange(w))
  allowed,before,guardcheck=S.prepare_all_transfer_guards(base,arrays['valid'],potential,metric)
  guard=dict(before,allowed=allowed);assert not np.any(allowed&(core>0)) and not np.any(allowed&~arrays['editable'])
  with np.load(ev/'all_terminal_guard_20261101/transfer_guard.npz') as d:assert np.array_equal(guard['terminals'],d['terminals'])
  assert not np.any(allowed&(arrays['water']|arrays['source_protected']))
  arrays.update(baseline_m=base,editable=allowed,held=~allowed,neighbor=added,interface=interface,core_owner=core,old_context_owner=owner,context_covered=coverage)
  ph=pack('support.npz',arrays);gh=pack('guard.npz',guard);nh=pack('native_support.npz',union)
  report=dict(status='TRANSITION_SUPPORT_QUALIFIED_NOT_PLACEMENT',accepted_terrain_sha256=sha(candidate),payload_sha256=ph,guard_sha256=gh,native_payload_sha256=nh,frame=q['frame'],geometry=geomcheck,closure=closure,guard=guardcheck,neighbor_cells=int(added.sum()),neighbor_with_existing_context_cells=int((added&coverage).sum()),neighbor_needing_new_context_cells=int((added&~coverage).sum()),interface_cells=int(interface.sum()),immutable_core_cells=int((core>0).sum()),allowed_cells=int(allowed.sum()),prior_terminal_identities_exact=True,units_touching_neighbor=units,terrain_attempts=0,layouts=0,limitations=['Numerical masks and existing source-window coverage only; no new terrain or natural shared-divide claim.','Old mutable support is restricted to source units actually intersecting the approved neighbor, excluding every accepted core.','Full landform/gradient support and final source-use/repetition checks remain before placement admission.'],script_sha256=sha(Path(__file__)))
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in report.items() if k not in ('geometry','closure','guard','units_touching_neighbor')}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
