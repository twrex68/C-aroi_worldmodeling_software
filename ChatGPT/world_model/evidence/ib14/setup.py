"""Reserve bounded initialization diagnosis/repair from the existing balance."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    assert not p.exists(),p;p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);cl=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert len(j['owners'])==1119 and cl['owned_seconds_remaining']==717.98 and cl['new_output_bytes_remaining']==1834444957
assert j['candidate_attempts_used']==j['candidate_attempts_max']==19 and cl['comparison_layouts_remaining']==0
stamp=datetime.now(timezone.utc).isoformat()
save(D/'APPROVAL.json',dict(author_verbatim='Proceed with fixes and work towards shortest viable path goals per the prompt sent this morning.',written_utc=stamp,
    scope='Continue the diagnosed initialization defect through bounded analytical proof, repair and local tests. No real terrain attempt, review layout or acquisition.',
    added_seconds=0,added_bytes=0,added_attempts=0,added_layouts=0))
save(D/'CONTROL.json',dict(run_id='ib14',written_utc=stamp,reservation_owned_seconds=600,reservation_output_bytes=150000000,
    starting_owned_seconds=717.98,starting_output_bytes=1834444957,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    mandatory_test_reserve_seconds=180,aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,
    jobs=[],unowned_failed_launch_seconds=0,layouts_authorized=0,terrain_attempts_authorized=0,
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
s=(R/'ChatGPT/world_model/evidence/rp14/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/rp14','evidence/ib14')
(D/'run_job.ps1').write_text(s,encoding='utf-8')
print('ib14 reserved600 existing seconds/150MB, including180s complete local suite. No credits or terrain/layout authority.')
