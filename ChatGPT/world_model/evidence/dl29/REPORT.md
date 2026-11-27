# LP coastal plain frontages at 50 m

The 714 new coastal frontages cover **52,990.615665 km²** of dry terrain in 79 reviewed blocks. They contain **21,548,475 distinct dry elevations** and 124,510 marine interface samples at 0 m. All 714 reached their mapped open coast when independently routed from the saved elevations. All four D-113 level-plain measures passed on each frontage. [Final geographic reconciliation](verify_r2/out/VERIFIED.json)

| Open sea lies to the | New frontages |
|---|---:|
| North | 173 |
| South | 330 |
| West | 211 |

The native census used D-115's signed ordinary-plain mask, the registered native LP projection, the corrected marine component and the established open-sea anchor. It excluded the earlier coastal tiles, complete watersheds, inland bank, prior fjord products and the active northern fjord band. The check compared all 714 new rectangles with one another and against the earlier protected areas. The signed footprints contain entire straight native frontages. Inland construction ends at the saved regional-grade margin. The rest of the irregular shoreline and the adjoining inland districts still need their own terrain. [Native source and footprint inventory](census_r1/out/TILES.json)

Each native cell was subdivided to keep both physical sample intervals at or below 50 m. The D-113 constructor generated the fine terrain with a stable, geographically keyed seed. The regional seaward base falls at 0.060 m/km. On north- and south-facing fronts this grade varies by ±0.2% alongshore to give the back margin a strict descent toward a flank. Two fixed landward rows preserve that approach. The 828 construction panels share 19,798 exact border heights. An independent worker recovered the original native land and water classifications, compared heights at every construction join, traced both stored and independently calculated steepest descents, and recomputed slope p50, slope p90, 1 km moving-window relief and structure Hurst on the interior terrain. [Independent checks for the first 50 frontages](check_r1/out/READY.json)

Of the first-pass frontages, 700 met the class limits with the original height field and 13 used a strictly increasing compression above the highest fixed margin. The western frontage in 42/19 needed a different curve over the same heights. With its 0.458838 m margin held fixed, a 1.2 exponent and 0.84 scale gave slopes of 0.114240° and 0.286592°, 1 km relief of 1.965243 m, and Hurst of 0.605588. Its 21,060 dry samples drain through 135 fine marine exits. The source seed, shoreline and side elevations stayed exact. [Measured correction](build_r16/out/BUILD.json) · [Independent verification](check_r5/out/READY.json)

Fourteen immutable production releases retain the georeferenced two-band land and water rasters, fine receivers and geographic axes, construction controls, per-block inventories and content hashes. The exporter read each raster back from F and compared every land and water sample against its restart payload. The final inventory checked every production file hash. [Final frontage release](export_r5/out/PUBLISHED.json) · [All fourteen release identities](verify_r2/out/VERIFIED.json)

The first bounded constructor trial exposed a NumPy scalar type rejected by the registered frame contract. The next trial exposed a flat landward contour on the north/south-oriented grid. Both trial outputs remain in the tracked round. The successful first-pass constructor is preserved with its original file identity. [First-pass source](terrain_first_pass.py) · [Producer with residual fit](terrain.py)
