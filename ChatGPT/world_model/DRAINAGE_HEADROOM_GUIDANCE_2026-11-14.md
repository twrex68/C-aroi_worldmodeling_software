# Drainage-aware guidance test, 14 November 2026

Serves S1: retain terrain structure without losing fixed-control drainage or silently changing the error reference. This is an analytical component experiment for reusable generation, not a real terrain attempt or a production release.

## Result

**Held.** Mapping the original requested variation into drainage headroom substantially changes slope and route directions, but does not meet the original end-to-end error requirement. A stricter version refuses final selection. No production, producer, manifest or test-suite code changes; v147 remains the existing default and its morphology hold stays.

The 177,317-cell fixture, seed, 34,273 fixed controls, metric geometry, physical adjustment/cut limits, original request arrays and four morphology ranges are unchanged. The experiment changes only internal guidance in the existing projector. Guidance is not relabelled as the error reference. No district/world-specific constants or amplitude/seed sweep is used.

## First mapping

The helper computes the least drainage-feasible floor in the original error box, retains a feasible upper witness, and maps the original request's physical-interval fraction between those surfaces. The same existing forest selection and bounded solver consume that guidance. Errors are still calculated against the pre-guidance request. The helper is experimental: it explicitly records squared-error regressions and cannot pass the existing production adoption gate.

| Final measure | Existing v147 | Headroom experiment | Original accepted range |
|---|---:|---:|---:|
| Median slope, degrees | 0.190237 | 1.450518 | 1.085242 to 3.507171 |
| Slope p90, degrees | 4.560112 | 3.172576 | 3.065854 to 9.332333 |
| 1 km relief, m | 14.705902 | 18.519222 | 18.784897 to 54 |
| Hurst exponent | 0.350259 | 0.461836 | 0.421064 to 0.729895 |

Final raw drainage southeast fraction is 12.669 percent. Its p99 straight run falls from about 7.23 km to 0.500 km, but the maximum is still 3.597 km. These are diagnostics, not new morphology thresholds or a visual acceptance claim. Relief still fails. No novelty claim is made.

Initialization maximum error remains 66.17204284667969 m. Its original-reference squared error rises from 21,972,210.57212999 to 39,020,745.715554506. The final per-call request cap is also preserved, but initialization has changed the subsequent carving request. Against the **frozen historical final request**, final maximum error is **46.719879150390625 m**, exceeding the unchanged **16.56005859375 m** cap. This is a failed candidate, not a valid terrain repair. The worker's `passed` means it completed its experimental checks, not that all adoption conditions passed.

All 21 fixed transfer cases retain controls, physical bounds, witness drops, complete drainage and their original maximum-error caps. Several squared-error results worsen. Feasible nulls and pointwise-optimum cases retain existing behavior. These results support mechanical portability only.

## Strict follow-up and discriminating check

The same mapping then intersects the historical reference/error bounds and necessary backward cut bounds before initialization. For conservatism this prototype also froze the previous final physical envelope and imposed the new per-call request cap. Those two extra obligations are identified separately from the author's original limits; they are not new author decisions.

The initializer completes. Final selection refuses with the exact message:

`Original-reference/physical obligations have 12 empty intervals`

All 12 are editable cells. Each has a 0.048919677734375 m continuous contradiction between the new current-request lower bound and the extra previous-final-envelope upper bound. None is a rounding-only conflict. The initializer satisfies the necessary backward bounds supplied to it, which therefore are insufficient to guarantee later compatibility.

Read-only all-path checks separate actual requirements from those added conservative restrictions. They select no final terrain:

| Final feasibility box for this fixed strict initializer | Pointwise empty intervals | Cells reaching an outlet | Unreachable cells |
|---|---:|---:|---:|
| Current physical limits plus frozen historical reference/cap | 0 | 174,283 | 3,034 |
| Same plus new current-request cap | 0 | 174,283 | 3,034 |
| Required box plus previous final physical envelope | 0 | 99,373 | 77,944 |

