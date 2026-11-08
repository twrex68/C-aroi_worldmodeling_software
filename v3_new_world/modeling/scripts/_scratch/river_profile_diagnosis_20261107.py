"""Independent saved readback and shelf attribution, not another terrain fit.
REUSE CHECK: accepted course samples, F124 explicit monotonicity switch and
F123 baseline. Remove only the order inequality to distinguish its effect
from the curvature objective; no inferred Earth source truth or bank changes.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'river_profile_qualification_20261107';out=ev/'river_profile_diagnosis_20261107';work=ev/'_w_rpd_20261107';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x',encoding='utf-8') as f:json.dump(j,f,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist());f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import l3_plains_stage_v124 as F
 report=read(src/'READBACK.json');assert sha(src/'profiles.npz')==report['payload_sha256'];refs=[r['id'] for r in report['references'] if r['id']!='receiving']
 with np.load(src/'profiles.npz') as f:p={k:f[k] for k in f.files}
 rows=[];payload={}
 for row in report['references']:
  key=row['id'];z=p[key+'_raw_m'];d=p[key+'_distance_m'];n=len(z);r=np.r_[np.arange(1,n),-1];length=np.r_[np.diff(d),0.];fixed={0:float(z[0])} if key=='receiving' else {n-1:float(z[-1])}
  if key!='receiving':
   assert sha(row['locator']['source'])==row['locator']['sha256']
   with np.load(row['locator']['source']) as f:assert np.array_equal(z,f['height_m'].ravel()[p[key+'_native_indices']])
  for name,variant in row['variants'].items():
   y=p[key+'_'+name];assert np.max(np.diff(y))<1e-5 and all(y[i]==v for i,v in fixed.items())
   # Independently reconstruct the paper's discrete scalar objective.
   second=2/(length[:-2]+length[1:-1])*((y[:-2]-y[1:-1])/length[:-2]-(y[1:-1]-y[2:])/length[1:-1]);scale=25**2*variant['solve']['smoothing_k']*np.sqrt(n/(n-2));res=z-y;tau=variant['solve']['quantile'];objective=np.sum(np.maximum(tau*res,(tau-1)*res))+np.sum((scale*second)**2)
   assert abs(objective-variant['solve']['objective'])<1e-5 and abs(objective-variant['solve']['solver_objective'])<1e-4
  free,diag=F.qualify_earth_longitudinal_profile(z,r,length,fixed,refs,quantile=.5,smoothing_k=5.,grid_spacing_m=25.,monotone=False,seconds_limit=20.)
  payload[key+'_no_order']=free
  def longest(y,absolute=False):
   grad=-np.diff(y)/np.diff(d);mask=(abs(grad) if absolute else grad)<=1e-5;best=run=0.;start=beststart=bestend=0
   for i,(m,l) in enumerate(zip(mask,np.diff(d))):
    if m:
     if run==0:start=i
     run+=l
     if run>best:best=run;beststart=start;bestend=i+1
    else:run=0.
   return dict(length_m=float(best),start_index=beststart,end_index=bestend,distance_km=[float(d[beststart]/1000),float(d[bestend]/1000)])
  y=p[key+'_k5_q0.5'];shelf=longest(y);lo=shelf['start_index'];hi=shelf['end_index'];floor=np.minimum.accumulate(z);maxrise=np.max(z-floor);width=np.maximum.accumulate(z[::-1])[::-1]-np.minimum.accumulate(z)
  diagnostic=dict(id=key,raw_local_adverse_rise_m=float(maxrise),raw_envelope_max_width_m=float(max(0,width.max())),k5_shelf=shelf,
    raw_height_range_within_shelf_m=float(np.ptp(z[lo:hi+1])),minimum_raw_height_minus_comparison_endpoint_m=float(z.min()-z[-1]),shelf_touches_comparison_endpoint=bool(hi==n-1),
    no_order_near_flat=longest(free,absolute=True),no_order_uphill_edges=int((np.diff(free)>1e-6).sum()),no_order_fit=diag,
    no_order_max_change_m=float(np.max(abs(free-z))),maximum_order_constraint_effect_m=float(np.max(abs(free-y))))
  rows.append(diagnostic);print(json.dumps(diagnostic),flush=True)
 with (out/'diagnostics.npz').open('xb') as f:np.savez_compressed(f,**payload);f.flush();os.fsync(f.fileno())
 protected={'accepted_pilot':ev/'holistic_profile_integrity_20261103_r6/diagnostic_surface.npz','accepted_fit':ev/'production_connected_fit_20261107/fitted.npz'}
 hashes={k:sha(v) for k,v in protected.items()};assert hashes['accepted_pilot']=='1644165aa58da12e9289c5fb40226859197ed895327528bb4c14af93d1c94a15';assert hashes['accepted_fit']=='8c7a77ce12e51c8995958afd32b0eee9d9dfc25fd5bd066cf42e795e3279301d'
 save('READBACK.json',dict(status='EQUATIONS_QUALIFIED_STRICT_ORDER_PROFILE_NOT_ADMITTED',references=rows,source_comparison_sha256=sha(src/'READBACK.json'),diagnostic_payload_sha256=sha(out/'diagnostics.npz'),independent_objective_and_source_readback_pass=True,accepted_hashes=hashes,original_terrain_changed=False,terrain_attempts=0,production_adopted=False,limitations=['No-order alternative isolates the cause, but is not an approved drainage solution.','Source paths are routing-derived guides, not independently mapped perennial channels.','Long shelves and sensitive profile changes block automatic method adoption.']))
