"""Qualify F79 opt-in gradient refresh and complete accepted support coverage.
REUSE CHECK: transition_context_check F76 null fixture, same six acquired GIS
banks, original placement transforms, S23 accepted support. No new donor or
reference geometry. This prepares gradient targets, not a terrain attempt.
"""
import os,json,hashlib,sys,subprocess,contextlib
from pathlib import Path
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'transition_policy_context_20261102';work=ev/'_w_transition_policy_context_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 subprocess.run([sys.executable,'-B','_s12_patchers/make_plains_stage_v79.py'],check=True,stdout=log,stderr=log)
 import l3_plains_stage_v79 as F
 ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['joining_support_author_reply']=='Accept support; continue fitting'
 q=read(ev/'transition_policy_support_20261102/READBACK.json');assert sha(ev/'transition_policy_support_20261102/support.npz')==q['support_sha256']
 with np.load(ev/'transition_policy_support_20261102/support.npz') as d:base=d['baseline_m'];free=d['editable'];locked=d['core_owner']
 with np.load(ev/'fine_nested_source_20261101/fine_source_support.npz') as d:bed=d['baseline_m']
 with np.load(ev/'transition_support_20261102/support.npz') as d:oldfree=d['editable']
 ctx=ev/'distinct_context_20261101';cr=read(ctx/'READBACK.json');assert sha(ctx/'source_context.npz')==cr['payload_sha256']
 with np.load(ctx/'source_context.npz') as d:original={k:d[k] for k in d.files}
 sr=ev/'source_extent_proposal_20261101_r2';rr=read(sr/'READBACK.json');assert sha(sr/'source_context.npz')==rr['payload_sha256']
 banks=[]
 with np.load(sr/'source_context.npz') as d:
  for qual in cr['qualification']:
   ident=qual['id'];yy,xx=np.nonzero(d[ident+'_proposed']);z=d[ident+'_height_m'][yy.min():yy.max()+1,xx.min():xx.max()+1].copy()
   banks.append(dict(id=ident,height_m=z,step_m=25.,accepted_window_yx=qual['accepted_window_yx']))
 g=G.sheet_geom('lp',frame=q['frame']);lat,_=g.latlon(np.arange(base.shape[0]),np.zeros(base.shape[0]));dy,dx=g.nt.step_km(lat);dx=np.broadcast_to(dx,lat.shape)*1000
 centres=[p['centre_yx'] for p in cr['placements'][:6]]
 retained=dict(context_owner=original['context_owner'],core_owner=original['core_owner'],placements=cr['placements'])
 print('Default full-frame null check against saved F76 context',flush=True)
 null,nr=F.prepare_distinct_earth_target_neighbourhoods(base,oldfree,banks,dx,25.,centres,'rolling_dendritic:transition:20261102',retained=retained,regional_bed_m=bed)
 prior=ev/'transition_context_20261102';pr=read(prior/'READBACK.json');assert sha(prior/'source_context.npz')==pr['payload_sha256']
 with np.load(prior/'source_context.npz') as d:previous={k:d[k] for k in d.files}
 assert all(np.array_equal(null[k],v) for k,v in previous.items());del null,original
 print('Preparing accepted policy support with qualified source-gradient refresh',flush=True)
 retained=dict(context_owner=previous['context_owner'],core_owner=previous['core_owner'],placements=pr['placements'])
 arrays,report=F.prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,25.,centres,'rolling_dendritic:policy_support:20261102',retained=retained,regional_bed_m=bed,refresh_mutable_source_gradients=True)
 old=previous['context_owner']>0;assert np.array_equal(arrays['context_owner'][old],previous['context_owner'][old])
 assert np.array_equal(arrays['source_texture_m'][old],previous['source_texture_m'][old])
 assert np.array_equal(arrays['core_owner'],locked) and not np.any(free&(arrays['context_owner']==0))
 for before,after in zip(pr['placements'],report['placements']):
  for k in ('centre_yx','bbox_yxyx','bank_index','reference_id','quarter_turn','source_window_yx'):assert before[k]==after[k]
 changes={}
 for key,axis in [('east_difference_m',1),('south_difference_m',0)]:
  p,t=(np.s_[:,:-1],np.s_[:,1:]) if axis==1 else (np.s_[:-1],np.s_[1:]);m=(free[p]|free[t])&old[p]&old[t];delta=arrays[key]-previous[key]
  changes[key]=dict(eligible_retained_edges=int(m.sum()),changed_edges=int(np.sum(m&(delta!=0))),rms_change_m=float(np.sqrt(np.mean(delta[m]**2))))
 payload=out/'source_context.npz'
 with payload.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
 with np.load(payload) as d:assert all(np.array_equal(d[k],v) for k,v in arrays.items())
 report.update(status='SOURCE_COVERAGE_AND_REFRESH_QUALIFIED_NOT_SCALAR',null_full_arrays_bit_exact=True,retained_source_texture_exact=True,retained_transforms_exact=True,accepted_core_ownership_exact=True,refreshed_edges=changes,qualification=pr['qualification'],payload_sha256=sha(payload),support_sha256=q['support_sha256'],source_footprint_sha256=rr['payload_sha256'],producer_sha256=sha(F.__file__),terrain_attempts=0,layouts=0,refresh_mutable_source_gradients=True)
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(dict(placements=len(report['placements']),changes=changes,unsupported=report['unsupported_cells'])),flush=True)
