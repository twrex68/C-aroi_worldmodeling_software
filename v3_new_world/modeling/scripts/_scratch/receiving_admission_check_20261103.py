"""Install/test same-line admission and refuse the actual incomplete context.
REUSE CHECK: integrity12/F95/chain59, saved source23/E7 fields and old tests;
no new terrain, erosion, source acquisition or visual acceptance.
"""
import os,json,hashlib,contextlib,subprocess,sys,ast
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'receiving_admission_check_20261103';work=ev/'_w_rac_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  for name in ('make_drainage_integrity_v12.py','make_plains_stage_v95.py','make_medium_chain_v59.py'):
   subprocess.run([sys.executable,'-B','_s12_patchers/'+name],check=True,stdout=log,stderr=log)
  import numpy as np
  import l3_drainage_integrity_v12 as I
  import l3_plains_stage_v94 as F0
  import l3_plains_stage_v95 as F
  import c1_s12_medium_chain_v58 as C0
  import c1_s12_medium_chain_v59 as C
  import cearoi_s12_sheet_geom_v3 as G
  import test_drainage_integrity_v12 as tests
  result=tests.run();result['dispatch_cases']=[]
  for scope in ('approved-25m-physical-drainage-repair','approved-25m-holistic-physical-first-step','approved-25m-rolling-plains-transition','approved-25m-production-profile-repair'):
   profile=work/(scope+'.json');cfg=dict(scope=scope,approved=True,output=str(root/'v3_new_world/modeling/intermediates/rf1/receiving_dispatch_fixture_not_launched'),inputs={},code={},contract='not-executed',authority='test-only',inspector='not-executed',after_review='not-executed');profile.write_text(json.dumps(cfg));
   def invoke(module):
    calls=[]
    with patch.object(sys,'argv',['chain','--fine-review',str(profile)]),patch.object(module.COMPLETE,'earth_reference_evidence',return_value='fixture'),patch.object(module.subprocess,'run',side_effect=lambda command,**kw:calls.append(command) or SimpleNamespace(returncode=0)):
     module._fine_plains_review()
    return calls
   calls=invoke(C)
   if scope!='approved-25m-production-profile-repair':assert calls==invoke(C0)
   else:assert len(calls)==1 and 'l3_plains_stage_v95.py' in calls[0]
   result['dispatch_cases'].append(dict(scope=scope,mocked=True,producer_launches=0,passed=True))
  def functions(module):return {n.name:n for n in ast.parse(Path(module.__file__).read_text()).body if isinstance(n,ast.FunctionDef)}
  a,b=functions(F0),functions(F)
  for key in ('fine_review_main','reconcile_physical_fine_review'):
   fn=b[key];fn.body=[n for n in fn.body if not(isinstance(n,ast.If) and 'approved-25m-production-profile-repair' in ast.dump(n.test))]
  assert all(ast.dump(b[k])==ast.dump(v) for k,v in a.items());result['F94_default_functions_exact']=len(a)
  try:F.admit_production_receiving(dict(inputs={}),None,None,None,None,None);raise AssertionError('Missing evidence admitted')
  except ValueError as e:assert 'Missing or changed receiving evidence' in str(e)
  ledger=read(ev/'repair25_approved_cycle_20261101.json');pr=ledger['profile_repair_review'];payload=root/pr['surface'];assert sha(payload)==pr['surface_sha256']
  with np.load(payload) as d:z=d['height_m'];pilot=d['analysis']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');h,w=z.shape;metric=G.sheet_geom('lp',frame=ar['frame']).geom_grid(np.arange(h),np.arange(w));anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape);dest=np.full(z.shape,anchor,np.int32)
  rejected=np.zeros(z.shape,bool)
  with np.load(ev/'receiving_production_audit_20261103/profiles.npz') as d:p=d['accepted_reach'];rejected[p[:,0].astype(int),p[:,1].astype(int)]=True
  report,masks=I.receiving_reference_coverage(z,z,pilot,dest,pilot,pilot,rejected,metric)
  assert not report['passed'] and 'known_unqualified_profile' in report['reasons'] and 'receiving_path_on_unqualified_frame_edge' in report['reasons']
  result['actual_saved_context']=report;result['surface_sha256']=sha(payload);result['code_hashes']={str(Path(m.__file__).resolve()):sha(m.__file__) for m in (I,F,C)}
  with (out/'coverage.npz').open('xb') as f:np.savez_compressed(f,**masks);f.flush();os.fsync(f.fileno())
  result['coverage_sha256']=sha(out/'coverage.npz')
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
  print(json.dumps(result),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
