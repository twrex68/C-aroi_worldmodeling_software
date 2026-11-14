"""Prepare truthful partial-test evidence and the next single-candidate proposal."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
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
focused=read(D/'fixed_r1/out/FOCUSED.json');scale=read(D/'scale_r1/out/FULL_SCALE.json');marine=read(D/'marine_r1/out/MARINE_CONTROLS.json')
assert focused['passed'] and focused['tests_run']==3 and not focused['skips'] and scale['passed'] and marine['passed']
for rel,digest in focused['code'].items():assert sha(R/rel)==digest,rel
assert sha(R/'ChatGPT/world_model/drainage_contracts.py')==scale['code_sha256']
baseline=read(R/'ChatGPT/world_model/evidence/sv14/TEST_INPUTS_BEFORE.json')
names=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*baseline['pathspecs']],cwd=R).decode('utf-8').strip('\0').split('\0')))
assert names==[v['path'] for v in baseline['files']]
changed=[v['path'] for v in baseline['files'] if sha(R/v['path'])!=v['sha256']]
assert set(changed)==set(focused['code'])-{'v3_new_world/modeling/scripts/l3_plains_stage_v141.py'}
save(D/'SOURCE_REVIEW.json',dict(source_file_count=len(names),file_set_unchanged=True,changed_from_sv14=changed,
    prior_pass_covers_current_source=False,focused_end_of_run_hashes_match=True,full_suite_pending=True))
paths=['APPROVAL.json','SOURCE_REVIEW.json','focused_r1/out/ERROR.txt','focused_r1_owner.result.json',
    'fixed_r1/out/FOCUSED.json','fixed_r1/out/FOCUSED_TESTS.txt','fixed_r1_owner.result.json',
    'scale_r1/out/FULL_SCALE.json','scale_r1_owner.result.json','marine_r1/out/MARINE_CONTROLS.json',
    'marine_r1_owner.result.json','proposal_r1/out/NEXT_ROUND_PLAN.json','proposal_r1/out/PREPARATION.json','proposal_r1_owner.result.json']
stamp=datetime.now(timezone.utc).isoformat()
attp=R/'ChatGPT/world_model/attestations/20261114_fm14_partial.json'
save(attp,dict(schema='local-test-partial-record-v1',written_utc=stamp,passed=False,full_suite_run=False,
    full_suite_pending=True,publication_held=True,focused_passed=True,focused_tests=3,focused_skips=[],
    original_defect_reproduced=True,retained_worker_failure='Original omission reproduced, but the diagnostic wrapper expected errors instead of failures.',
    source_hashes=focused['code'],source_hash_timing='Recorded at the end of focused tests; checked again at closure. No pre-run full-source snapshot is claimed.',
    source_base_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),
    source_committed_before_focused_test=False,full_suite_test_revision=None,
    files=[dict(path=(D/x).relative_to(R).as_posix(),sha256=sha(D/x),bytes=(D/x).stat().st_size) for x in paths],
    hosted_ci_used=False,production_acceptance=False,scientific_acceptance=False))
record=R/'ChatGPT/world_model/PLATE_SCALE_AND_MARINE_PREFLIGHT_2026-11-14.md'
assert not record.exists()
record.write_text('''# Full-frame scale proof and land/sea critical path

This pass serves S1, the repaired real inland carver, and S6, marine input custody. The author's current direction remains new 50 m land generated from authored controls and qualified district examples, with Libera/Kunis and the remaining continental shelf. The 12 November prompt is applied with later rulings: hosted CI is replaced by local attestations, all eleven rosters are approved, the rr14 component is accepted, and the 300-second test limit is a maximum. The delayed reply to the si14 +200-second request does not grant another credit; sv14 already consumed that approval once.

REUSE CHECK: the existing real-unit adapter, v144 scoped constructor, v143 accepted algorithm, file journal, owned-process controller and local v5 suite are retained. The ca14 flood proof is extended only as an analytical worker. The 12 November full-frame native-workspace witness and the accepted rr14 recipe inform the next plan. P1c/P1e source masks and the November target registration supply marine controls. No second runner, descriptor framework or producer is introduced.

## Implemented and tested

The v2 profile code list now explicitly includes its called v141 geometry helper. A regression mutates that helper after a successful saved result and requires refusal before fresh generation and before resume; it checks that the retained blob stays unchanged. Restoring the original omitted list reproduces the defect: `AssertionError: changed helper reached constructor`. The first diagnostic worker wrongly expected unittest to classify that assertion as an error rather than a failure. Its complete failure receipt is retained and charged. A separate focused run checks the repaired source and passes all three tests with zero skips, including scoped/default numerical agreement and the existing full-size refusal.

The full suite has not run on this changed source. The previous 413-test pass covers sv14, not this repair. All 10,945 source paths still match the former file set; exactly the adapter and its test have changed. The focused report binds their end-of-run hashes, checked again at close; no pre-run whole-source snapshot or committed focused-test revision is claimed. Publication is held for a complete fresh pass. The numerical drainage implementation and manifest v6 are unchanged.

The temporary analytical flood now runs at the real inland array dimensions: 4,179 by 2,839, or 11,864,181 cells. It preserves every plane height and verifies all 11,861,342 non-port edges against independent physical lengths, strict positive drops and exact interval bounds. A finite strictly descending graph with only declared ports as terminals proves all cells reach a port. The kernel takes 3.141455 seconds including compilation; its whole owner takes 6.087320 seconds and peaks at 4,981,506,048 bytes. The test touches 3,277,612,695 bytes of caller storage, including a planning stand-in for measured overlap.

This is one simple full-frame analytical flood, not a generated Cëaroi candidate or whole-producer memory/runtime guarantee. Heap storage, real frontier population, iterative searches, native descriptor/filter workspaces and journal publication can differ. The earlier full-frame native distance witness remains useful and is not repeated. The 32 GiB project ceiling, 16 GiB proposed candidate allocation, four CPUs and 24 GiB free-host preflight remain unchanged.

## Marine controls and timing

Complete retained-mask readback verifies 1,029,143 Libera source pixels and 738,533 Kunis pixels, exact registered bounds, no overlap, and no image-edge contact. Hashes match both accepted review plates, their masks, the world source, the preserved red/yellow snapshot and the first-build target registration. The inland terminal shares its registered region with Palan Sea only, separate from the Libera/Kunis scope. The missing original red-only source remains an explicit preservation gap; no byte-exact old/new comparison is claimed.

The governing P1f answer in AUTHOR_DECISION_QUEUE.md is **"Hold for final shoreline (recommended)"**. The later shorthand that drafting was authorized did not carry that timing decision. Do not spend a layout on provisional b1 sea polygons that must be redone. Preserve accepted source controls, prepare the existing marine interfaces, and extract/sn ap only after the final coastal/fjord shoreline is available. Minith remains a separately named open connection; painted source cuts do not establish navigable native topology. Targets stay 250 m for shelf/coastal water and 1,000 m for deep basins. No marine heights, shelf-break boundary or native polygon is newly accepted.

## Shortest viable continuation

1. Complete the exact real-unit v2 release contract and fresh local tests, then run one full-frame inland candidate using the accepted requested-path method. This supplies whole-producer timing, memory, retained stages and a full-landscape morphology check. Keep default component limits and the failed legacy real route held. No seed search, larger cuts or automatic retries.
2. Use measured whole-run cost to implement the existing pipeline's tiler, deterministic tile journals/ports and district dispatcher. Manifest v7 stays held until actual implemented producers can be bound. Numerical collars are temporary interfaces, not authored divides. Do not promote historical coarse flow paths to authored channels.
3. Qualify the eleven approved banks for the nine no-fill classes. None is complete. Canterbury's structural/fan leads and five Death Valley mixed-context windows are supplemental evidence, not complete district banks. Prioritize multiple usable regional landscapes and missing class coverage rather than repeatedly refining tiny held windows. No further A1 acquisition or renewed roster approval is indicated.
4. Bind coast/fjord output to S6, preserve Minith connectivity, then snap final sea polygons and produce the native-shore review. The full land-and-sea plate remains held until its banks, dispatch, joins, marine/export and scientific gates are satisfied. No two-pass placeholder plate is inferred.

Retain every stage for later hydrology/climate feedback and local campaign/writing refinement. The repaired inland schema has 22 fields at 100 bytes/cell. If used everywhere on 25-40 billion land cells, that schema alone would be about 2.5-4.0 TB before halos and overhead, rather than the old 16-field estimate of 1.7-2.7 TB. Other district schemas must be costed individually. Full-plate storage belongs on the author-selected volume through configuration, not a hardcoded producer path. No new volume write, move or retention-floor rule is imposed here.

## Concrete next request

[Frozen single-attempt proposal](evidence/fm14/proposal_r1/out/NEXT_ROUND_PLAN.json): **+1,500 processing seconds, one terrain attempt and one R117 layout**, with **3 GB from existing output allowance** and no additional storage or download. The proposal binds the unchanged real controls, interface verifier, scalar measurements, seed20261112 and accepted bounds: initial displacement at most30.131328582 m, total cut limit60.262657164 m and target grade0.005 with the proved local positive-grade treatment.

The 1,500-second envelope reserves40 for preflight,60 for scoped release integration/regressions,180 for the complete suite,900 for one candidate,180 for independent saved-output verification,60 for the single layout,40 for closure/publication and40 for diagnosis without another attempt. These are maximum allocations; charge only actual elapsed time. The 900-second candidate budget is a planning cap, not a runtime prediction from the simple plane. The previous real verifier completed in41.610 seconds after its distance-predicate fix; its earlier240-second timeout remains retained.

Approval would also authorize only the stated real-unit v2 scope amendment: exactly11,864,181 main cells and12,306,987 chart cells behind an exact request/approval binding. Ordinary262,144-cell and1,048,576-chart defaults, legacy v1 and the full LP hold stay. Implement and test this release contract before creating the one candidate; changed controls/recipe, absent authority or failed tests refuse before construction. A scientifically failed candidate stays retained and consumes the attempt. The review is an inland engineering test, not the full land-and-sea plate or novelty certification.

Wall-clock: pending close.
'''.replace('extract/sn ap','extract/snap'),encoding='utf-8')
replace(R/'README.md','Explicit v141 dependency binding and full-size workspace/runtime checks remain before release; the construction hold stays active.',
    'The [14 November follow-up](ChatGPT/world_model/PLATE_SCALE_AND_MARINE_PREFLIGHT_2026-11-14.md) explicitly binds the v141 helper and passes three focused regressions; its fresh full suite is pending, so the repair is not published. An 11.86-million-cell analytical flood passes with a 4.98 GB owner peak including touched caller reserve. Whole-producer readiness remains unproved and the construction hold stays active. Marine controls verify; the P1f author decision requires waiting for final shoreline before sea polygon extraction.')
replace(R/'ChatGPT/world_model/attestations/README.md',
    'Current evidence: [14 November sv14 complete local pass](20261114_sv14_local.json), 413 tests with zero skips on the unchanged scoped-integration source. Both analytical memory checks pass. All 10,945 input identities and the file set match. Full-size release and complete per-profile dependency closure remain open.',
    'Current changed source: [14 November fm14 partial record](20261114_fm14_partial.json), three focused tests pass; the complete suite is pending and publication is held. The helper identity omission is repaired. A full-frame analytical flood and retained marine-control checks pass.\n\nPrior complete evidence: [14 November sv14 pass](20261114_sv14_local.json), 413 tests with zero skips on the preceding source; it does not cover the fm14 adapter/test edits.')
replace(R/'ChatGPT/world_model/TESTING.md',
    'The pass covers the tested behavior; explicit v141 helper binding and full-size memory/runtime readiness remain open.',
    'That pass covers the preceding source. The fm14 helper-binding regression now rejects a changed helper before fresh execution and resume, and all three focused tests pass. Its complete local suite is pending; do not carry the sv14 pass over the changed adapter/test. Whole-producer memory/runtime readiness remains open.')
print('Partial evidence, current documentation and exact next request prepared; publication held.')
