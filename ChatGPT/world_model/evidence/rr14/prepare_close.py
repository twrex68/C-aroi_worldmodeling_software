"""Bind the inspected saved comparison to unchanged complete local tests."""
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
subprocess.run([str(R/'ChatGPT/world_model/.venv/Scripts/python.exe'),'-B',str(R/'ChatGPT/world_model/evidence/rp14/check_test_scope.py')],check=True,cwd=R)
prior=R/'ChatGPT/world_model/attestations/20261114_rp14_local.json';att=read(prior)
assert att['passed'] and att['tests_run']==410 and not att['skips']
for f in att['files']:assert sha(R/f['path'])==f['sha256'],f['path']
verify=read(D/'verify_r1/out/VERIFY.json');assert verify['passed'] and verify['identical_requested_initialization']
render=read(D/'render_r1/out/RENDER.json');assert render['layouts']==1 and sha(D/'render_r1/out/REVIEW.png')==render['image_sha256']
stamp=datetime.now(timezone.utc).isoformat();record=R/'ChatGPT/world_model/REQUESTED_PATH_COMPONENT_REVIEW_2026-11-14.md'
paths=[D/x for x in ('APPROVAL.json','CONFIRMATION.json','preflight_r1/out/PREFLIGHT.json','candidate_r1/out/REPORT.json',
    'candidate_r1/out/journal/commit-000001.json','verify_r1/out/VERIFY.json','render_r1/out/RENDER.json','render_r1/out/REVIEW.png')]
save(D/'SCIENTIFIC_REVIEW.json',dict(written_utc=stamp,decision='COMPONENT_DRAINAGE_VERIFIED_MORPHOLOGY_IMPROVED_AUTHOR_REVIEW',
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in paths],
    scientific_record_prefix_sha256=hashlib.sha256(record.read_bytes().split(b'\nWall-clock: pending')[0]).hexdigest(),
    source_admissions=0,newly_qualified_banks=0,new_terrain_attempts=1,new_layouts=1,review_image_inspected=True,
    visual_findings=['Long horizontal steps are substantially reduced in the repaired initialization and final terrain.',
        'More oblique branching and local relief survive; straight grid-aligned reaches and the manufactured central corridor remain.',
        'All nine panels, full context, controls, physical scales, legends, captions and one review question inspected; no overlap or replacement.'],
    scientific_acceptance=False,author_component_acceptance=False,full_lp_release=False,retained_failed_owners=0))
att.update(written_utc=stamp,full_suite_rerun=False,evidence_only_carry_forward=True,
    verified_publication_base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
    prior_attestation=dict(path=prior.relative_to(R).as_posix(),sha256=sha(prior)),
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in [prior,D/'SCIENTIFIC_REVIEW.json',D/'verify_r1/out/VERIFY.json']],
    limits_of_claim=['No fresh suite in rr14; all 10,942 production/test/profile/dependency input identities and file set match the prior 410-test zero-skip Windows snapshot.',
        'One approved component and one inspected layout; identical requested initialization compared against held v142.',
        'Engineering checks pass and visible horizontal terracing is substantially reduced; author morphology judgment and novelty remain open.',
        'Full-size hold and source manifest remain unchanged; no source or bank admission.'])
save(R/'ChatGPT/world_model/attestations/20261114_rr14_local.json',att)
replace(R/'ChatGPT/world_model/attestations/README.md','Current evidence: [14 November rp14 local pass]',
    'Current evidence: [14 November rr14 evidence-only attestation](20261114_rr14_local.json), carrying forward 410 tests with zero skips after all 10,942 input identities and the file set match. One saved comparison verifies complete drainage and substantially reduced horizontal terraces; no fresh suite or production-code change.\n\nEarlier evidence: [14 November rp14 local pass]')
replace(R/'README.md','The repaired component still needs a saved morphology comparison before any real-unit proposal.',
    'The [saved v143 comparison](ChatGPT/world_model/REQUESTED_PATH_COMPONENT_REVIEW_2026-11-14.md) now drains all 65,536 cells, preserves all 1,274 controls and substantially reduces the horizontal terraces: east-west channel edges fall from 66.22% to 31.68%, and retained requested cut volume rises from 62.92% to 92.73%. The inspected single plate is ready for component review. Straight grid-aligned reaches remain; morphology judgment, novelty, real-size applicability and the missing reference banks still precede full LP release.')
print(json.dumps(dict(carried_forward_tests=410,full_suite_rerun=False,inputs=10942,review='READY_FOR_AUTHOR')))
