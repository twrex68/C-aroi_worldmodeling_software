# LP coverage/binding pass, 8 November 2026 (integration plan step 1)

The author approved starting this pass on 8 November, after the terrain progress audit's correction plan. It executes step 1 of [the integration plan](LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md): reconcile the 105 legacy district instances with authored overlays and current subclass banks, and identify unresolved subclasses and exact authored overlaps together, before any launch. It runs no terrain, qualifies no bank, extends no approved bank scope and authorizes nothing. Blocked rows are the product.

## What ran

The new checker `world_model/subclass_coverage.py` joins the validated manifest (`profiles/lp_production_manifest_v1.json`, unchanged), the hash-bound legacy district inventory (districts v9, identity verified against the manifest before reading) and the staged author-drawn LP composition control (`Review/overlays and ai output/S13_compositions/control_LPF-b1_full.json`, sha256 `6bcdb052…794c`, identity recorded in the matrix). Every instance receives exactly one explicit binding state; an out-of-scope bank citation or a disagreeing inventory is refused, never defaulted. Five regression tests cover the state assignment, the block-rectangle geometry, the feature-point walk and the whole-matrix build on a synthetic inventory, without local GIS assets.

Execution ran under the resource owner (`owned_process_v3`): four attempts, 12.02 seconds elapsed in total, 0.97 GiB peak memory, all records preserved (`evidence/subclass_coverage_20261108_owner*.{start,result}.json`). The third attempt was refused, with a captured log, by the checker's own shape contract on `r138_raise_mask_native.npy`; the first two failed with exit 1 before log capture was wired in, with memory profiles matching the same refusal. All three are retained as failures. The successful run r4 omitted that mask, see below. Output: `evidence/LP_R04_20261025/subclass_coverage_20261108/COVERAGE_MATRIX.json` (77,067 bytes, sha256 `453e82c85ad5102a4a14f098e674cc4485f54204b9543b624b4769f45fcbdce0`, hash-bound local evidence outside Git) plus 972 bytes of run logs. No terrain attempt, no comparison layout, no install, no frozen file touched.

## Coverage result

105 of 105 instances are mapped; none fell to an unknown fallback. One instance is partially bound; 104 are explicitly blocked.

| Class | Name | Instances | Area (km²) | Binding state | Authored-stroke overlaps |
|---|---|---:|---:|---|---:|
| D01 | alpine/branching massif | 11 | 6,336,812 | blocked: no qualified bank | 599 |
| D02 | collision front and hinterland | 4 | 10,103,210 | blocked: no qualified bank | 0 |
| D05 | rounded dissected uplands | 2 | 494,334 | blocked: no qualified bank | 0 |
| D06 | fault-block basin and range | 2 | 2,045,519 | blocked: no qualified bank | 0 |
| D07 | rift corridor | 1 | 2,244,639 | blocked: no qualified bank | 0 |
| D08 | plateau/escarpment country | 7 | 6,384,099 | blocked: no qualified bank | 171 |
| D09 | quiet veined plain | 44 | 55,212,818 | 1 bound (partial); 43 blocked on subclass determination and author bank scope | 18,440 |
| D11 | mountain-front piedmont | 3 | 499,281 | blocked: no qualified bank | 39 |
| D13 | lake-rich lowland | 4 | 6,357,258 | blocked: no qualified bank | 1,513 |
| D15 | fjord coast | 15 | 4,582,114 | blocked: no qualified bank | 21,552 |
| D16 | rocky coastal mosaic | 2 | 169,506 | blocked: no qualified bank | 1,019 |
| D17 | river-mouth/lake-margin lowland | 10 | 5,086,601 | blocked: no qualified bank | 1,598 |

The one bound instance is LP-E024 (D09), carrying the approved `rolling_dendritic_plains` bank: six qualified footprints (Nebraska, western Kansas, Georgia, Uruguay, Córdoba, Guadalete; 3,061 km² total), within the 6–12 contract, with subclass verification still pending because the production field has not run. The bank's recorded scope expressly denies blanket approval for all D09 or all LP terrain, and the repaired validator now enforces that scope mechanically.

