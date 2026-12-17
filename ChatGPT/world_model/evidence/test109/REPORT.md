# LP controlled erosion and northern lake reconciliation

Keep the shared regional elevations. Controlled erosion passed drainage checks with a constrained boundary. Broad erosion and visual acceptance remain open. See [lake evidence](SHORE.md) for the separate depth conflict.

## Paired experiment

Rebuilt open107 from join106 and shift105, using s173a5 and s461a20. For each receiving class select the largest upstream group sharing a first mapped contact, excluding the exterior edge and requiring southern coverage for the marine test. Compare untouched relief against ten steps of erosion on exactly that group. Catchments are independent within each run. The southern marine sample repeats exactly between runs. Ertu and R01 select different contacts across variants, so comparisons are paired within each row only.

Use geodesic downhill slopes and native area as a uniform runoff proxy. Accumulate upstream supply, apply implicit stream power from the project v4 solver with coefficient 7.5 and exponent 0.45, transport sediment with valley87, and redetermine flow each step. No bank lowering. Keep the first contact, catchment perimeter and mapped controls fixed. Prevent deposition on the initial and current receivers of locked donors so that the boundary route remains available. This limits the experiment to internal changes. Water and sediment balances passed. Material leaving a contact is counted as export. No downstream sediment simulation or elapsed geological age is implied.

| Variation | Receiver | Local changes | Small sections with both sides at least 1 m higher, before → after |
|---|---|---:|---:|
| s173a5 | Ertu | 47,683 | 2.64% → 14.35% |
| s173a5 | R01 | 979 | 0% → 1.59% |
| s173a5 | Southern sea | 27,633 | 0% → 0.22% |
| s461a20 | Ertu | 53,113 | 6.76% → 11.28% |
| s461a20 | R01 | 12,679 | 2.14% → 4.34% |
| s461a20 | Southern sea | 27,633 | 0% → 0.22% |

Independent whole-grid downhill readback found identical terminal cells everywhere. Across 9,230,007 scored starts per run there were zero dry stops, blocked destinations or frame escapes. P4, fixed strokes, seed heights, stages and both Ertu exits passed. P2 remains released. Outer context with unresolved supply remains outside the scored area.

## Interpretation

Sections use one grid neighbor on either side perpendicular to flow and 10–100 km² contributing area, recalculated after migration. The 1 m diagnostic is descriptive. Section populations change, particularly at the marine site where they more than double. Ertu's fraction with two positive sides actually fell in both runs. On the original fixed sections the median lower bank relative to the channel declined in every row. Normal-light side contrast rose slightly in Ertu and fell slightly in the first R01 group. There is no consistent evidence of stronger small valleys. Regional sampling cannot establish visual quality at fine scale.

Next compare the same upstream inputs on nested finer grids, measuring profile continuity along moving channels and the effect of sharing sediment across adjacent catchments. Check resolution and deposition before tuning incision. Keep the northern lake beds provisional.

## Reproduction and limits

See erosion_r3/out/checks.json, trials.csv, sections.csv and the six paired arrays. The first attempt failed the local route check in the second R01 group. Restricting deposition at boundary receivers resolved it under the same inputs. The first assertion combined loss of descent and perimeter escape, so the specific failed edge was not recorded. The second attempt completed lake bounds but reused a control variable name before erosion and stopped. Isolated the stages and corrected the fragment. All exact worker snapshots and failures retained. Receipts verified four jobs, 175.71 worker seconds and 42,848,292 output bytes. The gate warns about 54 unlocated obligations and unresolved corridor extents. No production attempt, layout, visual verdict, source map change or binding terrain.
