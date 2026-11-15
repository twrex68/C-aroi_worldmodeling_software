# Ceiling-guided routing under the original error cap, 14 November 2026

This work serves S1, the shared district carver. The author authorized one alternative route test under the original error cap and standing 600-second short-test allowance, with controls, physical limits and morphology ranges preserved. No real terrain attempt, layout, download or source admission was used.

## Implemented behavior

The existing `project_requested` now offers explicit `ceiling_guided` routing. It first preserves the existing request-floor result. Its closed upper field H is a feasible witness inside the original minimax box [L,U]. The preference floor G=min(max(request,L),H) satisfies L<=G<=H<=U, so the same H proves that a complete flood within [G,U] exists. The new forest is then closed against the original [L,U] and fitted using the existing bounded-tree L2 selector. Only a strict reduction in actual float32-height squared error, with no worse maximum error, replaces the prior result. No coordinate, district, world name or exceptional cell enters the algorithm.

Plains v147 changes only the two explicit projection options in v146, through its byte-preserving patcher. The existing adapter binds it as `ceiling_guided_witness`, retains all 22 fields and preserves checkpoint/resume custody. Both real-unit schemas refuse it before construction. The 262,144-cell component guard and all full-size holds remain. Historical defaults and producer null behavior pass unchanged.

A separately reproduced shared-helper defect was also repaired. Float64 addition could lose a tiny part of a required drop before float32 inward rounding, creating six invalid represented edges on a varying-distance fixture. The correction compares the actual stored-height difference against the unchanged drop and advances one float32 step where needed. Positive and negative datums, tiny drops, exact/below/above dyadic drops and minimal representable steps are tested. No tolerance was relaxed. The original failed float64 case now passes, alongside the retained float32 case.

## Frozen component result

All 177,317 cells drain; all 34,273 fixed cells remain exact. Independent spherical control-distance budgets, all witness drops, raw D8 routes, complete measurement stencils and saved sections verify. All 22 integrated fields match the prototype bit for bit. The unchanged original initialization maximum-error cap is 66.17204284667969 m. Initialization SSE falls from 28,155,327.975613903 to 21,972,210.57212999, about 21.96 percent. The new forest has zero interval conflicts.

| Final measurement | Previous | Ceiling-guided | Original range | Result |
|---|---:|---:|---:|---|
| Slope p50, degrees | 0.139953 | 0.190237 | 1.085242 to 3.507171 | Held |
| Slope p90, degrees | 9.494495 | 4.560112 | 3.065854 to 9.332333 | Inside |
| 1 km relief, m | 11.764114 | 14.705902 | 18.784897 to 54 | Held |
| Hurst exponent | 0.086073 | 0.350259 | 0.421064 to 0.729895 | Held |

All four measurements move toward their original ranges, but three still fail. Southeast descent falls from about 50.63 percent to 47.48 percent. Long straight paths persist: the 99th percentile increases from about 6.88 km to 7.23 km and the maximum from 8.91 km to 9.19 km. Lower fit error does not prove that bands are resolved, and no visual acceptance is claimed. Final morphology, novelty, calibration, generalized morphology transfer and the saved real-frame repair remain unproven.

## Generality and verification

Eight new reusable unit tests cover exact represented rounding, the original varying-distance failure, rotated/reflected feasible nulls, a shallow controlled plane, an interior fixed anchor with cut-only limits, option/size guards, the producer null path and actual adapter checkpoint/resume/custody plus real-route refusal. Twenty-one predetermined transfer cases also pass complete saved-field checks. The old request-floor result remains exactly unchanged in those transfer cases; they establish non-regression, not widespread morphology improvement. The improvement on the frozen failure component is separately demonstrated.

The production-source snapshot binds the full local suite, including all new tests, before and after execution. The manifest validator must still report valid, production_ready=false and production_authorized=false. The fresh report and attestation supply exact counts and timing. No hosted Actions are used.

Retained failed jobs: `probe_r1` exposed the pre-existing represented-drop defect; `verify_r1` referenced the predecessor inspection using the current round directory and failed before numerical checks. `focused_r1` retained the smallest captured failure, and `verify_r2` corrected only that path reference and checked the complete outputs. Two administrative preparation failures are retained separately. No failure was overwritten.

## Scale and next test

The additional guidance uses linear arrays, with a conservative named-array allowance of 512N+2048 bytes, excluding the caller and native workspace. Live families include original/open/closed intervals and the wish; old/exact/proposed flood levels, orders, receivers and drops; both selected fields and fitted/rounded candidates; the preference floor; repeated L2 workspace (72N+256); and float64 casts, comparisons and error temporaries. Even conservatively retaining all three flood families and two L2 workspaces leaves substantial headroom under 512N. At 177,317 cells that allowance is 90,788,352 bytes; at the unchanged component guard it is 134,219,776 bytes. Owner receipts record actual process memory. This is not a whole-producer or plate memory authorization.

The next bounded test should locate where the remaining median slope and relief are lost, separating initialization from cut selection while checking the longer straight paths. Use this frozen fixture and its unchanged original ranges as the failure regression. Require improved morphology and direction/run-length evidence before proposing another real attempt. Standing short-test authority covers that diagnosis; real terrain and layouts remain separately exhausted. Full LP remains held.

## Closed resources

Eight owned jobs, including two retained failures, charged 221.085631900 test seconds under the standing 600-second-per-test ceiling; known advisory preparation charged 0.0000000 ordinary seconds. The reasoning reviewer used no tools; two administrative failures charged 0.4247322 seconds; no numerical work ran outside owners. Charged 27,436,369 retained bytes; 524,732,586 bytes remain. The finite non-test balance is 0.83 seconds and does not block authorized short tests. No new attempt, layout, storage credit, deletion or move. Attempts 20/20 and layouts 197/allowance 157 remain exhausted.
