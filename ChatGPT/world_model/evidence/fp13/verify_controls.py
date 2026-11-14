"""Independent spherical lengths/receivers and height-sorted interval readback."""
import argparse,json,hashlib,sys,traceback
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/fp13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)))
sys.path.insert(0,str(D))
from graded_interval_prototype import prepare_intervals
from numba import njit
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
digest=lambda z:hashlib.sha256(memoryview(np.ascontiguousarray(z))).hexdigest()
report=read(D/'graded_controls_r2/out/REPORT.json');source=R/report['files'][0]['path']
with source.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==report['files'][0]['sha256']
with np.load(source) as f:z=f['baseline_m'];fixed=f['authored_fixed']|f['context_fixed'];ports=f['outlets']
frame=read(R/report['files'][1]['path'])['profile']['metric_frame'];h,w=z.shape
latitude=frame['lat_n']-(np.arange(h)+.5)*frame['dlat_deg']
# Reconstruct the Cëaroi sphere directly, without sheet geometry or router calls.
north=np.float32(10512.07*np.pi/180*frame['dlat_deg']).astype(float)
east=(10512.07*np.pi/180*frame['dlon_deg']*np.cos(np.deg2rad(latitude))).astype(np.float32).astype(float)
best=np.zeros(z.shape);rec=np.full(z.shape,-1,np.int32);length=np.ones(z.shape,np.float32);ids=np.arange(z.size,dtype=np.int32).reshape(z.shape)
for dy in (-1,0,1):
 for dx in (-1,0,1):
  if dy==dx==0:continue
  sy=slice(max(0,-dy),min(h,h-dy));sx=slice(max(0,-dx),min(w,w-dx));ty=slice(max(0,dy),min(h,h+dy));tx=slice(max(0,dx),min(w,w+dx))
  dist=np.sqrt((dy*north)**2+(dx*east[sy,None])**2)*1000
  slope=(z[sy,sx].astype(float)-z[ty,tx])/dist
  take=(slope>best[sy,sx])&~ports[sy,sx]
  best[sy,sx][take]=slope[take];rec[sy,sx][take]=ids[ty,tx][take]
  length[sy,sx][take]=np.broadcast_to(dist,slope.shape)[take]
assert digest(rec.ravel())==report['receiver_sha256']
assert np.array_equal(rec<0,ports)
order=np.argsort(-z.ravel(),kind='stable');r=rec.ravel();edge=np.flatnonzero(r>=0);par=r[edge]
@njit(cache=False)
def terminal_roots(order,r):
 roots=np.full(len(r),-1,np.int32)
 for k in range(len(order)-1,-1,-1):
  i=order[k];roots[i]=i if r[i]<0 else roots[r[i]]
 return roots
roots=terminal_roots(order,r);assert np.all(roots>=0) and np.all(ports.ravel()[roots])
delta=z.ravel()[edge].astype(float)-z.ravel()[par];lengths=length.ravel()[edge].astype(float)
assert float(delta.min())>0 and 15<lengths.min()<lengths.max()<75
drops=np.zeros(z.size);drops[edge]=np.minimum(.005*lengths,.5*delta)
fixed_below=int(np.sum((delta<.005*lengths)&fixed.ravel()[edge]&fixed.ravel()[par]))
assert fixed_below==report['fully_fixed_edges_below_requested']==224521
for row in report['rows']:
 lo,hi=prepare_intervals(z,fixed,ports,r,order,row['down_m'],row['up_m'],drops)
 assert digest(lo)==row['lower_sha256'] and digest(hi)==row['upper_sha256']
 assert np.all(lo[edge].astype(float)-lo[par]>=drops[edge]) and np.all(hi[edge].astype(float)-hi[par]>=drops[edge])
 assert np.all(lo<=z.ravel()) and np.all(hi>=z.ravel())
 del lo,hi
result=dict(passed=True,cells=z.size,independent_receivers_match_exactly=True,independent_spherical_lengths_metres=True,
 all_cells_reach_declared_ports=True,independent_height_sorted_order=True,interval_hashes_match=True,
 all_interval_edge_inequalities_verified=True,fixed_edges_below_requested_grade=fixed_below,
 limitation='Full-grid interval closure kernel is reused for readback; its independent ancestry/descendant oracle is in the analytic fixture. Receivers, lengths, topological ordering, all-edge invariants and roots are independently reconstructed here.',
 superseded_metric_reports=['controls_r1 physical_edge_grade_min only','graded_controls_r1 grade field, bounds and metrics'],
 current_metric_report='graded_controls_r2/out/REPORT.json',no_real_terrain_constructed=True,new_layouts=0,new_terrain_attempts=0)
(a.out/'VERIFY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
