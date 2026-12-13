# Lishan and Palantine basin routing, 25 November 2026

The October ledger accounts for 21 basins. Fifteen have surface routes. L4 drains on both sides of its valley, giving 16 directed legs in total. Two legs deliver to another indexed basin and 14 deliver directly to water. Palantine also has one kept closed basin and five agreed Riftlands exemptions. The sources locate every origin and identify every immediate receiver by basin, body, shore direction or bay direction. The retained October routing files give no physical centerline, corridor width or internal L4 watershed.

## Which decisions apply

| Source and lines | Evidence |
|---|---|
| [R104, lines 7 and 38 to 45](../../AUTHOR_RULINGS_2026-09-27_R104.md) | The author wrote “on the Ela_tarem_v7_reference crops those unresolved basin examples are fine, they are intermountain valleys.” The September extension to the three LP crops was the integrator’s reading. |
| [R117, lines 140 to 149](../../AUTHOR_RULINGS_2026-10-02_R117.md) | The rule applies to closed mountain basins “over 1000KM squared”. The author specified “a valley pathway through the” mountains, grading toward a plain or shore, and allowed “UP TO 1 large basin per” continent with balanced inflow and outflow. The LP route decisions name the exceptions. |
| [R127, lines 63 to 68 and 77 to 90](../../AUTHOR_RULINGS_2026-10-04_R127.md) | The author explicitly wrote “exempt candidates agreed.”, “P2 is” followed by “endorheic.”, “P4 drains north to carrand.”, and “P1 drains east into the lake.” The Lishan paragraph names the original south and west outlet directions, L6 to L7, and the earlier L2 to L4 route. |
| [R128, lines 10 to 11 and 21 to 22](../../AUTHOR_RULINGS_2026-10-04_R128.md) | The author's correction reads “L2 drains to l3 which drains west to the closest shore not to l4.” L4's two directions depend on “side of” the valley. The recorded reading assigns its two sides south and west. “all others correct as shown” confirms the remaining routing on the verification plates. |
| [R130, lines 14 to 20](../../AUTHOR_RULINGS_2026-10-04_R130.md) | The remaining amendments affect Karas Guran and Ulthwain. The LP ledger's corrections end with R128. R130 reiterates the five Palantine exemptions. |
| [Answers of 23 to 25 November, lines 73 to 77, 242 to 258, 260 to 272 and 300 to 304](../world_model/obligations/records/AUTHOR_ANSWERS_2026-11-23.md) | The 43 old-surface sinks are pilot controls. On 24 November the author selected “No, keep them” when asked about the three valleys versus the general R117 rule. With both specific rulings in view, the author settled the pair on 25 November, “for p1 and p4 follow the 10/4 routing.” P2 stays closed. [D-102, lines 714 to 720](../world_model/AUTHOR_DECISION_LOG_2026-11-15.md) |

## Native inputs and receiver check

All coordinates below are native LP row, column. Each sink was checked against the integer label at that cell in `rf1/basin_inventory2_20261004_w1_lp/lp_depression_labels.npz`, key `labels`. All 21 agreed. The three September crop points independently return P2 at (3698,3990), P1 at (4022,3546) and P4 at (3426,4227). The October ledger stores a representative sink within each basin.

The October ledger is `v3_new_world/modeling/intermediates/rf1/basin_routing_20261004_v1/basin_routing_final.json` in the main checkout. Its matching review copy begins the Lishan records at line 5285 and the Palantine records at line 5530. SHA-256 is `288b1928e82e15414092a2aef282f14fe431e1aa1082e559c8f33b593bc3800e`. The depression label file has SHA-256 `c7373599e3f239d24d91e91962e320c3ccca7bed3df8a7036bb7018d79b81681`.

