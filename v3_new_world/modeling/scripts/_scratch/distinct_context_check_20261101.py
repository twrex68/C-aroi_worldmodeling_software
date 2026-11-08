"""Qualify the author-approved broader source support and opt-in F74 placement.
REUSE CHECK: source_extent_proposal r2 native readback, F73 whole-target check,
S21 terminal guard and the exact existing physical sampler. No terrain attempt.
All six original selections remain immutable source anchors; full landform
contexts are compared before and after. Spatial uniqueness is not final realism.
"""
import os,json,hashlib,contextlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import l3_plains_stage_v74 as F
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'distinct_context_20261101';work=ev/'_w_distinct_context_20261101';out.mkdir();work.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=json.loads((ev/'repair25_approved_cycle_20261101.json').read_text(encoding='utf-8-sig'))
  assert ledger['broader_source_author_reply']=='Approve broader footprints and correction (recommended)'
  q=json.loads((ev/'fine_nested_source_20261101/QUALIFICATION.json').read_text());guard=json.loads((ev/'all_terminal_guard_20261101/READBACK.json').read_text())
  assert sha(ev/'fine_nested_source_20261101/fine_source_support.npz')==q['payload_sha256'];assert sha(ev/'all_terminal_guard_20261101/transfer_guard.npz')==guard['payload_sha256']
  with np.load(ev/'fine_nested_source_20261101/fine_source_support.npz') as d:base=d['baseline_m']
  with np.load(ev/'all_terminal_guard_20261101/transfer_guard.npz') as d:free=d['allowed']
  src=ev/'source_extent_proposal_20261101_r2';r=json.loads((src/'READBACK.json').read_text());assert sha(src/'source_context.npz')==r['payload_sha256']
  for plate in r['plates']:assert sha(plate['path'])==plate['sha256'] and plate in ledger['proposed_source_plates']
  old=ev/'fine_gis_sampling_20261101';oldr=json.loads((old/'READBACK.json').read_text());assert sha(old/'sampled_sources.npz')==oldr['payload_sha256']
  banks=[];qualification=[]
  with np.load(src/'source_context.npz') as d,np.load(old/'sampled_sources.npz') as accepted:
   for ref in r['references']:
    ident=ref['id'];mask=d[ident+'_proposed'];z=d[ident+'_height_m'];ys,xs=np.nonzero(mask);y0,y1,x0,x1=int(ys.min()),int(ys.max()+1),int(xs.min()),int(xs.max()+1)
    assert mask[y0:y1,x0:x1].all() and mask.sum()==(y1-y0)*(x1-x0)
    z=z[y0:y1,x0:x1].copy();am=d[ident+'_accepted'];ay,ax=np.nonzero(am);oy,ox=int(ay.min()-y0),int(ax.min()-x0)
    assert np.array_equal(z[oy:oy+240,ox:ox+240],accepted[ident+'_25m'])
    assert np.isfinite(z).all() and z.shape in ((480,480),(240,240))
    banks.append(dict(id=ident,height_m=z,step_m=25.,accepted_window_yx=[oy,ox]))
    qualification.append(dict(id=ident,shape=list(z.shape),accepted_exact=True,accepted_window_yx=[oy,ox],native_source=ref['source'],geometry=ref['geometry'],imagery=ref['imagery'],limitations=ref['limitations'],source_boundary='Censored geographic source footprint, not claimed complete watershed'))
  assert banks[-1]['height_m'].shape==(240,240)
  cap=json.loads((ev/'whole_target_capacity_20261101/READBACK.json').read_text());centres=[p['centre_yx'] for p in cap['placements'][:6]]
  g=G.sheet_geom('lp',frame=q['frame']);lat,_=g.latlon(np.arange(base.shape[0]),np.zeros(base.shape[0]));dy,dx=g.nt.step_km(lat);dx=np.broadcast_to(dx,lat.shape)*1000
  arrays,report=F.prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,25.,centres,'rolling_dendritic:distinct_context:20261101')
  # Independent equality of the old/new coverage and core ownership rules.
  with np.load(ev/'whole_target_context_20261101_r3/source_context.npz') as prior:
   assert np.array_equal(arrays['core_owner'],prior['core_owner'])
   assert np.array_equal(arrays['context_owner'],prior['context_owner'])
  payload=out/'source_context.npz'
  with payload.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
  with np.load(payload) as d:assert all(np.array_equal(d[k],v,equal_nan=True) for k,v in arrays.items())
  ex=free[:,:-1]&free[:,1:];ey=free[:-1]&free[1:]
  assert np.array_equal(arrays['east_difference_m'][~ex],np.diff(base.astype(float),axis=1)[~ex]);assert np.array_equal(arrays['south_difference_m'][~ey],np.diff(base.astype(float),axis=0)[~ey])
  report.update(payload_sha256=sha(payload),source_sha256=q['payload_sha256'],guard_sha256=guard['payload_sha256'],sampling_sha256=r['payload_sha256'],qualification=qualification,producer_sha256=sha(F.__file__),script_sha256=sha(__file__),terrain_attempts=0,layouts=0)
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in report.items() if k not in ('placements','qualification')}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
