"""Saved source-context assembly on the complete actual target support.
REUSE CHECK: accepted sampling, F48/F44 gradient assembly, F47 saved placements.
Complete readback and source correspondence precede any terrain height solve.
"""
import os,json,hashlib,time
from pathlib import Path
import numpy as np
import l3_plains_stage_v67 as F
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'target_reference_context_20261101_r2/placement';out=ev/'target_reference_context_20261101_r2/assembly';out.mkdir();start=time.perf_counter()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
plan=json.loads((src/'PLACEMENT.json').read_text());read=json.loads((src/'READBACK.json').read_text());assert sha(src/'placement.npz')==plan['payload_sha256']==read['payload_sha256'];assert sha(src/'PLACEMENT.json')==read['manifest_sha256']
with np.load(src/'placement.npz') as d:placement={k:d[k] for k in d.files}
with np.load(ev/'fine_source_support_20261031/fine_source_support.npz') as d:base=d['baseline_m'].astype(float)
with np.load(ev/'fine_transfer_check_20261031/transfer_guard.npz') as d:free=d['allowed']
sr=json.loads((ev/'branch_profile_20261101/composition/SOURCE_BINDINGS.json').read_text());banks=[]
with np.load(sr['source_path']) as d,np.load(ev/'branch_profile_20261101/composition/source_bindings.npz') as b:
 for ref in sr['references']:
  ident=ref['id'];banks.append(dict(id=ident,height_m=d[ref['source_key']],labels=b[ident+'_labels'],receivers=b[ident+'_receivers'],step_m=75.,features=ref['inventory']['features']))
arrays,report=F.assemble_earth_target_branches(base,free,banks,placement,plan)
with (out/'source_context.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
with np.load(out/'source_context.npz') as d:assert all(np.array_equal(d[k],v,equal_nan=True) for k,v in arrays.items())
ox=free[:,:-1]&free[:,1:];oy=free[:-1]&free[1:];assert np.array_equal(arrays['east_difference_m'][~ox],np.diff(base,axis=1)[~ox],equal_nan=True);assert np.array_equal(arrays['south_difference_m'][~oy],np.diff(base,axis=0)[~oy],equal_nan=True)
assert not np.any(arrays['context_owner'][~free])
selected=placement['node_owner']>0;assert np.array_equal(arrays['context_owner'][selected],placement['node_owner'][selected])
ownership=arrays['context_owner'];sy=arrays['source_y'];sx=arrays['source_x'];perref={b['id']:0 for b in banks};source_counts=[]
for i,(tid,row) in enumerate(zip(placement['chosen_templates'],placement['placements']),1):
 t=plan['templates'][tid];b=banks[t['bank_index']];anchor=int(row[0]);ay,ax=divmod(anchor,base.shape[1])
 # Bound the numerical source context by its actual target extent, not a 7M-cell scan per unit.
 y0=max(0,ay-70);y1=min(base.shape[0],ay+71);x0=max(0,ax-70);x1=min(base.shape[1],ax+71);sl=np.s_[y0:y1,x0:x1];mask=ownership[sl]==i
 yy=sy[sl][mask];xx=sx[sl][mask];z=b['height_m'];expected=z[yy,xx]-z[tuple(t['source_receiving_yx'])]+row[2]
 assert np.array_equal(arrays['source_texture_m'][sl][mask],expected);perref[b['id']]+=int(mask.sum());source_counts.append(int(mask.sum()))
ids=np.flatnonzero(ownership);owners=ownership.ravel()[ids]-1;template_ids=placement['chosen_templates'][owners]
bank_at=np.array([t['bank_index'] for t in plan['templates']])[template_ids];quarter_at=np.array([t['quarter_turn'] for t in plan['templates']])[template_ids]
expected_grad=np.zeros((4,base.size));rotations=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
for bi,b in enumerate(banks):
 for turn,rot in enumerate(rotations):
  p=ids[(bank_at==bi)&(quarter_at==turn)];yy=sy.ravel()[p];xx=sx.ravel()[p];z=b['height_m']
  for k,direction in enumerate(((0,1),(0,-1),(1,0),(-1,0))):
   dy,dx=np.array(direction)@rot;expected_grad[k,p]=z[yy+dy,xx+dx]-z[yy,xx]
expected_grad=expected_grad.reshape((4,*base.shape))
ex=np.diff(base,axis=1);ey=np.diff(base,axis=0);ex[ox]+=(.5*(expected_grad[0,:,:-1]-expected_grad[1,:,1:]))[ox];ey[oy]+=(.5*(expected_grad[2,:-1]-expected_grad[3,1:]))[oy]
assert np.array_equal(ex,arrays['east_difference_m'],equal_nan=True) and np.array_equal(ey,arrays['south_difference_m'],equal_nan=True)
report.update(payload_sha256=sha(out/'source_context.npz'),placement_sha256=plan['payload_sha256'],manifest_sha256=sha(src/'PLACEMENT.json'),producer_sha256=sha(F.__file__),script_sha256=sha(__file__),checks=['saved_arrays_exact','complete_unit_context_ownership_exact','every_context_sample_matches_source_and_datum','no_held_ownership','held_crossing_differences_exact'],per_reference_context_cells=perref,context_cells_per_unit_percentiles=np.percentile(source_counts,[0,5,50,95,100]).tolist(),seconds=time.perf_counter()-start,terrain_attempts=0)
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(report),flush=True)
if report['unsupported_cells']:raise SystemExit('HOLD: uncovered source context; no target height solve')
