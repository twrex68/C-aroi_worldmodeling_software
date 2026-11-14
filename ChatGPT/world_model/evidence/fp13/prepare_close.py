"""Bind verified proof/measurement evidence to the unchanged local-test scope."""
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
subprocess.run([str(R/'ChatGPT/world_model/.venv/Scripts/python.exe'),'-B',str(R/'ChatGPT/world_model/evidence/fr13/check_test_scope_v2.py')],check=True,cwd=R)
prior=R/'ChatGPT/world_model/attestations/20261113_fr13_local.json';att=read(prior)
assert att['passed'] and att['tests_run']==399 and not att['skips']
for f in att['files']:assert sha(R/f['path'])==f['sha256'],f['path']
assert read(D/'proof_verify_r1/out/VERIFY.json')['passed'] and read(D/'windows_verify_r2/out/VERIFY.json')['passed']
stamp=datetime.now(timezone.utc).isoformat();record=R/'ChatGPT/world_model/FEASIBLE_DRAINAGE_AND_FAN_WINDOWS_2026-11-13.md'
paths=[D/x for x in ('graded_analytic_r1/out/REPORT.json','graded_controls_r2/out/REPORT.json','proof_verify_r1/out/VERIFY.json',
 'WINDOW_OBSERVATIONS.json','qualification_r2/out/REPORT.json','windows_verify_r2/out/VERIFY.json','NEXT_ROUND_PLAN.json')]
save(D/'SCIENTIFIC_REVIEW.json',dict(written_utc=stamp,decision='FEASIBLE_FAMILY_PROVED_FIVE_CONTEXT_WINDOWS_QUALIFIED_CORE_AND_FULL_TERRAIN_HELD',
 files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in paths],
 scientific_record_prefix_sha256=hashlib.sha256(record.read_bytes().split(b'\nWall-clock: pending')[0]).hexdigest(),
 source_admissions=0,newly_qualified_banks=0,new_terrain_attempts=0,new_layouts=0,all_six_raw_windows_inspected=True,
 qualified_complete_context_windows=5,partial_context_windows=1,qualified_D11_core_windows=0,
 retained_diagnostics=['controls_r1 physical-grade scalar and graded_controls_r1 metric bounds superseded after correcting metre/kilometre interpretation.',
 'windows_verify_r1 failed exact range comparison; qualification_r2 corrects float32 range subtraction and windows_verify_r2 passes.'],
 scientific_limits=['No generated real terrain; interval existence does not establish morphology or novelty.',
 'Local adaptive grades are explicit, not a global .005 minimum or calibrated process law.',
 'Context measurements do not release pure-role D11 targets, a regional example or a bank.']))
att.update(written_utc=stamp,full_suite_rerun=False,evidence_only_carry_forward=True,
 verified_publication_base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
 prior_attestation=dict(path=prior.relative_to(R).as_posix(),sha256=sha(prior)),
 files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in [prior,D/'SCIENTIFIC_REVIEW.json',D/'proof_verify_r1/out/VERIFY.json',D/'windows_verify_r2/out/VERIFY.json']],
 limits_of_claim=['No fresh full-suite run in fp13; all 10,936 production/test/profile/dependency inputs and file set match the prior 399-test zero-skip Windows snapshot.',
 'Analytic/real-control proof workers and six-window qualification have separate independent checks; they are not new contract-suite tests.',
 'Production source, profiles, manifest v6 and the full-size construction hold remain unchanged.',
 'Production integration is separately proposed with a new 300-second complete-suite reservation.'])
save(R/'ChatGPT/world_model/attestations/20261113_fp13_local.json',att)
replace(R/'ChatGPT/world_model/attestations/README.md','Current evidence: [13 November fr13 local pass]',
 'Current evidence: [13 November fp13 evidence-only attestation](20261113_fp13_local.json), carrying forward the 399-test zero-skip Windows pass after checking all 10,936 unchanged inputs and the exact file set. Independent analytic/full-control proofs and six-window checks are separate evidence. No fresh full-suite run, production change or real terrain generation.\n\nEarlier evidence: [13 November fr13 local pass]')
anchor='| Area | Demonstrated capabilities | Remaining work |'
note=('The [feasible-construction and fan-window proof](ChatGPT/world_model/FEASIBLE_DRAINAGE_AND_FAN_WINDOWS_2026-11-13.md) now demonstrates bounded, fixed-control-preserving drainage on an analytic fixture. All 11.86 million unchanged real control cells admit feasible intervals under explicitly local physical grades, independently checked; no real height field was generated. Five Death Valley windows qualify for relative mixed-context comparison, while W1 retains an observed-feature hold. These are measurements within one landscape, not six examples or a qualified D11 bank. Production integration, morphology and novelty remain open; the full-size hold stays.\n\n')
replace(R/'README.md',anchor,note+anchor)
print(json.dumps(dict(full_suite_rerun=False,carried_forward_tests=399,input_files=10936,proof_and_window_verification=True)))
