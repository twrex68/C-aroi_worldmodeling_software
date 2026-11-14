# Request-guided small-fixture repair, 14 November 2026

Serves S1: repair the proved unnecessary path constraints on small manufactured
fixtures before another real 50 m Lishan/Palantine attempt. The author explicitly
authorized this work under the standing 600-second short-test allowance. No real
terrain attempt, styled layout, download, source admission or guard enlargement.

## Cause and opt-in repair

The existing minimax search supplies a feasible forest, but that forest can exclude
a better terrain field under the same physical constraints. On the saved pd14
outlier fixture it changed 186 cells although a one-cell change was feasible and
attained the separable squared-error lower bound.

The new opt-in path first tests the request clipped to inward-rounded physical
bounds with exact fixed controls. If that field has a complete positive-drop
certificate, it is preserved exactly. For other cases, the existing flood proposes
one forest starting from requested heights. Its provisional upper ceilings are
relaxed only to propose topology. Those temporary levels are never output or
treated as proof that fixed controls can be raised.

The proposed topology is closed against the original minimax intervals and fitted
with the unchanged bounded-tree L2 selector. A strict reduction in final float32
squared error, with no worse maximum error and all physical constraints intact,
is required to replace the old result. Infeasible or non-improving proposals retain
the old result. The physical metric edge-drop law, including its half-baseline-fall
fallback, is unchanged. This is a bounded heuristic over forests, not a general
optimizer or a proof that the baseline's influence has been removed.

The exact-clipped branch returns intervals closed from the physical box. Other
branches return intervals closed from the minimax box. `guidance_selected` records
which branch was used. The exact returned heights still meet the previous maximum
error bound; its returned interval arrays must not be interpreted as that error
bracket. Independent review identified this provenance distinction; it is explicit
here rather than silently claiming the interval meanings are identical.

Plains v146 comes from a byte-preserving patcher that changes only the two explicit
construction calls in v145. The adapter exposes `request_guided_witness` only for
manufactured component-v3 profiles and requires the additional code identity.
Both real-unit schemas refuse it before construction/publication. The numerical
helper separately refuses this method above 262,144 cells. Historical defaults,
old producers, controls, targets, seeds, taper and cut/displacement limits remain.

## Predetermined results

| Check | Previous route | Request-guided route |
|---|---:|---:|
| Outlier changed cells | 186 | 1 |
| Outlier squared error | 9,252.238309 | 9,216, exact lower bound |
| Flat-origin noisy squared error | 14,273.811413 | 13,067.089989 |
| Tilted-origin noisy squared error | 9,050.195205 | 8,300.787673 |
| Component initialization squared error | 491,745.936777 | 418,800.629100 |
| Component final median slope | 3.425596 degrees | 3.456432 degrees |
| Component final Hurst | 0.693964 | 0.690421 |

The 66,049-cell component uses a registered spherical frame with north-south and
maximum east-west cardinal spacing just inside 50 m. Row widths vary with latitude.
It keeps the existing manufactured fixed-control pattern and the inland profile's
seed, scalar targets, taper and construction limits. It is not cropped real terrain.
All four original reference ranges pass for both versions. The new initializer
reduces squared error by about 14.8 percent. The final carving proposal conflicts
with 42 interval cells, so that stage correctly retains its prior feasible selection
on the new initialization. Fixed-anchor cut-only fallback and feasible nulls are exact.

Both component results have mixed directions. Agreement with the baseline's raw
receivers rises from 24.88 to 26.26 percent, so not every diagnostic improves.
The predecessor already passes morphology on this fixture: these results do not
reproduce or repair the held real-frame slope/Hurst and banding failure. No arbitrary
direction-share threshold, changed morphology range or new scientific acceptance.

## Verification and retained failures

Independent readback checks every analytical witness edge and complete route,
raw D8 drainage, physical intervals and fixed controls. For both component stages,
it reconstructs spherical control distances, taper and physical budgets directly,
checks all edges/routes and fixed values, and independently checks slope quantiles.
The same pinned referee is intentionally reused for complete-window relief and
full-segment Hurst. Two float32 relative ulps bound metric-vector representation
differences in the independent float64 slope/length comparisons, not height budgets.

The actual adapter saves and reads back all 22 fields bit-identically to the frozen
prototype and resumes with identical reports. Prototype accepted-forest adaptive
edge/pooling metadata copied prior values and is not authoritative; independent
counts and the integrated production report supersede those metadata fields.

Seven new regressions cover the exact clipped optimum, controlled baseline cases,
fixed-anchor fallback, defaults/nulls, invalid options, the size guard, component
publication/resume/custody and pre-construction real-route refusal. The complete
local suite passes **435 tests, zero skips**. All **10,953** pre-run identities and
the complete input set match; manifest v6 remains valid but not ready or authorized.
No hosted CI or new Linux run. The new helper and v146 pins require new profiles;
no frozen profile or manifest hash was rewritten.

Two failed owners are retained. The first stopped before output creation after
imports had created the work/cache directory; the precise exception was not retained,
so that cause remains an inference. Moving imports inside the exception boundary
corrected startup. The second refused the test grid because choosing longitude
spacing at the north edge exceeded 50 m farther south. The corrected comparison
uses its southernmost cell centre. No controls, seed, target ranges or method changed.

Administrative preparation also stopped with `AssertionError` at
`prepare_close.py:66: assert '428' not in source and 'mg14' not in source`.
That guard rejected the intentional historical reference to the previous mg14
pass. No close script, ledger or pointer had been written by that failure. The
corrected preparer checks obsolete paths instead, retains the first script and
charges its measured 0.2320487 seconds. Scientific work was not rerun for this.

The added guidance work is bounded to linear arrays, conservatively 256 bytes per
cell plus 1,024 bytes of named additional workspace, excluding native workspace and
the caller's existing arrays. This is a planning bound, not a full-producer memory
measurement or release above the component guard.

## Readiness and next action

Implemented and tested: the opt-in component path repair and exact-default behavior.
Analytically proved: the pd14 pointwise optimum and valid constrained improvements
on the declared fixtures. Scientifically validated or author-accepted real terrain:
none. The saved real candidate, novelty, eleven missing banks, full LP and marine
shoreline/construction obligations remain held.

Next, use a bounded failure fixture representing the saved shallow baseline and
fixed-anchor regime. It must expose the old bands and show the replacement drains,
preserves controls and meets the unchanged slope/Hurst ranges before another real
attempt is proposed. The standing short-test authority already covers that test;
no small time-approval request is needed.

Evidence: [prototype comparison](evidence/pg14/probe_r3/out/REPORT.json),
[independent checks](evidence/pg14/verify_r2/out/VERIFY.json),
[adapter readback](evidence/pg14/verify_r1/out/VERIFY.json),
[local attestation](attestations/20261114_pg14_local.json).

## Closed resources

Seven owned jobs charged 197.337137400 test seconds under the standing 600-second-per-test ceiling; known advisory preparation charged 2.2759972 ordinary seconds; the retained administrative preparation failure adds 0.2320487 seconds. Six review/test-preparation read durations remain unavailable, not zero. Charged 20,432,514 retained bytes; 584,883,756 bytes remain. The finite non-test balance is 6.03 seconds and does not block authorized short tests. No new attempt, layout, storage credit, deletion or move. Attempts 20/20 and layouts 197/allowance 157 remain exhausted.
