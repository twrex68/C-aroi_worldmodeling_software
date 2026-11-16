# er14 bound-source diagnosis and continuation, 15 November 2026

Advisory work by Claude on the author's instruction "audit then diagnosis and continuation". Serves S1 (repair the frozen failure fixture). Evidence-only: no production code, manifest, reference, control, limit, range or ledger was changed. The companion audit is [terrain_progress_audit_20261114_b](../ChatGPT/terrain_progress_audit_20261114_b/REPORT.md).

## Result

**The bounded path-exchange family is exhausted, and the reason is not the tree.** Exchanges do bring both refused trees under both pointwise bounds. The single permitted fit on each then passes every control, physical and maximum-error obligation and the initial SSE gate, and fails the final SSE gate and three of four morphology ranges. The trace shows why no shared tree can be expected to do better: the final error budget is almost entirely the cost of lifting requested valleys above one fixed collar cell, and the field that minimizes that error is flat.

Status: implemented as experimental scripts; tested and independently read back; no scientific validation or author acceptance of any terrain. Nothing is adopted.

## What was run

Four jobs under the existing `owned_process_v3`, 4 CPUs, one numerical thread, 4 GiB, 600 s ceiling, in `ChatGPT/world_model/evidence/bs14/`:

| Job | Purpose | Expected | Actual | Outcome |
|---|---|---:|---:|---|
| `trace_r1` | Trace lower and upper bound sources on the er14 and jt14 trees | 30 s | 4.80 s | passed |
| `exchange_r1` | Bounded receiver exchanges, exact tree minima, one fit per tree, morphology referee | 240 s | 557.57 s | passed; estimate was wrong by 2.3 times |
| `focused_r1` | Request-datum counterfactual (diagnostic only) | 20 s | 8.87 s | passed |
| `verify_r1` | Independent readback without numba or `drainage_contracts` | 40 s | 2.14 s | passed |

Total 573.38 owned test seconds and 7,272,852 bytes. **These are not in the shared ledger.** The integrator should charge them once. No failed or pre-owner launch occurred.

Inputs were hash-checked against the er14 report (`PAIRED.npz`, `PROPOSALS.npz`, `FIELDS.npz`). The trace closure matches the saved closed intervals bit for bit and reproduces er14's two bounds. The referee call reproduces the retained final field's documented 0.190237 degrees, 14.705902 m and 0.350259.

## 1. Where the bound comes from

Final stage, budget 3,589,530.49 m2.

| Quantity | er14 guided tree | jt14 joint tree |
|---|---:|---:|
| Tree lower bound | 3,593,524.13 | 3,602,119.78 |
| Over budget | 3,993.63 | 12,589.28 |
| All-path floor part (same for every shared tree) | 3,571,137.97 | 3,571,137.97 |
| Tree excess, lower propagation | 5,961.16 | 0.00 |
| Tree excess, upper propagation | 16,425.00 | 30,981.81 |

**Lower side.** 77,073 cells have a final reference below the least level any shared path allows. On the jt14 tree, fixed collar cell (row 490, column 326), 306.895 m, the lowest inner collar cell, sources 3,428,914 m2 of the bound (96 percent) over 71,631 cells, through chains with a median of 327 and a maximum of 714 edges. Ten sources account for 99.98 percent. The jt14 tree is the all-path floor tree, so it has no avoidable lower excess. The er14 tree raised 73,342 cells above that floor and paid 5,961 m2 for it.

**Upper side.** This is what pushed both trees over budget. A fixed collar cell that is not a port must drain through a neighbour, and that neighbour is capped below the fixed height minus the drop. Where the reference is higher, error is forced. On the er14 tree, fixed controls source 14,140.6 m2 of the 16,425.0 m2 from 90 cells; initial physical upper bounds source 2,284.4 m2. Ten sources carry 90 percent, the largest being fixed cell (183, 20) at 6,192.6 m2 over 138 cells. The excess of only 27 cells exceeds the whole overage. The er14 "all-path bound" does not include this side at all.