| Basin | Depression ID | Ledger sink | Ruled immediate receiver | Data at the immediate receiver |
|---|---:|---|---|---|
| L1 | 918 | 2550,1724 | NW shore | Sea cell 2342,1516 |
| L2 | 228 | 2165,1872 | L3 | Depression 253, sink 2199,1841 |
| L3 | 253 | 2199,1841 | Closest western shore | Sea cell 2199,1529 |
| L4 | 7525 | 4023,2568 | South sea and west shore on opposite sides of the valley | Sea cells 4714,2732 and 4023,1868 |
| L5 | 9439 | 4275,3211 | SW sea | Sea cell 4736,3058 |
| L6 | 1971 | 2554,1885 | L7 | Depression 1901, sink 2538,2074 |
| L7 | 1901 | 2538,2074 | NE lake | Lake 3 at 2463,2195, within the Saral bed footprint |
| P1 | 7515 | 4029,3546 | Eastern lake | Lake 4 at 4151,4062 |
| P4 | 4670 | 3426,4223 | North to Carrand | Lake 1 at 3095,4145, within the Carrand bed footprint |
| P6 | 2823 | 2716,5897 | East shore | Sea cell 2990,6442 |
| P7 | 4538 | 3343,4444 | SE bay | Sea cell 3968,5457, used as a bay proxy |
| P9 | 11543 | 6591,3402 | East shore | Sea cell 6549,3453 |
| P11 | 260 | 2334,5834 | NE lake | Lake 2 at 2166,6341 |
| P12 | 4592 | 3371,6217 | East shore | Sea cell 3344,6332 |
| P14 | 4451 | 3241,6169 | NE shore | Sea cell 3085,6423 |

The six other labels have no outgoing surface-route leg in the ledger. P2 (5693) is kept closed and carries the inflow and outflow balance requirement. P3 (2075), P5 (332), P8 (1313), P10 (1398) and P13 (2400) have status `exempt_riftlands`. The exemption concerns the surface-outlet requirement. Lishan keeps zero endorheic basins.

The native water check used `rf1/partition_20260924_v17d_lp/lp_partition.npz`. Each endpoint labelled sea above has class 0. The lake endpoints have class 2 and the indicated lake ID. The chained ledger records also report ultimate points for L2 (2245,1533) and L6 (2453,2191). These differ from rays recorded on the downstream L3 and L7 entries. The difference preserves the source evidence for two receiver chains and does not create additional required mouths.

## What the map supports

The October verification plate draws a line between successive representative sinks and an arrow from the last sink to the bound water point. The implementation is `builder_RT/build_plates.py` lines 311 to 339 and `build_plates_r128.py` lines 131 to 157 under `v3_new_world/modeling/intermediates/archive_s12_20260925/session_ce718594_20261004_06/`. The terminal binder uses rays to water. Its explicit treatment of P7 uses a coastline point as a substitute for a separate bay polygon. P4 uses the entire old lake 1. See `builder_RT/routing_core.py` lines 225 to 270 and `Review/overlays and ai output/S13_routing/lp_r127_routing_plate.png` in the main checkout.

There is independent support for named-lake receivers. The author's 11 October bed approval binds the four control JSONs and sparse bed NPZs by hash. I verified the eight hashes and used each control’s `origin_native_yx` to place its local `cell_y` and `cell_x` on the sheet. The P4 point occurs exactly once in Carrand and zero times in Wuran, Osul or Saral. The two recorded L6/L7 lake points occur once each in Saral alone. The P1 and P11 points fall outside all four named bed footprints. This identifies the P4 and L7 receiving bodies without assigning a new mouth coordinate or receiving stage. [Named-bed approval, lines 1 to 119](../world_model/profiles/carrand_named_lake_beds_approval_v1.json)

For S1, the source and intermediate basin footprints, receiver points, and the plate’s directional arrows are available as evidence for finding affected ground. Any use of the displayed arrows must retain their schematic status. The sources leave the grade, mouth choice along the required shore, path around intervening obstacles, lateral extent and L4 watershed geometry for the drainage-skeleton work. A lookup hit on an endpoint or source basin establishes only that location. A lookup miss between the endpoints cannot clear that ground as free of routing obligations. These facts support 16 staged route legs and zero verified physical corridors. [October outlet design, section 4.5](../../CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03.md) · [Stage S4, item 2](<../../consulting - claude/proposed_prompts/terrain_build_series_20261124/S4_PRODUCTION_ROUTE.md>)

