"""Attest the fresh final suite and bind the separately verified evidence."""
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
subprocess.run([str(R/'ChatGPT/world_model/.venv/Scripts/python.exe'),'-B',str(D/'check_test_scope_v2.py')],check=True,cwd=R)
t=read(D/'checks_r2/out/TESTS.json');owner=read(D/'checks_r2_owner.result.json');start=read(D/'checks_r2_owner.start.json')
assert t['passed'] and t['tests_run']==399 and not t['skipped'] and not t['failures'] and not t['errors']
assert owner['exit_code']==0 and owner['accounting']['active_processes']==0
snapshot=read(D/'TEST_INPUTS_BEFORE_R2.json');stamp=datetime.now(timezone.utc).isoformat()
assert read(D/'saved_r3/out/VERIFY.json')['passed'] and read(D/'imagery_verify_r1/out/VERIFY.json')['passed']
paths=[D/x for x in ('TEST_INPUTS_BEFORE_R2.json','checks_r2/out/TESTS.json','checks_r2/out/TEST_LOG.txt',
 'checks_r2/out/VALIDATOR.json','checks_r2_owner.result.json','checks_r2_owner.start.json',
 'saved_r3/out/VERIFY.json','imagery_verify_r1/out/VERIFY.json','source_r1/out/REPORT.json')]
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
 'The earlier 399-test pass is retained but does not cover the later pre-construction hold; the second fresh suite does.',
 'Saved terrain and imagery workers have separate verification; these are not terrain generation or bank admission.',
 'Full-size construction remains held before the constructor. Small-fixture guard passes do not prove a feasible full-size construction.'])
save(R/'ChatGPT/world_model/attestations/20261113_fr13_local.json',att)
record=R/'ChatGPT/world_model/BOUNDED_DRAINAGE_CONTRACTS_2026-11-13.md'
save(D/'SCIENTIFIC_REVIEW.json',dict(written_utc=stamp,decision='CONTRACT_REFUSALS_VERIFIED_FULL_CONSTRUCTION_AND_SOURCE_ADMISSION_HELD',
 files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in paths[6:]+[D/'imagery_r1/out/REPORT.json',R/'ChatGPT/world_model/drainage_contracts.py',R/'ChatGPT/world_model/district_carver.py']],
 scientific_record_prefix_sha256=hashlib.sha256(record.read_bytes().split(b'\nWall-clock: pending')[0]).hexdigest(),
 source_admissions=0,newly_qualified_banks=0,new_terrain_attempts=0,new_layouts=0,raw_image_inspected=True,
 retained_failures='Two read-only verifier startups: JIT import created work before mkdir; replay retained the exact WinError183. The corrected worker initializes directories before importing kernels.',
 tests=399,skips=0,full_size_constructor_invoked=False))
replace(R/'ChatGPT/world_model/attestations/README.md','Current evidence: [13 November fd13 evidence-only attestation]',
 'Current evidence: [13 November fr13 local pass](20261113_fr13_local.json), a fresh final Windows run of 399 tests, zero skips, bound to 10,936 unchanged inputs. Finite-cut and fixed-outflow regressions pass; the full-size construction hold is exercised before output creation. Saved-array and dated-imagery checks are separate evidence. No terrain or source admission.\n\nEarlier evidence: [13 November fd13 evidence-only attestation]')
old=('The subsequent [saved-drainage diagnosis and fan qualification](ChatGPT/world_model/FAN_QUALIFICATION_AND_DRAINAGE_DIAGNOSIS_2026-11-13.md) identifies two engineering defects: the receiving-floor feasibility check omits finite incision limits, and the fixed pilot anchor loses its downhill continuation. Independent graph checks certify 95,576 sinks infeasible under the retained cut bounds. Dated 2024 USDA imagery now supports a bounded Death Valley comparison; source-use and bank qualification remain open. A scoped repair is proposed before another real terrain attempt.')
new=('The [bounded drainage contracts](ChatGPT/world_model/BOUNDED_DRAINAGE_CONTRACTS_2026-11-13.md) now enforce finite-cut feasibility and witnessed fixed-control outflow. A full-size construction hold prevents a repeat of the failed recipe before generation; small analytic fixtures exercise refusal, retained diagnostics and valid draining cases. All 399 local tests pass with zero skips. These guards do not repair the saved inland terrain: a feasible construction, morphology and novelty remain unproved. Dated June 2024 Death Valley imagery now covers 33.1075 km2 of mapped alluvial candidate, including six registered 1 km measurement opportunities; exact roles, works, uncertainty and bank qualification remain open. No new terrain attempt or source admission.')
replace(R/'README.md',old,new)
print(json.dumps(dict(tests=399,skips=0,tested_revision=snapshot['tested_revision'],input_files=len(snapshot['files']))))
