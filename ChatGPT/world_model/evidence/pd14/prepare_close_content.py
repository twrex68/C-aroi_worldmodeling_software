"""Prepare the evidence-only record and established pointer replacements."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
prior=read(D.parent/'ia14/CLOSE_CONTENT.json')
next_action=('Check whether the verified pointwise feasible competitor applies to the saved inland initialization before designing a production repair; '
             '50 seconds and 5 MB from existing resources, no terrain, layout, source acquisition or production change.')
pointer=('**14 November - avoidable drainage-forest restriction proved on a small fixture.** '
    'Thirty-two rotated/reflected analytical cases have identical mapped paths/heights; 16 feasible nulls stay bit exact. '
    'Independent exhaustive least-level and 17,408-edge checks pass. A separate direct competitor on the same 1,089-cell fixture '
    'changes one cell instead of 186, preserves all 128 controls and drains every cell within the same bounds. '
    'Its squared error 9,216 attains the physical pointwise lower bound, versus 9,252.238309 for the existing selector, '
    'with unchanged 96 m maximum request error. The better field violates 95 selected-forest edges and 16 closed intervals: '
    'the chosen forest excludes a feasible optimum. This proves the analytical defect, not the cause or repair of real-frame bands. '
    'Four owners close without failure; no production edit, real terrain, layout or fresh suite. The 421-test zero-skip pass '
    'carries under all 10,948 unchanged inputs/file set. {remaining} processing seconds remain. '
    'Attempts 20/20; layouts 197/allowance 157 retain historical 40 overrun, none available. '
    'The late ib14 attempt/layout approval is already consumed by il14/ia14 and is not credited twice. '
    'Next 50-second/5MB read-only applicability check fits existing resources. Full LP and morphology remain held. '
    'Record: ChatGPT/world_model/DRAINAGE_PATH_DIAGNOSIS_2026-11-14.md.')
record='''# Drainage-path diagnosis, 14 November 2026

Serves S1: isolate the implementation constraint behind unnecessary initialization
changes before another 50 m Lishan/Palantine inland terrain attempt. The author
released a 60-second diagnosis using existing resources. The late ib14 approval
confirms the attempt/layout already credited in il14 and consumed by attempt 20
and ia14; it does not supply another credit. See `evidence/pd14/CONTINUATION.json`.

## Verified result

The chosen numerical forest can exclude a better physically admissible height
field. On the existing 33x33 sine/plane fixture with its single +100 m request
outlier and unchanged +/-4 m physical limits, the current selector changes 186
cells. Clipping only that outlier to its permitted height changes one cell.
The latter field preserves all 128 fixed controls, satisfies all 1,024 physical
drainage edges and routes all 1,089 cells to the declared ports. Minimum edge
margin is 0.009998321533203125 m. Its squared request error is 9,216 rather than
9,252.238309208013; both have the same 96 m maximum request error.

The competitor attains the independent pointwise squared-error lower bound.
Thus it is a global optimum for this particular fixture under these physical
bounds and drainage rules. It violates 95 edges and 16 closed intervals of the
existing selected forest. The forest, not the original height/control bounds,
therefore excludes that optimum. The 185 collateral cell changes are avoidable.
This does not establish that the same shortcut fixes the real inland frame or
that all remaining bands have this cause. No general optimizer is claimed.

## Negative symmetry result retained

The original predetermined check comprises two existing fixtures, each with
its feasible null and incompatible request under eight dihedral transforms:
32 unchanged projector calls and 16 raw certificate calls. Signed metric bases,
fixed cells and ports transform with the coordinates, including anisotropic
spacing on the 9x9 fixture. Mapped paths and heights are bit identical across
orientations; all 16 null heights are unchanged. This check does not establish
traversal-order dependence. It also does not establish optimal path selection.

Independent synchronous exhaustive relaxation reproduces every raw least-level
certificate. The two fixtures have 57 and 790 cells with alternative equal-level
parents, respectively; 151 and 1,623 additional parent choices are enumerated.
All 17,408 saved solution edges, metric mappings, fixed values, bounds, complete
routes, statistics and nulls pass independent readback. The negative symmetry
result remains frozen in `diagnosis_r1/out/REPORT.json` and `verify_r1/out/VERIFY.json`.

The direct competitor was a recorded adaptive follow-up, not a replacement
fixture or amplitude search. `DIRECT_WITNESS_ADDENDUM.md` fixes its construction
before execution. It uses no additional projector call. A second independent
worker reconstructs the source equation, checks every complete path and scalar
bound, and proves the attained lower bound. Its records are
`direct_r1/out/REPORT.json` and `direct_verify_r1/out/VERIFY.json`. Primitive saved
arrays are retained locally with exact hashes; no real terrain is read or written.

## Scope and verification

REUSE CHECK: method/quantity searches locate `drainage_contracts.py`,
`tests/test_requested_construction.py`, `tests/test_bounded_l2_selection.py`,
and the existing ib14 analytical fixture. Reuse them unchanged. A separate
evidence worker is necessary to retain this diagnosis without editing immutable
previous runs or production code. `verify_paths.py` uses independent exhaustive
relaxation, metric reconstruction and path checks, not producer imports.
`verify_direct.py` uses complete path walks and a separable scalar lower bound.
The existing ia14 close pattern owns the shared ledger and four pointers.

Four owned workers exit successfully. No numerical production source, test,
manifest, scientific threshold, control, cut limit, terrain attempt or layout
changes. The 421-test zero-skip local pass is carried only after all 10,948 exact
input identities and the complete file set match; no fresh full suite is claimed.
Recorded preparation time includes the exposed runner receipts; one earlier
truncated timing remains explicitly unknown in `ADVISORY_ACCOUNTING.json`.
GitHub remains version control with local attestations, not hosted testing.

Implemented: retained analytical diagnosis and independent verifiers.
Tested: all declared small arrays, controls, paths, bounds and comparisons.
Scientifically validated: no new terrain or bank claim.
Author accepted: the bounded diagnostic execution, not a morphology repair.
Full LP, missing-bank, novelty, marine/shoreline and publication holds remain.

## Next discriminating check

`evidence/pd14/NEXT_STEP.json` prepares a 50-second/5MB read-only applicability
check using existing resources. Before implementing a narrow clipping shortcut,
test whether the saved full-size request, bounded pointwise by its original
physical intervals, already has permitted local outflows. Evaluate hypothetical
neighbor values in bounded strips; do not save a modified real terrain array or
run the constructor. Count cells without any physical downhill edge and compare
with restrictions of the retained selected forest. Independently verify the
complete counts and unchanged source identities. A draining pointwise field
supports a narrow repair; remaining blocked cells identify where coupled path
selection is still necessary. Do not infer success from the small fixture alone.

No additional resources are requested for that read-only check. Any later
production change needs a concrete regression and complete local-suite plan;
another terrain attempt and review require separate allowance. The original
publication-cap mistake must also be corrected in a future run plan: budget both
temporary logical names while charging the single physical payload once.
'''
old=prior['readme_new']
new=old.replace('A bounded analytical path-choice diagnosis is prepared before another real attempt.',
    'The [analytical path diagnosis](ChatGPT/world_model/DRAINAGE_PATH_DIAGNOSIS_2026-11-14.md) now proves one avoidable forest restriction: '
    'on the existing 1,089-cell fixture, a physically admissible one-cell change attains the request-error lower bound while the selector changes 186 cells. '
    'The better field violates 95 chosen-forest edges. Rotation/reflection checks do not show traversal-order dependence. '
    'Real-frame applicability must be checked before a production repair or another terrain attempt.')
assert new!=old
att_new=('Current evidence: [14 November pd14 carried local pass](20261114_pd14_local.json), 421 tests with zero skips under all 10,948 unchanged identities and complete input set. '
    'No production edit or fresh suite. Four analytical owners verify coordinate-equivalent results and an independent feasible optimum excluded by the selected forest on the existing small fixture. '
    'Real-frame applicability, morphology and production publication remain held. Prior ia14/il14/ib14/ft14/fu14/fm14 records remain unchanged.')
content=dict(pointer=pointer,record=record,next=next_action,readme_old=old,readme_new=new,
    attestation_old=prior['attestation_new'],attestation_new=att_new)
plan=dict(status='PREPARED_READ_ONLY_APPLICABILITY_CHECK',purpose='S1: determine whether the proved avoidable-forest defect admits a narrow repair on the saved full inland frame',
    existing_seconds_planned=50,existing_output_bytes_planned=5000000,additional_seconds_requested=0,additional_bytes_requested=0,
    terrain_attempts_requested=0,layouts_requested=0,production_change=False,
    allocation_seconds=dict(saved_frame_neighbor_census=25,independent_complete_check=15,identity_and_closure=10),
    memory_bytes=2147483648,cpu_count=4,numeric_threads=1,
    reuse=['evidence/ia14/audit_saved.py','evidence/ia14/inspect_constraints.py','drainage_contracts.py physical edge rule','evidence/pd14/direct_verify_r1/out/VERIFY.json'],
    input_scope='Retained attempt20 source identities, original baseline/request/fixed masks, registered geometry and original physical caps; no Earth acquisition or generation.',
    array_design='Read source fields only; evaluate clipped hypothetical neighbor values in bounded strips with one-cell halo, do not retain a whole modified height field. Keep working set below 2 GiB; output scalar counts and provenance only.',
    pass_condition='All nonport cells have a permitted strict downhill neighbor in the pointwise-bounded request, implying finite descent to a port, with fixed controls unchanged. Otherwise report the complete blocked population as evidence that a clipping-only repair is insufficient.',
    independent_check='Second complete local-edge census with independent vector/neighbor indexing and source readback; no route constructor or production algorithm.',
    stop_condition='Retain timeout, failure or blocked population; no automatic retry, amplitude change, source/physical-bound change, production edit, terrain or image.',
    future_gate='Only after applicability is measured, prepare the smallest regression/repair plus full local-suite allowance. Terrain and review remain separately held.')
for name,value in [('CLOSE_CONTENT.json',content),('NEXT_STEP.json',plan)]:
    p=D/name;assert not p.exists();p.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print('Prepared dated record, four pointers, README, attestation index and existing-resource next-step plan.')
