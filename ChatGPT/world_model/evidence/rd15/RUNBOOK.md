# rd15: request-datum test under the comparator decision, 15 November 2026

Advisory evidence round by Claude. Serves S1. Evidence-only: no production code, manifest, control, limit, range or shared ledger is changed. Receipts stay in this folder for the integrator to charge once.

## Author decision (verbatim)

Question put to the author on 15 November: "Make error against the original request a reported comparator instead of an acceptance gate on this fixture?"

Answer: "Yes, comparator".

Scope as understood: this frozen 177,317-cell fixture only. Error against the original initial request and the historical final request is measured and reported for every candidate, and no longer refuses one. Nothing else changes: 34,273 fixed controls exact, complete drainage, the 30.131328581968866 m adjustment limit, the cut limit, no final raises, the minimum grade drop law, the seed, the targets and the four morphology ranges.

## Why hg14 is the starting point

hg14 `probe_r1` already mapped the request into drainage headroom on this fixture. It was refused on the two original-error conditions only. Under the decision above those are comparators, so its retained field is re-scored first, with no new compute on its heights.

## The one new run, fixed before running

hg14's mapping confined its guidance to the original error box (request plus or minus the minimax cap) and rejected a candidate whose maximum error exceeded the prior's. Both are error-gate machinery. The single change is to remove them:

1. Floor: least all-path drainage level in the physical box only (`dc._interval_flood`).
2. Ceiling: the physical upper limit closed on the floor's own tree (`dc._close_witness_intervals`).
3. Guidance: floor + (ceiling - floor) * q, where q is the original request's fraction of the physical interval, clipped to 0..1. Same formula as hg14.
4. Forest, closure, least-squares fit and float32 selection: the existing `dc` functions, as hg14.

Applied to both projector calls of the unmodified `l3_plains_stage_v147.carve_reference_district_feasible` through a patch of `dc.project_requested`. No amplitude, seed, weight, lift or range parameter exists in the rule. One run. No retry with a changed rule.

## Gates

Fixed controls exact in both stages; every cell reaches a port by strict raw descent in both stages; initial within the tapered adjustment limit; final never above initial; cut within the tapered cut limit; every witness edge keeps its drop; all four unchanged morphology ranges on the final field.

## Comparators (reported, not gated)

Initial SSE and maximum error against the original initial request (budgets 21,972,210.57 and 66.172 m). Final SSE and maximum error against the historical cg14 final request (budgets 3,589,530.49 and 16.560 m).

## Outcomes

- All gates pass: a fixture candidate exists. Not terrain acceptance; the integrator decides on a production form and the full suite.
- Only relief fails: report the band arithmetic (drainable band against the relief target) and stop.
- Anything else: report and stop. No second rule.

## Jobs

`probe_r1` (expected 60 s), `verify_r1` (expected 30 s), under `owned_process_v3`, 4 CPUs, one numerical thread, 4 GiB, 600 s ceiling, 64 GiB free floor. The generic transfer cases of hg14 are not rerun; portability of this variant is therefore not claimed.
