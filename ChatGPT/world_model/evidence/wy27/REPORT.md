# LP inland waterways and the southern Riftlands margin

## Saral to Carrand

The district builder generated the wet bed and water surface on the existing 1,717.725 km course. It takes a range of 50 m station indices, places 123 samples across each section on the globe, applies the signed lake beds at the mouths and measures contiguous passing width on the saved heights. The authored 1.60–6.00 km course widens and narrows along its length. Water drops 365.76 m from Saral to Carrand. The 34,356 sections include the exact terminal section. [Southern operator](../../lp_waterway.py) · [Construction requests](water_r1/out/BUILD.json)

| Measure on the constructed route | Result |
|---|---:|
| Bed and water samples checked | 4,225,788 |
| Wet samples, including samples owned by the signed lake beds | 2,615,382 |
| Signed lake samples preserved at the two mouths | 1,617 |
| Minimum distance between continuously wet sample centres | 1,500 m |
| Minimum contiguous width at 5 m water depth | 1,200 m |
| Shallowest point on the three central tracks, spaced 50 m apart | 10.38 m |
| Sampled downstream rises | 0 |
| Folded cells in the central 100 m corridor | 0 of 68,710 |

The cargo test gives opposing loaded 80 × 30 ft hulls 79.52 m in total. It allows each ship its full diagonal, one beam between ships and one beam at each bank. Five metres is a trial water depth. The central passing corridor cleared both its width and depth tests on every row. The mathematical bank-to-bank width is at least 1,600 m between the signed design stations. On the constructed grid, distances measured only between wet cell centres give the smaller 1,500 m value above. [Width and bend checks](verify_r1/out/WATERWAY_CHECK.json)

Six wet-bed strips are retained in full, including both mouths and nested 2 and 4 km windows at the bottleneck and on a broader reach. Forward and reverse builds matched, including recovery after interruption in a separate worker. The full-width sections were streamed along the entire course. The retained longitudinal file includes three bed and surface tracks, the widths at three trial depths and every station's position along the route. [Bounded strips](water_r1/out/forward) · [Whole-course cargo tracks](verify_r1/out/CARGO_COURSE.npz)

The first place to check against operating discharge is **1.25 km from the Saral end**. It has the smallest resolved wetted section, 11,824.7 m², and the steepest sampled surface grade, 3.21 m/km. With the earlier trial of 10 km/h through the water and 4 km/h upstream over ground, the opposing current allowance is 6 km/h. A section-average current of that speed corresponds to about 19,708 m³/s there. This is a conditional comparison for the flow model. Actual seasonal discharge, currents in the passing lane, loaded draft and the vessel's response remain to be established. The world ruling requires upstream passage under Illiriac power and reserves the sea-facing falls as the sole boat barrier. [All-section flow calculation](flow_r1/out/CARGO_FLOW.json) · [Operating trial](../pc27/REFERENCE_BOAT.json)

## Wuran, Osul and Carrand

The northern build placed absolute bed and water heights at **1,090 distinct native locations**. Its five branches contain 1,094 guide stations, including 840 on the inland itinerary and 254 on the approach to the falls head. Each of the two confluences has one shared water level and bed. The four intermediate lake basins stay level. The fitted stages are tied to Osul at 2,800 ft, Wuran at 2,870 ft and Carrand at 3,000 ft. Every guide sounding retains the approved northern bed depth. The shallowest inland centre sounding is 9.54 m. These controls occupy the signed native guide lines. The connecting fairways across the full widths still need vessel-scale terrain and current checks. [Northern readback](northcheck_r1/out/NORTHERN_READBACK.json) · [Earlier comparable bank-to-bank measurements](../xp27/nav_r2/out/NAVIGATION.json)

The two fitted confluence levels, 738.92 m at the Wuran–Osul junction and 682.40 m where that flow meets Carrand, remain engineering values. A fit on the retained guide lengths and four level pools gives a maximum grade of 0.7032 m/km. The fall approach ends at 400 m. The sea falls remain outside the inland route. Twelve ordinary district requests reproduced the retained source heights across two window sizes at all six endpoints and junctions. Unsupported cells remain masked and signed named-lake cells retain their own heights. The optional district request field is `include_northern_guide`. [Portable guide controls](portable_r1/out/CHANNEL_CONTROLS.json) · [District readbacks](districtnorth_r2/out/DISTRICT_NORTH.json)

## Southern Riftlands margin, block 35/55

All **3,081** reviewed exterior cells now have a weight for blending rift-edge terrain into the adjacent plain. On the 160 faces touching the detailed rift outline, the median contribution from the plain is 1.99%. On the 168 faces touching the adjoining plain, it is 98.335%. The two district windows returned identical values on their overlap. All 15 pre-existing terrain and water fields matched, including 11,963 detailed rift-floor cells. Absolute margin heights and drainage through its ruled outlets will use these weights when the adjoining relief is constructed. [Land checks](landcheck_r2/out/LAND_CHECK.json)

## Decisions and further construction

The placement input that can be supplied now is the author's one to three additional through-rivers across LP's level inland plain. A marked course or a source and receiving water for each would locate them. The separately required super river is placed by the hydrology. The existing lake route, cargo dimensions, eight terrain forms and detailed fjord and rift boundaries already have rulings. [Author's river decision](../../obligations/records/AUTHOR_ANSWERS_2026-11-23.md)

Later terrain reviews have specific prerequisites. The west-facing Kav Alar collision front needs a comparison from the actual front before asking whether its 110 m local relief allowance should be raised. The scalar-only reference check and any revised level-plain ranges need measured proposals. The marine provinces and shore-profile standard need a draft before the sea-bed stage, and the climate pass is selected when comparable runs exist. The whole-sheet attempt and final sea polygons retain their separate release. [Production plan, sections 4–7](../../LP_BUILD_PLAN_UPDATE_2026-11-24.md)

The scoped workers carried the current LP inputs, including the registered unresolved route corridors. The gate reported 11 sheet rulings without a locator and 15 still-unmapped physical route corridors. This round built bounded geography and generated the southern channel in sections. It used zero full terrain attempts and zero review layouts. The first northern district readback stopped while writing a long confluence-named checkpoint on Windows. Short output names allowed all twelve cases to complete. [Run inventory](CONTROL.json) · [Software suite](../wt27/REPORT.md)
