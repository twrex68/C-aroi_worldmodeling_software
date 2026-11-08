"""Recover saved solved local problem; retain original failed audit verbatim.
The r5 global audit incorrectly imposed new old-tree flat requirements outside
its free support, even where actual routing was not flat. Validate the solved
problem, all PRIOR requirements and unchanged surroundings independently.
No solver rerun, tolerance weakening, or terrain acceptance.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'holistic_fine_grade_fit_20261103_r5';out=ev/'holistic_fine_grade_recover_20261103';work=ev/'_w_hfrec_20261103';out.mkdir();work.mkdir()
import numpy as np
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  event=read(src/'solver_03.json');assert event['info']['status']=='Solved' and sha(src/'solver_03.npz')==event['arrays_sha256']
  proof=read(src/'PREFLIGHT.json');y0,y1,x0,x1=proof['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1]
  with np.load(src/'fit_inputs.npz') as d:base=d['base_m'];free=d['free'];edges=d['edges'];required=d['drops']
  with np.load(src/'solver_03.npz') as d:correction=d['correction'];multipliers=d['multipliers']
  assert correction.shape==(int(free.sum()),) and multipliers.shape==(len(edges),)
  delta=np.zeros(base.shape);delta[free]=correction;fitted=base+delta
  actual=fitted.ravel()[edges[:,0]]-fitted.ravel()[edges[:,1]];slack=actual-required
  # Independent normal-equation residual for the original unit-conductance
  # source-gradient objective. Free support is strictly inside this crop.
  assert not free[[0,-1]].any() and not free[:,[0,-1]].any()
  residual=4*delta;residual[1:]-=delta[:-1];residual[:-1]-=delta[1:];residual[:,1:]-=delta[:,:-1];residual[:,:-1]-=delta[:,1:]
  np.add.at(residual.ravel(),edges[:,0],-multipliers);np.add.at(residual.ravel(),edges[:,1],multipliers)
  stat=float(abs(residual[free]).max());violation=float(np.maximum(-slack,0).max());gap=float(abs(np.dot(multipliers,slack)))
  assert stat<1e-7 and violation<1e-8 and np.min(multipliers)>=-1e-9 and gap<1e-5
  prior=ev/'holistic_fine_grade_fit_20261103_r4';prior_report=read(prior/'READBACK.json');assert sha(prior/'diagnostic_surface.npz')==prior_report['payload_sha256']
  with np.load(prior/'diagnostic_surface.npz') as d:z=d['height_m']
  assert np.array_equal(z[sl],base);result=z.copy();result[sl]=fitted
  unchanged=np.ones(z.shape,bool);unchanged[sl]=~free;assert np.array_equal(result[unchanged],z[unchanged])
  with np.load(ev/'holistic_sparse_capture_readback_20261102/routing.npz') as d:recv=d['raw_receivers'].ravel()
  pr=read(prior/'PREFLIGHT.json');a,b,c,d=pr['bbox_yxyx'];prior_required=np.zeros(z.shape)
  with np.load(prior/'fit_inputs.npz') as saved:prior_required[a:b,c:d]=saved['required_m']
  positive=prior_required.ravel()>0;old_slack=(result.ravel()-result.ravel()[np.maximum(recv,0)]-prior_required.ravel())[positive]
  assert old_slack.min()>=-1e-8
  with (out/'diagnostic_surface.npz').open('xb') as f:np.savez_compressed(f,height_m=result);f.flush();os.fsync(f.fileno())
  report=dict(status='RETAINED_LOCAL_SOLVE_RECOVERED_REQUIRES_READBACK',source_directory=str(src),source_surface_sha256=prior_report['payload_sha256'],payload_sha256=sha(out/'diagnostic_surface.npz'),input_sha256=sha(src/'fit_inputs.npz'),solver_sha256=event['arrays_sha256'],independent_stationarity_max=stat,independent_violation_m=violation,independent_complementarity_gap=gap,prior_physical_requirements_preserved=int(positive.sum()),prior_minimum_margin_m=float(old_slack.min()),unchanged_outside_local_support=True,free_cells=int(free.sum()),maximum_change_m=float(abs(delta).max()),layouts=0,terrain_attempts=0,original_worker_failure_preserved=True,limitations=['Original r5 final audit requested unsolved new old-tree requirements outside the local domain; these are not silently asserted satisfied.','All original solver constraints and prior physical requirements verified; actual routing, source fidelity and morphology remain independent.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
