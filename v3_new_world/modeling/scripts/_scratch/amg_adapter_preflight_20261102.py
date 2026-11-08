"""Prepare exact package/adapter approval; do NOT install or execute PyAMG.
REUSE CHECK: prior project Stommel AMG, F86/F87 gradient fitter, existing
owner and official PyPI wheel metadata. Capture-only optional-path test.
"""
import os,json,hashlib,contextlib,subprocess,sys,urllib.request,zipfile,io,site,types,importlib.util,importlib.metadata
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'amg_adapter_preflight_20261102';work=ev/'_w_amgp';out.mkdir();work.mkdir()
import numpy as np
from scipy.sparse import diags
from packaging.requirements import Requirement
from packaging.version import Version
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  assert sys.version_info[:2]==(3,13) and sys.maxsize>2**32 and importlib.util.find_spec('pyamg') is None
  url='https://pypi.org/pypi/pyamg/5.3.0/json'
  with urllib.request.urlopen(url,timeout=30) as response:raw=response.read(2000000)
  meta=json.loads(raw);wheel=next(x for x in meta['urls'] if x['filename']=='pyamg-5.3.0-cp313-cp313-win_amd64.whl')
  assert wheel['url'].startswith('https://files.pythonhosted.org/') and wheel['size']<4000000
  with urllib.request.urlopen(wheel['url'],timeout=30) as response:payload=response.read(4000001)
  assert len(payload)==wheel['size'] and hashlib.sha256(payload).hexdigest()==wheel['digests']['sha256']
  (out/'pypi_metadata.json').write_bytes(raw);(out/wheel['filename']).write_bytes(payload)
  with zipfile.ZipFile(io.BytesIO(payload)) as archive:
   names=archive.namelist();unpacked=sum(x.file_size for x in archive.infolist());assert unpacked<33554432
   metadata=archive.read('pyamg-5.3.0.dist-info/METADATA').decode();wheelmeta=archive.read('pyamg-5.3.0.dist-info/WHEEL').decode()
   implementation=archive.read('pyamg/aggregation/aggregation.py').decode();multilevel=archive.read('pyamg/multilevel.py').decode()
   assert 'def smoothed_aggregation_solver(' in implementation and 'def aspreconditioner(' in multilevel
   for name in ('symmetry','max_coarse','strength','presmoother','postsmoother'):assert name in implementation
   assert 'Tag: cp313-cp313-win_amd64' in wheelmeta
  dependencies=[]
  for line in metadata.splitlines():
   if not line.startswith('Requires-Dist: '):continue
   req=Requirement(line.split(': ',1)[1])
   if req.marker and not req.marker.evaluate({'extra':''}):continue
   version=importlib.metadata.version(req.name);assert Version(version) in req.specifier
   dependencies.append(dict(name=req.name,version=version,requirement=str(req)))
  subprocess.run([sys.executable,'-B','_s12_patchers/make_plains_stage_v87.py'],check=True,stdout=log,stderr=log)
  import l3_plains_stage_v86 as old
  import l3_plains_stage_v87 as new
  yy,xx=np.mgrid[:25,:31];base=50.+.1*yy+.2*xx;desired=base+np.sin(xx*.37)+np.cos(yy*.29)
  valid=np.ones(base.shape,bool);held=np.zeros(base.shape,bool);held[[0,-1]]=True;held[:,[0,-1]]=True;held[8:17,15]=True
  args=(base,valid,held,np.diff(desired,axis=1),np.diff(desired,axis=0),np.ones((25,30)),np.ones((24,31)))
  a,ar=old.join_earth_gradients(*args);b,br=new.join_earth_gradients(*args);assert np.array_equal(a,b) and ar==br
  captured={};fake=types.ModuleType('pyamg')
  class CaptureHierarchy:
   def __init__(self,A):self.A=A;self.levels=[types.SimpleNamespace(A=A)]
   def aspreconditioner(self,cycle):assert cycle=='V';return diags(1/self.A.diagonal())
   def operator_complexity(self):return 1.
   def grid_complexity(self):return 1.
  def capture(A,**kw):captured.update(kw);return CaptureHierarchy(A)
  fake.smoothed_aggregation_solver=capture;original_version=importlib.metadata.version;sys.modules['pyamg']=fake
  importlib.metadata.version=lambda name:'5.3.0' if name=='pyamg' else original_version(name)
  try:c,cr=new.join_earth_gradients(*args,gradient_preconditioner='pyamg_5_3_0')
  finally:sys.modules.pop('pyamg');importlib.metadata.version=original_version
  assert np.array_equal(a,c) and captured['max_coarse']==200 and captured['symmetry']=='symmetric'
  states=[]
  try:new.join_earth_gradients(*args,maxiter=1,gradient_observer=lambda e:states.append(e))
  except ValueError as error:assert 'failed convergence' in str(error)
  else:raise AssertionError('Failure fixture unexpectedly converged')
  state=next(e for e in states if e['phase']=='returned');assert state['info']==1 and np.isfinite(state['correction']).all()
  assert importlib.util.find_spec('pyamg') is None
  report=dict(status='INSTALLATION_APPROVAL_REQUIRED_NOT_INSTALLED',package='pyamg',version='5.3.0',wheel=dict(filename=wheel['filename'],url=wheel['url'],sha256=wheel['digests']['sha256'],download_bytes=len(payload),unpacked_bytes=unpacked,member_count=len(names)),
   existing_dependencies=dependencies,user_site=site.getusersitepackages(),default_result_and_report_bit_exact=True,optional_path_capture_matches=True,returned_failed_iterate_callback_verified=True,
   package_code_executed=False,package_installed=False,qualification_seconds_proposed=300,followup_surface_owner_ceiling_seconds=600,layouts=0,terrain_attempts=0,
   source_url=url,prior_project_asset='modeling/scripts/05_l4_stommel_v12_amg.py',adapter='l3_plains_stage_v87.py',
   limitations=['Capture-only test verifies dispatch, not real AMG convergence, SPD behavior, runtime or memory.','No package installation, terrain solve or permission inferred from package download.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
