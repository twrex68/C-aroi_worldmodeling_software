"""Construct only deterministic analytic fixtures, with an independent oracle."""
import argparse,json,hashlib,sys,traceback
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)))
sys.path.insert(0,str(Path(__file__).parent))
from graded_interval_prototype import prepare_intervals,select_analytic,close_intervals
from world_model.drainage_contracts import cut_barrier_bound,fixed_outflow_check

def raw_routes(z,ports):
 h,w=z.shape;rec=np.full(z.size,-1,np.int32)
 for y in range(h):
  for x in range(w):
   if ports[y,x]:continue
   best=0.
   for dy in (-1,0,1):
    for dx in (-1,0,1):
     if (dy==dx==0) or not(0<=y+dy<h and 0<=x+dx<w):continue
     slope=(float(z[y,x])-float(z[y+dy,x+dx]))/np.hypot(dy,dx)
     if slope>best:best=slope;rec[y*w+x]=(y+dy)*w+x+dx
 assert np.array_equal(rec<0,ports.ravel())
 for start in range(z.size):
  node=start;seen=set()
  while rec[node]>=0:
   assert node not in seen and z.ravel()[node]>z.ravel()[rec[node]]
   seen.add(node);node=int(rec[node])
  assert ports.ravel()[node]
 return rec

n=49;y,x=np.indices((n,n));base=(400.-.25*x+.015*y).astype(np.float32)
fixed=np.zeros(base.shape,bool);fixed[[0,-1],:]=True;fixed[:,[0,-1]]=True;fixed[24,23]=True
ports=np.zeros(base.shape,bool);ports[:,-1]=True
# Analytic eastward forest, distinct from the independently measured steepest routes.
rec=np.arange(n*n,dtype=np.int32).reshape(n,n)+1;rec[:,-1]=-1;rec=rec.ravel()
order=np.arange(n*n,dtype=np.int32)
drops=np.where(rec>=0,.125,0.)
lo,hi=prepare_intervals(base,fixed,ports,rec,order,8.,8.,drops)
desired=(base+5*np.sin(x*.41)*np.cos(y*.37)).astype(np.float32);desired[fixed]=base[fixed]
initial=select_analytic(desired.ravel(),lo,hi,rec,order,drops).reshape(base.shape)
assert np.array_equal(initial[fixed],base[fixed]) and np.max(abs(initial.astype(float)-base))<=8.
raw_routes(initial,ports);assert fixed_outflow_check(base,initial,fixed,ports)['passed']
clo,chi=prepare_intervals(initial,fixed,ports,rec,order,3.,0.,drops)
desired_cut=(initial-2.5*(.5+.5*np.sin(x*.23+y*.31))).astype(np.float32);desired_cut[fixed]=initial[fixed]
final=select_analytic(desired_cut.ravel(),clo,chi,rec,order,drops).reshape(base.shape)
assert np.all((final.ravel()[:-1].astype(float) if False else final.ravel())[rec>=0].astype(float)-final.ravel()[rec[rec>=0]]>=drops[rec>=0])
assert np.array_equal(final[fixed],base[fixed]) and np.all(final<=initial) and np.max(initial.astype(float)-final)<=3.
raw_routes(final,ports);assert fixed_outflow_check(base,final,fixed,ports)['passed']
bound=cut_barrier_bound(initial,fixed,ports,max_cut_m=3.,floor_m=initial.astype(float)-3.)
assert np.all(bound<=final)
# Independent exact ancestry/descendant oracle for the interval closure. Each
# chain walks raw constraints one representable step at a time, no shared pass.
rawlo=(base.ravel()-8).astype(np.float32);rawhi=(base.ravel()+8).astype(np.float32)
rawlo[fixed.ravel()]=base.ravel()[fixed.ravel()];rawhi[fixed.ravel()]=base.ravel()[fixed.ravel()]
oraclelo=np.empty(base.size,np.float32);oraclehi=np.empty(base.size,np.float32)
for node in range(base.size):
 q=node;steps=0;v=rawlo[node]
 while rec[q]>=0:
  q=int(rec[q]);steps+=1;t=rawlo[q]
  for _ in range(steps):t=np.float32(float(t)+.125)
  v=max(v,t)
 oraclelo[node]=v
 row,col=divmod(node,n);v=rawhi[node]
 for upstream in range(col):
  t=rawhi[row*n+upstream]
  for _ in range(col-upstream):t=np.float32(float(t)-.125)
  v=min(v,t)
 oraclehi[node]=v
np.testing.assert_array_equal(lo,oraclelo);np.testing.assert_array_equal(hi,oraclehi)
# Equal locked heights cannot certify a strict edge.
badlo=np.array([1,1],np.float32);badhi=badlo.copy()
bl,bh=close_intervals(badlo,badhi,np.array([1,-1]),np.array([0,1]),np.array([.125,0.]))
assert np.any(bl>bh)
np.savez_compressed(a.out/'ANALYTIC.npz',baseline=base,initial=initial,final=final,desired=desired,fixed=fixed,ports=ports,lo=lo.reshape(base.shape),hi=hi.reshape(base.shape))
result=dict(passed=True,analytic_cells=base.size,real_terrain_constructed=False,new_terrain_attempts=0,new_layouts=0,
 exact_independent_interval_oracle=True,all_raw_paths_reach_ports=True,fixed_heights_exact=True,
 initial_delta_min_m=float((initial-base).min()),initial_delta_max_m=float((initial-base).max()),
 retained_requested_delta_rms_ratio=float(np.linalg.norm((initial-base)[~fixed])/np.linalg.norm((desired-base)[~fixed])),
 final_max_cut_m=float(np.max(initial.astype(float)-final)),final_raises=0,
 fixed_anchor=dict(yx=[24,23],baseline_m=float(base[24,23]),initial_m=float(initial[24,23]),final_m=float(final[24,23])),
 limits=['Numerical feasibility only, not district morphology, novelty, calibrated erosion or a production recipe.',
 'Witness paths may impose aligned valleys; no morphology or amplitude-retention threshold has been selected.',
 'The illustrative .125 m drop on a 50 m edge is .0025 grade, explicit local adaptation below .005; not a global grade ruling.'],
 prototype_sha256=hashlib.sha256(Path(__file__).with_name('graded_interval_prototype.py').read_bytes()).hexdigest())
(a.out/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
