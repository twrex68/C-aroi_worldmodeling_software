"""Reserve an evidence-only pass against unchanged tested production inputs."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);cl=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert len(j['owners'])==1038 and cl['owned_seconds_remaining']==175.79 and cl['new_output_bytes_remaining']==3167709716 and cl['comparison_layouts_remaining']==0
prior=R/'ChatGPT/world_model/evidence/di13';att=R/'ChatGPT/world_model/attestations/20261113_di13_local.json'
assert read(att)['passed'] and read(att)['tests_run']==395
subprocess.run([str(R/'ChatGPT/world_model/.venv/Scripts/python.exe'),'-B',str(prior/'check_test_scope.py')],check=True,cwd=R)
ctl=dict(run_id='fd13',author='Proceed with the remaining Death Valley qualification and diagnose the saved inland drainage failure.',written_utc=datetime.now(timezone.utc).isoformat(),
 reservation_owned_seconds=170,reservation_output_bytes=150000000,network_bytes_cap=40000000,starting_owned_seconds=175.79,starting_output_bytes=3167709716,
 ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,
 layouts_authorized=0,terrain_attempts_authorized=0,jobs=[],unowned_failed_launch_seconds=0,
 production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json'),
 test_policy=dict(mode='evidence_only_carry_forward',authority='ChatGPT/world_model/TESTING.md:83',attestation=str(att.relative_to(R)),sha256=sha(att),
  requirement='Verify unchanged production/test/profile/dependency scope before every worker and publication. A production change needs a new 300-second test reservation; none is released here.'),
 work=['Read-only phase and retained-floor/receiver diagnosis; never call a terrain constructor or repair.',
       'Bounded dated-image detail for fan sectors and observed works; preserve old holds and missing-measurement status.',
       'Independent evidence verification and exact resource closure; no styled layout or terrain candidate.'])
assert not (D/'CONTROL.json').exists();(D/'CONTROL.json').write_text(json.dumps(ctl,indent=2)+'\n')
wrapper=(prior/'run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/di13','evidence/fd13')
start=wrapper.index('$taskTestsDone=$false');end=wrapper.index('$taskCtl.jobs+=',start)
wrapper=wrapper[:start]+"& $taskPython -B (Join-Path $taskRoot 'ChatGPT/world_model/evidence/di13/check_test_scope.py')\nif($LASTEXITCODE -ne 0){throw 'Production scope changed; fresh full-suite allowance required'}\n"+wrapper[end:]
(D/'run_job.ps1').write_text(wrapper,encoding='utf-8')
print(json.dumps(dict(reserved_seconds=170,output_bytes=150000000,new_allowance=0,test_evidence_carried_forward=True)))