Initial stage: both trees are far under budget (bounds 20.37 M and 20.30 M against 21.97 M). 3.01 M m2 of initial error is forced by the physical box alone, because the initial request ranges from 66.5 m below to 62.4 m above the baseline against a 30.13 m adjustment limit.

## 2. Bounded exchanges

Rule, fixed before running: candidates are the top 300 final upper-bound sources and up to eight cells downstream of each; any other D8 neighbour may become the receiver; a move is kept only if the tree stays acyclic with every cell reaching a port, closed intervals stay non-empty, the final bound strictly falls and the initial bound does not rise; two sweeps at most. Original boxes, drop law, incision and references unchanged.

| | jt14 start | er14 start |
|---|---:|---:|
| Candidates tested / moves kept | 27,680 / 584 | 20,123 / 460 |
| Final bound, start to end | 3,602,119.78 to 3,581,959.27 | 3,593,524.13 to 3,582,142.29 |
| Initial bound, start to end | 20,295,899.89 to 20,272,851.79 | 20,374,738.41 to 20,361,568.59 |
| Both pointwise bounds pass | yes | yes |
| Exact single-stage final minimum on the tree | 3,812,113.18 (fails) | 3,586,389.19 (passes by 3,141.31) |
| Exact single-stage initial minimum | 20,738,416.00 | 20,658,970.59 |
| Fitted initial SSE (budget 21,972,210.57) | 21,010,358.80 pass | 20,889,226.53 pass |
| **Fitted final SSE (budget 3,589,530.49)** | **4,182,264.59 fail** | **3,934,840.44 fail** |
| Maximum errors, fixed controls, cut exact, initial box, both edge laws | all pass | all pass |
| Final median slope (1.085 to 3.507) | 0.2004 fail | 0.2012 fail |
| Final slope p90 (3.066 to 9.332) | 3.933 pass | 3.791 pass |
| Final 1 km relief (18.78 to 54) | 13.70 fail | 14.10 fail |
| Final Hurst (0.4211 to 0.7299) | 0.4064 fail | 0.4124 fail |
| Raw straight-run p99 | 7.23 km | 7.23 km |

Two things follow. The pointwise bound is weak: the jt14 tree passes it while its exact final minimum is 222,583 m2 over budget. And on the er14 tree, where even the exact final minimum passes, the final-only optimum has just 3,141 m2 to spare; I did not determine whether some other weighting on that tree satisfies both stage gates, because the next section makes the answer immaterial for morphology.

## 3. Why no shared tree can be expected to pass morphology under these gates

Measured with the same referee, no fitting:

| Field | Median slope | Slope p90 | Relief | Hurst | Fails |
|---|---:|---:|---:|---:|---|
| Initial reference | 2.179 | 3.979 | 29.91 | 0.611 | none |
| Final reference (`requested_carved_m`) | 1.862 | 5.642 | 27.32 | **0.360** | Hurst |
| All-path floor alone | 0.075 | 1.204 | 1.81 | 0.292 | all |
| Error-ideal, clip(reference, floor, upper) | **0.200** | 4.596 | **14.71** | **0.348** | three |
| Retained old final | 0.190 | 4.560 | 14.71 | 0.350 | three |

- 63,818 of 112,408 measured cells (56.8 percent) have the final reference below the floor, by 5.25 m on average, 16.54 m at most.
- For any shared fixed-incision field F at or above the floor, the squared error on those cells is at least the floor's error plus (F minus floor) squared. The budget leaves 18,392.53 m2 above the all-path bound, so F is within 0.49 m RMS of the floor there. The floor has a median slope of 0.075 degrees.
- The error-ideal field already fails the same three measures by the same amounts as every result since cg14.
- The final reference is outside the Hurst range by itself. Zero final error would fail Hurst.

