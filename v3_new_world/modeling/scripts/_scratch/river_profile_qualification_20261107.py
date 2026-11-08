"""Bounded approved profile comparison; no terrain solve.
REUSE CHECK: extend F123 via F124 patcher, retain F123 soft-profile baseline,
reuse accepted F122 branch graph/native GIS and known receiving course.
Analytic and independent optimum checks precede source comparisons. Current
source geometry is reused, not a new bank or Earth-gap reconstruction.
"""
from pathlib import Path
import os,json,hashlib,subprocess,sys,contextlib,traceback,ast
from collections import deque
import numpy as np
from scipy.optimize import linprog
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'river_profile_qualification_20261107';work=ev/'_w_rpq_20261107';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x',encoding='utf-8') as f:json.dump(j,f,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist());f.flush();os.fsync(f.fileno())
def failure(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=failure
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 subprocess.run([sys.executable,'-B',str(s/'_s12_patchers/make_plains_stage_v124.py')],check=True,stdout=log,stderr=log)
 import l3_plains_stage_v124 as F
 import l3_plains_stage_v123 as old
 proposal=ev/'production_receiving_arrangement_20261107';comp=read(proposal/'COMPOSITION.json');inputs=read(proposal/'INPUTS.json');refs=[u['reference_id'] for u in comp['units']]
 functions=lambda p:{n.name:ast.dump(n) for n in ast.parse(Path(p).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
 aa,bb=functions(old.__file__),functions(F.__file__);assert all(bb[k]==v for k,v in aa.items())
 def fit(z,d,*,k=5.,tau=.5,fixed=None,release=None,r=None,monotone=True):
  if r is None:r=np.r_[np.arange(1,len(z)),-1]
  lengths=np.r_[np.diff(d),0.] if np.ndim(d)==1 else d
  return F.qualify_earth_longitudinal_profile(z,r,lengths,({len(z)-1:float(z[-1])} if fixed is None else fixed),refs,quantile=tau,smoothing_k=k,grid_spacing_m=25.,release_curvature=release,monotone=monotone,seconds_limit=20.)
 # Known linear truth, unequal spacings, and exact interior control.
 d=np.r_[0,np.cumsum(np.tile([25.,25.*np.sqrt(2)],20))];truth=20-.004*d
 y,q=fit(truth,d,fixed={17:float(truth[17])});assert np.max(abs(y-truth))<1e-6 and y[17]==truth[17]
 # A marked slope break must remain, even under extreme regularization.
 d2=np.arange(61)*25.;broken=30-.003*d2-.012*np.maximum(0,d2-750);release=np.zeros(61,bool);release[30]=True
 keep,kdiag=fit(broken,d2,k=100.,release=release);smooth,_=fit(broken,d2,k=100.)
 assert np.max(abs(keep-broken))<1e-5 and np.max(abs(smooth-broken))>.05
 # Confluence with differing slopes: no shared-curvature penalty there.
 rz=np.array([3.,2.,4.,2.5,1.,0.]);rr=np.array([1,4,3,4,5,-1]);ll=np.array([25.,25.,25.,25.,25.,0.])
 jy,jq=F.qualify_earth_longitudinal_profile(rz,rr,ll,{5:0.},refs,quantile=.5,smoothing_k=100.,grid_spacing_m=25.,seconds_limit=20.)
 assert jq['confluences']==1 and np.max(abs(jy-rz))<1e-5
 for bad in (np.array([1,0,-1]),np.array([-1,2,-1])):
  try:F.qualify_earth_longitudinal_profile(np.array([3.,2.,1.]),bad,np.ones(3),{2:1.},refs,quantile=.5,smoothing_k=5.,grid_spacing_m=25.)
  except ValueError:pass
  else:raise AssertionError('Invalid graph accepted')
 # Separate linear-program optimum for K=0; independent algorithm (HiGHS).
 zz=np.array([5.,4.,4.5,2.,2.7,1.]);dd=np.arange(6)*25.;ly,lq=fit(zz,dd,k=0.,tau=.37)
 n=len(zz);I=np.eye(n);G=np.zeros((n-1,n));G[np.arange(n-1),np.arange(n-1)]=-1;G[np.arange(n-1),np.arange(1,n)]=1
 eq=np.block([I,I,-I]);eq=np.vstack((eq,np.r_[I[-1],np.zeros(2*n)]))
 lp=linprog(np.r_[np.zeros(n),np.full(n,.37),np.full(n,.63)],A_ub=np.c_[G,np.zeros((n-1,2*n))],b_ub=np.zeros(n-1),A_eq=eq,b_eq=np.r_[zz,zz[-1]],bounds=[(None,None)]*n+[(0,None)]*(2*n),method='highs')
 assert lp.success and abs(lp.fun-lq['objective'])<1e-6
 bump=truth.copy();bump[20]+=8.;by,bq=fit(bump,d);assert abs(by[20]-truth[20])<1.
 # Same existing height/soft-mean-grade baseline and exact default replay.
 def baseline(z,d,module=F):
  step=np.diff(d);grade=max((z[0]-z[-1])/d[-1],1e-6);shape=(1,len(z));r=np.r_[np.arange(1,len(z)),-1];w=(z[-1]+grade*(d[-1]-d))[None,:]
  gx=np.r_[step,step[-1]][None,:]/1000;metric=dict(gxx=gx,gyy=np.full(shape,.025),gxy=np.zeros(shape),gyx=np.zeros(shape))
  a,b=module.fit_earth_receiving_profile(w,z[None,:],np.ones(shape,bool),r,metric,np.full(len(z),grade),np.full(len(z),d[-1]),refs,seconds_limit=20.)
  return a['height_m'],b
 oldy,oq=baseline(truth,d,old);newy,nq=baseline(truth,d);assert np.array_equal(oldy,newy)
 analytic=dict(status='PASS',inherited_functions_ast_exact=True,existing_fitter_default_bit_exact=True,unequal_linear_max_error_m=float(np.max(abs(y-truth))),marked_break_max_error_m=float(np.max(abs(keep-broken))),unreleased_break_max_change_m=float(np.max(abs(smooth-broken))),confluence_error_m=float(np.max(abs(jy-rz))),independent_linear_optimum_error=abs(lp.fun-lq['objective']),outlier_remaining_error_m=float(abs(by[20]-truth[20])),invalid_graphs_refused=True)
 save('ANALYTIC.json',analytic)
 with np.load(proposal/'branch_graph.npz') as f:g={k:f[k] for k in f.files}
 payload={};reports=[]
 def metrics(z,y,d):
  drops=-np.diff(y);length=np.diff(d);flat=drops/length<=1e-5;run=longest=0.
  for v,l in zip(flat,length):run=run+l if v else 0.;longest=max(longest,run)
  return dict(max_change_m=float(np.max(abs(y-z))),median_change_m=float(np.median(abs(y-z))),longest_near_flat_m=longest,near_flat_threshold_m_per_km=.01,uphill_edges=int((drops < -1e-6).sum()),net_drop_m=float(y[0]-y[-1]))
 def compare(key,z,d,locator,fixed=None):
  row=dict(id=key,nodes=len(z),length_m=float(d[-1]),raw=metrics(z,z,d),locator=locator,variants={});payload[key+'_distance_m']=d;payload[key+'_raw_m']=z
  for k,tau in [(1.,.5),(5.,.5),(10.,.5),(5.,.25),(5.,.75)]:
   name='k%g_q%g'%(k,tau);yy,qq=fit(z,d,k=k,tau=tau,fixed=fixed);payload[key+'_'+name]=yy;row['variants'][name]=dict(metrics=metrics(z,yy,d),solve=qq)
  if fixed is None:
   yy,qq=baseline(z,d);payload[key+'_existing']=yy;row['existing']=dict(metrics=metrics(z,yy,d),fit=qq)
  else:row['baseline_note']='Existing fitter fixes last node; actual guide fixes authored first node. No misleading unequal-constraint score comparison.'
  row['k1_to_k10_max_difference_m']=float(np.max(abs(payload[key+'_k1_q0.5']-payload[key+'_k10_q0.5'])))
  reports.append(row);print(json.dumps(row),flush=True)
 # Longest retained same-source path in each accepted source unit. Never cross
 # removed replacement branches, unknown water, or invented gap geometry.
 for u in comp['units']:
  uid=u['unit_id'];selected=np.flatnonzero(g['unit_ids']==uid);mask=np.zeros(len(g['receivers']),bool);mask[selected]=True;rr=g['receivers'];edges=selected[(rr[selected]>=0)];edges=edges[mask[rr[edges]]]
  degree=np.zeros(len(rr),int);np.add.at(degree,rr[edges],1);queue=deque(selected[degree[selected]==0].tolist());distance=np.zeros(len(rr));previous=np.full(len(rr),-1);count=0
  while queue:
   i=queue.popleft();count+=1;j=rr[i]
   if j<0 or not mask[j]:continue
   length=np.linalg.norm(g['coordinates_yx'][i]-g['coordinates_yx'][j])*25
   if distance[i]+length>distance[j]:distance[j]=distance[i]+length;previous[j]=i
   degree[j]-=1
   if degree[j]==0:queue.append(int(j))
  assert count==len(selected);end=int(selected[np.argmax(distance[selected])]);path=[end]
  while previous[path[-1]]>=0:path.append(int(previous[path[-1]]))
  path=np.array(path[::-1]);native=g['source_indices'][path];entry=next(e for e in inputs['references'] if e['id']==u['reference_id']);assert sha(entry['grid'])==entry['grid_sha256']
  with np.load(entry['grid']) as f:z=f['height_m'].ravel()[native].astype(float)
  xy=g['coordinates_yx'][path];d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1)*25)]
  payload[u['reference_id']+'_native_indices']=native;payload[u['reference_id']+'_compound_yx']=xy
  compare(u['reference_id'],z,d,dict(source=str(entry['grid']),sha256=entry['grid_sha256'],unit_id=uid,native_indices_key=u['reference_id']+'_native_indices',endpoint_held_for_equal_method_comparison_only=True))
 with np.load(ev/'production_receiving_course_overlap_20261107/known_course.npz') as f:z=f['height_m'].astype(float);d=f['distance_m'];payload['receiving_target_yx']=f['target_yx']
 assert z[0]==inputs['anchor_height_m'];compare('receiving',z,d,dict(physical_anchor_height_m=float(z[0]),anchor_global_yx=inputs['anchor_yx'],source_endpoint_not_fixed=True),fixed={0:float(z[0])})
 with (out/'profiles.npz').open('xb') as f:np.savez_compressed(f,**payload);f.flush();os.fsync(f.fileno())
 save('READBACK.json',dict(status='PROFILE_COMPARISON_REQUIRES_SCIENTIFIC_REVIEW',analytic=analytic,references=reports,producer_sha256=sha(F.__file__),payload_sha256=sha(out/'profiles.npz'),source_inputs=str(proposal/'INPUTS.json'),source_inputs_sha256=sha(proposal/'INPUTS.json'),terrain_attempts=0,layouts=0,original_terrain_changed=False))
