# Drainage-path diagnosis, 14 November 2026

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

## Closed resources

Charged 13.090387500 processing seconds (11.532980500 owned plus 1.5574070 reported runner preparation) and 3,672,691 new retained bytes. Remaining: 67.54 seconds and 619,190,427 bytes. Attempts 20/20 unchanged; layouts 197/allowance 157 retain the historical 40 overrun; 0 available. No real terrain is loaded, copied or charged again. No new credit, deletion, move or source admission.
