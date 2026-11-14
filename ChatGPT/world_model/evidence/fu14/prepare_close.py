"""Bind the failed attempt, repaired complete-suite pass and one-attempt retry proposal.

REUSE CHECK: sv14/fm14 attestation preparation and the frozen fm14 request.
No failed output is rewritten; no allowance or attempt is credited here.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,runpy,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def replace(p,old,new):
    raw=p.read_bytes();a=old.encode();b=new.encode()
    if b'\r\n' in raw:a=a.replace(b'\n',b'\r\n');b=b.replace(b'\n',b'\r\n')
    assert raw.count(a)==1,p
    p.write_bytes(raw.replace(a,b))
runpy.run_path(str(D/'check_repair_scope.py'))
tests=[read(D/(name+'/out/TESTS.json')) for name in ('checks_r1','checks_r2')]
assert [v['tests_run'] for v in tests]==[413,415] and all(v['passed'] and not v['skipped'] for v in tests)
candidate=read(D/'candidate_r1_owner.result.json');assert candidate['exit_code']==1 and candidate['accounting']['active_processes']==0
assert 'Witness construction is limited to float32 component fixtures' in (D/'candidate_r1/out/FAILURE.txt').read_text(encoding='utf-8')
assert not (D/'candidate_r1/out/REPORT.json').exists() and not list((D/'candidate_r1/out/journal').glob('commit-*.json'))
assert read(D/'diagnosis_r1/out/REPRODUCTION.json')['reproduced']
assert read(D/'constructor_scope_r1/out/TEST.json')['passed']
snapshot=read(D/'TEST_INPUTS_REPAIR.json');stamp=datetime.now(timezone.utc).isoformat()
changed=[v['path'] for v in read(D/'TEST_INPUTS_BEFORE.json')['files'] if sha(R/v['path'])!=v['sha256']]
assert set(changed)=={'ChatGPT/world_model/drainage_contracts.py','ChatGPT/world_model/tests/test_scoped_requested_execution.py'}
paths=['APPROVAL.json','TEST_INPUTS_BEFORE.json','TEST_INPUTS_REPAIR.json','checks_r1/out/TESTS.json','checks_r1/out/TEST_LOG.txt',
    'checks_r1_owner.result.json','checks_r2/out/TESTS.json','checks_r2/out/TEST_LOG.txt','checks_r2/out/TEST_PROGRESS.txt',
    'checks_r2/out/VALIDATOR.json','checks_r2_owner.start.json','checks_r2_owner.result.json','preflight_r1/out/PROFILE.json',
    'preflight_r1/out/PREFLIGHT.json','candidate_r1/out/ATTEMPT_STARTED.json','candidate_r1/out/FAILURE.txt','candidate_r1_owner.result.json',
    'diagnosis_r1/out/REPRODUCTION.json','diagnosis_r1/out/REPRODUCTION.txt','focused_r2/out/FOCUSED.json',
    'constructor_scope_r1/out/TEST.json','constructor_scope_r1/out/TEST_LOG.txt']
current=tests[1];owner=read(D/'checks_r2_owner.result.json')
attp=R/'ChatGPT/world_model/attestations/20261114_fu14_local.json'
att=dict(schema='local-test-attestation-v1',written_utc=stamp,attested_by='Codex integrating session',
    tested_source_revision=None,source_base_revision=snapshot['source_base_revision'],
    source_revision_verified_after_run=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),
    source_committed_before_run=False,source_identity_authority='Exact pre-run file hashes and file set, rechecked after testing and commit.',
    suite=current['suite'],passed=True,tests_run=415,failures=0,errors=0,skips=[],
    dependency_preflight_passed=current['dependency_preflight_passed'],required_dependencies=current['required_dependencies'],
    python=current['python'],platform=current['platform'],suite_seconds=current['seconds'],owner_seconds=owner['elapsed_seconds'],
    limits=read(D/'checks_r2_owner.start.json')['limits'],test_sources=current['test_sources'],
    source_identity=dict(snapshot_captured_before_run=True,all_recorded_input_hashes_match_after_run=True,input_files=len(snapshot['files']),
        file_set_unchanged=True,pathspecs=snapshot['pathspecs']),
    files=[dict(path=(D/x).relative_to(R).as_posix(),sha256=sha(D/x),bytes=(D/x).stat().st_size) for x in paths],
    full_suite_rerun=True,hosted_ci_used=False,production_acceptance=False,scientific_acceptance=False,
    real_candidate_failed=True,real_candidate_retry_performed=False,new_layouts=0,
    limits_of_claim=['415-test pass covers repaired scope propagation, with public projection and full constructor above default size.',
        'The earlier413-test pass covered the source used by the failed real attempt; it did not catch the inner validator size guard.',
        'Attempt18 failed before a terrain checkpoint; no full-frame drainage, morphology or novelty result is certified.',
        'The approved layout remains unused. One new attempt requires author approval; no added time or storage is proposed.'])
save(attp,att)
request=read(R/'ChatGPT/world_model/evidence/fm14/proposal_r1/out/NEXT_ROUND_PLAN.json')
retry=dict(request)
retry.update(status='PROPOSED_RETRY_NOT_APPROVED',execution_authorized=False,total_owned_envelope_seconds=1080,
    generation_wall_seconds=800,additional_owned_seconds_requested=0,additional_terrain_attempts_requested=1,
    additional_layouts_requested=0,additional_output_bytes_requested=0,reserved_existing_seconds=1080,
    reuse_unspent_layout_approval='ChatGPT/world_model/evidence/fu14/APPROVAL.json',
    previous_failed_attempt=18,previous_failure='Internal final witness validator did not receive the approved cell_limit.',
    scope_amendment_already_authorized=True,source_revision_verified_after_run=att['source_revision_verified_after_run'],
    current_local_attestation=dict(path=attp.relative_to(R).as_posix(),sha256=sha(attp)),
    source_snapshot=dict(path=(D/'TEST_INPUTS_REPAIR.json').relative_to(R).as_posix(),sha256=sha(D/'TEST_INPUTS_REPAIR.json')),
    expected_code={rel:sha(R/rel) for rel in read(D/'preflight_r1/out/PROFILE.json')['code']},
    stages=[dict(name=name,max_seconds=seconds) for name,seconds in (
        ('identity_profile_and_available_memory_preflight',20),('one_candidate',800),('independent_verification',180),
        ('one_previously_approved_layout',60),('retention_and_publication',20))],
    prelaunch=['New one-attempt author receipt must bind this proposal; no automatic retry.',
        'Every source hash and file set must still match the415-test snapshot; changes require fresh full tests.',
        'Prepare a fresh v2 profile bound to this request, new author receipt and repaired code identities.',
        'Verify unchanged baseline, controls, seed, targets, scopes, cut bounds and memory/disk before claiming attempt19.',
        'No extra source admission, seed search, cut increase, footprint expansion or full LP release.'],
    cost_basis=['Initial real construction reached final witness validation in147.543198s before the implementation refusal.',
        'The entire263169-cell analytical constructor now completes, including both projections and raw drainage.',
        '800s candidate allocation retains headroom for the unmeasured second-stage and descriptor/publication costs; it is not a runtime promise.',
        '180s verifier and60s single layout reuse the existing approved preparation. No new layout credit requested.',
        'The latest complete suite may carry forward only under exact source/file-set matching. The1080s pass fits the closing balance.'])
retry['evidence']=request['evidence']+[dict(path=(D/x).relative_to(R).as_posix(),sha256=sha(D/x),bytes=(D/x).stat().st_size) for x in (
    'candidate_r1/out/FAILURE.txt','candidate_r1_owner.result.json','diagnosis_r1/out/REPRODUCTION.json','constructor_scope_r1/out/TEST.json')]
assert sum(v['max_seconds'] for v in retry['stages'])==1080
save(D/'NEXT_ROUND_PLAN.json',retry)
record=R/'ChatGPT/world_model/FULL_FRAME_REQUESTED_PATH_TEST_2026-11-14.md'
replace(record,'Execution and independent results: pending.',f'''## Attempt failure and repaired scope propagation

Attempt18 stopped after **{candidate['elapsed_seconds']:.6f} owned seconds**, with a **{candidate['accounting']['reported_peak_job_memory_bytes']:,}-byte** peak. Exact failure: `ContractError: Witness construction is limited to float32 component fixtures`. The real initial projection had reached final witness validation, whose private checker still applied262,144 cells. The approved cell limit had reached the public projection but was not forwarded to this checker. This is an integration defect, not evidence that the real terrain is infeasible. The earlier full-frame analytical flood bypassed this final checker, and all original constructor fixtures were smaller than the default limit.

No completed terrain/report/checkpoint was saved. In-memory work is unavailable for recovery; the attempt receipt, full traceback and owner diagnostics remain. Attempt18 is consumed. The saved-output verifier and prepared R117 renderer were not launched, so the review layout remains available. No real retry or replacement terrain was run.

The defect reproduces on a temporary262,656-cell analytical fixture. The repair passes the already validated cell limit to the existing final validator, with the ordinary262,144 default and strict11,864,181 numerical maximum unchanged. The bounds, grade, search, seed and scientific rules are unchanged. Six focused checks then pass. A second regression exercises the **complete263,169-cell constructor**, including both projections and raw drainage, above the old default; it passes in10.648029 owned seconds and saves no terrain candidate.

The fresh complete suite now passes **415 tests, zero skips** in **{current['seconds']:.6f} suite seconds**, **{owner['elapsed_seconds']:.6f} owned seconds**. All10,945 pre-run identities and the file set match. This later pass covers the guard repair; the earlier413-test run remains the evidence for the source used by the failed attempt. [Local attestation](attestations/20261114_fu14_local.json). Neither test pass certifies real morphology or novelty.

## Prepared retry without extra processing or layout allowance

[Exact retry proposal](evidence/fu14/NEXT_ROUND_PLAN.json) requests **one additional terrain attempt only**, using1080 existing seconds,3GB existing storage and the **unused approved layout**. It allocates20s to fresh profile/identity preflight,800s to the single candidate,180s to independent verification,60s to the existing layout and20s to closure. This is a planning cap with actual-time charging, not a predicted full runtime. No added seconds, bytes or layouts are requested.

The same controls, seed, reference targets, frame and cut limits remain. The narrow scope amendment was already authorized; the new receipt must bind this retry request and the repaired source. Carry the415-test pass forward only while every input identity and file set remains unchanged. No automatic retry is inferred from unused processing time. The full LP, missing-bank, final-shore and scientific holds stay in force.''')
replace(R/'README.md',
    'The [14 November follow-up](ChatGPT/world_model/PLATE_SCALE_AND_MARINE_PREFLIGHT_2026-11-14.md) explicitly binds the v141 helper and passes three focused regressions; its fresh full suite is pending, so the repair is not published. An 11.86-million-cell analytical flood passes with a 4.98 GB owner peak including touched caller reserve. Whole-producer readiness remains unproved and the construction hold stays active. Marine controls verify; the P1f author decision requires waiting for final shoreline before sea polygon extraction.',
    'The [full-frame continuation](ChatGPT/world_model/FULL_FRAME_REQUESTED_PATH_TEST_2026-11-14.md) binds the v141 helper and the author-approved v2 scope. Its one real attempt stopped at an inner validator cap before saving terrain. That scope-propagation omission is repaired; 415 local tests pass with zero skips, including the complete constructor above the old component limit. One new terrain attempt is proposed using existing time/storage and the unused layout. Whole-producer and scientific readiness remain unproved. Marine controls verify; P1f requires final shoreline before sea polygon extraction.')
replace(R/'README.md','The latest Windows run passes 413 tests with zero skips;','The latest Windows run passes 415 tests with zero skips;')
replace(R/'ChatGPT/world_model/attestations/README.md',
    'Current changed source: [14 November fm14 partial record](20261114_fm14_partial.json), three focused tests pass; the complete suite is pending and publication is held. The helper identity omission is repaired. A full-frame analytical flood and retained marine-control checks pass.',
    'Current evidence: [14 November fu14 complete local pass](20261114_fu14_local.json), 415 tests with zero skips on the repaired scope propagation. Exact pre-run bytes/file set match; tests precede the verified source commit. The real attempt failed before checkpoint on the now-repaired inner guard; no retry or layout was run. Earlier fm14 partial evidence remains unchanged.')
replace(R/'ChatGPT/world_model/TESTING.md',
    'That pass covers the preceding source. The fm14 helper-binding regression now rejects a changed helper before fresh execution and resume, and all three focused tests pass. Its complete local suite is pending; do not carry the sv14 pass over the changed adapter/test. Whole-producer memory/runtime readiness remains open.',
    'That pass covers the preceding source. The fu14 suite now passes415 tests, including changed-helper refusal, exact approved-scope binding, a262,656-cell public projection and a263,169-cell complete constructor above the default guard. The real attempt exposed a missing cell_limit argument to the final witness checker; its failure is retained and the repair preserves ordinary limits. Whole-producer memory/runtime and real morphology remain unproved. The415-test source snapshot governs any carry-forward.')
print('Fresh415-test attestation, retained failure and one-attempt-only retry proposal prepared.')
