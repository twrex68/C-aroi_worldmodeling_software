# LP plain transitions and the Wuran–Osul–Carrand–Saral passage

The LP district entry point now binds all 4,004 previously unassigned dry cells in the five purple blocks. It uses the detailed fjord and rift outlines across the sheet. The revised table covers 3,907 blocks in and around 105 districts. The changes govern terrain construction. The saved products in this round are bindings and channel checks. [Author's ruling](RULING.md) · [Current block table](current_r1/out/BLOCK_BINDINGS.json) · [LP production obligations](CARRY_OVER_LP.json)

## The five plain transitions

| District | Block row, column | Cells | Adjoining terrain |
|---|---|---:|---|
| LP-E025 | 19, 64 | 698 | Rolling plain |
| LP-E025 | 20, 62 | 196 | 176 rolling and 20 enclosed plain |
| LP-E025 | 20, 63 | 79 | Rolling plain |
| LP-E024 | 36, 48 | 2,989 | 2,685 between rolling and lowland plain, 123 rolling, 181 enclosed plain |
| LP-E019 | 44, 22 | 42 | Rolling plain |

The transition in LP-E024 follows the native patch between its rolling and lowland neighbours. Each cell takes its weights from the shared edges, with the physical grid spacing accounted for. The two enclosed pockets have no plain edge connected to a measured subtype. They inherit their enclosing plain class. Water, ranges, islands and separately ruled terrain keep their own assignments. Subtype weights carry the neighbouring proposals. Heights and drainage still come from their respective production controls. [Per-cell weights and source faces](blends_r1/out/BLENDS.json)

## Detailed outlines

Along the fjord boundary, the detailed R122 outline adds 63,364 dry cells to the regional hatch and removes 1,021,083. Along the rift, the traced R78-2 floor adds 117,646 dry cells and removes 1,257. There are 261,696 dry cells where fjord surface overlies uplifted sea bed near Wuran and Osul. Open water receives neither land form. The block table retains the drawing and the boundary differences alongside the final assignment. [Whole-sheet comparison](current_r1/out/TERRAIN_SUMMARY.json)

Independent readback through 21 ordinary district requests checked the 4,004 cells against the original reviewed footprints, including overlap between crops and a shared block boundary. It reproduced the saved weights, held the four lake levels and beds, and verified added and removed land on both outlines. All 13 real-raster registry checks passed. [District readback](entry_r1/out/ENTRY_CHECK.json) · [Real-raster checks](raster_r1/out/NATIVE_TESTS.json)

## Other plain ground still needing a subtype

Of the 32 blocks historically flagged for being steeper than the rolling-plain reference, 24 have all their eligible plain ground covered by a more specific terrain ruling or island footprint. Eight contain 21,591 plain cells outside those areas. The five purple blocks were a separate group. Historical gradients on these eight came from the old surface and supply no production height. The open choice is whether their remaining ground should grade into the adjoining plains or have a distinct steeper form. [Native counts and overlapping controls for all 32 blocks](steep_r1/out/STEEP_REVIEW.json) · [Original review map and geographic scale](../bp27/REPORT.md)

| District | Native block row, column | Plain cells awaiting subtype |
|---|---|---:|
| LP-E020 | 16, 25 | 4,944 |
| LP-E025 | 19, 58 | 1,819 |
| LP-E025 | 19, 59 | 2,801 |
| LP-E025 | 19, 63 | 1,235 |
| LP-E025 | 22, 53 | 1,812 |
| LP-E024 | 35, 55 | 3,081 |
| LP-E023 | 35, 65 | 4,744 |
| LP-E019 | 43, 32 | 1,155 |

## Reference boat for review

I propose the **Linssen Grand Sturdy 35.0 AC**, an inland motor cruiser. Linssen gives a length of 10.70 m, beam of 3.40 m and nominal draft of 1.00 m for hull 3910. A charter operator lists the same model, *Idefix*, and gives a cruising range of 10–12 km/h for its fleet. [Linssen dimensions](https://www.linssenyachts.com/en/latest-news/new-for-sale-grand-sturdy-35-0-ac-3910.html) · [Charter fleet and cruising speed](https://yachtcharterbly.nl/en/licence-free/)

| Proposed operating case | Value |
|---|---:|
| Loaded design draft | 1.20 m |
| Under-keel clearance | 0.30 m |
| Minimum water depth | 1.50 m |
| One-vessel clear width at that depth | 10.20 m, three beams |
| Cruise speed through water | 10 km/h |
| Minimum upstream speed over ground | 4 km/h |
| Maximum opposing current at that cruise speed | 6 km/h, about 1.67 m/s |

The extra 0.20 m of draft, under-keel clearance, lane width and speed margin are proposed design choices. Apply them to one vessel travelling in either direction at the operating water level. [Machine-readable proposal](REFERENCE_BOAT.json)

## What the inland designs support

| Route section | Result at the proposed clearances |
|---|---|
| Wuran, Osul and Carrand and their confluences | All 840 inland guide station readings clear 1.50 m. The shallowest is 9.54 m at Wuran. Each diagonal step has a wet route through shared cell edges. |
| Lake entrances | All 162 northern lake/channel edges tested connect to their respective lake interiors at the depth threshold. Both ends of the Carrand–Saral channel join their lake interiors at native resolution. |
| Carrand–Saral channel | All 2,600 design sections across 1,717.72 km clear both thresholds. Minimum depth across the 10.20 m lane is 10.38 m. Minimum clear width at 1.50 m depth is 1,422 m. |

The screening uses the approved **relative** bed depths with the current shoreline controls of Osul at about 2,800 ft, Wuran at about 2,870 ft, Carrand at 3,000 ft and Saral at 4,200 ft. The northern depths are sampled on a kilometre-scale grid. Southern sections are spaced up to 898 m apart. A round-trip passage test still needs the northern fairway width, continuous shoal and lake-entrance geometry, and current at operating flow along both legs. The governing falls into the sea are outside the inland itinerary and remain the sole required transfer to airship. [Station, lake entrance and width results](nav_r1/out/NAVIGATION.json) · [Water-surface grade and confluence fit](../hv27/grades_r1/out/GRADES.json)
