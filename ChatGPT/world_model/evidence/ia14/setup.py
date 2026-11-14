"""Reserve existing allowance for a read-only audit; credit nothing."""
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
j=read(lp);ret=read(rp);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1130 and all(v.get('active_processes',0)==0 for v in j['owners'])
assert cl['owned_seconds_remaining']==129.93 and cl['new_output_bytes_remaining']==633610368
assert j['candidate_attempts_used']==j['candidate_attempts_max']==20 and cl['terrain_attempts_remaining']==0
assert cl['comparison_layouts_used_cumulative']==196 and cl['comparison_layouts_remaining']==1
assert al['comparison_layouts_cumulative_ceiling']==157 and shutil.disk_usage(R).free>=68719476736
plan=D.parent/'il14/NEXT_STEP.json';prior=D.parent/'il14/APPROVAL.json'
assert read(plan)['planning_owned_seconds']==90 and read(plan)['planning_output_bytes']==50000000
stamp=datetime.now(timezone.utc).isoformat()
save(D/'CONTINUATION.json',dict(author_verbatim='Proceed.',written_utc=stamp,
    plan=dict(path=plan.relative_to(R).as_posix(),sha256=sha(plan)),
    reused_layout_approval=dict(path=prior.relative_to(R).as_posix(),sha256=sha(prior)),
    added_owned_seconds=0,added_bytes=0,added_attempts=0,added_layouts=0,
    terrain_generation=False,orphan_promotion=False,production_acceptance=False))
save(D/'CONTROL.json',dict(run_id='ia14',author='Proceed.',written_utc=stamp,status='APPROVED_UNSTARTED',
    reservation_owned_seconds=90,reservation_output_bytes=50000000,network_bytes_cap=0,mandatory_test_reserve_seconds=0,
    starting_owned_seconds=129.93,starting_output_bytes=633610368,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,layouts_authorized=1,
    terrain_attempts_authorized=0,attempts_started=0,render_jobs_started=0,jobs=[],unowned_failed_launch_seconds=0,
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
(D/'check_test_scope.py').write_text("from pathlib import Path\nimport runpy\nrunpy.run_path(str(Path(__file__).resolve().parent.parent/'ib14/check_test_scope.py'))\n",encoding='utf-8')
s=(D.parent/'il14/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/il14','evidence/ia14')
s=s.replace("$taskSpent=[double]$taskCtl.unowned_failed_launch_seconds", "if($taskCtl.closed_utc){throw 'Closed round cannot launch'}\n$taskSpent=[double]$taskCtl.unowned_failed_launch_seconds")
(D/'run_job.ps1').write_text(s,encoding='utf-8')
print('Reserved 90 existing seconds and 50 MB; reused one layout; no credits or attempt.')
