"""Record standing short-test authority and prepare the existing owner wrapper."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    tmp=p.with_name(p.name+'.mgsetup.tmp')
    with tmp.open('xb') as stream:stream.write((b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw);stream.flush();os.fsync(stream.fileno())
    os.replace(tmp,p)
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);balance=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert len(j['owners'])==1142 and balance['owned_seconds_remaining']==17.81 and balance['new_output_bytes_remaining']==614912407
assert j['candidate_attempts_used']==j['candidate_attempts_max']==20 and balance['comparison_layouts_remaining']==0
assert 'standing_short_test_policy_20261114' not in j and not (D/'CONTROL.json').exists()
stamp=datetime.now(timezone.utc).isoformat();before=sha(lp)
policy=dict(author_verbatim='stop asking for small second approvals presume you have 600 seconds for a test presuming the test was meant to run in a short fashion.',
    written_utc=stamp,per_test_wall_seconds=600,scope='Tests intended to run briefly, including focused regressions, analytical fixtures and full local suite.',
    actual_usage_seconds=0.,unused_allowance_banked=False,additional_legacy_seconds_credited=0,
    ordinary_non_test_seconds_remaining=17.81,
    policy_path='ChatGPT/world_model/SHORT_TEST_EXECUTION_POLICY_2026-11-14.md',
    pending_af14_230_second_request='Superseded by standing test authority, not separately credited.')
j['standing_short_test_policy_20261114']=policy;save(lp,j)
save(D/'AUTHORITY.json',dict(policy=policy,ledger_before_sha256=before,ledger_after_policy_sha256=sha(lp),
    policy_sha256=sha(R/policy['policy_path']),planned_pass='af14/NEXT_ROUND_PLAN_v2.json, released for intended-short testing',
    added_attempts=0,added_layouts=0,added_output_bytes=0))
save(D/'CONTROL.json',dict(run_id='mg14',status='AUTHORIZED_SHORT_TEST_PASS',written_utc=stamp,
    per_test_wall_seconds=600,expected_total_seconds=240,ordinary_non_test_seconds_start=17.81,
    reservation_output_bytes=30000000,starting_output_bytes=614912407,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json'),
    jobs=[],unowned_failed_launch_seconds=0,attempts_started=0,render_jobs_started=0))
pointer=('**14 November author policy - intended-short tests authorized up to 600 seconds each.** '
    'Author: "stop asking for small second approvals presume you have 600 seconds for a test presuming the test was meant to run in a short fashion." '
    'Do not ask for small time increases for this scope. Use the existing supervisor, a 600-second per-test ceiling, expected-duration records and actual-use accounting. '
    'The old finite balance is not a blocker for these tests; record their actual usage separately and do not bank unused allowance. '
    'The earlier 300-second ceiling and pending af14 +230-second request are superseded for intended-short tests, with no one-time credit. '
    'The morphology-gate and consumer-contract pass proceeds. Memory, storage and scientific gates remain; no terrain attempt, layout or acquisition release. '
    'Policy: ChatGPT/world_model/SHORT_TEST_EXECUTION_POLICY_2026-11-14.md. Authority: ChatGPT/world_model/evidence/mg14/AUTHORITY.json.')
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
    p=R/rel;old=p.read_bytes();bom=b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in old else b'\n'
    p.write_bytes(bom+pointer.encode()+nl*2+old[len(bom):])
print('Standing 600-second short-test authority recorded; no legacy-time, terrain or layout credit.')
