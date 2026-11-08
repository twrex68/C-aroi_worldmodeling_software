"""Independent all-terminal ownership proof on fixture and complete target.
REUSE CHECK: S21 extends S20/S18 D8 guard; same metric and raw receiver line.
No terrain heights are generated; second context exit is retained explicitly.
"""
import os,json,hashlib,contextlib
from pathlib import Path
import numpy as np
import l3_source_support_v21 as S
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'all_terminal_guard_20261101';work=ev/'_w_all_terminal_guard_20261101';out.mkdir();work.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  y,x=np.indices((19,23));z=(100.-abs(x-11)-.1*y).astype(float);valid=np.ones(z.shape,bool);edit=valid.copy();edit[[0,-1],:]=False;edit[:,[0,-1]]=False
  metric={k:np.full(z.shape,v,np.float32) for k,v in dict(gyy=.025,gxy=0,gyx=0,gxx=.0248).items()}
  allowed,before,proof=S.prepare_all_transfer_guards(z,valid,edit,metric);assert len(proof['groups'])==2 and all(g['allowed_cells']>0 for g in proof['groups'])
  assert S.verify_drainage_transfer(z,z.copy(),valid,allowed,metric)['terminal_changes']==0
  src=ev/'fine_nested_source_20261101';q=json.loads((src/'QUALIFICATION.json').read_text());assert sha(src/'fine_source_support.npz')==q['payload_sha256']
  with np.load(src/'fine_source_support.npz') as d:z=d['baseline_m'];valid=d['valid'];edit=d['editable']
  g=G.sheet_geom('lp',frame=q['frame']);h,w=z.shape;metric=g.geom_grid(np.arange(h),np.arange(w))
  allowed,before,proof=S.prepare_all_transfer_guards(z,valid,edit,metric)
  with np.load(ev/'fine_nested_transfer_20261101/raw_transfer.npz') as old:assert all(np.array_equal(old[k],v) for k,v in before.items())
  yy,xx=np.nonzero(allowed);term=before['terminals']
  for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
   assert np.array_equal(term[yy,xx],term[yy+dy,xx+dx])
  assert len(proof['groups'])==2 and all(g['allowed_cells']>0 for g in proof['groups'])
  payload=out/'transfer_guard.npz'
  with payload.open('xb') as f:np.savez_compressed(f,allowed=allowed,**before);f.flush();os.fsync(f.fileno())
  with np.load(payload) as d:assert np.array_equal(d['allowed'],allowed) and all(np.array_equal(d[k],v) for k,v in before.items())
  result=dict(status='ALL_TERMINAL_GUARD_CHECK_PASS_NOT_TERRAIN',guard=proof,source_sha256=q['payload_sha256'],payload_sha256=sha(payload),producer_sha256=sha(S.__file__),script_sha256=sha(__file__),checks=['two_outlet_metric_fixture','no_terminal_domain_discarded','saved_full_target_graph_exact','all_eight_neighbours_same_terminal','readback_all_arrays'],terrain_attempts=0,layouts=0)
  with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(result),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
