"""Independent increasing-level union-find certificate for all saved sink bounds."""
import argparse,hashlib,json,sys,traceback,time
from pathlib import Path
import numpy as np
from numba import njit
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/fd13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
@njit(cache=False)
def root(par,i):
 while par[i]!=i:par[i]=par[par[i]];i=par[i]
 return i
@njit(cache=False)
def union_bounds(level,order,ports,sinks,h,w):
 n=len(level);par=np.full(n,-1,np.int32);size=np.zeros(n,np.int32);wet=np.zeros(n,np.uint8)
 head=np.full(n,-1,np.int32);tail=np.full(n,-1,np.int32);nextq=np.full(len(sinks),-1,np.int32);qmap=np.full(n,-1,np.int32)
 ans=np.full(len(sinks),np.nan)
 for k in range(len(sinks)):qmap[sinks[k]]=k
 for i in order:
  par[i]=i;size[i]=1;wet[i]=ports[i];head[i]=tail[i]=qmap[i];threshold=level[i]
  if wet[i] and head[i]>=0:ans[head[i]]=threshold;head[i]=tail[i]=-1
  y=i//w;x=i%w
  for dy in (-1,0,1):
   for dx in (-1,0,1):
    yy=y+dy;xx=x+dx
    if (dy==0 and dx==0) or yy<0 or yy>=h or xx<0 or xx>=w:continue
    j=yy*w+xx
    if par[j]<0:continue
    p=root(par,i);q=root(par,j)
    if p==q:continue
    if size[p]<size[q]:p,q=q,p
    if head[q]>=0:
     if head[p]<0:head[p]=head[q];tail[p]=tail[q]
     else:nextq[tail[p]]=head[q];tail[p]=tail[q]
    wet[p]|=wet[q];par[q]=p;size[p]+=size[q]
    if wet[p] and head[p]>=0:
     k=head[p]
     while k>=0:ans[k]=threshold;k=nextq[k]
     head[p]=tail[p]=-1
 return ans
t=time.perf_counter();P=R/'ChatGPT/world_model/evidence/LP_R04_20261025/lp5012/candidate_r1/out'
entry=read(P/'journal/commit-000001.json');blob=P/'journal'/entry['blob']['path'];assert sha(blob)==entry['blob']['sha256']
f=np.load(blob);z=f['height_m'];carved=f['carved_m'];floor=f['feasibility_floor_m'];fixed=f['authored_fixed']|f['context_fixed'];ports=f['outlets'];rec=f['receiver'].ravel()
r=read(D/'diagnose_r1/out/REPORT.json');p=R/r['sink_evidence']['path'];assert sha(p)==r['sink_evidence']['sha256'];q=np.load(p);sinks=q['sink_indices'];assert np.array_equal(sinks,np.flatnonzero((rec<0)&~ports.ravel()))
lower=np.maximum(carved.astype(float)-r['cut_bound_m'],floor);lower[fixed]=carved[fixed]
ans=union_bounds(lower.ravel(),np.argsort(lower.ravel()),ports.ravel(),sinks,*z.shape)
assert np.isfinite(ans).all();difference=float(np.max(np.abs(ans-q['required_lower_bound_m'])));assert difference<1e-9
blocked=ans>z.ravel()[sinks].astype(float)+1e-9
assert int(blocked.sum())==r['optimistic_bound']['impossible_sink_count']
assert int(q['basin_cells'][blocked].sum())==r['optimistic_bound']['impossible_sink_upstream_cells']
del lower
floor_ans=union_bounds(floor.ravel(),np.argsort(floor.ravel()),ports.ravel(),sinks,*z.shape)
floor_blocked=floor_ans>z.ravel()[sinks].astype(float)+1e-9
fixed_sinks=sinks[fixed.ravel()[sinks]];fixed_rows=[]
for i in fixed_sinks:
 y,x=divmod(int(i),z.shape[1]);rows={}
 for key in ('baseline_m','initial_m','carved_m','breached_m','widened_m','height_m'):
  b=f[key][y-1:y+2,x-1:x+2];rows[key]=b.tolist()
 fixed_rows.append(dict(index=int(i),yx=[y,x],authored=bool(f['authored_fixed'].ravel()[i]),context=bool(f['context_fixed'].ravel()[i]),neighborhoods=rows))
out=dict(passed=True,independent_algorithm='increasing-level disjoint-set connectivity; no flood producer or heap helpers',
 complete_cells=z.size,sinks_verified=len(sinks),maximum_bound_difference_m=difference,
 cut_and_receiving_floor_impossible_sinks=int(blocked.sum()),upstream_cells_of_impossible_sinks=int(q['basin_cells'][blocked].sum()),
 receiving_floor_only_impossible_sinks=int(floor_blocked.sum()),fixed_terminal_details=fixed_rows,
 conclusion='Receiving-floor feasibility alone omits the finite per-cell incision bound. Global route feasibility must include both before initialization/carving; retrying the same repair cannot fix the certified impossible sinks.',
 limits=['No new terrain, repair or relaxed cut limit.','The remaining sinks are not proved repairable; length, positive grade, fixed ordering and algorithm search remain additional constraints.'],
 source_report_sha256=sha(D/'diagnose_r1/out/REPORT.json'),sink_evidence_sha256=sha(p),saved_blob_sha256=entry['blob']['sha256'],worker_seconds=time.perf_counter()-t)
(a.out/'VERIFY.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='fixed_terminal_details'}))
