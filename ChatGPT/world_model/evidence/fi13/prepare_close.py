"""Extend the existing local attestation workflow for the new component pass."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def replace(p,old,new):
    raw=p.read_bytes();old=old.encode();new=new.encode()
    if b'\r\n' in raw:new=new.replace(b'\n',b'\r\n')
    assert raw.count(old)==1,p
    p.write_bytes(raw.replace(old,new))
subprocess.run([str(R/'ChatGPT/world_model/.venv/Scripts/python.exe'),'-B',str(D/'check_test_scope.py')],check=True,cwd=R)
t=read(D/'checks_r1/out/TESTS.json');owner=read(D/'checks_r1_owner.result.json');start=read(D/'checks_r1_owner.start.json')
assert t['passed'] and t['tests_run']==405 and not t['skipped'] and not t['failures'] and not t['errors']
assert owner['exit_code']==0 and owner['accounting']['active_processes']==0
snapshot=read(D/'TEST_INPUTS_BEFORE.json');stamp=datetime.now(timezone.utc).isoformat()
assert read(D/'verify_r1/out/VERIFY.json')['passed'] and read(D/'focused_r1/out/TESTS.json')['passed']
paths=[D/x for x in ('TEST_INPUTS_BEFORE.json','checks_r1/out/TESTS.json','checks_r1/out/TEST_LOG.txt',
    'checks_r1/out/VALIDATOR.json','checks_r1_owner.result.json','checks_r1_owner.start.json',
    'verify_r1/out/VERIFY.json','focused_r1/out/TESTS.json','prepare_r1/out/PROPOSED_PROFILE.json','prepare_r1/out/NEXT_ROUND_PLAN.json')]
att=dict(schema='local-test-attestation-v1',written_utc=stamp,attested_by='Codex integrating session',
    tested_source_revision=snapshot['tested_revision'],suite=t['suite'],passed=True,tests_run=t['tests_run'],failures=0,errors=0,skips=[],
    dependency_preflight_passed=t['dependency_preflight_passed'],required_dependencies=t['required_dependencies'],
    python=t['python'],platform=t['platform'],suite_seconds=t['seconds'],owner_seconds=owner['elapsed_seconds'],
    limits=start['limits'],run_started_utc=start['written_utc'],run_closed_utc=owner['written_utc'],
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in paths],
    test_sources=t['test_sources'],source_identity=dict(snapshot_captured_before_run=True,all_recorded_input_hashes_match_after_run=True,
        input_files=len(snapshot['files']),file_set_unchanged=True,pathspecs=snapshot['pathspecs']),
    full_suite_rerun=True,evidence_only_carry_forward=False,hosted_ci_used=False,production_acceptance=False,scientific_source_admission=False,
    limits_of_claim=['Windows local pass, no new Linux or hermetic clean-checkout claim.',
        'Temporary component fixtures prove bounded drainage behavior, not morphology, novelty or calibrated erosion.',
        'The real-unit route, historical pins and full-size construction hold remain unchanged.',
        'No real terrain, new saved candidate, review layout, source admission or bank qualification.'])
save(R/'ChatGPT/world_model/attestations/20261113_fi13_local.json',att)
record=R/'ChatGPT/world_model/FEASIBLE_CONSTRUCTION_INTEGRATION_2026-11-13.md'
replace(record,'The fresh full local suite and final resource reconciliation are pending. Software tests remain separate from source qualification and terrain acceptance.',
    f'The fresh full local suite passes **405 tests, zero skips**, with Clarabel required. The pre-run snapshot binds all {len(snapshot["files"]):,} inputs and the exact file set; all remain unchanged after testing. [Local attestation](attestations/20261113_fi13_local.json). This is a Windows pass, with no hosted or new Linux run. Software tests remain separate from source qualification and terrain acceptance.')
replace(record,'The next terrain step must test morphology on one bounded component with a separately authorized attempt and review layout.',
    'The [prepared next plan](evidence/fi13/prepare_r1/out/NEXT_ROUND_PLAN.json) requests **one terrain attempt and one review layout**, using at most **180 seconds and 100 MB from existing resources**. It binds the retained 256×256 manufactured baseline, seed 20261112, unchanged qualified A1 scalar targets and fixed controls; a nominal 50 m spherical numerical chart and explicit interval budgets are recorded in the proposed profile. No additional seconds, storage or data are requested. One attempt, no automatic retry; inspect directional artifacts and the amount of relaxed dissection before real execution planning. This plan is pending and uncredited.')
save(D/'SCIENTIFIC_REVIEW.json',dict(written_utc=stamp,decision='COMPONENT_CONSTRUCTION_VERIFIED_MORPHOLOGY_AND_FULL_SIZE_HELD',
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in paths[6:]],
    scientific_record_prefix_sha256=hashlib.sha256(record.read_bytes().split(b'\nWall-clock: pending')[0]).hexdigest(),
    tests=405,skips=0,source_admissions=0,newly_qualified_banks=0,new_terrain_attempts=0,new_layouts=0,
    owner_failures=0,administrative_failed_launches=2,administrative_seconds_charged=2,full_size_constructor_invoked=False))
replace(R/'ChatGPT/world_model/attestations/README.md','Current evidence: [13 November fp13 evidence-only attestation]',
    f'Current evidence: [13 November fi13 local pass](20261113_fi13_local.json), 405 tests, zero skips, bound to {len(snapshot["files"]):,} unchanged inputs. Bounded-witness component integration and historical default custody pass; real terrain and morphology remain held.\n\nEarlier evidence: [13 November fp13 evidence-only attestation]')
replace(R/'README.md','These guards do not repair the saved inland terrain: a feasible construction, morphology and novelty remain unproved.',
    'These guards do not repair the saved inland terrain. The subsequent construction work below addresses feasibility; morphology and novelty remain open.')
replace(R/'README.md','Production integration, morphology and novelty remain open; the full-size hold stays.',
    'The subsequent [bounded construction integration](ChatGPT/world_model/FEASIBLE_CONSTRUCTION_INTEGRATION_2026-11-13.md) adds an explicit v142 component option with preserved historical defaults, local positive-grade intervals and separately retained requested/realized cuts. All 405 local tests pass with zero skips. Independent analytical checks preserve all controls and drain every cell within the declared bounds. One saved component attempt and review layout are proposed next; morphology, novelty and full-size integration remain held.')
print(json.dumps(dict(tests=405,skips=0,tested_revision=snapshot['tested_revision'],input_files=len(snapshot['files']))))
