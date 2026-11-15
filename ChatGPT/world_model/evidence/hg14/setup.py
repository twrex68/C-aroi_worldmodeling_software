"""Prepare the original-reference drainage-headroom guidance test."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ledger=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';retention=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(ledger);balance=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert len(j['owners'])==1176 and balance['new_output_bytes_remaining']==485189878
assert j['standing_short_test_policy_20261114']['per_test_wall_seconds']==600
ctl=dict(run_id='hg14',status='AUTHORIZED_DRAINAGE_HEADROOM_GUIDANCE_TEST',written_utc=datetime.now(timezone.utc).isoformat(),
    per_test_wall_seconds=600,expected_total_seconds=140,reservation_output_bytes=80000000,
    starting_output_bytes=balance['new_output_bytes_remaining'],ordinary_non_test_seconds_start=balance['owned_seconds_remaining'],
    ledger_before_sha256=sha(ledger),retention_before_sha256=sha(retention),production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json'),
    jobs=[],unowned_failed_launch_seconds=0,attempts_started=0,render_jobs_started=0)
authority=dict(author_verbatim='Proceed with testing drainage-aware guidance, preserving the original error reference, controls, limits and morphology ranges. Use the 600-second test allowance and keep the approach reusable for the worldbuilding generator.',
    terrain_attempts=0,layouts=0,downloads=0,added_processing_seconds=0)
for name,value in [('AUTHORITY.json',authority),('CONTROL.json',ctl)]:
    with (D/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,indent=2);f.write('\n')
with (D/'run_job.ps1').open('x',encoding='utf-8',newline='\n') as f:
    f.write((D.parent/'cg14/run_job.ps1').read_text().replace('evidence/cg14','evidence/hg14'))
with (D/'diagnostics.py').open('xb') as f:f.write((D.parent/'cg14/diagnostics.py').read_bytes())
