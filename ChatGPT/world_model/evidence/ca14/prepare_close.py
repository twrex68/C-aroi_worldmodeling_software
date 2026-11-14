"""Bind the author decision and bounded scale evidence to unchanged local tests."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, subprocess
D = Path(__file__).resolve().parent
R = D.parents[3]
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def replace(p, old, new):
    raw = p.read_bytes()
    old, new = old.encode(), new.encode()
    if b'\r\n' in raw:
        new = new.replace(b'\n', b'\r\n')
    assert raw.count(old) == 1, p
    p.write_bytes(raw.replace(old, new))

subprocess.run([str(R/'ChatGPT/world_model/.venv/Scripts/python.exe'), '-B',
    str(R/'ChatGPT/world_model/evidence/rp14/check_test_scope.py')], check=True, cwd=R)
prior = R/'ChatGPT/world_model/attestations/20261114_rr14_local.json'
att = read(prior)
assert att['passed'] and att['tests_run'] == 410 and not att['skips']
for f in att['files']:
    assert sha(R/f['path']) == f['sha256'], f['path']
accept = read(D/'ACCEPTANCE.json')
assert accept['author_component_improvement_accepted'] and not accept['full_size_release']
assert sha(R/accept['plate']['path']) == accept['plate']['sha256']
scale = read(D/'assessment_r1/out/SCALE_ASSESSMENT.json')
kernel = read(D/'kernel_r1/out/KERNEL_SCALE.json')
assert scale['passed'] and kernel['passed']
assert scale['candidate_blob_sha256'] == accept['candidate_blob_sha256']
assert sha(R/scale['code']['path']) == scale['code']['sha256'] == kernel['code_sha256']
assert scale['projected_raw_payload_bytes'] == scale['main_cells'] * sum(v['itemsize'] for v in scale['fields'])
assert [(v['cells'],v['reached_cells']) for v in kernel['records']] == [(n,n) for n in (16384,16384,65536,262144)]
assert not kernel['saved_terrain'] and not kernel['production_code_changed']
for job in ('assessment_r1','kernel_r1'):
    owner = read(D/(job+'_owner.result.json'))
    assert owner['exit_code'] == 0 and owner['accounting']['active_processes'] == 0
paths = [prior] + [D/p for p in ('ACCEPTANCE.json','assessment_r1/out/SCALE_ASSESSMENT.json',
    'kernel_r1/out/KERNEL_SCALE.json','assessment_r1_owner.result.json','kernel_r1_owner.result.json')]
att.update(written_utc=datetime.now(timezone.utc).isoformat(), full_suite_rerun=False, evidence_only_carry_forward=True,
    verified_publication_base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
    prior_attestation=dict(path=prior.relative_to(R).as_posix(), sha256=sha(prior)),
    author_component_improvement_accepted=True,
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in paths],
    limits_of_claim=[
        'No fresh suite in ca14; all 10,942 production/test/profile/dependency identities and the file set match the prior 410-test zero-skip Windows snapshot.',
        'Author accepts the unchanged v143 manufactured-component improvement; no repeat judgment is pending for that exact result.',
        'Separate archive-header and temporary analytical kernel checks pass; they do not establish whole-producer duration or full-size peak memory.',
        'No production edit, saved terrain attempt, layout, source admission or full-size release.'])
target=R/'ChatGPT/world_model/attestations/20261114_ca14_local.json'
assert not target.exists()
target.write_text(json.dumps(att,indent=2)+'\n',encoding='utf-8')
replace(R/'ChatGPT/world_model/attestations/README.md', 'Current evidence: [14 November rr14 evidence-only attestation]',
    'Current evidence: [14 November ca14 evidence-only attestation](20261114_ca14_local.json), carrying forward 410 tests with zero skips after all 10,942 input identities and the file set match. The author accepts the exact saved component improvement; separate header and analytical kernel scale checks pass. No production edit or fresh full suite.\n\nEarlier evidence: [14 November rr14 evidence-only attestation]')
replace(R/'README.md',
    'The inspected single plate is ready for component review. Straight grid-aligned reaches remain; morphology judgment, novelty, real-size applicability and the missing reference banks still precede full LP release. Morphology, novelty and full-size integration remain held; more source data does not fix this defect.',
    'The author [accepted this component improvement](ChatGPT/world_model/COMPONENT_ACCEPTANCE_AND_SCALE_PLAN_2026-11-14.md) on 14 November; the unchanged component judgment is closed. Broader morphology, novelty, real-size applicability and the missing reference banks still precede full LP release. Header checks identify 1,186,418,100 raw bytes for the full inland checkpoint, exceeding the old internal 1 GiB journal guard. Analytical kernel checks pass through 262,144 cells, but do not establish whole-producer runtime or memory. The global memory allowance remains 32 GiB; the recent 4 GiB allocations were for small component jobs.')
replace(R/'README.md', '**Progress updated 13 November 2026; setup review 11 November.**',
    '**Progress updated 14 November 2026; setup review 11 November.**')
replace(R/'README.md', 'The latest Windows run passes 395 tests with zero skips;',
    'The latest Windows run passes 410 tests with zero skips;')
print(json.dumps(dict(author_component_improvement_accepted=True, tests_carried_forward=410,
    full_suite_rerun=False, source_inputs=10942, bounded_assessments_passed=2)))
