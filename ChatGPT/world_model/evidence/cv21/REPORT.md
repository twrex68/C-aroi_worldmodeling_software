# Catchment-matched D02 valley at the western subalpine front

**25 November S0 annotation.** D-97 identifies the station 5064 face as eastern hinterland. The frontal-thrust fit stops at this pilot. The reference and fitted dimensions below cannot qualify a hinterland operator. Parent elevations and coarse sink labels describe the historical fixture. [Decisions D-91 and D-97](../../AUTHOR_DECISION_LOG_2026-11-15.md)

**21 November 2026, D-65.** The Bauges headwater at **45.640061° N, 5.952475° E** drains through the frontal thrust independently mapped by BRGM. At matched 50 m support it drains 0.2050 km², 28% more than the 0.16034 km² contributing to LP station 5064. The French station is east 262500, north 5058575 in EPSG:32632. Both measured floors coincide with the routed channel, and both pairs of half-depth bank brackets lie on its upstream side. **Attempt 27 is held.**

## Geology and drainage

BRGM Savoie feature `GEO050K_HARM_073_L_STRUCT_2154:354` explicitly identifies the thrust at the front of the subalpine chains. On the original D8 heights the channel crosses it 284.36 m from the station in map distance. The local channel tangent makes an angle of 89.84 degrees to the mapped strike. At both spans the four bank-bracketing samples sit 283.97 to 284.69 m on the upstream side of the local thrust line. BRGM maps Kimmeridgian limestone and marl at the valley floor, with Tithonian limestone also intersecting the negative-offset bank support. [Structural and geological evidence](search_r4/out/WITNESSES.json)

The search used a factor-of-two working band around the LP area, 0.08017 to 0.32068 km². The initial search screened the Bauges, Pallars and Canterbury terrain. A targeted second pass covered all 1,909 size-matched Bauges stations near the explicitly mapped frontal thrust. Of these, 263 drained through the thrust within the search distance and seven had a centered floor, transverse orientation and upstream banks at both spans. One also passed the native 25 m same-stream and drainage-area checks. Width and incision magnitudes played no part in ranking. [Regional screen](search_r3/out/SEARCH.json) · [Targeted census](search_r4/out/SEARCH.json)

| Grid | Outlet definition | Contributing cells | Catchment |
|---|---|---:|---:|
| Cëaroi, about 50 m | Saved 5064 thalweg | 65 | 0.16034 km² |
| Bauges, 50 m | Selected transverse valley floor | 82 | 0.20500 km² |
| Bauges, 25 m | Connected stream cell inside the same 50 m footprint | 333 | 0.208125 km² |
| Bauges, native 5 m | Dominant channel cell inside that footprint | 8,281 | 0.207025 km² |

At 5 m the channel cell is 22.69 m from the coarse center. The nearest 5 m pixel alone drains just 25 m². The connected 5 m path independently intersects the very same mapped thrust segment, and its contributing basin touches neither a void nor the edge of the native window. This distinction matters when using a narrow headwater at different resolutions. [Native elevation and catchment readback](coverage_r1/out/NATIVE.json) · [LP ground-area proof](../tv21/verify_r1/out/VERIFY.json)

## Floor, banks and measurements

The IGN 5 m RGE ALTI archive identifies laser survey provenance at the floor, all four bank-bracketing samples and both shoulder bands. The source polygons describe 1 m survey resolution at the floor. The 50 m cross-section uses the mean of the four retained 25 m bare-earth cells beneath each sample. Its floor is 757.143 m. The individual 5 m sample at that projected center is 744.150 m. The change with support is substantial in this steep valley. Three mixed radar/laser groups at offsets -1,150 to -1,050 m lie outside the floor, bank and shoulder contributors on both reported spans. [Raw source provenance and point-scale sensitivity](coverage_r1/out/NATIVE.json)

| Section | 2 km width | 2 km incision | 4 km width | 4 km incision |
|---|---:|---:|---:|---:|
| Bauges, matched 50 m support | 180.62 m | 117.11 m | 182.98 m | 120.48 m |
| Bauges, native 5 m point samples on the same transect | 172.18 m | 147.60 m | 162.15 m | 136.91 m |
| Saved LP 5064, both bounded fixtures | 167.19 m | 4.78 m | 874.36 m | 8.53 m |
| LP minus Bauges at matched support | -13.43 m | -112.33 m | +691.38 m | -111.95 m |

The widths use the first two half-depth bank crossings. Incision is the lower outer-shoulder median minus the valley-floor elevation. At 2 km the LP section is close in width and much shallower. At 4 km the Earth profile still closes on the same bank brackets, while the LP positive-offset bank moves from 123 to 768 m. The largest incision the current LP profile permits, even allowing independent favorable floor and shoulder heights, is 6.33 m at 2 km and 9.60 m at 4 km. This example does not supply a class range. [Saved 5064 fixture specification](../tv21/FIXTURE_SCOPE.json)

**Qualification status.** The structural position, upstream contributing area, terrestrial survey provenance and bilateral geometry pass. On matched support, the negative-offset bank is bracketed by 865.87 and 803.57 m at -150 and -100 m. The positive-offset bank is bracketed at +50 and +100 m. Both spans use those same four samples. The retained IGN water and works inventories have zero coverage at this location. Consequently the five floor and bank samples cannot yet be certified free of water surface, crossings or grading. A zero feature count outside a query footprint provides no exclusion evidence. The 50 m dimensions above are provisional comparisons, with neither span admitted as a numerical reference. [Exact contributors and independent fixture results](check_r4/out/CHECK.json) · [Coverage test](qualify_r1/out/GRADE.json)

**Remaining decision.** A single-headwater request is pending for IGN hydrography, roads and works, and dated orthophotography over these sampled footprints. Its ceilings are 180 owned seconds and 35,000,000 bytes from existing storage, with zero attempts and layouts. The D-64 release expired at its close. Reassess the five floor/bank supports and the shoulder bands when coverage is available. The comparison uses the saved 4,446- and 9,660-cell fixtures, whose overlaps, null fields, fixed cells and boundary rings pass byte-exact readback. The full terrain suite and a real join were outside this diagnostic.

Ten owned jobs used 211.488 standing short-test seconds. The two retired regional searches exposed a polygon-decoder assumption and a tangent-index mix-up. Three verifier runs exposed an import, path normalization, and JSON scalar serialization issue. Their source identities and available traces are preserved. The final reference and fixture verifier passed; no release bytes were acquired. [Resource close](checkpoint/CHECKPOINT.json)
