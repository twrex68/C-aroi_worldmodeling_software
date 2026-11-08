"""Same-QP fixture proof and actual native construction, deliberately no target solve.
REUSE CHECK: accepted fixture from retry preflight, F58 exact backend, existing
physical metric binding, bounded owner. No alternative solver or terrain output.
"""
import hashlib,json,os,time
from pathlib import Path
import numpy as np
import clarabel
import l3_plains_stage_v58 as F
import cearoi_s12_sheet_geom_v3 as G
import cearoi_metric_v1 as M
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'all_rows_preflight_20261101';out.mkdir();started=time.perf_counter()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
fixture=ev/'branch_profile_20261101/fit';rec=read(fixture/'READBACK.json')
assert sha(fixture/'fitted.npz')==rec['payload_sha256']
with np.load(fixture/'fitted.npz') as d:base=d['base'];valid=d['valid'];free=d['free'];witness=d['witness'];edges=d['edges'];drops=d['drops'];accepted=d['fitted']
with np.load(ev/'branch_profile_20261101/composition/branch_input.npz') as d:gx=d['east_difference_m'];gy=d['south_difference_m']
args=(base,valid,~free,gx,gy,np.ones_like(gx),np.ones_like(gy));kw=dict(drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=rec['witness']['suggested_constraint_tolerance_m'],constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_solver_time_limit_s=30.)
null,nr=F.join_earth_gradients(*args,**kw);assert np.array_equal(null,accepted,equal_nan=True)
states=[];full,fr=F.join_earth_gradients(*args,**kw,constraint_all_rows=True,constraint_checkpoint=states.append)
assert fr['iterations']==0 and fr['unconstrained_screen_skipped'] and len(fr['downhill_constraints']['constraint_rounds'])==1
assert states[0]['selected_rows'].size==states[0]['multipliers'].size
assert np.array_equal(full[valid&~free],base[valid&~free]) and np.all(full.ravel()[edges[:,0]]>full.ravel()[edges[:,1]])
resumed,rr=F.join_earth_gradients(*args,**kw,constraint_resume=states[0]);assert np.array_equal(resumed,full,equal_nan=True) and rr['iterations']==0
assert rr['downhill_constraints']['resumed_completed_certificate']
small=dict(default_exact=True,all_rows_certificate=fr['downhill_constraints'],maximum_solution_difference_m=float(np.max(abs(full[valid]-null[valid]))),objective_energy_difference=float(fr['edge_error_energy_after']-nr['edge_error_energy_after']),screen_iterations=fr['iterations'],completed_resume_exact=True)
cfg=read(ev/'fine_retry_preflight_20261101_r2/profile.json')
for key in ('source','guard','assembly','witness','qualification'):assert sha(cfg[key])==cfg['inputs'][cfg[key]]
with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid']
with np.load(cfg['guard']) as d:free=d['allowed']
with np.load(cfg['assembly']) as d:gx=d['east_difference_m'];gy=d['south_difference_m']
with np.load(cfg['witness']) as d:witness=d['witness'];edges=d['edges'];drops=d['drops']
q=read(cfg['qualification']);h,w=base.shape;geom=G.sheet_geom('lp',frame=q['frame']);lat,_=geom.latlon(np.arange(h,dtype=float),np.zeros(h));dy=1000*M.KM_PER_DEG*q['frame']['dlat_deg'];dx=1000*M.ew_km_per_deg(lat)*q['frame']['dlon_deg']
wx=np.broadcast_to((dy/dx)[:,None],(h,w-1));wy=np.broadcast_to(((dx[:-1]+dx[1:])/(2*dy))[:,None],(h-1,w))
native_factory=clarabel.DefaultSolver;native=[];setup={};target_started=time.perf_counter()
class NoTargetSolve(Exception):pass
class DrySolver:
 def solve(self):raise NoTargetSolve('Native object constructed; target solve intentionally unexecuted')
def construct(P,rhs,A,b,cones,settings):
 assert A.shape==(len(edges),int(free.sum())) and len(b)==len(edges)
 t=time.perf_counter();native.append(native_factory(P,rhs,A,b,cones,settings))
 setup.update(variables=P.shape[0],constraints=A.shape[0],quadratic_nonzeros=P.nnz,constraint_nonzeros=A.nnz,constructor_seconds=time.perf_counter()-t,requested_threads=settings.max_threads,linear_solver=settings.direct_solve_method)
 return DrySolver()
clarabel.DefaultSolver=construct
try:
 try:F.join_earth_gradients(base,valid,~free,gx,gy,wx,wy,drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=min(1e-7,float(drops.min())/4),constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_solver_time_limit_s=30.)
 except NoTargetSolve:pass
 else:raise AssertionError('Target solve interception failed')
finally:clarabel.DefaultSolver=native_factory
assert len(native)==1;setup['all_setup_seconds']=time.perf_counter()-target_started
receipt=dict(status='ALL_ROWS_PREPARED_NO_TARGET_SOLVE',fixture=small,actual_setup=setup,producer_sha256=sha(F.__file__),checker_sha256=sha(__file__),inputs={k:dict(path=cfg[k],sha256=sha(cfg[k])) for k in ('source','guard','assembly','witness','qualification')},seconds=time.perf_counter()-started,actual_terrain_attempts=0,limitations=['Actual native construction proves setup and memory coverage, not numerical convergence time.','One full QP avoids subset rediscovery but actual fine-terrain fidelity remains untested.'])
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(receipt),flush=True)
