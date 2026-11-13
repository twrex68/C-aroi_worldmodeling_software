"""Reserve the existing balance for continued Canterbury qualification."""
from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone

D=Path(__file__).resolve().parent
R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);cl=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert len(j['owners'])==938 and cl['owned_seconds_remaining']==532.09 and cl['new_output_bytes_remaining']==3952976051
assert not (D/'CONTROL.json').exists()
ctl=dict(run_id='ci13',author='proceed with work',written_utc=datetime.now(timezone.utc).isoformat(),
    purpose='Resume the existing Canterbury 2024 imagery acquisition with verified cached metadata and independent complete-image checks',
    starting_owned_seconds=532.09,starting_output_bytes=3952976051,
    reservation_owned_seconds=525,reservation_output_bytes=100000000,mandatory_test_reserve_seconds=300,
    stages=[dict(id='imagery',wall_seconds=200),dict(id='verification',wall_seconds=25),dict(id='tests',wall_seconds=300)],
    ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    added_owned_seconds=0,added_output_bytes=0,layouts_authorized=0,terrain_attempts_authorized=0,
    aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,
    jobs=[],unowned_failed_launch_seconds=0,production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json'))
(D/'CONTROL.json').write_text(json.dumps(ctl,indent=2)+'\n',encoding='utf-8')
wrapper=(R/'ChatGPT/world_model/evidence/sa13/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/sa13','evidence/ci13')
needle="if($taskSpent+$Wall -gt $taskCtl.reservation_owned_seconds){throw 'Round time cap'}"
replacement=needle+"\nif($Job -notlike 'checks*' -and $taskSpent+$Wall+$taskCtl.mandatory_test_reserve_seconds -gt $taskCtl.reservation_owned_seconds){throw 'Mandatory test reserve'}"
assert needle in wrapper
(D/'run_job.ps1').write_text(wrapper.replace(needle,replacement),encoding='utf-8')
print(json.dumps(ctl,indent=2))
