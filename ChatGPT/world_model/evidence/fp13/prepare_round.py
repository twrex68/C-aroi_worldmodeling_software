"""Reserve retained-source and analytic proof work inside the current allowance."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);cl=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert len(j['owners'])==1057 and cl['owned_seconds_remaining']==281.33 and cl['new_output_bytes_remaining']==3107648409
assert not (D/'CONTROL.json').exists()
ctl=dict(run_id='fp13',written_utc=datetime.now(timezone.utc).isoformat(),author='Proceed with proving a feasible drainage construction and qualifying the six Death Valley windows.',
 reservation_owned_seconds=180,reservation_output_bytes=50000000,network_bytes_cap=0,
 starting_owned_seconds=281.33,starting_output_bytes=3107648409,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
 memory_bytes=4294967296,aggregate_cpu_count=4,min_free_C_bytes=68719476736,jobs=[],unowned_failed_launch_seconds=0,
 new_terrain_attempts=0,new_layouts=0,production_code_changes=False,
 production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json'),
 scope='Analytic fixture construction and unchanged real-control interval proof; retained six-window qualification. No constructor/repair on real terrain. Production/test scope remains unchanged; fresh-suite reservation applies to a later integration pass.')
(D/'CONTROL.json').write_text(json.dumps(ctl,indent=2)+'\n')
wrapper=(R/'ChatGPT/world_model/evidence/fr13/run_job_v2.ps1').read_text(encoding='utf-8-sig')
start=wrapper.index('$taskTestsDone=$false');end=wrapper.index('$taskCtl.jobs+=')
wrapper=wrapper[:start]+'''& $taskPython -B (Join-Path $taskRoot 'ChatGPT/world_model/evidence/fr13/check_test_scope_v2.py')
if($LASTEXITCODE -ne 0){throw 'Evidence-only proof requires unchanged production/test scope'}
'''+wrapper[end:]
wrapper=wrapper.replace("'ChatGPT/world_model/evidence/fr13'","'ChatGPT/world_model/evidence/fp13'")
(D/'run_job.ps1').write_text(wrapper,encoding='utf-8')
print(json.dumps(ctl))
