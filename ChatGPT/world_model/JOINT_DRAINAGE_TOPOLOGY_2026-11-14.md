# Joint drainage topology test, 14 November 2026

Serves S1 and reusable worldbuilding generation. The author continued the proposed bounded joint initialization/carving path test under the standing 600-second short-test authority.

## Result

**Joint path construction is mechanically feasible, but this candidate is not a terrain repair.** It changes 61,205 initialization receivers and 66,586 final receivers while preserving all 34,273 fixed cells, both original maximum-error caps, the exact retained incision field and complete drainage of all 177,317 cells. Final squared error worsens and three morphology ranges fail. No production adoption, producer/manifest change, real terrain attempt, review layout or source acquisition/admission.

The prototype reuses the existing all-path heap, tree interval closure and bounded forest selector. It does not replace the production pipeline. The fixture seed, geometry, authored/context controls, ports, initial and final reference arrays, physical limits and morphology ranges are unchanged. This is a paired-height kernel experiment; the full producer/dissection pipeline was not rerun or integrated.

## Construction and scope

Retain the internally generated incision field `C = original_initial - original_final` as an exact float64 difference of represented heights. C is not Earth terrain and is not made an error reference. Select final heights F and initial heights I=F+C together on one new shared forest. Both stored stages must reproduce C exactly.

For a directed edge, let c be the incision difference, f the final fall, gL the unchanged metric grade target and dI the initial-stage drop required by the unchanged baseline. The original stage requirements reduce to:

`f >= max(dI - c, min(gL, c))`.

The joint drop is positive. The final-height box intersects the original initialization physical/error bounds shifted by C with the original final-reference error box. Fixed cells remain singleton and C remains within the existing cut budget. No historical final physical envelope is added. A common forest and fixed C restrict the experiment family; failure in it does not rule out other joint topologies, separate stage forests or variable incision.

The internal preference `(initial_reference-C+final_reference)/2` minimizes the equally weighted sum of the two original squared errors on a selected forest. It is a numerical fitting preference, not a changed reference or calibrated Earth error weight. Each original maximum error and squared error is separately measured and gated.

## Results against the original references

| Measure | Retained original pair | Joint combined-objective pair |
|---|---:|---:|
| Initial maximum error, m | 66.17204284667969 | 66.17204284667969 |
| Final maximum error, m | 16.56005859375 | 16.56005859375 |
| Initial squared error, m2 | 21,972,210.57212999 | 21,032,127.64307081 |
| Final squared error, m2 | 3,589,530.4949564757 | 4,202,947.151379617 |
| Final median slope, degrees | 0.190236564 | 0.200405690 |
| Final slope p90, degrees | 4.560112019 | 3.943843733 |
| Final 1 km relief, m | 14.705902100 | 13.665115519 |
| Final Hurst exponent | 0.350259496 | 0.405740551 |

Only slope p90 satisfies its original morphology range. The initial SSE improvement does not compensate for the final SSE failure. Exact physical bounds, controls, original reference caps, all original stage edge inequalities and raw outlet reachability pass for both stored heights; there are no conditioning raises or representability exceptions.

Two endpoint fits diagnose the objective tradeoff on the same new forest, without a topology or parameter search:

| Objective | Initial SSE | Final SSE |
|---|---:|---:|
| Initial reference only | 20,759,581.006976876 | 4,903,040.038840096 |
| Final reference only | 22,107,080.94533969 | 3,831,859.3247184753 |

Both endpoints fail final SSE. The initialization-only endpoint reaches Hurst 0.423151916, but still fails median slope, relief and final fidelity; no candidate is selected by cherry-picking that measure.

## Why objective-weight changes cannot rescue this tree

Independent tree closure reconstructs every necessary lower and upper bound from the original box and selected joint edges, using separate adjacency queues and exact inward rounding. Even dropping all remaining edge constraints and fitting each final cell independently inside that closed box gives SSE **3,602,119.7769122357 m2**, which exceeds retained final SSE by **12,589.281955759972 m2**.

That is a certified lower bound over this fixed-incision joint tree with the identical original reference, full cell set and SSE definition. Therefore every field permitted by this closed tree fails the old final-SSE gate, regardless of fitting weights. It is not a lower bound over all possible joint trees or variable-incision constructions. No further weight changes on this tree are proposed.

## Verification

- 2,646 exact rational checks verify the joint-edge equivalence.
- Twenty-four 2x2 cases cover rotations/reflections, zero incision, constant incision on editable cells, variable incision and nonuniform metric lengths. All 3,000 possible represented-height fields are exhaustively checked against the two original stage laws. Complete reachability and componentwise least feasible heights agree with the new flood. Feasible nulls remain exact. Discrete optimum comparisons are reported separately for each returned forest and the entire tiny candidate set.
- Independent full-fixture checks cover all eight allowed neighbors, all 176,460 witness edges, both original stage laws, all controls, exact incision, spherical metric representation, raw drainage, unchanged reference errors and the original morphology referee. The paired experiment and both objective endpoints are read back and checked.
- A separate checker reconstructs the complete tree closure and certifies the final-SSE lower bound. No producer success flag substitutes for that proof.
- The prior 443-test, zero-skip full suite remains applicable only because all 10,956 tested input identities and the full file set match. No fresh full suite is claimed; production and test-suite sources are unchanged.

Five owned jobs completed successfully, with no failed launch, retry or unowned numerical execution. All use the existing supervisor and bounds. The round reserves 80 MB of existing output allowance; per-cell evidence is compressed rather than expanded into large JSON reports. No new terrain attempt or review layout is consumed.

## Evidence and next investigation

Evidence root: `ChatGPT/world_model/evidence/jt14/`. `focused_r1/out/TESTS.json` binds the exhaustive tests; `probe_r1/out/REPORT.json` and `PAIRED.npz` retain the paired candidate and references; `focused_r2/out/REPORT.json` and `ENDPOINTS.npz` retain the objective endpoints; `verify_r1/out/VERIFY.json` records independent checks; `checks_r1/out/IDENTITY.json` and `LOWER_BOUND.npz` bind the exact closure, lower bound and carried suite.

Implemented: an experimental generic joint-edge kernel and bounded test harness. Tested: the exact tiny cases, full analytical fixture and retained arrays. Scientifically validated: no accepted terrain. Author-accepted: the test scope only. Full LP and morphology remain held.

The next proposed bounded investigation is to incorporate each stage's original fidelity requirement into path selection, or test coupled separate stage forests. Both are hypotheses, not proved necessities or sufficient repairs. Preserve original references, controls, physical bounds, squared-error gates and morphology ranges. Stop refining weights on this excluded shared tree. No additional time approval is needed for an intended-short test within the standing 600-second ceiling; real terrain and layouts remain separately held.

## Closed resources

Five successful owned jobs charged 28.711858000 test seconds under the standing 600-second-per-test ceiling; known advisory preparation charged 0.0000000 ordinary seconds. The reasoning reviewer used no tools; zero tool usage is recorded in ADVISORY_RECEIPT.json; no numerical work ran outside owners. Charged 16,289,004 retained bytes; 358,720,128 bytes remain. The finite non-test balance is 0.83 seconds and does not block authorized short tests. No new attempt, layout, storage credit, deletion or move. Attempts 20/20 and layouts 197/allowance 157 remain exhausted.
