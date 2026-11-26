# Minith shelf to basin handoff and LP's two fjord mouths

**25 November S0 annotation.** R117-3 requires fresh shelf geometry from authored sills, stages and marine provinces. The model wet-depth floor, v7 bed and incidental coarse destinations below are diagnostic references. [Updated marine route](../../LP_BUILD_PLAN_UPDATE_2026-11-24.md)

22 November 2026. Two bounded Minith fixtures now join a 250 m Libera shelf grid to a 1 km Kunis basin grid at the archived -500 m sill. The grids share exact bed and water values at their common nodes. Their exchange areas agree. Carry the archived bed and the existing passage-area rule forward. The alternative shoulder fit meets the authored width but raises the modeled bed locally by up to 428.62 m. Its bank shape still needs independent support.

## Marine handoff

The 100 km and 120 km squares use the archived thalweg tangent and the Cëaroi metric at the sill, following the bf14 local-frame method. Nearest archived wet-bed samples are retained only where every covering native sheet is ocean. Source pixels span about 7.9 to 8.0 km here. Sampling at 250 m and 1 km tests grid integration. It adds no new fine-scale depth evidence. Each local route starts at the first corresponding offshore path vertex in its half-window. The independent reader checked all intervening archive and native-cell crossings, including the short link from each source vertex to its grid node. [Prior full offshore approaches](../mp22/check_r5/out/PASSAGE.json) · [Construction](build_r1/out/JOINS.json) · [Saved-grid verification](check_r1/out/VERIFY.json)

| Measured on the saved shoulder fixture | 100 km | 120 km |
|---|---:|---:|
| Common 1 km bed nodes | 101 | 121 |
| Maximum shared height mismatch | 0 m | 0 m |
| Minimum depth on the local Libera path | 434.43 m | 434.08 m |
| Minimum depth on the local Kunis path | 37.80 m | 37.80 m |
| Sill bed elevation | -500 m | -500 m |
| Reachable common nodes, open / 19 m shoal | 60 / 0 | 60 / 0 |

The outlet check reopened the native height source. Sana Ger's three steps and Corprey's six steps each end at exactly 0 m. Both original Corprey 50 m tiles retained their fixed stages and 199 unsupported wet bins. The present windows reach the Minith approaches. The depth profile between each island's nearshore fixture and its offshore approach remains open. [Outlet and route readback](check_r1/out/VERIFY.json)

## What the width test costs

The archive-only reconstruction gives 65.25 km of contiguous passable midpoint samples and a geometric area of 28,180,737 m². The registered solver rule gives 30,000,000 m². Both resolutions use the same fine-face areas. Four fine faces sum to one coarse face. Nonuniform signed flow balanced across the interface on both saved fitted windows. [Archive-only handoff](build_r1/out/JOINS.json) · [Exchange check](check_r1/out/VERIFY.json)

The single opt-in shoulder fit uses a 6 m outer shoulder, one source pixel of transverse transition and a taper to zero at 50 km on either side of the sill. Its null setting reproduced every original saved field byte for byte. The two exact 20 m samples are 60.00 km apart. Counting the full 250 m bins with midpoints at or deeper than 20 m gives 60.25 km. Geometric area is 26,003,145 m² and the solver still exchanges 30,000,000 m². The largest shelf edit raises the bed 387.69 m. The basin maximum raises it from -435.04 to -6.42 m. Retain both settings. The fit is a sensitivity result, pending support for the shoulder profile. [Setting and null test](build_r2/out/SETTING.json) · [Face and edit measurements](check_r5/out/CUTOFF.json)

## Two actual LP fjords

The D01/D15 contact previously tested has two ocean exits but zero fjord crossings. Searching the retained LP partition found a D15 section at native row 346, column 6445, with 13 consecutive fjord cells between two D15 plain banks. The bank-center span is 31.45 km and their C2 heights are 156.80 and 1.00 m. Both 48-square and 96-square crops reproduce the section. This measures the coarse mapped banks. The native water stage supplies no underwater section. [Section and both crops](build_r4/out/FJORD.json)

The first search failed because it required an existing route from the fjord to class-zero water inside D15. Extending the search over the full LP partition still gave zero connected fjord cells out of D15's 57,413. R116-4 identifies the underlying R12 land barriers and directs a natural mouth at each of the two R13 bodies. The existing mouth producer supplies the proposed 4 km footprint. Replaying its original search and mouth-local metric on both crop sizes gives the following results. [Retained failed search](build_r3/out/FAILURE.txt) · [Partition diagnosis](check_r2/out/PARTITION.json) · [Author's ruling](../../../../AUTHOR_RULINGS_2026-10-01_R116.md) · [Verified masks](check_r4/out/MOUTHS.json)

| Fjord body | Fjord to main ocean endpoints, native row/column | Endpoint distance | Highest existing land on centerline | Candidate cells on both crops |
|---|---|---:|---:|---:|
| 44,690 cells, contains the D15 section | (332, 6364) to (331, 6356) | 4.49 km | 81.1 m | 16 |
| 22,692 cells | (1010, 6676) to (1009, 6679) | 3.28 km | 817.3 m | 6 |

Both four-connected candidate masks open into the verified main ocean and clear the locked classes and the three-cell lake/channel guard. The producer ranks on approximate orthogonal cell steps at the body bounding-box center. Its search distances are 5.45 and 3.33 km. The table uses Cëaroi great-circle distances between the selected endpoints. The 4 km width remains a prototype choice. The centerline crest at the second mouth makes landward grading a material qualification issue.

## Next production input

Use the first mouth for the next bounded land, shoreline and submerged-sill section. Its C2 centerline has the lower barrier and its upstream district has a verified two-bank fixture. Reuse the existing R116 mouth grader, check bank profiles against the retained fjord reference and measure the bed-to-shelf join. Carry the second mouth as the high-barrier case. Both need a physical sill profile before a real joined terrain run. The sea masks alone do not supply those depths.

Nine serial owned jobs used 23.9792125 seconds, including the retained failed search. All edits in this round are bounded fixture and evidence code. The preceding 499-test working-tree pass belongs to the preceding revision. Attempt 27, the full LP plate and final sea polygons remain held. [Accounting](checkpoint/CHECKPOINT.json)
