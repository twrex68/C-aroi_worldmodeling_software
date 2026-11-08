"""Approved same-line F76 continuation; compare default output to frozen F74.
REUSE CHECK: distinct_context_check_20261101 source sampling and ownership;
S21 qualified transition support, same F74 cell-mean sampler/gradient objective.
No terrain attempt; source detail, joins and drainage still need actual checks.
"""
import os,json,hashlib,contextlib,subprocess,sys,importlib
from pathlib import Path
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';scripts=root/'v3_new_world/modeling/scripts'
out=ev/'transition_context_20261102';work=ev/'_w_transition_context_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  subprocess.run([sys.executable,'-B',str(scripts/'_s12_patchers/make_transition_context_20261102.py')],stdout=log,stderr=log,check=True)
  F=importlib.import_module('l3_plains_stage_v76');sup=ev/'transition_support_20261102';q=read(sup/'READBACK.json');assert sha(sup/'support.npz')==q['payload_sha256']
  with np.load(sup/'support.npz') as d:base=d['baseline_m'];free=d['editable']
  with np.load(ev/'fine_nested_source_20261101/fine_source_support.npz') as d:bed=d['baseline_m']
  with np.load(ev/'all_terminal_guard_20261101/transfer_guard.npz') as d:oldfree=d['allowed']
  ctx=ev/'distinct_context_20261101';cr=read(ctx/'READBACK.json');assert sha(ctx/'source_context.npz')==cr['payload_sha256']
  with np.load(ctx/'source_context.npz') as d:prior={k:d[k] for k in d.files}
  sr=ev/'source_extent_proposal_20261101_r2';rr=read(sr/'READBACK.json');assert sha(sr/'source_context.npz')==rr['payload_sha256']
  banks=[]
  with np.load(sr/'source_context.npz') as d:
   for qual in cr['qualification']:
    ident=qual['id'];yy,xx=np.nonzero(d[ident+'_proposed']);z=d[ident+'_height_m'][yy.min():yy.max()+1,xx.min():xx.max()+1].copy()
    banks.append(dict(id=ident,height_m=z,step_m=25.,accepted_window_yx=qual['accepted_window_yx']))
  g=G.sheet_geom('lp',frame=q['frame']);lat,_=g.latlon(np.arange(base.shape[0]),np.zeros(base.shape[0]));dy,dx=g.nt.step_km(lat);dx=np.broadcast_to(dx,lat.shape)*1000
  centres=[p['centre_yx'] for p in cr['placements'][:6]]
  print('Checking exact default full-target arrays against accepted F74 context',flush=True)
  null,nr=F.prepare_distinct_earth_target_neighbourhoods(bed,oldfree,banks,dx,25.,centres,'rolling_dendritic:distinct_context:20261101')
  assert all(np.array_equal(null[k],v) for k,v in prior.items());del null
  retained=dict(context_owner=prior['context_owner'],core_owner=prior['core_owner'],placements=cr['placements'])
  arrays,report=F.prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,25.,centres,'rolling_dendritic:transition:20261102',retained=retained,regional_bed_m=bed)
  assert np.array_equal(arrays['core_owner'],prior['core_owner'])
  assert np.array_equal(arrays['context_owner'][prior['context_owner']>0],prior['context_owner'][prior['context_owner']>0])
  for before,after in zip(cr['placements'],report['placements']):
   for k in ('centre_yx','bbox_yxyx','bank_index','reference_id','quarter_turn','source_window_yx'):assert before[k]==after[k]
  # Count exact nearest source-cell overlap with PRIOR placements, separately
  # from conservative sample-footprint dilation. This diagnoses geographic reuse.
  def footprint(record,take):
   y0,y1,x0,x1=record['bbox_yxyx'];cy,cx=record['centre_yx'];y,x=np.nonzero(take);y=y+y0;x=x+x0
   matrices=(((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))
   xy=np.column_stack(((x-cx)*dx[y],-(y-cy)*25.));v=xy@np.array(matrices[record['quarter_turn']]).T+np.array([2987.5,-2987.5])
   iy=np.rint(-v[:,1]/25).astype(int)+record['source_window_yx'][0];ix=np.rint(v[:,0]/25).astype(int)+record['source_window_yx'][1]
   m=np.zeros(banks[record['bank_index']]['height_m'].shape,bool);m[iy,ix]=True;return m
  olduses=[np.zeros(b['height_m'].shape,np.uint16) for b in banks]
  for p in cr['placements']:
   y0,y1,x0,x1=p['bbox_yxyx'];olduses[p['bank_index']]+=footprint(p,prior['context_owner'][y0:y1,x0:x1]==p['unit_id'])
  reuse=[]
  for p in report['placements']:
   y0,y1,x0,x1=p['bbox_yxyx'];take=(arrays['context_owner'][y0:y1,x0:x1]==p['unit_id'])&(prior['context_owner'][y0:y1,x0:x1]==0)
   if not take.any():continue
   f=footprint(p,take);oldmap=olduses[p['bank_index']].copy()
   if p['unit_id']<=len(cr['placements']):oldmap-=footprint(p,prior['context_owner'][y0:y1,x0:x1]==p['unit_id'])
   reuse.append(dict(unit_id=p['unit_id'],reference_id=p['reference_id'],new_target_cells=int(take.sum()),source_cells=int(f.sum()),source_cells_used_by_other_prior_units=int(np.sum(f&(oldmap>0)))))
  payload=out/'source_context.npz'
  with payload.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
  with np.load(payload) as d:assert all(np.array_equal(d[k],v) for k,v in arrays.items())
  report.update(status='TRANSITION_CONTEXT_QUALIFIED_NOT_PLACEMENT_ACCEPTANCE',default_arrays_bit_exact=True,retained_transforms_exact=True,accepted_cores_exact=True,prior_geographic_reuse=reuse,payload_sha256=sha(payload),qualification=cr['qualification'],support_sha256=q['payload_sha256'],sampling_sha256=rr['payload_sha256'],producer_sha256=sha(Path(F.__file__)),script_sha256=sha(Path(__file__)),terrain_attempts=0,layouts=0)
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(dict(status=report['status'],placements=len(report['placements']),prior_geographic_reuse=reuse)),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
