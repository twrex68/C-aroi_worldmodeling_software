"""Record the approved one-attempt retry and reuse the checked fu14 workers.

REUSE CHECK: fu14 approval, serial owned launcher, preflight and saved-output
workers. No numerical code, source data, recipe, scope or test input changes.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];P=D.parent/'fu14'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    old=p.read_bytes() if p.exists() else b''
    raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    if old.startswith(b'\xef\xbb\xbf'):raw=b'\xef\xbb\xbf'+raw
    tmp=p.with_name(p.name+'.ft14.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert not (D/'APPROVAL.json').exists() and 'full_frame_retry_approval_20261114' not in j
assert len(j['owners'])==1111 and cl['owned_seconds_remaining']==1100.44 and cl['new_output_bytes_remaining']==3032133718
assert j['candidate_attempts_used']==j['candidate_attempts_max']==18 and cl['terrain_attempts_remaining']==0
assert cl['comparison_layouts_used_cumulative']==195 and cl['comparison_layouts_remaining']==1 and al['comparison_layouts_cumulative_ceiling']==156
assert ret['new_payload_bytes_since_audit']==215198539
assert all(row.get('active_processes',0)==0 for row in j['owners'])
assert shutil.disk_usage(R).free>=68719476736
plan=P/'NEXT_ROUND_PLAN.json';request=read(plan)
assert request['additional_terrain_attempts_requested']==1 and request['additional_layouts_requested']==0 and request['additional_owned_seconds_requested']==0
assert request['total_owned_envelope_seconds']==1080 and request['existing_output_reservation_bytes']==3000000000
stamp=datetime.now(timezone.utc).isoformat()
approval=dict(schema='inland-50m-author-approval-v1',author_verbatim='Approved and proceed',written_utc=stamp,
    request=dict(path=plan.relative_to(R).as_posix(),sha256=sha(plan)),execution_authorized=True,
    scope_release=request['requested_guard_amendment'],full_suite_required_before_constructor=True,
    full_suite_carry_forward='415 tests, zero skips; every pre-run identity and file set must match.',
    added_owned_seconds=0,added_layouts=0,added_terrain_attempts=1,added_output_bytes=0,
    reused_layout_approval='ChatGPT/world_model/evidence/fu14/APPROVAL.json',starting_owned_seconds=1100.44,
    starting_output_bytes=3032133718,scientific_acceptance=False,automatic_retries=0)
save(D/'APPROVAL.json',approval)
shutil.copy2(lp,D/'LEDGER_BEFORE_APPROVAL.json')
j['candidate_attempts_max']=19;cl['terrain_attempts_remaining']=1
j['full_frame_retry_approval_20261114']=dict(approval=str(D/'APPROVAL.json'),request=str(plan),added_seconds=0,added_bytes=0,added_attempts=1,added_layouts=0)
j['written_utc']=stamp;save(lp,j)
save(D/'CONTROL.json',dict(run_id='ft14',author=approval['author_verbatim'],written_utc=stamp,status='APPROVED_UNSTARTED',
    reservation_owned_seconds=1080,reservation_output_bytes=3000000000,network_bytes_cap=0,mandatory_test_reserve_seconds=0,
    starting_owned_seconds=1100.44,starting_output_bytes=3032133718,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    aggregate_cpu_count=4,memory_bytes=17179869184,min_free_C_bytes=68719476736,layouts_authorized=1,
    terrain_attempts_authorized=1,attempts_started=0,render_jobs_started=0,jobs=[],unowned_failed_launch_seconds=0,
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
for name in ('verify_saved.py','render_review.py'):
    shutil.copy2(P/name,D/name)
(D/'check_test_scope.py').write_text("from pathlib import Path\nimport runpy\nrunpy.run_path(str(Path(__file__).resolve().parent.parent/'fu14/check_repair_scope.py'))\n",encoding='utf-8')
s=(P/'preflight.py').read_text(encoding='utf-8-sig')
s=s.replace("D/'checks_r1/out/TESTS.json'","D.parent/'fu14/checks_r2/out/TESTS.json'").replace("D/'checks_r1_owner.result.json'","D.parent/'fu14/checks_r2_owner.result.json'")
s=s.replace("D/'TEST_INPUTS_BEFORE.json'","D.parent/'fu14/TEST_INPUTS_REPAIR.json'").replace('requested-path-inland-20261114-r1','requested-path-inland-20261114-r2')
s=s.replace("real_constructor_called=False,","real_constructor_called=False,full_suite_rerun=False,")
(D/'preflight.py').write_text(s,encoding='utf-8')
s=(P/'candidate.py').read_text(encoding='utf-8-sig').replace('attempt=18','attempt=19')
(D/'candidate.py').write_text(s,encoding='utf-8')
s=(P/'run_repair_job.ps1').read_text(encoding='utf-8-sig').replace("'ChatGPT/world_model/evidence/fu14'","'ChatGPT/world_model/evidence/ft14'")
s=s.replace("Join-Path $taskRound 'checks_r2/out/TESTS.json'","Join-Path $taskRoot 'ChatGPT/world_model/evidence/fu14/checks_r2/out/TESTS.json'")
s=s.replace("Join-Path $taskRound 'checks_r2_owner.result.json'","Join-Path $taskRoot 'ChatGPT/world_model/evidence/fu14/checks_r2_owner.result.json'")
s=s.replace("'check_repair_scope.py'","'check_test_scope.py'")
(D/'run_job.ps1').write_text(s,encoding='utf-8')
pointer=('**14 November author approval - one inland retry released.** Author: "Approved and proceed". '
    'Credits one terrain attempt only against the frozen fu14 retry proposal. No added processing seconds, storage or layout. '
    'Reserve 1080 existing seconds and 3 GB from 1100.44 seconds and 3,032,133,718 bytes; reuse the unused fu14 review layout. '
    'Attempts18/19, layouts195/allowance156 with historical40 overrun unchanged. Same frame, controls, seed, targets, cut bounds and exact v2 scope. '
    'Carry the415-test zero-skip pass only after every source identity and file set matches. One candidate, no automatic retry. '
    'Full LP, missing banks and scientific holds remain. Approval: ChatGPT/world_model/evidence/ft14/APPROVAL.json.')
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    p.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
print('Approved one attempt; no added seconds, bytes or layout. Workers prepared without numerical changes.')
