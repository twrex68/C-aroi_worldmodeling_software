# Initialization, carving and straight-path diagnosis, 14 November 2026

This evidence-only pass serves S1, the generalized district generator. The author requested diagnosis under the original controls, limits and morphology ranges, using standing 600-second short-test authority. No production/test source, request, seed, parameter, control, error cap or reference range changed. No real terrain attempt, styled layout or acquisition occurred.

## Finding and next direction

The current initialization requests deep valleys that cannot drain to the fixed outlets in this shallow-baseline fixture. The necessary drainage floor removes those valleys. The selected forest and its least-squares projection add further changes, especially to roughness. Carving restores much of the lost slope and relief temporarily, but asks for incision below the same necessary drainage floor. The final projection raises those inadmissible cuts and largely restores the initial long straight routes.

This is a generator-request compatibility problem as well as a routing problem. It is not evidence that the original morphology ranges are impossible, that authored controls should move, or that the numeric collar is authored geography. The next discriminating test should construct guidance using available drainage headroom while preserving the original request as the error reference. All controls, physical bounds, error caps and morphology ranges remain obligations. A better route alone cannot preserve heights below every admissible drainage path.

## Exact replay and stage localization

The v147 producer was replayed with observation wrappers only. All 22 saved fields and the complete generation report match cg14 exactly. All 177,317 cells and 34,273 fixed controls are unchanged. The original referee measured every stage on the same eligible support, including 110,856 complete slope stencils and 3,746 complete relief centres. Independent spherical slopes, raw receivers and straight-run lengths verify.

| Stage | Median slope, degrees | 1 km relief, m | Hurst | Raw straight-run p99, km |
|---|---:|---:|---:|---:|
| Original request | 2.178857 | 29.907288 | 0.611090 | 0.351 |
| Physical clipping | 2.035514 | 27.566860 | 0.602663 | 1.825 |
| Original error-box clipping | 2.035514 | 27.566860 | 0.602663 | 1.825 |
| Selected initialization intervals | 0.357001 | 14.760701 | 0.473830 | 7.300 |
| Realized initialization | 0.241856 | 14.793610 | 0.364316 | 7.300 |
| First carving pass and its limits | 1.584655 | 24.210571 | 0.375874 | 3.159 |
| Second carving pass and its limits | 1.861890 | 27.322983 | 0.360091 | 1.894 |
| Selected final intervals | 0.189330 | 14.705902 | 0.350373 | 7.230 |
| Final projection | 0.190237 | 14.705902 | 0.350259 | 7.230 |

The original ranges remain: slope p50 1.085242 to 3.507171 degrees, slope p90 3.065854 to 9.332333 degrees, relief 18.784897 to 54 m, and Hurst 0.421064 to 0.729895. Three final measures still fail. Intermediate clipped or carved fields are diagnostics, not admissible terrain. Quantile differences do not partition causation additively; the report separately verifies the exact paired gradient-energy identity for adjacent stages.

Physical clipping changes 10,496 initialization cells. The original error box adds no pointwise clipping. Selected-forest interval closure then changes 75,315 cells, and edge-constrained selection changes another 52,763 relative to that interval-clipped field. These are sequential whole-domain counts, not disjoint shares of morphology loss.

## Necessary all-path bounds, not just the chosen tree

Four complete certificates cover initialization and final carving in both the physical box and the original error box. Each has a complete strictly descending witness and an independent Bellman check over every directed D8 neighbor extension. The certified field equals the minimum admissible inward-rounded extension at every non-port. Following any other feasible path from a fixed port proves that its heights cannot fall below this field. The existing drop law, ceilings and fixed controls are unchanged.

- Initialization: 56,378 core requests lie below the necessary all-path floor; 54,628 are even below the lowest eligible outlet. The selected lower bounds reject 201 additional core requests. Their excess over the all-path floor is 0.001007 m at the median, 0.866302 m at p99 and 1.206726 m maximum. The 201 count does not capture all extra displacement at cells already rejected by both floors.
- Final carving: 59,311 core cut requests lie below the necessary all-path floor; 55,658 are below the lowest outlet. Selected lower bounds reject 296 additional core requests. In the physical-box comparison their excess is 0.000031 m median, 3.366362 m p99 and 6.526947 m maximum. Original-error-box results are retained separately.
- Pointwise clipping to only the physical all-path floor already gives initialization median slope 0.350597 degrees and relief 14.714957 m; for the cut request, 0.176780 degrees and 14.705917 m. These diagnostic fields may violate edges and do not bound what a different feasible request could achieve.

