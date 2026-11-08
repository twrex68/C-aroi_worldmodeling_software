"""Actual target source-support preparation, no candidate terrain solve.
REUSE CHECK: F71 extends F70 whole context, installed physical cell means and
S21 all-terminal guard. Six accepted source footprints remain unchanged.
"""
import os,json,hashlib,contextlib
from pathlib import Path
import numpy as np
import l3_plains_stage_v72 as F
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'whole_target_context_20261101_r2';work=ev/'_w_whole_target_context_20261101_r2';out.mkdir();work.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  q=json.loads((ev/'fine_nested_source_20261101/QUALIFICATION.json').read_text());guard=json.loads((ev/'all_terminal_guard_20261101/READBACK.json').read_text())
  assert sha(ev/'fine_nested_source_20261101/fine_source_support.npz')==q['payload_sha256'];assert sha(ev/'all_terminal_guard_20261101/transfer_guard.npz')==guard['payload_sha256']
  with np.load(ev/'fine_nested_source_20261101/fine_source_support.npz') as d:base=d['baseline_m']
  with np.load(ev/'all_terminal_guard_20261101/transfer_guard.npz') as d:free=d['allowed']
  src=ev/'fine_gis_sampling_20261101';receipt=json.loads((src/'READBACK.json').read_text());assert sha(src/'sampled_sources.npz')==receipt['payload_sha256']
  with np.load(src/'sampled_sources.npz') as d:banks=[dict(id=r['id'],height_m=d[r['id']+'_25m'],step_m=25.) for r in receipt['references']]
  cap=json.loads((ev/'whole_target_capacity_20261101/READBACK.json').read_text());centres=[p['centre_yx'] for p in cap['placements'][:6]]
  g=G.sheet_geom('lp',frame=q['frame']);lat,_=g.latlon(np.arange(base.shape[0]),np.zeros(base.shape[0]));dy,dx=g.nt.step_km(lat);dx=np.broadcast_to(dx,lat.shape)*1000
  arrays,report=F.prepare_earth_target_neighbourhoods(base,free,banks,dx,25.,centres,'rolling_dendritic:whole_target:20261101')
  payload=out/'source_context.npz'
  with payload.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
  with np.load(payload) as d:assert all(np.array_equal(d[k],v,equal_nan=True) for k,v in arrays.items())
  ex=free[:,:-1]&free[:,1:];ey=free[:-1]&free[1:]
  assert np.array_equal(arrays['east_difference_m'][~ex],np.diff(base.astype(float),axis=1)[~ex])
  assert np.array_equal(arrays['south_difference_m'][~ey],np.diff(base.astype(float),axis=0)[~ey])
  report.update(payload_sha256=sha(payload),source_sha256=q['payload_sha256'],guard_sha256=guard['payload_sha256'],sampling_sha256=receipt['payload_sha256'],producer_sha256=sha(F.__file__),script_sha256=sha(__file__),terrain_attempts=0,layouts=0)
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in report.items() if k!='placements'}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