## Concrete authored-feature overlaps

The staged LP composition control (LP-b1, "Lishan-Palantine north-coast fjordland", window y0 83, x0 72, 3,186 by 8,007 native pixels) was intersected feature-by-feature with every district's native block rectangle. Counts are per-district bounding-box intersections: a feature crossing several districts is counted in each, so column sums overlap; 471 features (offshore or without coordinates) intersect no district. Heaviest authored loads:

- LP-E041 (D15, the author's northern-coast fjordland): 16,443 authored strokes (890 trunk valleys, 15,553 tributary valleys).
- LP-E020 and LP-E025 (D09 plains whose rectangles reach the fjord window): 9,476 and 8,755 authored strokes. Any fitting in their northern margins touches author-drawn valleys and must surface overlap plates before changes, per the 2 November joining/fitting rule.
- LP-E045 (D15): 1,826; LP-E037 (D13 lake-rich lowland, the Carrand lakes region): 1,513; LP-E057 (D17): 931; LP-E050 (D16): 786.
- LP-E024, the one bound instance, lies south of the window: 0 composition strokes, no known authored overlap beyond its boundary contracts.

Also carried, not newly computed here: 60 instances hold resolved boundary-contract IDs (boundary_contracts_20260920_v4, 576/576); the R138 falls and the ≥500 m Carrand 4-lake raise remain registered authored obligations in the control's falls object and rulings R138/R139. The sidecar `r138_raise_mask_native.npy` is 2,274 by 2,797 cells, matching neither the native grid (7,572 by 8,192) nor the composition window; its frame is not documented in the reachable records, so this pass records it as unresolved rather than guessing an origin. Resolving that frame is a small prerequisite before any fitting near the Carrand lakes.

## Gap list (the product of this pass)

The stop rule applies: most subclasses need new acquisition, so this pass stops at the gap list instead of starting any binding runs.

1. **D09 subclass determination, 43 instances, 48.0 M km²:** the coarse census does not qualify them as the accepted rolling/dendritic subclass. Each needs a subclass determination; reuse of the existing bank for any of them is an author scope decision after that determination, never an automatic extension.
2. **Eleven classes with no qualified bank at all (61 instances, 44.3 M km²):** D01, D02, D05, D06, D07, D08, D11, D13, D15, D16, D17. Each affected subclass needs its own 6–12-example multi-source bank with scientific imagery, effective-resolution and water-exclusion records. Eleven new banks is the floor, reached only if every class collapses to one subclass; the 31 October contract expects meaningful subclasses per class, so the real count is higher and is itself an output of the determination work.
3. **Existing material qualifies nothing:** the ten Copernicus tiles and the two USGS 3DEP Kansas bare-earth exports are single-source discovery/lineage assets, not banks.
4. **Priority signal from authored load:** D15 fjord coast carries by far the heaviest authored obligation (21,552 stroke overlaps across 15 instances) and already has the accepted Norway calibration history; D13/D17 around the Carrand lakes come next; D02 collision front (10.1 M km², zero strokes, LP-E008's authored subduction datum) is the largest bank-absent area.

## Author decisions surfaced (no answer presumed)

1. Scope policy for the `rolling_dendritic_plains` bank: which, if any, of the 43 undetermined D09 instances may cite it once their subclass is determined to match.
2. Acquisition scope and order for the uncovered classes, with the fjord/lake/collision priorities above as a starting proposal.
3. The proposed 8 h / 8-attempt / 12-layout allowance remains pending and is unchanged by this pass; acquisition work beyond analysis would draw on it.

## Accounting

Owned execution charged: 12.02 seconds (all four owner attempts), against the retained remaining balance of 20,126.14 seconds, leaving 20,114.12 seconds by this record; the canonical close checkpoint updates at its next entry. New payload: about 82 KB. Attempts and layouts unchanged at 6/7 and 89/90. The manifest, frozen records and terrain arrays are untouched.
