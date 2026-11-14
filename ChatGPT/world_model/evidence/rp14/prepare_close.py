"""Use the existing local attestation contract for the requested-path repair."""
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
assert t['passed'] and t['tests_run']==410 and not t['skipped'] and not t['failures'] and not t['errors']
assert owner['exit_code']==0 and owner['accounting']['active_processes']==0
for rel in ('proof_r1/out/PROOF.json','verify_r1/out/VERIFY.json','focused_r1/out/TESTS.json','integrated_r1/out/TESTS.json'):
    assert read(D/rel)['passed']
snapshot=read(D/'TEST_INPUTS_BEFORE.json');stamp=datetime.now(timezone.utc).isoformat()
paths=[D/x for x in ('TEST_INPUTS_BEFORE.json','checks_r1/out/TESTS.json','checks_r1/out/TEST_LOG.txt',
    'checks_r1/out/VALIDATOR.json','checks_r1_owner.result.json','checks_r1_owner.start.json',
    'proof_r1/out/PROOF.json','verify_r1/out/VERIFY.json','focused_r1/out/TESTS.json','integrated_r1/out/TESTS.json',
    'prepare_r1/out/PROPOSED_PROFILE.json','prepare_r1/out/NEXT_ROUND_PLAN.json')]
att=dict(schema='local-test-attestation-v1',written_utc=stamp,attested_by='Codex integrating session',
    tested_source_revision=snapshot['tested_revision'],suite=t['suite'],passed=True,tests_run=t['tests_run'],failures=0,errors=0,skips=[],
    dependency_preflight_passed=t['dependency_preflight_passed'],required_dependencies=t['required_dependencies'],
    python=t['python'],platform=t['platform'],suite_seconds=t['seconds'],owner_seconds=owner['elapsed_seconds'],
    limits=start['limits'],run_started_utc=start['written_utc'],run_closed_utc=owner['written_utc'],
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in paths],
    test_sources=t['test_sources'],source_identity=dict(snapshot_captured_before_run=True,all_recorded_input_hashes_match_after_run=True,
        input_files=len(snapshot['files']),file_set_unchanged=True,pathspecs=snapshot['pathspecs']),
    full_suite_rerun=True,evidence_only_carry_forward=False,hosted_ci_used=False,production_acceptance=False,scientific_source_admission=False,
    limits_of_claim=['Windows local pass; no new Linux or clean-checkout claim.',
        'Requested-path selection tested on temporary analytical fixtures; no saved replacement terrain or morphology/novelty acceptance.',
        'Old defaults, real-unit route and full-size construction hold unchanged.',
        'No terrain attempt, review layout, source acquisition/admission or bank qualification.'])
save(R/'ChatGPT/world_model/attestations/20261114_rp14_local.json',att)
record=R/'ChatGPT/world_model/REQUESTED_DRAINAGE_PATHS_2026-11-14.md'
replace(record,'Fresh complete local testing and final accounting are pending. The required solver import and zero-unresolved-skip gate remain in force; the test job allocation is 180 seconds, below the author\'s 300-second maximum.',
    f'The fresh complete Windows local suite passes **410 tests, zero skips**, with Clarabel required, in {t["seconds"]:.2f} suite seconds. All **{len(snapshot["files"]):,}** pre-run input identities and the exact file set still match. [Local attestation](attestations/20261114_rp14_local.json). The 180-second job allocation is below the author\'s 300-second ceiling. No hosted or new Linux run is claimed.')
replace(R/'README.md','Correct path selection within the actual height/control bounds before another terrain attempt.',
    'The subsequent [v143 repair](ChatGPT/world_model/REQUESTED_DRAINAGE_PATHS_2026-11-14.md) selects drainage paths from the requested terrain within the actual height/control bounds. It preserves a feasible transverse trough exactly and independently drains all 15,851 analytical fixture cells. All 410 local tests pass with zero skips. The repaired component still needs a saved morphology comparison before any real-unit proposal.')
replace(R/'ChatGPT/world_model/attestations/README.md','Current evidence: [14 November br14 evidence-only attestation]',
    f'Current evidence: [14 November rp14 local pass](20261114_rp14_local.json), 410 tests, zero skips, bound to {len(snapshot["files"]):,} unchanged inputs. Requested-terrain path selection and historical defaults pass; saved morphology review and full LP remain held.\n\nEarlier evidence: [14 November br14 evidence-only attestation]')
save(D/'SCIENTIFIC_REVIEW.json',dict(written_utc=stamp,decision='REQUESTED_PATH_COMPONENT_VERIFIED_MORPHOLOGY_UNREVIEWED',
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in paths[6:]],
    scientific_record_prefix_sha256=hashlib.sha256(record.read_bytes().split(b'\nWall-clock: pending')[0]).hexdigest(),
    tests=410,skips=0,source_admissions=0,newly_qualified_banks=0,new_terrain_attempts=0,new_layouts=0,
    owner_failures=0,administrative_failed_launches=0,full_size_constructor_invoked=False))
print(json.dumps(dict(tests=410,skips=0,tested_revision=snapshot['tested_revision'],inputs=len(snapshot['files']))))
