"""Qualify approved placement drainage with existing source-guided forest.
REUSE CHECK: F74/F70 basin-spill witness; F59 whole-forest fixed-drop proof;
S21 all-terminal guard and full native-context readback. Not a terrain solve.
Both terminals and all five editable components survive; witnesses are numerical
certificates, never accepted landscape or a new geological drainage prescription.
"""
import os,json,hashlib,contextlib
from pathlib import Path
import numpy as np
from scipy import ndimage
import l3_plains_stage_v74 as F
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'distinct_forest_check_20261101';work=ev/'_w_distinct_forest_check_20261101';out.mkdir();work.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=json.loads((ev/'repair25_approved_cycle_20261101.json').read_text(encoding='utf-8-sig'));assert ledger['placement_author_reply']=='understood in that case, it looks good'
  q=json.loads((ev/'fine_nested_source_20261101/QUALIFICATION.json').read_text());pr=json.loads((ev/'distinct_projection_20261101/READBACK.json').read_text());gr=json.loads((ev/'all_terminal_guard_20261101/READBACK.json').read_text())
  assert sha(ev/'fine_nested_source_20261101/fine_source_support.npz')==q['payload_sha256'];assert sha(ev/'distinct_projection_20261101/projection.npz')==pr['payload_sha256'];assert sha(ev/'all_terminal_guard_20261101/transfer_guard.npz')==gr['payload_sha256']
  with np.load(ev/'fine_nested_source_20261101/fine_source_support.npz') as d:base=d['baseline_m'].astype(float);valid=d['valid']
  with np.load(ev/'distinct_projection_20261101/projection.npz') as d:proposal=d['proposal']
  with np.load(ev/'all_terminal_guard_20261101/transfer_guard.npz') as d:free=d['allowed'];graph={k:d[k] for k in d.files if k!='allowed'}
  h,w=base.shape;geom=G.sheet_geom('lp',frame=q['frame']);metric=geom.geom_grid(np.arange(h),np.arange(w));lab,nlab=ndimage.label(free,np.ones((3,3),bool));receiver=graph['receivers'].copy();reports=[]
  for label in range(1,nlab+1):
   mask=lab==label;term=np.unique(graph['terminals'][mask]);assert len(term)==1
   print('component',label,'cells',int(mask.sum()),'terminal',int(term[0]),flush=True)
   witness,edges,drops,proof=F.source_guided_drainage_witness(base,proposal,valid,mask,graph,int(term[0]),metric,routing_method='basin_spill')
   keep=mask.ravel()[edges[:,0]];receiver.ravel()[edges[keep,0]]=edges[keep,1]
   assert np.array_equal(witness[~mask],base[~mask]);reports.append(dict(component=label,terminal=int(term[0]),proof=proof))
   del witness,edges,drops
  # Every combined path is independently pointer-walked before requesting a
  # global feasibility proof: separate locally feasible trees are insufficient.
  ends=np.arange(base.size,dtype=np.int64);linked=valid.ravel()&(receiver.ravel()>=0);ends[linked]=receiver.ravel()[linked]
  for _ in range(base.size.bit_length()+1):
   nxt=ends[ends]
   if np.array_equal(nxt,ends):break
   ends=nxt
  else:raise ValueError('Combined source-guided forest cycles')
  assert np.array_equal(ends.reshape(base.shape)[valid],graph['terminals'][valid]),'Combined terminal obligations changed'
  diagnosis=json.loads((ev/'distinct_interface_diagnosis_20261101_r2/READBACK.json').read_text());assert diagnosis['projection_sha256']==pr['payload_sha256']
  required=np.zeros(base.shape)
  for item in diagnosis['cross_terminal_competition']:
   p=item['p'];assert receiver.ravel()[p]==item['receiver'];required.ravel()[p]=item['required_drop_m']+4e-7
  witness,edges,drops,proof=F.prescribed_forest_witness(base,proposal,valid,free,receiver,minimum_edge_drop_m=required)
  result=dict(status='COMBINED_FOREST_QUALIFICATION',components=reports,forest=proof,terminal_obligations_exact=True,projection_sha256=pr['payload_sha256'],source_sha256=q['payload_sha256'],guard_sha256=gr['payload_sha256'],producer_sha256=sha(F.__file__),script_sha256=sha(__file__),terrain_attempts=0,layouts=0)
  if witness is not None:
   assert np.array_equal(witness[~free],base[~free]);actual=witness.ravel()[edges[:,0]]-witness.ravel()[edges[:,1]];assert np.all(actual>=drops)
   payload=out/'witness.npz'
   with payload.open('xb') as f:np.savez_compressed(f,witness=witness,edges=edges,drops=drops,receivers=receiver,required_drops=required);f.flush();os.fsync(f.fileno())
   with np.load(payload) as d:assert np.array_equal(d['witness'],witness) and np.array_equal(d['edges'],edges) and np.array_equal(d['drops'],drops)
   result.update(payload_sha256=sha(payload),maximum_witness_adjustment_m=float(np.max(abs(witness[free]-proposal[free]))),constraint_tolerance_m=min(1e-7,float(drops.min())/4),status='COMBINED_FOREST_FEASIBLE_NOT_TERRAIN')
  with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(result),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
