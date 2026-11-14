"""Record observed review and update only administrative documentation."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json
D = Path(__file__).resolve().parent
R = D.parents[3]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
def save(p, value):
    assert not p.exists(), p
    p.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')
stamp = datetime.now(timezone.utc).isoformat()
layout = read(D/'layout_r1/out/LAYOUT.json')
assert sha(R/layout['path']) == layout['sha256']
save(D/'LAYOUT_INSPECTION.json', dict(written_utc=stamp, image=layout['path'], sha256=layout['sha256'],
    inspected_saved_image=True, display_tool='view_image', new_renders=0,
    passed_for_source_progress_review=True, source_admission=False, terrain_acceptance=False,
    observations=['Four registered panels and locator, scale, direction, source and limitation text are legible.',
        'Terrain, mapped alluvium, partial toe/road holds and eight blue visual leads are distinguishable.',
        'Geology coverage ends within the study; gray context is not admitted core.',
        'The image-edge hold is narrow; its exact area comes from the independent grid verification.',
        'No exact fan sectors, complete works absence or qualified target profiles are established.']))
save(D/'ADVISORY.json', dict(written_utc=stamp, agent='/root/plate_progress_audit',
    task='Read-only reconciliation of S1-S7 and current goal; no science, tests, edits or Git mutation.',
    state='COMPLETED_READ_ONLY_REVIEW', descendants=0, tool_batches=4,
    charged_seconds=9.6, measurement='Conservative sum of reported tool-wrapper wall durations; no owned-process receipt exists.',
    accounting='Separate advisory charge, not an owned-process runtime or failed launch.',
    later_shell_timings_seconds=[0.4039,0.3554], later_shell_timings_included_in_charge=True,
    limits=['First two shell-level timings were unavailable; wrapper timing is used without invented precision.',
        'README command was independently checked as v5; the advisory claim of v4 was rejected.'],
    findings=['A real inland attempt exists and failed drainage despite preservation and scalar-range checks.',
        'Eleven approved rosters are not eleven qualified banks.',
        'Manifest, scheduler, dispatcher, marine and full export proofs remain open.']))
record = R/'ChatGPT/world_model/DEATH_VALLEY_IMAGERY_RECOVERY_2026-11-13.md'
paths = [D/'recover_r1/out/REPORT.json', D/'mirror_r1/out/REPORT.json', D/'register_r2/out/REPORT.json',
    D/'fan_detail_r1/out/REPORT.json', D/'masks_r1/out/REPORT.json', D/'verify_r1/out/VERIFY.json',
    D/'layout_r1/out/LAYOUT.json', D/'LAYOUT_INSPECTION.json', D/'ADVISORY.json',
    R/'ChatGPT/world_model/evidence/dq13/SCIENTIFIC_REVIEW.json']
save(D/'SCIENTIFIC_REVIEW.json', dict(written_utc=stamp,
    decision='IMAGERY_AND_PARTIAL_HOLDS_VERIFIED_SOURCE_QUALIFICATION_OPEN',
    files=[dict(path=p.relative_to(R).as_posix(), sha256=sha(p)) for p in paths],
    source_admissions=0, newly_qualified_banks=0, new_layouts=1, layout_inspected=True,
    imagery_pixels_verified=18653889, registered_study_cells_verified=1000000,
    record_path=record.relative_to(R).as_posix(),
    scientific_record_prefix_sha256=hashlib.sha256(record.read_bytes().split(b'\nWall-clock: pending')[0]).hexdigest(),
    record_hash_scope='Scientific text before administrative closure.',
    limits=['Exact fan sectors, active channels, complete works screening and uncertainty/source-use binding remain open.',
        'CDFW is a delivery mirror of USDA NAIP, not independent provider diversity.',
        'Review confirms evidence presentation, not a source admission or generated-terrain acceptance.']))
p = R/'README.md'
raw = p.read_bytes()
changes = [
    (b'**Status reviewed 11 November 2026.**', b'**Progress updated 13 November 2026; setup review 11 November.**'),
    (b'| [`.github/workflows/`](.github/workflows/) and [`.githooks/`](.githooks/) | Automated tests and local repository checks. |',
     b'| [`.githooks/`](.githooks/) and [local attestations](ChatGPT/world_model/attestations/README.md) | Local repository checks and source-bound test evidence; hosted tests are disabled. |'),
    (b'The [GitHub workflow](.github/workflows/production-tests.yml) defines the automated Windows/Linux checks; inspect its actual run results for the selected commit.',
     b'The [local-attestation index](ChatGPT/world_model/attestations/README.md) records the actual tested source and platform. The latest Windows run passes 395 tests with zero skips; no new Linux or clean-clone result is claimed. Hosted tests are disabled.')]
for old, new in changes:
    assert raw.count(old) == 1, old
    raw = raw.replace(old, new)
anchor = b'| Area | Demonstrated capabilities | Remaining work |'
note = ('The [13 November progress review](ChatGPT/world_model/DEATH_VALLEY_IMAGERY_RECOVERY_2026-11-13.md) separates source qualification from software readiness. Death Valley dated imagery and partial holds are verified and its review is inspected; no new bank is admitted. Eleven rosters are approved, but their banks remain unqualified. The first real inland 50 m candidate exists and fails drainage; the complete plate also needs the 50 m manifest, tiling/dispatch and marine/export proofs. The full LP hold remains.\n\n').encode()
if b'\r\n' in raw: note = note.replace(b'\n', b'\r\n')
assert raw.count(anchor) == 1
p.write_bytes(raw.replace(anchor, note + anchor))
p = R/'ChatGPT/world_model/attestations/README.md'
raw = p.read_bytes(); old = b'Current evidence: [13 November dq13 local pass]'
assert raw.count(old) == 1
note = ('Current evidence: [13 November di13 local pass](20261113_di13_local.json), a fresh complete Windows run of 395 tests, zero skips. All 10,934 pre-run inputs remain identical after subsequent evidence-only work. Later image registration, partial masks and the saved review are separately verified; the contract suite does not test those evidence workers. No source admission or generated-terrain acceptance is claimed.\n\n').encode()
if b'\r\n' in raw: note = note.replace(b'\n', b'\r\n')
p.write_bytes(raw.replace(old, note + b'Earlier evidence: [13 November dq13 local pass]'))
print(json.dumps(dict(review_recorded=True, layout_sha256=layout['sha256'], source_admissions=0)))
