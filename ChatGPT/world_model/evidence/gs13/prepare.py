"""Reserve existing resources for the authorized source-use continuation."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);cl=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert len(j['owners'])==984 and cl['owned_seconds_remaining']==438.76 and cl['new_output_bytes_remaining']==3656508911
assert not (D/'CONTROL.json').exists()
c=dict(run_id='gs13',author='Proceed with the remaining Guadix and Canterbury source qualification, keeping us on the shortest path to the 50m Lishan and Palantine test plate.',
    written_utc=datetime.now(timezone.utc).isoformat(),purpose='Resolve product/source lineage, finer works screening and role suitability using the retained frames.',
    reservation_owned_seconds=430,reservation_output_bytes=100000000,mandatory_test_reserve_seconds=300,
    starting_owned_seconds=438.76,starting_output_bytes=3656508911,added_owned_seconds=0,added_output_bytes=0,
    ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,
    layouts_authorized=0,terrain_attempts_authorized=0,jobs=[],unowned_failed_launch_seconds=0,
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json'),
    stages=[dict(id='bounded_source_checks',seconds=70),dict(id='role_and_exclusion_binding',seconds=35),dict(id='independent_verification',seconds=25),dict(id='complete_local_suite',seconds=300)],
    reuse_check='Use gc13 source masks, cf13 retained imagery reader, existing verified Windows HTTPS transport and shared complete-window helpers. No new carver/descriptor framework.',
    stop_conditions=['Keep 300-second full-test reservation','No elevation acquisition, terrain attempt or styled layout','No invented error bounds or blanket bedrock/fan admission'])
(D/'CONTROL.json').write_text(json.dumps(c,indent=2)+'\n',encoding='utf-8')
(D/'run_job.ps1').write_text((R/'ChatGPT/world_model/evidence/gc13/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/gc13','evidence/gs13'),encoding='utf-8')
print(json.dumps(c,indent=2))
