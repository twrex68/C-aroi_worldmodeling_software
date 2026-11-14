"""Record incomplete tests honestly and prepare the exact continuation request."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def replace(p,old,new):
    raw=p.read_bytes();old=old.encode();new=new.encode()
    if b'\r\n' in raw:new=new.replace(b'\n',b'\r\n')
    assert raw.count(old)==1,p
    p.write_bytes(raw.replace(old,new))
subprocess.run([str(R/'ChatGPT/world_model/.venv/Scripts/python.exe'),'-B',str(D/'check_test_scope.py')],check=True,cwd=R)
owners=[read(D/(name+'_owner.result.json')) for name in ('checks_r1','checks_focused_r1')]
assert all(v['state']=='TIME_LIMIT' and v['exit_code']==124 and v['accounting']['active_processes']==0 for v in owners)
assert not (D/'checks_r1/out/TESTS.json').exists() and not (D/'checks_focused_r1/out/TESTS.json').exists()
snapshot=read(D/'TEST_INPUTS_BEFORE.json');stamp=datetime.now(timezone.utc).isoformat()
paths=[D/x for x in ('TEST_INPUTS_BEFORE.json','checks_r1_owner.start.json','checks_r1_owner.result.json',
    'checks_r1/out/VALIDATOR.json','checks_r1/out/TEST_LOG.txt','checks_focused_r1_owner.start.json',
    'checks_focused_r1_owner.result.json','checks_focused_r1/out/TEST_LOG.txt')]
save(R/'ChatGPT/world_model/attestations/20261114_si14_incomplete.json',dict(schema='local-test-attestation-v1',
    written_utc=stamp,attested_by='Codex integrating session',tested_source_revision=snapshot['tested_revision'],
    suite='all',passed=False,tests_run=None,failures=None,errors=None,skips=None,
    status='INCOMPLETE_TIMEOUT_PUBLICATION_HELD',full_suite_rerun=True,evidence_only_carry_forward=False,
    hosted_ci_used=False,production_acceptance=False,scientific_source_admission=False,
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in paths],
    source_identity=dict(snapshot_captured_before_run=True,all_recorded_input_hashes_match_after_run=True,
        input_files=len(snapshot['files']),file_set_unchanged=True,pathspecs=snapshot['pathspecs']),
    limits_of_claim=['Full suite stopped at 120 seconds without a final test report; completed test count and assertion outcomes are unknown.',
        'Focused run stopped at seven seconds during its first adapter integration test; no completed test result.',
        'Earlier 410-test pass does not cover these changed inputs. Local commits only; push and merge held.',
        'No actual full-size constructor, saved terrain, layout, source admission or scientific acceptance.']))
remaining=round(129.01-sum(v['elapsed_seconds'] for v in owners),2)
save(D/'NEXT_ROUND_PLAN.json',dict(schema='bounded-continuation-proposal-v1',written_utc=stamp,
    status='PENDING_AUTHOR_RESOURCE_APPROVAL',added_owned_seconds_requested=200,
    current_owned_seconds_remaining=remaining,total_reserved_seconds=200,output_bytes_from_existing_allowance=50000000,
    jobs=[dict(id='checks_r1',worker='ChatGPT/world_model/evidence/si14/run_checks_progress.py',sha256=sha(D/'run_checks_progress.py'),
               wall_seconds=180,condition='Fresh complete v5 suite, required solver and unchanged source identities; retain normal progress text'),
          dict(id='memory_r1',worker='ChatGPT/world_model/evidence/si14/memory_probe.py',sha256=sha(D/'memory_probe.py'),
               wall_seconds=20,condition='Only after a complete zero-unresolved-skip local pass')],
    memory_bytes=4294967296,global_memory_bytes=34359738368,cpu_count=4,min_free_bytes=68719476736,
    added_storage_bytes=0,terrain_attempts=0,layouts=0,elevation_acquisition=False,full_size_release=False,
    automatic_retry=False,publication_requires_complete_local_pass=True,
    reason='Actual 120.128220-second full-suite and 7.028642-second focused timeouts exhausted available processing; no successful run is claimed.'))
replace(R/'README.md','The global memory allowance remains 32 GiB; the recent 4 GiB allocations were for small component jobs.',
    'The global memory allowance remains 32 GiB; the recent 4 GiB allocations were for small component jobs. The subsequent [scoped integration](ChatGPT/world_model/SCOPED_REQUESTED_INTEGRATION_2026-11-14.md) binds v144 to the existing real-unit route and budgets all 22 retained fields. Validation is incomplete after local test timeouts; the changes are not released and the full-size construction hold remains.')
replace(R/'ChatGPT/world_model/attestations/README.md','Current evidence: [14 November ca14 evidence-only attestation]',
    'Current validation: [14 November si14 incomplete record](20261114_si14_incomplete.json). The changed scoped integration has no complete local pass: the full run and focused diagnostic timed out. Publication is held. The earlier 410-test pass does not cover these changed inputs.\n\nLatest completed pass, earlier source: [14 November ca14 evidence-only attestation]')
replace(R/'ChatGPT/world_model/TESTING.md','## Coverage and limits',
    '## Coverage and limits\n\n`test_scoped_requested_execution.py` adds three regressions for the opt-in v144 real-unit v2 route: retained-stage sizing, exact scoped/default algorithm agreement, physical descriptors, stored publication/resume, custody, authority and pre-construction full-size refusal. Its si14 execution is incomplete after timeouts; no pass is claimed for this changed source. The 410-test pass predates this integration. The prepared next run uses the same v5 suite with a flushed progress copy, preserving diagnostics if interrupted.')
print(json.dumps(dict(status='INCOMPLETE_TIMEOUT_PUBLICATION_HELD',remaining_seconds=remaining,request_seconds=200)))
