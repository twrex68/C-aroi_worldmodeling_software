# The four-lake system: recorded definitions, 23 November 2026

Collected at the author's request from the rulings and the October Carrand records. Nothing here is new. Each line names its source. Paths are from the project root.

## Which four lakes

Carrand Sea, Wuran Lake, Osul Lake (the three named lobes of the largest LP water body) and Lake Saral to the west. Sources: R15-2, R16-3, R138-1 item 4 and its delivery note. They are "four separately identified and modelled water bodies" that "can have different levels, beds, storage and transfers" (`ChatGPT/world_model/CARRAND_STATUS_AND_NEXT_WORK_2026-10-18.md`, "Author-approved design carried forward").

## Surface and shore heights above sea level

| Lake | Design surface | Displayed as | Surrounding plain mean (surface + 35 m) | Approved bed, mean / maximum depth |
|---|---:|---:|---:|---|
| Carrand Sea | 644.60 m | 645 m | 679.60 m | 700 / 1,500 m |
| Wuran Lake | 605.94 m | 605 m | 640.94 m | 500 / 1,100 m |
| Osul Lake | 550.00 m | 550 m | 585.00 m | 500 / 1,300 m |
| Lake Saral | 1,044.19 m | 1,045 m | 1,079.19 m | 300 / 800 m |

- **Surfaces.** Author selection of 10 October: "lets take the middle family on elevation", then "now proceed" (`ChatGPT/world_model/profiles/carrand_middle_elevation_approval_v1.json`). Datum: planet mean sea level. The record marks them as design targets: `terrain_built: false`, `hydraulically_validated: false`.
- **Floor.** R138-1 item 3: the plains of all four lakes are at least 500 m above sea level. R139 accepted the schematic, the raise extent and the measured deltas (Carrand +415.5 m, Saral +212.6 m from the old 84.5 m and 287.4 m). All four selected surfaces are above the floor.
- **Shore rule.** R12-2: a lake sits at the mean of a ring of surrounding plain minus 35 m. The October work fits each lake's plain to its own surface plus 35 m.
- **Shore grades.** Author, 10 October: land rises inland from the shoreline; the average grade differs between lakes ("some gentler some steeper"); and "not ALL areas of the shore of a lake will have the same grade it will vary with terrain" (`profiles/carrand_shore_grade_direction_v1.json`). The direction is approved. Per-lake numbers were not author-selected. Osul keeps the reviewed steeper approach.
- **Surfaces are level.** R11-2. Beds are a separate field (R11-1); the four bed designs were approved in October (`profiles/carrand_named_lake_beds_approval_v1.json`).

## The interconnection system

1. **Saral to Carrand.** A connector of roughly 1,700 km, the approved "more irregular v3 layout, with natural curves and branches". Water width 1.6 to 6 km. Broad reaches average about 10 to 15 m deep, deepest points 35 to 40 m, narrower passages deeper. Varied canyon character, at least four one-sided plain-bank openings and one lengthened steep double-canyon section. Source: the 18 October status record. The mapped channel it follows is the class 3 component at native rows 2127 to 2345, columns 2431 to 3243 (control `lake_basin_raise` note).
2. **Wuran, Osul and Carrand.** "The long, wide water between Wuran, Osul and Carrand is a connected canyon/lake system, not a single pooled lake mask." Flow order: the Wuran and Osul combination in the western marked area, then joining northbound Carrand farther east, then turning toward the falls. The markings give flow order, not exact currents or junction coordinates. Carrand's northern expansions C1, C2, C3 and C5 are lake basins; C4 is a wider flowing reach.
3. **The staircase.** R12-3, author verbatim: the lakes "should all have shorelines at an elevation roughly the same as the land they sit in, with the channel system connecting them getting progressively lower until it hits the point of the falls." The lowering belongs to the channels, not to the lake surfaces. R138 has it re-derived entirely above the 500 m floor.
4. **The falls.** Location: the author's yellow box (R138-1), registered at native rows 1543.6 to 1596.1, columns 4585.4 to 4625.7; the registered course is 117.79 km long. The old retaining strip is an artifact and must not return. The channel drops about 400 m to sea level in five falls (R139): falls 1 and 2 each separated by stretches, falls 3, 4 and 5 close together. Proposed and not ruled: drops of 150, 120, 60, 40 and 30 m, a 4 km width, 8 to 15 km stretches and 0.5 to 2 km cluster gaps.
5. **Below the falls.** A northward brackish-to-sea passage; the estuary channel, shelf and joining bed were separately approved in October.
6. **Tributary receiving levels.** 3,941 lake-rooted valley features in `Review/overlays and ai output/S13_compositions/control_LPF-b1_full.json` carry the marker "design >=500m, resolve actual at chain time (R138)". Each still has to be rebound to its own lake or connecting reach (`ChatGPT/world_model/CARRAND_INPUT_CONTRACT.md`).

## What is defined but not resolved

- Physical pool boundaries between the three Carrand lobes, exact junction coordinates and currents: explicitly not approved.
- The levels of the connecting reaches between the lakes and at the falls head. The record gives a guide gradient of 0.2326 m per km and nothing final.
- A numerical inconsistency the October contract already flagged: the proposed falls spacings total 25 to 49 km, against a registered course of 117.79 km.
- A level question this audit notices and the records do not answer: the surfaces are Wuran 605.94 m, Osul 550 m and Carrand 644.60 m, and the stated flow order has the Wuran and Osul combination joining Carrand before the falls. Osul is 95 m below Carrand, so the join must sit below 550 m, downstream of the Carrand lobe. The records do not say where.
- No terrain carries any of this. The October Carrand pilot stopped unfinished (18 October strategy correction).

## Gap against the current LP work

The 50 m LP track since November uses the C2 parent heights (`rf1/drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy`) as its control surface. On that surface the Carrand system stands at 84.5 m and Saral at 287.4 m. None of the selected levels, the plain rule, the connector or the falls is in it. The November architecture, handoff and shore reports do not cite the four selected surfaces. The raise mask is `Review/overlays and ai output/S13_compositions/r138_raise_mask_native.npy`, a 2,274 by 2,797 crop whose origin is native row 1150, column 2088.
