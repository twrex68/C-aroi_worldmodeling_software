"""Qualify approved placement drainage with existing source-guided forest.
REUSE CHECK: F74/F70 basin-spill witness; F59 whole-forest fixed-drop proof;
S21 all-terminal guard and full native-context readback. Not a terrain solve.
Both terminals and all current editable components must survive; witnesses are numerical
certificates, never accepted landscape or a new geological drainage prescription.
"""
import os,json,hashlib,contextlib
from pathlib import Path
import numpy as np
from scipy import ndimage
import subprocess,sys
subprocess.run([sys.executable,'-B','_s12_patchers/make_plains_stage_v78.py'],check=True)
import l3_plains_stage_v78 as F
import l3_plains_stage_v77 as OLD
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'transition_multiport_check_20261102';work=ev/'_w_transition_multiport_check_20261102';out.mkdir();work.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=json.loads((ev/'repair25_approved_cycle_20261101.json').read_text(encoding='utf-8-sig'));assert ledger['transition_fitted_author_reply']=='Address remaining detail loss first'
  q=json.loads((ev/'transition_support_20261102/READBACK.json').read_text());pr=json.loads((ev/'transition_readback_20261102/READBACK.json').read_text());gr=json.loads((ev/'transition_support_20261102/READBACK.json').read_text())
  assert sha(ev/'transition_support_20261102/support.npz')==q['payload_sha256'];assert sha(ev/'transition_projection_20261102/projection.npz')==pr['payload_sha256'];assert sha(ev/'transition_support_20261102/guard.npz')==gr['guard_sha256']
  with np.load(ev/'transition_support_20261102/support.npz') as d:base=d['baseline_m'].astype(float);valid=d['valid']
  with np.load(ev/'transition_projection_20261102/projection.npz') as d:proposal=d['proposal']
  with np.load(ev/'transition_support_20261102/guard.npz') as d:free=d['allowed'];graph={k:d[k] for k in d.files if k!='allowed'}
  h,w=base.shape;geom=G.sheet_geom('lp',frame=q['frame']);metric=geom.geom_grid(np.arange(h),np.arange(w));lab,nlab=ndimage.label(free,np.ones((3,3),bool));receiver=graph['receivers'].copy();reports=[]
  for label in range(1,nlab+1):
   mask=lab==label;term=np.unique(graph['terminals'][mask]);assert len(term)==1
   print('component',label,'cells',int(mask.sum()),'terminal',int(term[0]),flush=True)
   if label==1:
    old=OLD.source_guided_drainage_witness(base,proposal,valid,mask,graph,int(term[0]),metric,routing_method='basin_spill')
    null=F.source_guided_drainage_witness(base,proposal,valid,mask,graph,int(term[0]),metric,routing_method='basin_spill')
    assert all(np.array_equal(a,b) for a,b in zip(old[:3],null[:3])) and old[3]==null[3]
    del old,null
   witness,edges,drops,proof=F.source_guided_drainage_witness(base,proposal,valid,mask,graph,int(term[0]),metric,routing_method='basin_spill_multiport')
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
  # Re-derive F59 held-neighbor competition from accepted actual heights/metrics.
  required=np.zeros(base.shape);bf=base.ravel();tf=graph['terminals'].ravel();rf=graph['receivers'].ravel();ff=free.ravel()
  incoming=np.flatnonzero(valid.ravel()&~ff&(rf>=0));incoming=incoming[ff[rf[incoming]]];competition=[]
  for p in incoming:
   y,x=divmod(int(p),w);r=int(rf[p]);ry,rx=divmod(r,w);assert receiver.ravel()[p]==r
   def distance(dy,dx):return 1000*float(np.hypot(dy*metric['gyy'][y,x]+dx*metric['gyx'][y,x],dy*metric['gxy'][y,x]+dx*metric['gxx'][y,x]))
   length=distance(ry-y,rx-x);demand=0.
   for dy in (-1,0,1):
    for dx in (-1,0,1):
     yy,xx=y+dy,x+dx
     if not(dy or dx) or not(0<=yy<h and 0<=xx<w) or not valid[yy,xx]:continue
     n=yy*w+xx
     if tf[n]==tf[p] or bf[p]<=bf[n]:continue
     assert not ff[n]
     demand=max(demand,(bf[p]-bf[n])*length/distance(dy,dx))
   if demand>0:required.ravel()[p]=demand+4e-7;competition.append(dict(p=int(p),receiver=r,required_drop_m=demand))
  with (out/'COMPETITION.json').open('x') as f:json.dump(competition,f,indent=2);f.flush();os.fsync(f.fileno())
  witness,edges,drops,proof=F.prescribed_forest_witness(base,proposal,valid,free,receiver,minimum_edge_drop_m=required)
  result=dict(status='COMBINED_FOREST_QUALIFICATION',components=reports,forest=proof,terminal_obligations_exact=True,projection_sha256=pr['payload_sha256'],source_sha256=q['payload_sha256'],guard_sha256=gr['guard_sha256'],producer_sha256=sha(F.__file__),script_sha256=sha(__file__),terrain_attempts=0,layouts=0)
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