**Limit of the claim.** This is not a proof that no field passes both gates and the ranges. A 0.49 m RMS allowance could in principle be spent on cell-scale roughness. It does show that passing would require spending the entire remaining error budget on noise over a flat ramp, which is not terrain repair. It applies to fixed incision on a shared tree. For separate stage forests I have no new bound, but the retained separate-forest pair has the same three failures and sl14 found 59,311 cut-request heights below the corresponding floors.

## 4. Datum counterfactual (diagnostic only)

To test whether the reference's position relative to the sill is the cause, the final reference was lifted on editable cells, tapered over 20 cells from fixed cells, by the two measured deficits. No gate was evaluated against a lifted reference.

| Lift | Measured cells still below floor | Error-ideal median slope | Relief | Hurst | Cells over the initial physical upper limit |
|---:|---:|---:|---:|---:|---:|
| 0 | 56.8 percent | 0.200 | 14.71 | 0.348 | 0 |
| 5.25 m (mean deficit) | 27.0 percent | 1.207 inside | 19.66 inside | 0.363 | 7,286 |
| 16.54 m (maximum deficit) | 0 | 1.863 inside | 27.32 inside | 0.360 | 32,681 |

Slope and relief recover as the deficit is removed. Hurst does not, because it is a property of the carve request. A plain lift breaks the physical upper limit, because the reference already reaches the +30.13 m limit; a real repair has to rebudget amplitude, not just add an offset.

So there are two separate defects:

1. **Datum.** The request is centred on the baseline (mean offset of the final reference: +0.85 m) and then carved downward, while the collar is fixed at the uncarved baseline. Valleys cut below the collar's lowest inner cell cannot leave. This drives slope and relief.
2. **Carve roughness.** The request goes from Hurst 0.611 before carving to 0.360 after. The sl14 table already lists 0.360091 for the second carving pass. This drives Hurst and is independent of drainage.

hg14 fits this reading: guidance that respected drainage headroom brought slope, p90 and Hurst inside and relief to 18.52 m, and was refused only on the original errors.

## 5. Decision and continuation

Under the handoff's rule ("If no such route exists in the tested family, record the obstruction and the smallest discriminating test"):

- **Stop** tree, corridor and exchange variants under the present error gates. This was one fix attempt with two predeclared starts; I am not running a second.
- **Obstruction:** the original final-error gate measures distance to a reference that is undrainable over the fixed collar on 57 percent of measured cells and is itself outside the Hurst range. With 99.5 percent of the budget forced, the gate pins the solution to the failure.
- **Decision for the author:** keep "error against the original request" as an acceptance gate on this fixture, or make it a reported comparator and accept on exact controls, physical limits, complete drainage and the unchanged morphology ranges. I recommend the second, because the first cannot be met together with the ranges by any method tested or bounded here. Controls, limits and ranges would not change.
- **Smallest discriminating test after that decision:** same fixture, seed, controls, limits, ranges. Condition the request so that carved valley floors are at or above the level that drains to the witnessed sill, with relief built upward inside the existing 30.13 m and 60.26 m budgets, and run the existing v147 route once. Pass: all four ranges inside, controls exact, complete drainage, limits kept, no final raises. If only Hurst fails, the carve request (channel depth, TA-010) is the next single lever. If the conditioned request cannot stay inside the physical budgets while clearing the floor, report that conflict and stop.
- Coupled separate forests and variable incision remain untested hypotheses. Neither addresses the datum, so I would not test them first.

## Evidence

`ChatGPT/world_model/evidence/bs14/`: `trace.py`, `closure.py`, `exchange.py`, `focused.py`, `verify.py`, `run_job.ps1`; reports `trace_r1/out/REPORT.json`, `exchange_r1/out/REPORT.json`, `focused_r1/out/REPORT.json`, `verify_r1/out/VERIFY.json`; arrays `TRACE.npz`, `EXCHANGE.npz` (both exchanged trees and both fitted pairs); four owner receipts. The folder is untracked; nothing was committed or pushed. No full suite was run because no tested source changed.