Independent selected-bound propagation attributes all 56,579 lower-clipped initialization core cells to the fixed context boundary, with none sourced from the authored pilot anchor. The final selected lower bounds trace 59,311 of 59,607 affected core cells to that context boundary. The floor is near the shallow baseline; the present centered-noise request puts extensive valleys below it. This explains why simply proposing different drainage directions has limited ability to retain those valleys.

## Why the straight paths return

Use the previous frozen v146 final p99, 6,878.864 m, as a common diagnostic threshold, not a new acceptance rule. The final field has 1,473 starts with a straight suffix at least that long. Taking the union of their complete straight runs yields 8,562 directed edges:

- 8,558 already occur in the initialized field.
- 7,509 are interrupted during carving and restored by the final projection.
- Only 23 have exactly equal cuts at both ends; all 23 have zero cuts. Uniform subtraction is not the principal explanation for this long-run set.
- There are zero exact competing-receiver ties. The median winning gradient margin is small, about 0.00000291918 m/m, so the paths remain shallow and directionally constrained rather than being explained by exact tie-breaking.

Near-binding initialization edges number 86,237 of 111,781 interior witness edges. Of these, 84,646 use half the positive baseline fall. The largest connected near-binding set contains 23,675 cells across about 19.85 km north-south and 8.47 km east-west; after subtracting accumulated witness drops, its continuous-height span is about 0.000671 m. These are observed tight-edge sets, not a claim that the solver pooled exactly those nodes. Raw steepest paths can cross multiple witness branches. Restored edge identities may also reconnect formerly separate segments; an inherited edge is not the same as an inherited complete run.

## Carving details and limits

All 5,729 first-pass and 24,694 second-pass channels receive full nominal depth because `clip((area/threshold)**0.35,0,1)` equals one wherever the channel predicate `area>=threshold` is true. Untapered nominal depths are 12.052531 m and 4.519699 m. Width still varies with area. The nominal-depth saturation is verified, but its repair alone is not established as the main remedy.

The receiver limiter compares against the receiver's candidate height minus 0.1 m. It raises 8,915 and 13,754 candidate heights, reducing incision; it does not enforce a positive downhill drop. Uphill edges on the routing used by each carving pass rise from 9,735 to 10,740 and from 18,216 to 19,893 after this simultaneous limiter. This does not by itself count raw sinks or certify a hydrology defect beyond the demonstrated edge behavior. A subsequent complete projection is still required.

The cumulative incision caps change only 73 and 112 cells and leave the listed scalar summaries unchanged. The second pass's routing-only fill raises 49,295 cells, by up to 12.004375 m, to compute accumulation; those filled heights are not written as the carved surface. Keep that accumulation routing separate from raw descent and from the final witnessed drainage.

## Verification and software scope

Five intended-short jobs perform the exact replay, independent saved-field reconstruction, all-path feasibility certificates and full input-identity carry-forward. One verifier failure is retained: it compared float32 metre representations at an inappropriately exact tolerance, differing by at most 3.32134459e-11 degrees in the first slope check. The corrected verifier reproduces stored metre arithmetic for paired energy and independently compares physical slopes within the existing two-float32-ULP representation bound. No height, control or physical tolerance changed.

The existing 443-test, zero-skip cg14 pass is carried only after all 10,956 source identities and the complete file set match. No fresh full suite or production fix is claimed. Four serialized floor certificates and their measurements were read back. Saved operations, all raw routes, complete long-run unions, selected-bound source labels and same-referee descriptors verify. Nearest-channel distances are independently checked by haversine at every cell; nearest-source optimality relies on the established tested kernel rather than a new exhaustive search.

The 92 diagnostic arrays total 82,275,088 uncompressed bytes. The observation replay peaks at 526,438,400 job bytes, below the 4 GiB limit. The next test targets a reusable drainage-aware guidance construction in the existing generator. It must preserve the original request-error reference and caps, all controls and physical limits, and improve all original morphology ranges plus branching/run-length evidence before another real attempt. No production or full LP release is implied.

## Closed resources

Five owned jobs, including the retained first verification failure, charged 69.072617000 test seconds under the standing 600-second-per-test ceiling; known advisory preparation charged 0.0000000 ordinary seconds. The reasoning reviewer used no tools; its zero tool usage is recorded in ADVISORY_RECEIPT.json; no numerical work ran outside owners. Charged 39,542,708 retained bytes; 485,189,878 bytes remain. The finite non-test balance is 0.83 seconds and does not block authorized short tests. No new attempt, layout, storage credit, deletion or move. Attempts 20/20 and layouts 197/allowance 157 remain exhausted.