Every result is independently verified across all eight neighbors by a complete Bellman check and retained receiver witnesses. Thus the conservative old envelope causes a much larger restriction, but removing it does not make this initializer drainable under the actual original reference and limits. This is conditional on this initializer and the unchanged edge-drop law. It does not prove that all drainage-aware guidance, all initializers or the author's geography are infeasible.

The next smallest discriminating test should trace the 3,034 unreachable cells to their limiting bounds and test a shared initialization/carving feasibility obligation under the original historical reference. Do not introduce a third tuned guidance variant, widen limits, rebase requests, change controls or launch real terrain in response to these results. A later candidate must preserve original maximum errors and the production fidelity gate, drain completely, and satisfy all four existing morphology ranges before adoption can be proposed.

## Verification and retained failures

- Independent readback checks all 22 component fields, all controls, spherical physical budgets, every witness edge, complete raw routes, full original-referee measurements, four saved sections, and all 21 transfer cases.
- Separate checks verify both headroom mappings and the strict initializer, exact original-reference errors, all 12 contradictions and their bound sources. Three complete all-path feasibility certificates distinguish required and extra constraints.
- The prior **443-test, zero-skip** full-suite result carries only after all **10,956 input identities and the complete file set** match. No fresh full suite is claimed, since production and test sources are unchanged.
- Seven owners are retained. The strict experiment intentionally fails before final selection. The exact-refusal replay exceeds its mistaken 10 MB per-job output reservation and closes `DISK_LIMIT`, exit 124, reason `Output/free-disk budget exceeded`; it wrote 10,897,602 bytes including work files. Its completed saved inputs are independently verified as orphan evidence, never relabelled a successful owner. No replay retry or output-limit change was used to promote it.
- The first identity checker mistakes an empty skip list for integer zero and fails its assertion. A new checker corrects that type check; the failed script and receipt remain. No test assertion or scientific threshold was relaxed.
- All numerical work runs under the existing owner. Four CPUs, one numerical thread, 4 GiB memory limit and 64 GiB free-disk floor remain. Per-job 600 seconds is a ceiling, not a required reservation or finite bank. The round retains its 80 MB output reservation.

## Evidence and claims

Evidence root: `ChatGPT/world_model/evidence/hg14/`.

- `probe_r1/out/REPORT.json`, `FIELDS.npz`, `PROJECTIONS.npz`, `TRANSFER.npz`: completed first experiment, explicitly failed fidelity/morphology adoption.
- `probe_r2/out/REFUSAL.json`: strict-method refusal, with no final output.
- `focused_r1/out/REFUSAL_INPUTS.npz`: exact failed-call inputs, retained from the failed replay owner and independently checked.
- `verify_r1/out/VERIFY.json`: complete fields, routes, measurements and transfer verification.
- `verify_r2/out/VERIFY.json`: original-reference errors, mappings, 12 exact bound contradictions.
- `checks_r2/out/IDENTITY.json` and `FEASIBILITY.npz`: exact test applicability and independently checked original-versus-extra constraint results.

Implemented: experimental generic guidance and reproducible diagnostics only. Tested: the analytical cases and retained arrays above. Scientifically validated: no new terrain or bank. Author-accepted: test scope only, no generated terrain or new acceptance ranges. No terrain attempt, layout, source acquisition/admission or full-size release. Full LP remains held.

## Closed resources

Seven owned jobs, including three retained failed owners, charged 73.461690900 test seconds under the standing 600-second-per-test ceiling; known advisory preparation charged 0.0000000 ordinary seconds. The reasoning reviewer used no tools; zero tool usage is recorded in ADVISORY_RECEIPT.json; no numerical work ran outside owners. Charged 44,584,475 retained bytes; 440,605,403 bytes remain. The finite non-test balance is 0.83 seconds and does not block authorized short tests. No new attempt, layout, storage credit, deletion or move. Attempts 20/20 and layouts 197/allowance 157 remain exhausted.
