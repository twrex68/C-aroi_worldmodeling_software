"""Credit the author-approved one-attempt/one-layout comparison, once."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];P=D.parent/'ft14'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    if old.startswith(b'\xef\xbb\xbf'):raw=b'\xef\xbb\xbf'+raw
    tmp=p.with_name(p.name+'.il14.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert not (D/'APPROVAL.json').exists() and 'inland_l2_approval_20261114' not in j
assert len(j['owners'])==1126 and cl['owned_seconds_remaining']==524.3 and cl['new_output_bytes_remaining']==1823906266
assert j['candidate_attempts_used']==j['candidate_attempts_max']==19 and cl['terrain_attempts_remaining']==0
assert cl['comparison_layouts_used_cumulative']==196 and cl['comparison_layouts_remaining']==0 and al['comparison_layouts_cumulative_ceiling']==156
assert ret['new_payload_bytes_since_audit']==1423425991
assert all(row.get('active_processes',0)==0 for row in j['owners']) and shutil.disk_usage(R).free>=68719476736
plan=D.parent/'ib14/NEXT_ROUND_PLAN.json';request=read(plan)
assert request['additional_terrain_attempts_requested']==request['additional_layouts_requested']==1
assert request['additional_owned_seconds_requested']==request['additional_output_bytes_requested']==0
assert request['total_owned_envelope_seconds']==500 and request['existing_output_reservation_bytes']==1300000000
assert request['recipe']['connectivity']['method']=='bounded_l2_witness'
stamp=datetime.now(timezone.utc).isoformat()
approval=dict(schema='inland-50m-author-approval-v1',author_verbatim='Continue',written_utc=stamp,
    approval_context='Continuation follows the exact pending ib14 one-attempt/one-layout request.',
    request=dict(path=plan.relative_to(R).as_posix(),sha256=sha(plan)),execution_authorized=True,
    scope_release=request['requested_guard_amendment'],full_suite_required_before_constructor=True,
    full_suite_carry_forward='421 tests, zero skips; every pre-run input identity and the complete file set must match.',
    added_owned_seconds=0,added_layouts=1,added_terrain_attempts=1,added_output_bytes=0,
    starting_owned_seconds=524.3,starting_output_bytes=1823906266,scientific_acceptance=False,automatic_retries=0)
save(D/'APPROVAL.json',approval);shutil.copy2(lp,D/'LEDGER_BEFORE_APPROVAL.json')
j['candidate_attempts_max']=20;cl['terrain_attempts_remaining']=1
al['comparison_layouts_cumulative_ceiling']=157;cl['comparison_layouts_remaining']=1
j['inland_l2_approval_20261114']=dict(approval=str(D/'APPROVAL.json'),request=str(plan),added_seconds=0,added_bytes=0,added_attempts=1,added_layouts=1)
j['written_utc']=stamp;save(lp,j)
save(D/'CONTROL.json',dict(run_id='il14',author=approval['author_verbatim'],written_utc=stamp,status='APPROVED_UNSTARTED',
    reservation_owned_seconds=500,reservation_output_bytes=1300000000,network_bytes_cap=0,mandatory_test_reserve_seconds=0,
    starting_owned_seconds=524.3,starting_output_bytes=1823906266,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    aggregate_cpu_count=4,memory_bytes=17179869184,min_free_C_bytes=68719476736,layouts_authorized=1,
    terrain_attempts_authorized=1,attempts_started=0,render_jobs_started=0,jobs=[],unowned_failed_launch_seconds=0,
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
(D/'check_test_scope.py').write_text("from pathlib import Path\nimport runpy\nrunpy.run_path(str(Path(__file__).resolve().parent.parent/'ib14/check_test_scope.py'))\n",encoding='utf-8')
s=(P/'preflight.py').read_text(encoding='utf-8-sig')
s=s.replace('REAL_BOUNDED_CODE_PATHS','REAL_L2_BOUNDED_CODE_PATHS').replace('fu14/checks_r2','ib14/checks_r1').replace('fu14/TEST_INPUTS_REPAIR.json','ib14/TEST_INPUTS.json')
s=s.replace("    for row in request['evidence']:\n        assert sha(a.root/row['path'])==row['sha256'],row['path']\n", "    for rel,digest in request['expected_code'].items():assert sha(a.root/rel)==digest,rel\n    for key in ('current_local_attestation','source_snapshot'):\n        item0=request[key];assert sha(a.root/item0['path'])==item0['sha256']\n")
s=s.replace('requested-path-inland-20261114-r2','bounded-l2-inland-20261114-r1')
s=s.replace("    for row in profile['inputs'].values():", "    assert profile['code']==request['expected_code']\n    for row in profile['inputs'].values():")
(D/'preflight.py').write_text(s,encoding='utf-8')
s=(P/'candidate.py').read_text(encoding='utf-8-sig').replace('attempt=19','attempt=20')
(D/'candidate.py').write_text(s,encoding='utf-8')
s=(P/'run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/ft14','evidence/il14').replace('evidence/fu14/checks_r2','evidence/ib14/checks_r1')
(D/'run_job.ps1').write_text(s,encoding='utf-8')
pointer=('**14 November author approval - one full inland L2 comparison released.** Author: "Continue", following the exact ib14 proposal. '
    'Credits one terrain attempt and one R117 layout only. Reserve500 existing seconds and1.3GB from524.30 seconds and1,823,906,266 bytes; no added time/storage. '
    'Attempt allowance19/20; layouts196/allowance157 retain historical40 overrun, one newly available. Explicit v145 method, same frame/controls/seed/targets/grades/caps. '
    'Carry421 passing local tests only under all10948 unchanged input identities/file set. One candidate, no automatic retry or replacement layout. '
    'Full LP, bank, novelty and marine/shoreline holds remain. Approval: ChatGPT/world_model/evidence/il14/APPROVAL.json.')
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    p.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
print('One attempt and one layout credited. No processing time or storage added.')
