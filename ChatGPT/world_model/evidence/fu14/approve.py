"""Credit the explicitly approved full-frame attempt once, using rr14/sv14 records."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    if old.startswith(b'\xef\xbb\xbf'):raw=b'\xef\xbb\xbf'+raw
    temp=p.with_name(p.name+'.fu14.tmp')
    with temp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(temp,p)
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);before=sha(lp);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1103 and cl['owned_seconds_remaining']==30.38 and cl['new_output_bytes_remaining']==3046214423
assert j['candidate_attempts_used']==j['candidate_attempts_max']==17
assert cl['comparison_layouts_used_cumulative']==195 and cl['comparison_layouts_remaining']==0 and al['comparison_layouts_cumulative_ceiling']==155
plan=R/'ChatGPT/world_model/evidence/fm14/proposal_r1/out/NEXT_ROUND_PLAN.json';proposal=read(plan)
assert sha(plan)=='f2eea2ef6c34c72df917e0ea474534472e2f6af3e7b8f2e81a10e2295dcab9ab'
assert proposal['additional_owned_seconds_requested']==1500 and proposal['additional_terrain_attempts_requested']==proposal['additional_layouts_requested']==1
assert not (D/'APPROVAL.json').exists();shutil.copy2(lp,D/'before_approval_ledger.json')
stamp=datetime.now(timezone.utc).isoformat()
approval=dict(schema='inland-50m-author-approval-v1',author_verbatim='Approve full-size inland test',written_utc=stamp,
    plan_path=plan.relative_to(R).as_posix(),plan_sha256=sha(plan),request=dict(path=plan.relative_to(R).as_posix(),sha256=sha(plan)),
    execution_authorized=True,scope_release=proposal['requested_guard_amendment'],full_suite_required_before_constructor=True,
    added_owned_seconds=1500,added_layouts=1,added_terrain_attempts=1,added_output_bytes=0,
    starting_owned_seconds=1530.38,starting_output_bytes=3046214423,scientific_acceptance=False,automatic_retries=0)
save(D/'APPROVAL.json',approval)
cl['owned_seconds_remaining']=1530.38;al['owned_seconds_total']+=1500;al['owned_seconds_remaining_at_record']+=1500
j['candidate_attempts_max']=18;al['terrain_attempts_cumulative_ceiling']=18;cl['terrain_attempts_remaining']=1
al['comparison_layouts_cumulative_ceiling']=156;cl['comparison_layouts_remaining']=1
cl['layout_note']+=' | 14 Nov full-frame test approval releases one attempt and one layout; allowance156, historical40 overrun preserved.'
j['full_frame_requested_approval_20261114']=approval;j['written_utc']=stamp;j['status']='FULL_FRAME_REQUESTED_PATH_TEST_AUTHORIZED'
assert sha(lp)==before;save(lp,j)
save(D/'CONTROL.json',dict(run_id='fu14',author=approval['author_verbatim'],written_utc=stamp,reservation_owned_seconds=1500,
    reservation_output_bytes=3000000000,network_bytes_cap=0,mandatory_test_reserve_seconds=180,
    starting_owned_seconds=1530.38,starting_output_bytes=3046214423,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    aggregate_cpu_count=4,memory_bytes=17179869184,min_free_C_bytes=68719476736,layouts_authorized=1,terrain_attempts_authorized=1,
    attempts_started=0,render_jobs_started=0,jobs=[],unowned_failed_launch_seconds=0,
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
s=(R/'ChatGPT/world_model/evidence/sv14/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/sv14','evidence/fu14')
# Actual allowance is claimed before entering the one real worker, even if it fails.
marker='$taskCtl.jobs+=@{'
insert="""if($Job -like 'candidate*'){
 if(-not $taskTestsDone -or $taskCtl.attempts_started -ge $taskCtl.terrain_attempts_authorized){throw 'Candidate allowance or fresh complete tests absent'}
 $taskCtl.attempts_started++
}
if($Job -like 'render*'){
 if($taskCtl.render_jobs_started -ge $taskCtl.layouts_authorized){throw 'Layout allowance exhausted'}
 $taskCtl.render_jobs_started++
}
"""
assert s.count(marker)==1;s=s.replace(marker,insert+marker)
(D/'run_job.ps1').write_text(s,encoding='utf-8')
for name in ('capture_test_inputs.py','check_test_scope.py'):shutil.copy2(R/'ChatGPT/world_model/evidence/sv14'/name,D/name)
pointer=('**14 November author approval - full-frame requested-path inland test released conditionally.** Author: "Approve full-size inland test". '
    'Credits1500 seconds, one terrain attempt and one R117 layout once against the frozen fm14 proposal. Starting1530.38 seconds and3,046,214,423 output bytes; reserve1500 seconds and3GB existing storage. '
    'Authorize only the exact real-unit v2 scope amendment after fresh complete local tests, with unchanged controls/seed/cut limits, 16GiB job, four CPUs and24GiB available-host preflight. '
    'One candidate, no automatic retry or replacement layout. Attempts17/18; layouts195/allowance156 preserve historical40 overrun and one available. '
    'Full LP, legacy v1, ordinary component defaults, missing-bank and scientific holds remain. Approval: ChatGPT/world_model/evidence/fu14/APPROVAL.json.')
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    p.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
print(json.dumps(approval,indent=2))
