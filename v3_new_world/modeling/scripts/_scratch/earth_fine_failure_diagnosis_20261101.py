"""Read-only diagnosis of saved source/bed constraints and failed iterates.
REUSE CHECK: rg of earth* scratch diagnostics and source-gradient derivation;
retry preflight r2 provides checkpoint slack, novelty checker provides gradient
comparisons, F55 defines the exact objective. Extend those readback methods here;
no solver, terrain generation, rendered field or acceptance is produced.
"""
import argparse,hashlib,json,os,time
from pathlib import Path
import numpy as np
ap=argparse.ArgumentParser()
for k in ('profile','generation','out'):ap.add_argument('--'+k,required=True)
a=ap.parse_args();started=time.perf_counter();out=Path(a.out);out.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
cfg=read(a.profile);gen=Path(a.generation);failure=read(gen/'FAILURE.json')
assert not (gen/'terrain_75m.npz').exists()
for p in ('source','guard','assembly','witness'):assert sha(cfg[p])==cfg['inputs'][cfg[p]]
with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid']
with np.load(cfg['guard']) as d:free=d['allowed']
with np.load(cfg['witness']) as d:edges=d['edges'];drops=d['drops']
with np.load(cfg['assembly']) as d:gx=d['east_difference_m'];gy=d['south_difference_m'];texture=d['source_texture_m']
placement=Path(cfg['assembly']).parents[1]/'placement/placement.npz'
assert sha(placement)==cfg['inputs'][str(placement)]
with np.load(placement) as d:owner=d['node_owner'];chosen=d['chosen_templates']
p,q=edges.T;bf=base.ravel();ff=free.ravel();of=owner.ravel();tol=min(1e-7,float(drops.min())/4)
internal=(of[p]>0)&(of[p]==of[q]);exit_edge=(of[p]>0)&~internal
categories={'internal_source_unit':internal,'source_unit_exit':exit_edge,'unowned_context':ff[p]&(of[p]==0),'fixed_inflow':~ff[p]}
assert sum(int(m.sum()) for m in categories.values())==len(edges)
def stats(x):
 x=np.asarray(x);return dict(count=int(x.size),minimum=float(x.min()),p05=float(np.percentile(x,5)),median=float(np.median(x)),p95=float(np.percentile(x,95)),maximum=float(x.max())) if x.size else dict(count=0)
base_drop=bf[p]-bf[q];source_drop=texture.ravel()[p]-texture.ravel()[q]
seed_drop=base_drop+source_drop;seed_conflict=internal&(seed_drop<drops-tol)
source_audit=dict(internal_unit_edges=int(internal.sum()),source_only_nondescending=int(np.sum(internal&(source_drop<=0))),baseline_uphill_internal_edges=int(np.sum(internal&(base_drop<0))),source_plus_bed_conflicting_edges=int(seed_conflict.sum()),source_plus_bed_conflicting_drop_m=stats(seed_drop[seed_conflict]),source_drop_m=stats(source_drop[internal]),baseline_drop_m=stats(base_drop[internal]),note='Exact endpoint differences within each complete source unit; adding the regional bed can reverse its original downhill direction. No diagonal interpolation is used.')
checkpoints=[];prior=Path(cfg['retained_solver_seed']);current=sorted(gen.glob('solver_return_*.npz'))
assert current
for path in [prior,*current]:
 with np.load(path) as d:correction=d['correction']
 assert correction.shape==(int(free.sum()),) and np.isfinite(correction).all()
 z=base.copy();z[free]+=correction;slack=z.ravel()[p]-z.ravel()[q]-drops
 grouped={name:dict(edges=int(m.sum()),violations=int(np.sum(m&(slack<-tol))),slack_m=stats(slack[m])) for name,m in categories.items()}
 gradient={}
 for name,left,right,desired,actual,bed in (('east',owner[:,:-1],owner[:,1:],gx,np.diff(z,axis=1),np.diff(base,axis=1)),('south',owner[:-1],owner[1:],gy,np.diff(z,axis=0),np.diff(base,axis=0)):
  m=(left>0)&(left==right);s=(desired-bed)[m];t=(actual-bed)[m]
  gradient[name]=dict(edges=int(m.sum()),source_increment_rms_m=float(np.sqrt(np.mean(s*s))),iterate_increment_rms_m=float(np.sqrt(np.mean(t*t))),increment_error_rms_m=float(np.sqrt(np.mean((t-s)**2))),full_objective_edge_error_rms_m=float(np.sqrt(np.mean((actual[m]-desired[m])**2))))
 checkpoints.append(dict(path=str(path),sha256=sha(path),correction_m=stats(correction),violations=int(np.sum(slack<-tol)),near_active_feasible=int(np.sum((slack>=-tol)&(slack<=tol))),minimum_valid_height_m=float(z[valid].min()),grouped=grouped,gradient_diagnostics=gradient,not_terrain=True))
result=dict(status='FAILURE_CAUSE_DIAGNOSTICS_NO_TERRAIN',profile_sha256=sha(a.profile),script_sha256=sha(__file__),inputs={k:dict(path=cfg[k],sha256=sha(cfg[k])) for k in ('source','guard','assembly','witness')},source_bed_compatibility=source_audit,checkpoints=checkpoints,solver_history=failure['solver_history'],seconds=time.perf_counter()-started,limitations=['Partial iterates cannot establish final fidelity, stationarity or hydrologic acceptance.','Source/bed conflicts diagnose objective-versus-order tension; they do not make the certified feasible inequalities mathematically inconsistent.','No extra solve, terrain candidate, relaxed constraint or new layout.'])
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(dict(status=result['status'],source_bed_compatibility=source_audit,checkpoints=[{k:c[k] for k in ('path','violations','near_active_feasible','correction_m','grouped','gradient_diagnostics')} for c in checkpoints],seconds=result['seconds'])),flush=True)
