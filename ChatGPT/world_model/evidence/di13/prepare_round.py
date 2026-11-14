"""Reserve existing resources for Death Valley imagery recovery; no new allowance."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j=read(lp);cl=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert len(j['owners'])==1029 and cl['owned_seconds_remaining']==353.93 and cl['new_output_bytes_remaining']==3247332257 and cl['comparison_layouts_remaining']==1
prior=R/'ChatGPT/world_model/evidence/dq13';assert read(prior/'CONTROL.json')['layout_permit']['state']=='unclaimed'
frozen=[prior/x for x in ('SCIENTIFIC_REVIEW.json','verify_r2/out/VERIFY.json','grid_r3/out/REPORT.json','grid_r3/out/SCREENING.npz','masks_r1/out/REPORT.json','masks_r1/out/FEATURES.json','imagery_r1/out/FEATURES.json','quality_r1/out/imagery_ids/response.bin')]
ctl=dict(run_id='di13',author='Proceed with recovering the Death Valley imagery and completing the remaining source qualification checks. Use the approved review layout when ready.',written_utc=datetime.now(timezone.utc).isoformat(),reservation_owned_seconds=350,reservation_output_bytes=150000000,network_bytes_cap=60000000,mandatory_test_reserve_seconds=300,starting_owned_seconds=353.93,starting_output_bytes=3247332257,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,layouts_authorized=1,terrain_attempts_authorized=0,layout_permit=dict(id='death_valley_roles',state='unclaimed',prior_record='ChatGPT/world_model/evidence/dq13/CONTROL.json',authority='Existing unused author-approved layout; no new credit.'),jobs=[],unowned_failed_launch_seconds=0,production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json'),frozen_inputs=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in frozen],sequence=['Diagnosed recovery capped at 45 seconds while retaining the full 300-second test reservation.','Commit the evidence source, snapshot unchanged production scope, and run the complete suite once.','Use actual unused test-cap time for independently verified source screening and the conditional layout; production/test/dependency inputs must remain identical.','Close every owner and publish a local attestation with explicit evidence-only carry-forward checks.'])
assert not (D/'CONTROL.json').exists();(D/'CONTROL.json').write_text(json.dumps(ctl,indent=2)+'\n')
wrapper=(prior/'run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/dq13','evidence/di13')
old="if($Job -notlike 'checks*' -and $taskSpent+$Wall+$taskCtl.mandatory_test_reserve_seconds -gt $taskCtl.reservation_owned_seconds){throw 'Mandatory test reserve'}"
new="""$taskTestsDone=$false
$taskTestPath=Join-Path $taskRound 'checks_r1/out/TESTS.json'
$taskTestOwner=Join-Path $taskRound 'checks_r1_owner.result.json'
if((Test-Path -LiteralPath $taskTestPath) -and (Test-Path -LiteralPath $taskTestOwner)){
 $taskTest=Get-Content -Raw -LiteralPath $taskTestPath|ConvertFrom-Json
 $taskTestResult=Get-Content -Raw -LiteralPath $taskTestOwner|ConvertFrom-Json
 $taskTestsDone=($taskTest.passed -eq $true -and $taskTest.skipped.Count -eq 0 -and $taskTestResult.exit_code -eq 0 -and $taskTestResult.accounting.active_processes -eq 0)
 if($taskTestsDone){
  & $taskPython -B (Join-Path $taskRound 'check_test_scope.py')
  if($LASTEXITCODE -ne 0){throw 'Test scope changed; old pass cannot release reservation'}
 }
}
if($Job -notlike 'checks*' -and -not $taskTestsDone -and $taskSpent+$Wall+$taskCtl.mandatory_test_reserve_seconds -gt $taskCtl.reservation_owned_seconds){throw 'Mandatory test reserve'}"""
assert old in wrapper;wrapper=wrapper.replace(old,new);(D/'run_job.ps1').write_text(wrapper,encoding='utf-8')
(D/'check_test_scope.py').write_text("from pathlib import Path\nimport json,hashlib,subprocess\nD=Path(__file__).resolve().parent;R=D.parents[3]\ns=json.loads((D/'TEST_INPUTS_BEFORE.json').read_text())\nfor f in s['files']:assert hashlib.sha256((R/f['path']).read_bytes()).hexdigest()==f['sha256'],f['path']\np=set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*s['pathspecs']],cwd=R).decode().strip('\\0').split('\\0'))\nassert p=={f['path'] for f in s['files']}\nassert not subprocess.check_output(['git','diff','--name-only',s['tested_revision'],'--',*s['pathspecs']],cwd=R).strip()\n",encoding='utf-8')
print(json.dumps(dict(reserved_seconds=350,reserved_bytes=150000000,new_allowance=0,layout_carried_forward=1)))