## Registry lookup readback

On branch revision `2821e4a69`, the branch `lookup_place.py` ran for L1 through L7 and P1 through P14 with the main checkout as its raster root. Before row splitting, every L lookup returned both bundled Lishan rows and R117-9. Every P lookup returned the bundled Palantine row and R117-9. P2 also returned R104-4. The bundled R128 locator included all seven Lishan basins even though the correction concerned three. Eleven current LP rows had no locator in these lookups. Every route row appeared as staged. Counts are current intersecting rows / uncarried rows.

| L1 | L2 | L3 | L4 | L5 | L6 | L7 |
|---|---|---|---|---|---|---|
| 18/6 | 20/7 | 19/7 | 15/3 | 23/8 | 18/6 | 21/8 |

| P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 | P9 | P10 | P11 | P12 | P13 | P14 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 18/4 | 17/4 | 14/1 | 17/4 | 14/1 | 14/1 | 17/4 | 14/1 | 16/3 | 14/1 | 17/4 | 14/1 | 14/2 | 14/1 |

## Named-lake lookup and gate after the routing rows were split

The updated crosswalk maps each individual name to its approved sparse bed with the crop origin in the companion control. I checked every cell against the separately retained `water_feature_id` raster in `evidence/carrand_individual_masks_v1.work/individual_lakes_candidate_v1.npz` using its own native crop. All four footprints agreed exactly. Full-sheet extents below are half-open row, column rectangles for identifying the compared data. Lookup uses the actual sparse cells.

| Name | Native cells | Extent (y0, x0, y1, x1) | Crop origin (y, x) |
|---|---:|---|---|
| Carrand Sea | 991,658 | 2024, 3229, 3347, 4787 | 2021, 3226 |
| Wuran Lake | 141,028 | 1375, 3340, 1844, 4030 | 1372, 3337 |
| Osul Lake | 110,529 | 1195, 3717, 1610, 4262 | 1192, 3714 |
| Lake Saral | 52,913 | 2284, 2183, 2563, 2533 | 2281, 2180 |

All 479 aliases remain. Only the eight aliases for individual lakes changed resolution (two names per lake). The combined Carrand system still selects the original 1,303,264 cells with partition ID 1, including connecting waters. The historical four-lake system alias selects 1,356,177 cells from IDs 1 and 3.

With the expanded registry, P4 returned 19 hits, including five uncarried obligations. A one-cell gate check at (3095,4145) refused and named `OBL-R127-1-P4`. The 100-cell ocean window returned 12 intersecting rows, zero blockers and the explicit limitation covering all 15 unresolved basin route records. The named lake lookups returned hit / uncarried counts of 38/21 for Carrand, 36/18 for Wuran, 36/18 for Osul and 30/16 for Saral. The combined Carrand system returned 50/32.

From the main checkout, these commands reproduce the place and region lookups. Each lake name above can be passed as the final argument to the first command.

```powershell
& 'ChatGPT/world_model/.venv/Scripts/python.exe' -B '.claude/worktrees/obligations-registry/ChatGPT/world_model/obligations/lookup_place.py' . 'P4'
& 'ChatGPT/world_model/.venv/Scripts/python.exe' -B '.claude/worktrees/obligations-registry/ChatGPT/world_model/obligations/check_region.py' . lp bbox 7000 100 7010 110
```

Across a cold P4 lookup and five warm lake lookups in one interpreter, Windows reported 2,785,300,480 bytes peak process commit and 1,961,623,552 bytes peak working set. The first lookup took 5.266 seconds. Individual lakes then took 0.053 to 0.136 seconds. Independently the P4 receiver gate took 5.349 seconds with 2,716,213,248 bytes peak commit and 1,893,048,320 bytes peak working set. These readings used the expanded branch registry with 13 disjoint-union locators. The three focused modules passed 51 tests.

