"""Prepare scoped repair plan, review receipt and evidence-only test attestation."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
 assert not p.exists(),p
 p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
stamp=datetime.now(timezone.utc).isoformat();spent=sum(read(p)['elapsed_seconds'] for p in D.glob('*_owner.result.json'));remaining=round(175.79-spent,2)
assert remaining+400>=500
plan=dict(status='PROPOSED_NOT_APPROVED',prepared_utc=stamp,current_remaining_seconds=remaining,requested_additional_seconds=400,
 total_reserved_seconds=500,output_bytes_from_existing=100000000,new_terrain_attempts=0,new_review_layouts=0,new_elevation_acquisition=False,
 work=[dict(seconds=100,task='Repair finite-incision feasibility and witnessed fixed-control outflow contracts in existing producer/adapter; analytic regressions for both diagnosed failures.'),
 dict(seconds=40,task='Bounded 2024 retained-sector source-use/works qualification, no new landscape or elevation.'),
 dict(seconds=40,task='Independent saved-control feasibility and fixed-outflow checks; no constructor or repair run on real terrain.'),
 dict(seconds=300,task='Fresh full local suite with Clarabel required and zero unresolved skips; commit exact tested source before run.'),
 dict(seconds=20,task='Verify receipts, close resources, attest and publish.')],
 limits=dict(cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736),
 acceptance=['Finite-cut infeasibility refused before a candidate is generated; no silent bound increase.',
 'Fixed-control preservation includes witnessed downhill continuation, without inventing an authored course.',
 'Full LP and real-terrain execution holds remain; a new candidate is a separate later approval.',
 'No new source admission from incomplete profile/works evidence.'])
save(D/'NEXT_ROUND_PLAN.json',plan)
record=R/'ChatGPT/world_model/FAN_QUALIFICATION_AND_DRAINAGE_DIAGNOSIS_2026-11-13.md'
paths=[D/x for x in ('diagnose_r1/out/REPORT.json','verify_drainage_r1/out/VERIFY.json','detail_r1/out/REPORT.json',
 'dates_r1/out/REPORT.json','usda_r1/out/REPORT.json','post_r3/out/REPORT.json','sector_r1/out/REPORT.json','verify_sector_r1/out/VERIFY.json','NEXT_ROUND_PLAN.json')]
save(D/'SCIENTIFIC_REVIEW.json',dict(written_utc=stamp,decision='DRAINAGE_CAUSES_VERIFIED_FAN_QUALIFICATION_REMAINS_OPEN',
 files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in paths],
 record_path=record.relative_to(R).as_posix(),scientific_record_prefix_sha256=hashlib.sha256(record.read_bytes().split(b'\nWall-clock: pending')[0]).hexdigest(),
 source_admissions=0,newly_qualified_banks=0,new_layouts=0,new_terrain_attempts=0,raw_2022_and_2024_images_inspected=True,
 limits=['Optimistic minimum-barrier feasibility is necessary, not sufficient for a complete repair.',
 'All raw imagery inspections are unstyled source views, not new review layouts.',
 'Conservative channel/ambiguous-track enclosures are incomplete geomorphic mapping; no qualified radial profiles.']))
prior=R/'ChatGPT/world_model/attestations/20261113_di13_local.json';patt=read(prior)
subprocess.run([str(R/'ChatGPT/world_model/.venv/Scripts/python.exe'),'-B',str(R/'ChatGPT/world_model/evidence/di13/check_test_scope.py')],check=True,cwd=R)
for row in patt['files']:assert sha(R/row['path'])==row['sha256']
assert patt['passed'] and patt['tests_run']==395 and patt['skips']==[]
v=dict(patt);v.update(written_utc=stamp,attested_by='Codex integrating session',full_suite_rerun=False,
 evidence_only_carry_forward=True,verified_publication_base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
 prior_attestation=dict(path=prior.relative_to(R).as_posix(),sha256=sha(prior)),
 files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in [prior,D/'SCIENTIFIC_REVIEW.json',D/'verify_drainage_r1/out/VERIFY.json',D/'verify_sector_r1/out/VERIFY.json']],
 limits_of_claim=['No fresh contract-suite run in fd13. All 10,934 production/test/profile/dependency inputs match the pre-di13-run snapshot.',
 'New evidence workers are independently verified; they are not tested by the carried-forward contract suite.',
 'Read-only diagnosis is not a code repair or terrain attempt. Source and full LP scientific holds remain.',
 'A future production-code repair requires a new full local run under its 300-second reservation.'])
save(R/'ChatGPT/world_model/attestations/20261113_fd13_local.json',v)
# Preserve existing line endings while updating current documentation.
p=R/'ChatGPT/world_model/attestations/README.md';raw=p.read_bytes();old=b'Current evidence: [13 November di13 local pass]';assert raw.count(old)==1
note=('Current evidence: [13 November fd13 evidence-only attestation](20261113_fd13_local.json), carrying forward the 395-test, zero-skip di13 Windows run after rechecking all 10,934 input identities. No fresh contract-suite run. Independent full-grid union-find verifies the saved drainage diagnosis, and separate dated-image/mask checks verify the fan-sector assessment. No production-code change, terrain attempt or source admission.\n\n').encode()
if b'\r\n' in raw:note=note.replace(b'\n',b'\r\n')
p.write_bytes(raw.replace(old,note+b'Earlier evidence: [13 November di13 local pass]'))
p=R/'README.md';raw=p.read_bytes();anchor=b'| Area | Demonstrated capabilities | Remaining work |';assert raw.count(anchor)==1
note=('The subsequent [saved-drainage diagnosis and fan qualification](ChatGPT/world_model/FAN_QUALIFICATION_AND_DRAINAGE_DIAGNOSIS_2026-11-13.md) identifies two engineering defects: the receiving-floor feasibility check omits finite incision limits, and the fixed pilot anchor loses its downhill continuation. Independent graph checks certify 95,576 sinks infeasible under the retained cut bounds. Dated 2024 USDA imagery now supports a bounded Death Valley comparison; source-use and bank qualification remain open. A scoped repair is proposed before another real terrain attempt.\n\n').encode()
if b'\r\n' in raw:note=note.replace(b'\n',b'\r\n')
p.write_bytes(raw.replace(anchor,note+anchor))
print(json.dumps(dict(plan_seconds=500,additional_seconds_pending=400,remaining_seconds=remaining,test_carry_forward_verified=True)))
