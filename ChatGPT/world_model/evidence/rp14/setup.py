"""Release the existing br14 proof/repair plan; no added resource credit."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, shutil
D=Path(__file__).resolve().parent; R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);cl=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert len(j['owners'])==1081 and cl['owned_seconds_remaining']==286.45 and cl['new_output_bytes_remaining']==3087650077
plan=R/'ChatGPT/world_model/evidence/br14/NEXT_ROUND_PLAN.json'
stamp=datetime.now(timezone.utc).isoformat()
save(D/'APPROVAL.json',dict(author_verbatim='proceed',written_utc=stamp,plan_path=plan.relative_to(R).as_posix(),plan_sha256=sha(plan),added_seconds=0,added_bytes=0,added_attempts=0,added_layouts=0))
save(D/'CONTROL.json',dict(run_id='rp14',written_utc=stamp,reservation_owned_seconds=250,reservation_output_bytes=100000000,
    starting_owned_seconds=286.45,starting_output_bytes=3087650077,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    mandatory_test_reserve_seconds=180,aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,
    jobs=[],unowned_failed_launch_seconds=0,layouts_authorized=0,terrain_attempts_authorized=0,
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
wrapper=(R/'ChatGPT/world_model/evidence/fi13/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/fi13','evidence/rp14')
(D/'run_job.ps1').write_text(wrapper,encoding='utf-8')
for name in ('capture_test_inputs.py','check_test_scope.py'):
    shutil.copy2(R/'ChatGPT/world_model/evidence/fi13'/name,D/name)
print('rp14 released within existing resources')
