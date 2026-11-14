"""Bind the held morphology review to the unchanged local-test evidence."""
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
subprocess.run([str(R/'ChatGPT/world_model/.venv/Scripts/python.exe'),'-B',str(R/'ChatGPT/world_model/evidence/fi13/check_test_scope.py')],check=True,cwd=R)
prior=R/'ChatGPT/world_model/attestations/20261113_fi13_local.json';att=read(prior)
assert att['passed'] and att['tests_run']==405 and not att['skips']
for f in att['files']:assert sha(R/f['path'])==f['sha256'],f['path']
assert read(D/'verify_r2/out/VERIFY.json')['passed'] and read(D/'diagnosis_r1/out/DIAGNOSIS.json')['passed']
render=read(D/'render_r1/out/RENDER.json');assert render['layouts']==1 and sha(D/'render_r1/out/REVIEW.png')==render['image_sha256']
stamp=datetime.now(timezone.utc).isoformat();record=R/'ChatGPT/world_model/BOUNDED_COMPONENT_REVIEW_2026-11-14.md'
paths=[D/x for x in ('APPROVAL.json','registration_r1/out/REGISTRATION.json','registration_r1/out/PROFILE.json',
    'preflight_r2/out/PREFLIGHT.json','candidate_r1/out/REPORT.json','candidate_r1/out/journal/commit-000001.json',
    'verify_r2/out/VERIFY.json','diagnosis_r1/out/DIAGNOSIS.json','render_r1/out/RENDER.json','render_r1/out/REVIEW.png','NEXT_ROUND_PLAN.json')]
save(D/'SCIENTIFIC_REVIEW.json',dict(written_utc=stamp,decision='DRAINAGE_VERIFIED_FIXED_BASELINE_WITNESS_MORPHOLOGY_HELD',
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in paths],
    scientific_record_prefix_sha256=hashlib.sha256(record.read_bytes().split(b'\nWall-clock: pending')[0]).hexdigest(),
    source_admissions=0,newly_qualified_banks=0,new_terrain_attempts=1,new_layouts=1,review_image_inspected=True,
    visual_findings=['Long stepped horizontal valleys in bounded initialization and final terrain.',
        'Common style, full component context, scales, legends, titles and captions inspected; no overlap or replacement layout.',
        'Raw drainage map shows more and longer east-west reaches than prior component; two noise charts differ.'],
    engineering_defect='Compulsory baseline witness directions are an implementation overconstraint, not authored geography.',
    scientific_acceptance=False,full_lp_release=False,retained_failed_owners=3,administrative_failure_seconds=1))
att.update(written_utc=stamp,full_suite_rerun=False,evidence_only_carry_forward=True,
    verified_publication_base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
    prior_attestation=dict(path=prior.relative_to(R).as_posix(),sha256=sha(prior)),
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in [prior,D/'SCIENTIFIC_REVIEW.json',D/'verify_r2/out/VERIFY.json',D/'diagnosis_r1/out/DIAGNOSIS.json']],
    limits_of_claim=['No fresh suite in br14; all 10,939 production/test/profile/dependency inputs and file set match the prior 405-test zero-skip Windows snapshot.',
        'One separately approved saved manufactured component passes drainage/control/bounds checks but fails morphology review.',
        'Original proposed profile registration and encoding defects are retained with explicit correction; no production guard relaxed.',
        'Full-size hold, historical pins and source manifest remain unchanged; no source or bank admission.'])
save(R/'ChatGPT/world_model/attestations/20261114_br14_local.json',att)
replace(R/'ChatGPT/world_model/attestations/README.md','Current evidence: [13 November fi13 local pass]',
    'Current evidence: [14 November br14 evidence-only attestation](20261114_br14_local.json), carrying forward 405 tests with zero skips after all 10,939 inputs and the file set match. One saved component drains and preserves controls but is held for visible horizontal terracing. No fresh suite or production-code change.\n\nEarlier evidence: [13 November fi13 local pass]')
replace(R/'README.md','One saved component attempt and review layout are proposed next; morphology, novelty and full-size integration remain held.',
    'The [saved component review](ChatGPT/world_model/BOUNDED_COMPONENT_REVIEW_2026-11-14.md) now verifies drainage across all 65,536 cells and exact controls, but holds v142 for stepped horizontal valleys. Forcing the incidental baseline witness directions was an excessive implementation constraint, not an authored requirement. Only 62.92% of requested cut volume survives; roughly half the interior witness edges bind. Correct path selection within the actual height/control bounds before another terrain attempt. Morphology, novelty and full-size integration remain held; more source data does not fix this defect.')
print(json.dumps(dict(carried_forward_tests=405,full_suite_rerun=False,inputs=10939,morphology='HELD')))
