# Blue Hill Bay coverage of the first Kunis shelf cell

**25 November S0 annotation.** The 24 November audit closed Corprey bin fitting at TA-044. These stations describe one surveyed cell. Shelf production needs a qualified shore-normal profile class and a marine province assignment. [Production route](../../LP_BUILD_PLAN_UPDATE_2026-11-24.md)

**21 November 2026, D-76.** Blue Hill Bay supports the Corprey outlet profile to 116 m. It leaves the entire remaining centerline, the offset shelf center and the wet far face without qualified elevations. The 6 and 12 km fixtures have the same 15 wet subcells in their first receiving shelf cell. The conditional join stopped at the coverage check. [Approved scope and footprint](../ac21/REPORT.md)

## Coverage of all 15 wet subcells

The table gives the number of supported 1 m survey pixel centers out of the total in each wet 50 m footprint. Columns give the cross-shore-frame offsets perpendicular to the outlet axis. A blank denotes a dry fixture subcell. Each supported source pixel requires a valid NOAA DEM elevation and a class 40 seabed return in a 1 m bin within 2 m of its bin center. The worker also recorded the class 2 ground bins separately. All positions and their 2 m neighborhoods fit inside the retained point tile. [Reference qualification](../bh21/REPORT.md) · [Pixel counts and point samples](support_r1/out/SUPPORT.json)

| Distance along outlet | 0 m offset | +50 m | +100 m | +150 m | +200 m |
|---|---:|---:|---:|---:|---:|
| 0 to 50 m | 2,409/2,501 | | | | |
| 50 to 100 m | 2,500/2,500 | 1,891/2,500 | | | |
| 100 to 150 m | 671/2,500 | 1/2,500 | 0/2,500 | | |
| 150 to 200 m | 0/2,500 | 0/2,500 | 0/2,500 | 0/2,500 | |
| 200 to 250 m | 0/2,500 | 0/2,500 | 0/2,499 | 0/2,500 | 0/2,499 |

One subcell has complete support, four have partial support and ten have none. Only three subcell centers qualify, at nominal along/offset coordinates (25, 0), (75, 0) and (75, 50) m. Across the wet footprint 7,472 of 37,499 pixel centers qualify (19.93%). Of the rest, 160 lack only a valid elevation, 93 lack only nearby seabed returns and 29,774 lack both. Distances in the table are rounded from the native pitch of 49.999900 m. [Machine-readable coverage](support_r1/out/SUPPORT.json)

## Interface and fixture checks

- **Outlet line.** At 116 m the relative bed is -4.954 m. The DEM has no elevation at any of the 134 integer stations from 117 to 250 m inclusive. The 117 m station still has a nearby classified bed bin. Stations 118 to 250 m also lack that return support.
- **Shelf center and face.** The center, 125 m along and 100 m across, lacks a DEM elevation and lies 55.47 m from the nearest bed bin. None of the 250 samples across the wet far face has a qualified elevation.
- **Fixture controls.** Reopening both hash-pinned fixture packs reproduced the six-step route and every saved route height. All 4,412 marine cells on the 6 km fixture and 22,168 on the 12 km fixture retained exact positive 0 m stage. Their 5 by 5 ownership footprints match. [Bound route and controls](../ac21/verify_r1/out/VERIFY.json)
- **Remaining decision.** Additional reference coverage or explicit authored shelf controls are needed for the longitudinal continuation and the lateral bed, including the offset center and the terminal face. The 116 m bed remains the last supported interface. Attempt 27 and the final sea polygons remain held.

One owned support worker completed in 1.018251 seconds. The round used zero acquisitions, terrain attempts and layouts. [Accounting](checkpoint/CHECKPOINT.json)
