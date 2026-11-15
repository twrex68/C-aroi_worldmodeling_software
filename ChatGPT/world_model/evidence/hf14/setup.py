"""Prepare metadata-only handoff/document verification under existing authority."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ledger=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';retention=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(ledger);b=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert len(j['owners'])==1198 and b['new_output_bytes_remaining']==350414367
ctl=dict(run_id='hf14',status='AUTHORIZED_HANDOFF_PROMPT_REFRESH',written_utc=datetime.now(timezone.utc).isoformat(),per_test_wall_seconds=600,
    expected_total_seconds=10,reservation_output_bytes=10000000,starting_output_bytes=b['new_output_bytes_remaining'],ordinary_non_test_seconds_start=b['owned_seconds_remaining'],
    ledger_before_sha256=sha(ledger),retention_before_sha256=sha(retention),production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json'),
    jobs=[],unowned_failed_launch_seconds=0,attempts_started=0,render_jobs_started=0)
authority=dict(author_verbatim='write handoff and update readme and prompts with all current goals, work, progress, and plans to minimum quickest effective viable production of terrain. include guardrails against rabbit holes, checks for work, auditing and running progress notes, and include references to relevant prompts and reference files.',terrain_attempts=0,layouts=0,downloads=0,added_processing_seconds=0)
for name,value in [('AUTHORITY.json',authority),('CONTROL.json',ctl)]:
    with (D/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,indent=2);f.write('\n')
with (D/'run_job.ps1').open('x',encoding='utf-8',newline='\n') as f:f.write((D.parent/'er14/run_job.ps1').read_text().replace('evidence/er14','evidence/hf14'))
