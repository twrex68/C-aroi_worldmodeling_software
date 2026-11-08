"""Qualify same-line dispatch/defaults and render the corrected saved layout.
No terrain recompute, new physical step, source resampling or acceptance.
"""
import os,sys,subprocess,contextlib,json,ast
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'holistic_profile_finish_20261103';work=ev/'_w_hpf_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  for name in ('make_plains_stage_v94.py','make_medium_chain_v58.py','make_earth_source_inspection_v41.py'):
   subprocess.run([sys.executable,'-B','_s12_patchers/'+name],check=True,stdout=log,stderr=log)
  import test_drainage_integrity_v11 as tests
  import l3_plains_stage_v93 as F0
  import l3_plains_stage_v94 as F
  import c1_s12_medium_chain_v57 as C0
  import c1_s12_medium_chain_v58 as C
  result=tests.run();result['dispatch_cases']=[]
  for scope in ('approved-25m-holistic-physical-first-step','approved-25m-rolling-plains-transition','approved-25m-physical-drainage-repair'):
   profile=work/(scope+'.json');cfg=dict(scope=scope,approved=True,output=str(root/'v3_new_world/modeling/intermediates/rf1/profile_dispatch_fixture_not_launched'),inputs={},code={},contract='not-executed-contract',authority='test-only',inspector='not-executed-inspector',after_review='not-executed-review');profile.write_text(json.dumps(cfg),encoding='utf-8');calls=[]
   def invoke(module):
    trace=[]
    with patch.object(sys,'argv',['chain','--fine-review',str(profile)]),patch.object(module.COMPLETE,'earth_reference_evidence',return_value='mock-gate'),patch.object(module.subprocess,'run',side_effect=lambda command,**kw:trace.append(command) or SimpleNamespace(returncode=0)):
     module._fine_plains_review()
    return trace
   actual=invoke(C)
   if scope!='approved-25m-physical-drainage-repair':assert actual==invoke(C0)
   else:assert len(actual)==1 and 'l3_plains_stage_v94.py' in actual[0]
   result['dispatch_cases'].append(dict(scope=scope,mocked_dispatch=True,producer_launches=0,passed=True))
  for cfg in (dict(approved=False),dict(approved=True,steps=1,fine_spacing_m=25)):
   try:F.reconcile_physical_fine_review(work/'unused.json',cfg,out/'not-created');raise AssertionError('Unapproved erosion admitted')
   except ValueError as exc:assert 'no erosion step' in str(exc)
  def functions(module):return {n.name:n for n in ast.parse(Path(module.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
  a,b=functions(F0),functions(F);fn=b['fine_review_main'];kept=[n for n in fn.body if not(isinstance(n,ast.If) and 'approved-25m-physical-drainage-repair' in ast.dump(n.test))];assert len(kept)==len(fn.body)-1;fn.body=kept
  assert ast.dump(fn)==ast.dump(a['fine_review_main']);assert all(ast.dump(b[k])==ast.dump(v) for k,v in a.items())
  result['F93_default_functions_exact']=len(a);result['source_hashes']={str(Path(m.__file__).resolve()):__import__('hashlib').sha256(Path(m.__file__).read_bytes()).hexdigest() for m in (F,C)}
  with (out/'CODE_CHECKS.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
  ledger=json.loads((ev/'repair25_approved_cycle_20261101.json').read_text(encoding='utf-8-sig'));assert ledger['layout_baseline']+ledger['new_layouts']+1<ledger['layout_cap']
  subprocess.run([sys.executable,'-B','_scratch/earth_source_inspection_20261031_v41.py','--profile-repair',str(ev/'holistic_profile_readback_20261103_r6'),'--process-surface',str(root/'v3_new_world/modeling/intermediates/rf1/hp25_20261103_r2/step_001.npz'),'--reference-surface',str(ev/'holistic_fine_grade_fit_20261103_r7/diagnostic_surface.npz'),'--geometry-record',str(ev/'holistic_alignment_20261102/READBACK.json'),'--slug','lp','--prior-repair',str(ev/'holistic_physical_integrity_support_20261103'),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
 except BaseException:
  import traceback;traceback.print_exc();raise
