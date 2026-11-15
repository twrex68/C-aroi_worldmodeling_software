# Request-floor topology conflicts, 14 November 2026

Serves S1: diagnose the frozen small fixture's 127 rejected proposal cells before
another real terrain attempt. The author authorized continuation under the
standing 600-second short-test policy. No producer, controls, physical limits,
seed, ranges, terrain-attempt allowance or layout allowance changed.

## Finding

All 127 conflicting cells arise from **one editable cell's algorithmic
request-error upper cap**, not the pilot anchor or a globally infeasible physical
drainage requirement. There are 21 distinct endpoint pairs, each joining the same
upstream cell to a different fixed southern boundary-collar cell. All 127 have
positive continuous contradictions, so the finding is not a float32 artifact.

| Quantity | Verified value |
|---|---:|
| Frozen fixture cells | 177,317 |
| Proposal conflicts in the existing minimax box | 127 |
| Proposal conflicts in the physical box | 0 |
| Distinct upper-bound source cells | 1 |
| Distinct upper/lower endpoint pairs | 21 |
| Upper source row, column (zero-based) | 431, 122 |
| Existing algorithmic upper cap | 307.177978515625 m |
| Minimum cap for this fixed forest, other bounds unchanged | 307.28753662109375 m |
| Necessary single-cap increase for this forest | 0.10955810546875 m |
| Physical upper bound at that cell | 337.59130859375 m |

The target at that cell is 241.0059356689453 m. The current uniform error bracket
ends at 66.17204284667969 m; this forest requires at least 66.28160095214844 m error
there. The single-cap sensitivity certificate resolves all conflicts while leaving
30.30377197265625 m below the physical upper bound. One representable float32 step
below the proved threshold leaves 107 conflicts. No selected terrain is generated
by this test and no error policy is changed or recommended for adoption.

The original feasible baseline forest still verifies inside the **unchanged
minimax box**, not merely the wider physical box. Therefore the error cap and
fixed controls are jointly feasible with another forest. The failed proposal
does not prove a need to weaken authored constraints or physical budgets.
Neither feasibility statement proves acceptable morphology.

## Reconstruction and independent proof

The diagnostic observes the actual v146 helper's two closure calls, returning
their unmodified results. Initial heights, closed intervals, receivers, drops
and complete metadata match the frozen bf14 result exactly. An explicit replay
also matches the captured proposed receivers, order and drops. Every input and
code identity remains pinned to the frozen comparison.

Bound tracing retains the source of every propagated lower and upper endpoint.
Strict improvements replace provenance; equal values keep the earlier source.
The 127 saved paths are sufficient contradiction certificates, not an assertion
that all alternative causes or tied sources have been enumerated.

Independent readback reconstructs physical control distance and tapered budgets
on all cells, checks 176,460 edges in each of the baseline, proposed and fixed-
ceiling counterfactual forests, verifies complete routing and reproduces both
closures. It walks every contradiction path directly with independently written
inward rounding and also sums continuous drops. Physical edge lengths are checked
from spherical geometry with the already documented float32 representation bound.

The one predeclared counterfactual keeps exact ceilings at fixed cells during
proposal generation. It reaches all 177,317 cells, produces exactly the same
proposal and retains the same 127 conflicts. The original provisional levels
already exceed zero fixed controls. This rules out relaxed fixed ceilings as the
cause of this particular rejection; it is not a general claim that relaxed fixed
ceilings are harmless for other inputs.

The subsequent single-cap sensitivity uses the independently closed lower bound
as its derived threshold. Full reclosure at that threshold and one float32 step
below proves necessity and sufficiency for this **fixed forest and one cap only**.
It is not a global uniform-minimax optimum: that objective changes multiple
intervals, and alternative paths change the threshold.

## Status and next action

The earlier 435-test zero-skip local pass carries under all 10,953 exact input
identities and the complete file set. Fresh diagnostic and independent readback
jobs pass; no fresh full suite, Linux run or hosted Actions run is claimed.
No production/test-suite source changed. Manifest v6 and the held LP terrain are
unchanged. A separate pre-existing island-gazetteer edit is outside this pass.

Next, test a bound-aware alternative route around the identified obstruction
while keeping the original error box, controls and physical limits. Require a
complete feasible certificate and strict request-fit improvement before any
integration; the frozen fixture's original morphology ranges remain the later
terrain gate. Do not begin another real attempt or infer morphological success
from this diagnosis. The standing 600-second short-test authority covers the
next bounded experiment without a new small-time request.

Reuse check: the existing drainage_contracts flood, interval closure and fitter
remain the only construction implementation. bf14 supplies the frozen inputs;
its saved-output verifier supplies the physical-distance oracle. New evidence
adds bound-source tags and explicit contradiction paths, not a new generator.
One design reviewer used no tools or numerical execution.

Evidence: [diagnosis](evidence/tc14/diagnose_r1/out/REPORT.json),
[all contradiction paths](evidence/tc14/diagnose_r1/out/CHAINS.json),
[independent verification and threshold](evidence/tc14/verify_r1/out/VERIFY.json),
[local attestation](attestations/20261114_tc14_local.json).

## Closed resources

Three successful owned jobs charged 21.292926000 test seconds under the standing 600-second-per-test ceiling; known advisory preparation charged 0.0000000 ordinary seconds. The reasoning reviewer used no tools; its zero tool usage is recorded in ADVISORY_RECEIPT.json; no numerical work ran outside owners. Charged 14,389,834 retained bytes; 552,168,955 bytes remain. The finite non-test balance is 1.25 seconds and does not block authorized short tests. No new attempt, layout, storage credit, deletion or move. Attempts 20/20 and layouts 197/allowance 157 remain exhausted.
