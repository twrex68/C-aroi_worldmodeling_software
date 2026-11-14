"""Read-only saved-phase and optimistic cut-feasibility diagnosis. No carver/repair calls."""
import argparse,json,hashlib,sys,traceback,time
from pathlib import Path
import numpy as np
from numba import njit
import cearoi_erosion_v4 as E
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
@njit(cache=False)
def terminal_roots(rec):
 n=len(rec);roots=np.full(n,-1,np.int32)
 for i in range(n):
  if rec[i]<0:roots[i]=i
 for i in range(n):
  if roots[i]>=0:continue
  q=i
  while roots[q]<0:q=rec[q]
  end=roots[q];q=i
  while roots[q]<0:
   nxt=rec[q];roots[q]=end;q=nxt
 return roots
def pit_mask(z):
 h,w=z.shape;lower=np.zeros(z.shape,bool);equal=np.zeros(z.shape,bool)
 for dy in (-1,0,1):
  for dx in (-1,0,1):
   if dy==dx==0:continue
   ys=slice(max(0,-dy),min(h,h-dy));xs=slice(max(0,-dx),min(w,w-dx));yn=slice(max(0,dy),min(h,h+dy));xn=slice(max(0,dx),min(w,w+dx))
   lower[ys,xs]|=z[yn,xn]<z[ys,xs];equal[ys,xs]|=z[yn,xn]==z[ys,xs]
 return ~lower,equal
def quant(x):return {str(q):float(np.percentile(x,q)) for q in (0,25,50,75,90,99,100)} if len(x) else {}
t=time.perf_counter();P=R/'ChatGPT/world_model/evidence/LP_R04_20261025/lp5012';C=P/'candidate_r1/out';entry=read(C/'journal/commit-000001.json');blob=C/'journal'/entry['blob']['path']
assert sha(blob)==entry['blob']['sha256'];report=read(C/'REPORT.json');oldverify=read(P/'verify_r2/out/VERIFICATION.json')
f=np.load(blob);fixed=f['authored_fixed']|f['context_fixed'];ports=f['outlets'];z=f['height_m'];rec=f['receiver'].ravel();base=f['baseline_m'];ny,nx=z.shape;n=z.size
linked=np.flatnonzero(rec>=0);assert np.all(z.ravel()[linked]>z.ravel()[rec[linked]]);del linked
roots=terminal_roots(rec);reach=ports.ravel()[roots];assert int((~reach).sum())==oldverify['unconnected_cells']
sinks=np.flatnonzero((rec<0)&~ports.ravel());assert len(sinks)==121671
basins=np.bincount(roots,minlength=n);phases=[]
for name in ('baseline_m','initial_m','carved_m','breached_m','widened_m','height_m'):
 field=f[name];pits,equal=pit_mask(field);pits&=~ports
 assert np.array_equal(field[fixed],base[fixed])
 phases.append(dict(phase=name,interior_terminals=int(pits.sum()),equal_neighbor_terminals=int((pits&equal).sum()),strict_local_minima=int((pits&~equal).sum()),fixed_terminals=int((pits&fixed).sum())))
 if name=='height_m':assert np.array_equal(pits.ravel(),(rec<0)&~ports.ravel())
 del field,pits,equal
carved=f['carved_m'];floor=f['feasibility_floor_m'];cap=report['profile']['connectivity']['max_cut_m'];lower=np.maximum(carved.astype(float)-cap,floor);lower[fixed]=carved[fixed]
assert np.all(z.astype(float)>=lower-1e-9)
# This is a necessary condition only: even allowing arbitrarily long, zero-grade
# cuts, a path cannot cross a cell whose lower bound is above the starting sink.
# It is a diagnostic cost field, never written as terrain or used by a constructor.
required=E.fill_epsilon(lower,ports,0.,np.ones(8,float),False).reshape(z.shape)
margin=required.ravel()[sinks]-z.ravel()[sinks].astype(float)
blocked=margin>1e-9;blocked_nodes=np.zeros(n,bool);blocked_nodes[sinks[blocked]]=True
blocked_upstream=int(blocked_nodes[roots].sum())
samples=sinks[np.argsort(basins[sinks])[-12:][::-1]]
sample_rows=[dict(index=int(i),yx=[int(i//nx),int(i%nx)],basin_cells=int(basins[i]),height_m=float(z.ravel()[i]),
 minimum_barrier_m=float(required.ravel()[i]),barrier_above_sink_m=float(required.ravel()[i]-z.ravel()[i]),
 remaining_local_cut_m=float(z.ravel()[i]-lower.ravel()[i])) for i in samples]
out=dict(saved_blob_sha256=entry['blob']['sha256'],read_only_saved_terrain=True,terrain_attempts=0,cells=n,
 phase_terminal_counts=phases,unconnected_cells=int((~reach).sum()),final_sink_count=len(sinks),
 cut_bound_m=cap,optimistic_bound=dict(method='zero-grade minimum-barrier path over max(carved - max_cut, receiving_floor), fixed heights exact',
 ignores=['maximum breach length','positive minimum grade','endpoint ordering at fixed cells'],
 impossible_sink_count=int(blocked.sum()),impossible_sink_upstream_cells=blocked_upstream,
 barrier_excess_m=quant(margin[blocked]),not_ruled_out_sink_count=int((~blocked).sum()),
 limitation='Necessary condition: a pass is not proof of a realizable incision route. A positive barrier excess proves no cut-only path under the retained per-cell floor.'),
 remaining_cut_at_sinks_m=quant(z.ravel()[sinks]-lower.ravel()[sinks]),largest_sink_basins=sample_rows,
 main_passes=report['generation']['connectivity_repair']['passes'],
 alternate_port_no_change_passes=sum(x.get('changed_cells',0)==0 for x in report['generation']['connectivity_repair']['alternate_ports']),
 native_candidate_status_unchanged=True,source_code_changed=False,worker_seconds=time.perf_counter()-t)
np.savez_compressed(a.out/'SINK_BOUNDS.npz',sink_indices=sinks,basin_cells=basins[sinks],height_m=z.ravel()[sinks],required_lower_bound_m=required.ravel()[sinks],floor_m=lower.ravel()[sinks])
out['sink_evidence']=dict(path=(a.out/'SINK_BOUNDS.npz').relative_to(R).as_posix(),sha256=sha(a.out/'SINK_BOUNDS.npz'))
out['input_files']=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in (C/'REPORT.json',P/'verify_r2/out/VERIFICATION.json',R/'v3_new_world/modeling/scripts/cearoi_erosion_v4.py')]
(a.out/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:out[k] for k in ('phase_terminal_counts','unconnected_cells','optimistic_bound','worker_seconds')}))
