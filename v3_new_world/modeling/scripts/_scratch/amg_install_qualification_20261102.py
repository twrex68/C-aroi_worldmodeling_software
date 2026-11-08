"""Approved exact-wheel installation and bounded actual-backend qualification.
REUSE CHECK: saved official wheel, F86/F87, existing owner and gradient equations.
No terrain field, altered reference, dependency upgrade or new solver equation.
"""
import os,json,hashlib,contextlib,subprocess,sys,site,importlib.metadata,time
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'amg_install_qualification_20261102';work=ev/'_w_amgi';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  approval=read(ev/'repair25_approved_cycle_20261101.json')['amg_installation']
  assert approval['author_reply']=='Approve installation and bounded check (recommended)'
  prep=ev/'amg_adapter_preflight_20261102';pre=read(prep/'READBACK.json');wheel=prep/pre['wheel']['filename']
  assert sha(wheel)==pre['wheel']['sha256'] and site.getusersitepackages()==pre['user_site']
  before={k:importlib.metadata.version(k) for k in ('numpy','scipy')}
  subprocess.run([sys.executable,'-B','-m','pip','install','--user','--no-deps','--no-compile','--no-index','--no-cache-dir','--disable-pip-version-check',str(wheel)],check=True,stdout=log,stderr=log)
  import numpy as np
  import pyamg
  import l3_plains_stage_v86 as old
  import l3_plains_stage_v87 as new
  from scipy.sparse import diags
  assert importlib.metadata.version('pyamg')=='5.3.0'
  assert before=={k:importlib.metadata.version(k) for k in before}
  user=Path(site.getusersitepackages()).resolve();dist=importlib.metadata.distribution('pyamg');installed=[]
  for item in dist.files:
   p=Path(dist.locate_file(item)).resolve();assert p.is_relative_to(user)
   if p.is_file():installed.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
  rows=[]
  for h,w in ((65,81),(257,321)):
   yy,xx=np.mgrid[:h,:w];desired=50.+.1*yy+.2*xx+np.sin(xx*.37)+np.cos(yy*.29)
   held=np.zeros((h,w),bool);held[[0,-1]]=True;held[:,[0,-1]]=True;held[h//4:3*h//4,w//2]=True
   base=50.+.1*yy+.2*xx;base[held]=desired[held]
   args=(base,np.ones((h,w),bool),held,np.diff(desired,axis=1),np.diff(desired,axis=0),np.ones((h,w-1)),np.ones((h-1,w)))
   started=time.perf_counter();a,ar=new.join_earth_gradients(*args,gradient_preconditioner='pyamg_5_3_0');elapsed=time.perf_counter()-started
   error=float(np.max(np.abs(a-desired)));assert error<1e-5 and np.array_equal(a[held],base[held])
   row=dict(shape=[h,w],analytic_max_error_m=error,seconds=elapsed,fit=ar)
   if h==65:
    b,br=old.join_earth_gradients(*args);c,cr=new.join_earth_gradients(*args)
    assert np.array_equal(b,c) and br==cr and np.max(np.abs(a-b))<1e-5
    row['default_bit_exact']=True;row['old_new_max_difference_m']=float(np.max(np.abs(a-b)))
   rows.append(row)
  A=diags([-np.ones(399),np.full(400,2.),-np.ones(399)],[-1,0,1],format='csr')
  ml=pyamg.smoothed_aggregation_solver(A,symmetry='symmetric',max_coarse=200,strength=('symmetric',{'theta':.05}),coarse_solver='pinv',presmoother=('block_gauss_seidel',{'sweep':'symmetric'}),postsmoother=('block_gauss_seidel',{'sweep':'symmetric'}))
  M=ml.aspreconditioner(cycle='V');rng=np.random.default_rng(20261102);x=rng.normal(size=400);y=rng.normal(size=400)
  xy=float(x@(M@y));yx=float(y@(M@x));sym=abs(xy-yx)/max(1.,abs(xy),abs(yx));positive=float(x@(M@x))
  assert sym<1e-10 and positive>0
  report=dict(status='APPROVED_INSTALLATION_AND_REAL_AMG_QUALIFICATION_PASS',version='5.3.0',wheel_sha256=sha(wheel),user_site=str(user),dependencies_before=before,dependencies_unchanged=True,installed_files=installed,installed_payload_bytes=sum(x['bytes'] for x in installed),fixtures=rows,preconditioner_symmetry_relative_error=sym,positive_quadratic_form=positive,layouts=0,terrain_attempts=0,limitations=['Numerical fixtures do not certify full-grid runtime/memory, terrain drainage or morphological fidelity.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in report.items() if k!='installed_files'}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
