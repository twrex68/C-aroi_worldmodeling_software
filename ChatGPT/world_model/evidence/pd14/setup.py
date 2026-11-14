"""Reserve the authorized analytical pass without adding resource credits."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1135 and all(v.get('active_processes',0)==0 for v in j['owners'])
assert cl['owned_seconds_remaining']==80.63 and cl['new_output_bytes_remaining']==622863118
assert j['candidate_attempts_used']==j['candidate_attempts_max']==20 and cl['terrain_attempts_remaining']==0
assert cl['comparison_layouts_used_cumulative']==197 and cl['comparison_layouts_remaining']==0
assert al['comparison_layouts_cumulative_ceiling']==157 and shutil.disk_usage(R).free>=68719476736
plan=D.parent/'ia14/NEXT_STEP.json';assert read(plan)['existing_seconds_planned']==60
original=D.parent/'ib14/NEXT_ROUND_PLAN.json';approval=D.parent/'il14/APPROVAL.json'
assert read(approval)['request']==dict(path=original.relative_to(R).as_posix(),sha256=sha(original))
stamp=datetime.now(timezone.utc).isoformat()
save(D/'CONTINUATION.json',dict(author_verbatim='Proceed with the 60-second drainage-path diagnosis using existing resources, keeping us on the shortest viable path to the 50m Lishan and Palantine test plate.',
    written_utc=stamp,plan=dict(path=plan.relative_to(R).as_posix(),sha256=sha(plan)),
    late_reply=dict(question_call='call_6fae25c618df4cb083983ae0e0a2ee77',answer='Approve one attempt and layout',
        request=dict(path=original.relative_to(R).as_posix(),sha256=sha(original)),
        already_credited_approval=dict(path=approval.relative_to(R).as_posix(),sha256=sha(approval)),
        disposition='Confirms the already credited ib14 comparison: attempt20 and one ia14 review. No duplicate credit or new attempt inferred.'),
    added_owned_seconds=0,added_bytes=0,added_attempts=0,added_layouts=0,real_terrain_generation=False,production_change=False))
save(D/'CONTROL.json',dict(run_id='pd14',author='Proceed with the 60-second drainage-path diagnosis using existing resources.',written_utc=stamp,status='APPROVED_UNSTARTED',
    reservation_owned_seconds=60,reservation_output_bytes=10000000,network_bytes_cap=0,mandatory_test_reserve_seconds=0,
    starting_owned_seconds=80.63,starting_output_bytes=622863118,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    aggregate_cpu_count=4,memory_bytes=2147483648,min_free_C_bytes=68719476736,layouts_authorized=0,
    terrain_attempts_authorized=0,attempts_started=0,render_jobs_started=0,jobs=[],unowned_failed_launch_seconds=0,
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
(D/'check_test_scope.py').write_text("from pathlib import Path\nimport runpy\nrunpy.run_path(str(Path(__file__).resolve().parent.parent/'ib14/check_test_scope.py'))\n",encoding='utf-8')
s=(D.parent/'ia14/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/ia14','evidence/pd14')
(D/'run_job.ps1').write_text(s,encoding='utf-8')
print('Reserved 60 existing seconds and 10 MB; late ib14 approval confirms consumed allowance, no duplicate credit.')
