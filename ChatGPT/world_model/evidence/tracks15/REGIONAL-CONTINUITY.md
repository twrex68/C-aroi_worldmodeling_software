# LP-E031 • Regional continuity • 15 December 2026

## Consequence for construction

The current 64 km panel misses the principal through-flow in the C2 parent. Keep the existing river and its stages as one branch. Carry the other branch independently across the southern and eastern boundaries. The two meet a third, smaller tributary just outside the eastern edge. Preserve its 15 contributing cells as well. Routing the entire area into the visible reach would move that junction.

The two suspect southern exits in the previous check are symptoms of the open perimeter. They are not the main inlet. In particular, the first southern exit's nearest native path eventually uses the same downstream crossing as the main branch. Its exact confluence remains to be resolved at terrain scale.

## Reconstructed parent graph

| Quantity | Result |
|---|---:|
| Native cells whose centers lie in the panel | 841 |
| Links into the panel | 58 |
| Links out | 31 |
| External inflow in contributing-cell units | 7,366 |
| Total outflow in contributing-cell units | 8,207 |
| Main inlet count | 6,504 |
| Main outlet count | 6,878 |
| Retained branch outlet count | 523 |

The incoming sum plus 841 equals the outgoing sum. These are cell counts, not discharge. Six outbound links later re-enter the panel. Counting each crossing as a separate catchment would double count some drainage. None of the 89 crossing donors receives contributions flagged by the outer regional crop check. All 89 downstream traces reach the same native ocean cell, row 5758, column 5112.

The main branch enters at panel row 1280, column 362.26 and leaves at row 173.08, column 1280. The retained branch leaves at row 118.60, column 1280. Their meeting point is native row 5833, column 5331. Native samples are about 2.2 km apart. The projected crossings guide a search and do not fix 50 m centerlines. The 25 in-panel native centers on the principal branch fall from 24.51 to 13.76 m. None samples the wet mask. The closest sampled center lies about 7.53 km from it. All native links of the archived river guide agree with C2.

## What the stored 50 m heights allow

Use the original 37 × 37 parent patch, projection, spacing and cubic interpolation from wide49 to evaluate the next row of samples outside the saved panel. Keep every interior height and verify every previously free dry receiver. Continue the boundary by steepest descent until water, a dry stop or the first outside sample. An exterior step is necessary but cannot prove full downstream continuity.

Within half a parent step of each incoming crossing, test every rim sample with a higher exterior neighbour and a steepest step inward. Count a possible local connection only if it exits by the projected outgoing crossing within the same search radius plus one fine step. Repeat at a full parent step. The incoming condition is permissive. An uphill neighbour alone does not guarantee it drains here. The checks do not verify distinct paths for overlapping search areas. Meeting the frozen wet mask terminates a trace, since the downstream water continuation is absent.

| Entrance radius | Inlets with an inward option | Inlets with a possible through path | Main branch |
|---|---:|---:|---|
| 1.11 km | 43 of 58 | 5 of 58 | All 12 inward starts stop dry |
| 2.22 km | 54 of 58 | 5 of 58 | All 25 inward starts stop dry |

Of the 15 perimeter exits serving the central view, 13 continue outside on the cubic test. The two southern exits lead to dry stops near the perimeter and account for 68,468 central starts, including 59,038 in the southeast. Their best exterior neighbours are roughly 2.4 and 2.7 cm higher. The eastern exit used by 79,542 southeast cells has only 1.2 cm of fall. Changing the outside sampler alone to linear reverses that eastern sign, so its apparent continuity is sensitive to the seam. These are tests against the parent interpolant, not surveyed heights or a proof of a physical depression.

## Next construction sequence

1. Carry one regional graph across the window. Keep contributing areas across re-entry links and preserve the downstream junction. Reconcile the coarse guide with authored river controls before assigning new bed heights.
2. Construct both valley corridors and their shared divides with downstream control beyond the confluence. Retain the existing river stages and protected geography. Avoid making the entire frame a drainage terminal.
3. Check joined downhill flow, crossings and terminal identities before hillslope detail. Keep the selected complete tributary as a control and the separate comparison basin out of fitting. Inspect the connected 40 km view under normal light after the drainage tests.

This read-only check uses the existing C2 parent, plain48, wide49, e024rake47, C-053 and the earlier three-exit review. It does not change terrain, accept a candidate, resolve the 45 unlocated obligations or define the 15 unresolved corridors. The regional graph is diagnostic. No new rock, river classification or story placement is inferred.

[Crossings](through_r1/out/crossings.json) · [Conservation](through_r1/out/balance.json) · [Edge sensitivity](through_r1/out/edge.json) · [Through-flow tests](transfer_r1/out/transfer.json) · [Two branches](transfer_r1/out/routes.json) · [Earlier catchment check](REGIONAL-DRAINAGE.md)

## Saved network

[Regional graph](network_r2/out/regional.npz) · [Index](network_r2/out/index.json) · [Confluence](network_r2/out/join.json)

The extraction contains 8502 native cells, including 8048 unique cells in or draining into the panel. The common downstream path contains 319 samples including the junction and ocean endpoint. The junction receives 7417 cells from the extracted graph including itself. Its regional total is 7417. Counts are inclusive. Downstream tributaries that never enter this panel are outside the extraction.

Each row of native_yx is a zero-based LP row and column. receiver_index points to a row in the same archive. Only the ocean terminal points to itself. ground_m is the C2 source height. regional_count includes upstream contributions in the larger C2 crop. inside denotes the panel, upstream includes the panel and all upstream contributors, and main_inlet_upstream isolates the principal inlet catchment. Branch codes 1, 2 and 3 identify the main in-panel path, the branch carrying the retained river and their common downstream path. Other cells use 0. Each crossing_links entry corresponds in order to crossings.json, with zero-based successor crossing indices. Boxes use exclusive upper bounds.

The first extraction failed a confluence accounting assertion that omitted the junction cell and a third incoming tributary. The verified balance is 6,878 + 523 + 15 + 1 = 7,417. The corrected run checks all immediate donors plus the cell itself, compares the extracted upstream counts with the regional graph, and reads every saved coordinate, elevation, receiver and crossing back against the source.

