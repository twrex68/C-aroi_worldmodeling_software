# LP-R04 Himalayan facet binding — source audit, 25 October 2026 MDT

**State:** read-only source binding. No new terrain run, producer, GIS product, or four-facet acceptance follows from this record. The author accepted the Himalayan Earth reference and said the P5 plates and terrain look good so far; that reply is recorded with plate hashes in `AUTHOR_DECISION_QUEUE.md` and `LP_P5_TOPOLOGY_AND_PLATE_RESULT_2026-10-25.md`.

## Verified source geometry and inherited result

- R89-1 fixes LP-R04's collision front facing **west**, toward downgoing Lishan. R101-1 describes LP-8 as the **“western back edge”** of LP-R04/R05 that fades into a western high plain; R103-2 binds its 270° tilt and 0.3 drop. The two terms leave the R04 hinterland side ambiguous. An author question is pending; no side is selected here.
- The accepted target manifest binds LP-R04 to the Himalayan family and LP-P5 as its authored pass. The source range array `ranges_20260918_v3/lp_ranges.npz` contains 340,671 R04 polygon cells, native y2830–3843 and x3833–4754. At the source centroid's row y3361 the polygon reaches x4229–4649. These are polygon extents, not measured final front/hinterland limits.
- The completed exact-Carry P5 model uses crop y3192–3511, x4304–4559. It encloses the authored P5 hull and the R04 centroid, but it excludes much of the range polygon and both outer transitions. Its full-duration result and independent saved-surface route/relief review are in `LP_P5_FULL_DURATION_RESULT_2026-10-25.md` and `LP_P5_TOPOLOGY_AND_PLATE_RESULT_2026-10-25.md`. Its positive author review is preliminary.
- The older `drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy` shows high R04 terrain in 100×100 source blocks near y3200 x4500 and y3600 x4000. Those blocks are **site leads only**: the array predates exact-Carry final LP terrain and its near-6,960 m tops are not a qualified core exemplar.

## Work required before a wider facet run

1. Resolve the west-front versus LP-8 “back edge” interpretation with the author, then bind front, deep/core, and hinterland sites on the native range, regional controls and verified Carry source. The pass remains P5. Use separate windows if a combined footprint would dilute the review or inflate fixed field cost.
2. Check each candidate window's range/control coverage, physical support and clipping; verify its exact Carry tile identities, datum, source field and Stage C/Stage D opt-in contracts. Reuse the installed C34/D54 line and the accepted Himalayan Earth reference. The saved P5 window cannot certify full R04.
3. Write measured G1 cost, G2 anomaly disposition, G3 restart/readback, G4 waste and output count, G5 environment and G6 acceptance checks before each committed terrain run. Ask the operating-law §2.3 points-exhausted question for the specific bounded cycle. No wider run is authorized by P5's earlier confirmation.
4. Present legible, uncrowded author plates for front land, deep mountain, hinterland and P5 crossing, each with its own context, scale, graticule, like-for-like reference and one review question. Compare saved arrays, route topology and physical relief; distinguish screens from acceptance. Then continue the LP-wide target, hydrology, shoreline and GIS gates in the continent readiness handoff.

**§7 wall-clock spent:** source audit on 25 October; about minutes of read-only file and source-array inspection, exact start not captured.
**§7 compute and disk consumed:** two subsecond local source-array reads; no terrain compute or new generated arrays.
**§7 files added:** this one Markdown source-binding record.
**§7 product value:** the R04/P5 coverage gap and author-direction ambiguity are explicit before any wider terrain spend.
