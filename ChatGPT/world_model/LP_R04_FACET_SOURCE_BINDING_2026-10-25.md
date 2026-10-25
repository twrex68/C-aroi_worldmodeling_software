# LP-R04 Himalayan facet binding — source audit, 25 October 2026 MDT

**State:** read-only source binding, with the author's front/hinterland interpretation resolved after the initial audit. No new terrain run, producer, GIS product, or four-facet acceptance follows from this record. The author accepted the Himalayan Earth reference and said the P5 plates and terrain look good so far; that reply is recorded with plate hashes in `AUTHOR_DECISION_QUEUE.md` and `LP_P5_TOPOLOGY_AND_PLATE_RESULT_2026-10-25.md`.

## Verified source geometry and inherited result

- R89-1 fixes LP-R04's collision front facing **west**, toward downgoing Lishan. R101-1 describes LP-8 as the **“western back edge”** of LP-R04/R05 that fades into a western high plain; R103-2 binds its 270° tilt and 0.3 drop. The author resolved this review-site ambiguity verbatim: **“West front, east hinterland (Recommended)”**. LP-8 remains a separate western raised transition; the eastern side is the R04 hinterland review target. No source geography is rewritten by this interpretation.
- The accepted target manifest binds LP-R04 to the Himalayan family and LP-P5 as its authored pass. The source range array `ranges_20260918_v3/lp_ranges.npz` contains 340,671 R04 polygon cells, native y2830–3843 and x3833–4754. At the source centroid's row y3361 the polygon reaches x4229–4649. These are polygon extents, not measured final front/hinterland limits.
- The completed exact-Carry P5 model uses crop y3192–3511, x4304–4559. It encloses the authored P5 hull and the R04 centroid, but it excludes much of the range polygon and both outer transitions. Its full-duration result and independent saved-surface route/relief review are in `LP_P5_FULL_DURATION_RESULT_2026-10-25.md` and `LP_P5_TOPOLOGY_AND_PLATE_RESULT_2026-10-25.md`. Its positive author review is preliminary.
- The older `drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy` shows high R04 terrain in 100×100 source blocks near y3200 x4500 and y3600 x4000. Those blocks are **site leads only**: the array predates exact-Carry final LP terrain and its near-6,960 m tops are not a qualified core exemplar.

## Work required before a wider facet run

1. Bind west-front, deep/core, and east-hinterland sites on the native range, regional controls and verified Carry source under the author's ruling above. The pass remains P5. Use separate windows if a combined footprint would dilute the review or inflate fixed field cost.
2. Check each candidate window's range/control coverage, physical support and clipping; verify its exact Carry tile identities, datum, source field and Stage C/Stage D opt-in contracts. Reuse the installed C34/D54 line and the accepted Himalayan Earth reference. The saved P5 window cannot certify full R04.
3. Write measured G1 cost, G2 anomaly disposition, G3 restart/readback, G4 waste and output count, G5 environment and G6 acceptance checks before each committed terrain run. Ask the operating-law §2.3 points-exhausted question for the specific bounded cycle. No wider run is authorized by P5's earlier confirmation.
4. Present legible, uncrowded author plates for front land, deep mountain, hinterland and P5 crossing, each with its own context, scale, graticule, like-for-like reference and one review question. Compare saved arrays, route topology and physical relief; distinguish screens from acceptance. Then continue the LP-wide target, hydrology, shoreline and GIS gates in the continent readiness handoff.

## Candidate exact-Carry sites after the author's orientation ruling

These are **source sites**, not accepted terrain. The source range mask and partition were read at native resolution. The selected source tiles were checked against their retained SHA-256 payload entries and independent group verifier records; each crop has exactly one verified tile owner per cell. The numbers below measure local coverage only, not a full-R04 facet.

| Facet | Native crop `(y,x,h,w)` | R04 polygon cells | Exact Carry tiles | Why this site; limit |
|---|---:|---:|---|---|
| West-facing front | `(3328,4000,128,352)` | 22,712 | `108:13_31`, `109:13_32`, `109:13_33` | Includes the western range edge and 19,922 class-12 transition cells; no partial class-9 pass. R04 continues through the crop's eastern and southern edges. |
| Deep/core | `(3520,3968,192,256)` | 47,938 | `108:13_31`, `109:13_32`, `116:14_31`, `117:14_32` | A separate high R04 block in the inherited LP candidate; the range continues through all crop edges, so a core plate needs an interior display inset and a clipping statement. |
| Eastern hinterland | `(3296,4544,128,320)` | 13,067 | `101:12_35/36/37`, `109:13_35/36/37` | Includes the eastern range exit and 26,263 class-12 transition cells; R04 does not reach the east or south crop edges. The core and northern continuation remain outside. |

The west-front candidate was moved west from `(3296,4096,128,320)` because that earlier locator included 262 class-9 cells from a partial pass corridor. The selected three-tile crop has **zero** class-9 cells, zero protected cells and zero outlet cells; 23,716 class-4/5/6/11 cells are eligible by class/protection, of which **23,667 have positive uplift** in the saved field. It includes 4,004 cells of LP-8 region membership as western context; LP-8 remains a separate regional control, not R04's eastern hinterland. Its complete source coverage and class counts were checked read-only before build. The [first bounded field preflight](LP_R04_WEST_FRONT_FIELD_PREFLIGHT_2026-10-25.md) limits the authorized launch to this one source field.

**Field follow-through:** the author confirmed points exhausted for that field-only cycle. Stage C v34 and its independent readback passed on the three-tile crop; see the [result](LP_R04_WEST_FRONT_FIELD_RESULT_2026-10-25.md). It is still a pre-fit source field. Deep/core and eastern hinterland crops remain source candidates only.

**§7 wall-clock spent:** source audit and post-ruling site binding on 25 October; exact start not captured.
**§7 compute and disk consumed:** subsecond local source-array and tile-payload reads; no terrain compute or new generated arrays.
**§7 files added:** this one Markdown source-binding record, with a later same-file update.
**§7 product value:** the R04/P5 coverage gap, author direction and three source-bound facet sites are explicit before any wider terrain spend.
