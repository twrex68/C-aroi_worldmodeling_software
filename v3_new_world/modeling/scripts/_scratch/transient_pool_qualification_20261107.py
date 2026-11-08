"""Bounded equation qualification in the existing router; no terrain routing.
REUSE CHECK: route3 level_pool, its analytical weir law, climate loader's
immutable status/hash admission and current bank-water diagnostic. No new
hierarchy, climate choice or source-gap work. All source/terrain untouched.
"""
from pathlib import Path
import os,json,hashlib,contextlib,subprocess,sys,traceback,ast
import numpy as np
from scipy.optimize import brentq
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'transient_pool_qualification_20261107';work=ev/'_w_tpq_20261107';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 subprocess.run([sys.executable,'-B',str(s/'_s12_patchers/make_route_v4.py')],check=True,stdout=log,stderr=log)
 import cearoi_route_v4 as R
 import cearoi_route_v3 as OLD
 import cearoi_climate_loader_v1 as CL
 def call(level,volume,inputs,dt,initial=0.,width=1.,steps=24):return R.qualify_transient_level_pool(level,volume,inputs,dt,sill_m=1.,outlet_width_m=width,coefficient_m05_per_s=1.7,initial_storage_m3=initial,substeps=steps,connected_pool_verified=True)
 level=np.array([0.,1.,2.,4.]);volume=1000*level;water=np.array([100.,300.,400.]);a,q=call(level,volume,water,np.ones(3)*1000)
 assert np.array_equal(a['outflow_m3'],np.zeros(3)) and np.max(abs(a['storage_m3']-[0,100,400,800]))<1e-8
 drought,_=call(level,volume,np.array([-900.]),np.array([1000.]),initial=800.);assert drought['storage_m3'][-1]==0 and abs(drought['unmet_loss_m3'][0]-100)<1e-8
 stepped,sq=call(np.array([0.,.5,1.,2.]),np.array([0.,250.,1000.,3000.]),np.array([500.]),np.array([100.]),width=0.);assert abs(stepped['level_m'][-1]-(.5+250/1500))<1e-10
 isolated,_=call(level,volume,np.array([1800.]),np.array([1000.]),steps=1);exact=brentq(lambda v:v+1000*1.7*max(v/1000-1,0)**1.5-1800,0,1800);assert abs(isolated['storage_m3'][-1]-exact)<1e-8
 # Equilibrium flow parity with old constant-area periodic algorithm.
 inflow=.4;head=(inflow/1.7)**(2/3);initial=1000*(1+head);steady,sd=call(level,volume,np.full(16,inflow*1000),np.full(16,1000.),initial=initial);assert np.max(abs(steady['outflow_m3']-400))<1e-7
 # py_func avoids new cache payloads while preserving the unchanged algorithm.
 prior=OLD.lake_level_pool.py_func(np.full(16,400.),1000.,1000.,1/np.sqrt(inflow),1.7,24,400,1e-7);same=R.lake_level_pool.py_func(np.full(16,400.),1000.,1000.,1/np.sqrt(inflow),1.7,24,400,1e-7)
 assert np.array_equal(prior[0],same[0]) and np.max(abs(prior[0]-steady['outflow_m3']))<1e-7
 sensitivity={};series={}
 for n in (24,48,96):
  yy,qq=call(level,volume,np.array([0.,1800.,0.,0.]),np.full(4,1000.),steps=n);sensitivity[str(n)]=dict(outflow_m3=yy['outflow_m3'].tolist(),end_storage_m3=float(yy['storage_m3'][-1]),mass_error_m3=float(np.max(abs(yy['mass_error_m3']))));series[str(n)]=yy
 assert abs(sensitivity['96']['end_storage_m3']-sensitivity['48']['end_storage_m3'])<abs(sensitivity['48']['end_storage_m3']-sensitivity['24']['end_storage_m3'])
 for kw in ({'connected_pool_verified':False},{'connected_pool_verified':True,'initial_storage_m3':5000.}):
  opts=dict(sill_m=1.,outlet_width_m=1.,coefficient_m05_per_s=1.7,initial_storage_m3=0.,substeps=24);opts.update(kw)
  try:R.qualify_transient_level_pool(level,volume,np.array([1.]),np.array([1.]),**opts)
  except ValueError:pass
  else:raise AssertionError('Unqualified water accepted')
 try:call(level,volume,np.array([1e9]),np.array([1.]),steps=1)
 except ValueError:pass
 else:raise AssertionError('Bank overrun accepted')
 # Read approved freeze through its real loader; no selecting/adopting a new
 # experiment, recalculating climate or solving local water from stale Q.
 climate=[]
 for name in ('air2d','precip'):
  data,meta=CL.load(name,purpose='solve');climate.append(meta)
  if hasattr(data,'close'):data.close()
 report=dict(status='TRANSIENT_STORAGE_EQUATIONS_PASS_ACTUAL_ROUTING_UNQUALIFIED',empty_pool_no_false_overflow=True,below_sill_capacity_m3=1000.,unmet_dry_loss_m3=float(drought['unmet_loss_m3'][0]),independent_scalar_root_error_m3=abs(isolated['storage_m3'][-1]-exact),legacy_null_exact=True,steady_outflow_parity=True,substep_sensitivity=sensitivity,geometry_and_bank_overrun_refused=True,climate_inputs_verified=climate,producer_sha256=sha(R.__file__),actual_catchment_forcing_bound=False,actual_terrain_routed=False,terrain_attempts=0,layouts=0,limitations=['Synthetic isolated-pool tests, not prediction or acceptance of Cëaroi ponds.','Actual connected basin hierarchy, complete banks, inflow/evaporation and receiving destinations still required.','Approved frozen forcing is available, but historical pass2 discharge is experiment data and uses old terrain.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps({k:v for k,v in report.items() if k!='climate_inputs_verified'}),flush=True)
