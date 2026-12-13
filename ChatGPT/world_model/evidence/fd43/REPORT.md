# Six detailed-district fjord contacts

All six remaining detailed-district gaps in the pinned r36 queue now have independently checked local terrain. Each site has a 32 km and a 40 km fit, both retained at native 50 m. Together they recover 2,229 missing cells in each context. Of those, 2,223 have a submerged bed connected to open sea at exact 0 m and six have positive dry terrain. Both sets of fits preserve 357 fixed beds and wet coverage at all 5,539 marked route stations. [Independent readback of all twelve TIFFs](verify_r1/out/VERIFIED.json)

| Site | Restored cells per fit | Fixed beds | Previously wet stations | Wider terrain |
| --- | ---: | ---: | ---: | --- |
| o25 | 184 | 75 | 854 | [50 m GeoTIFF](F:/LP-terrain/terrain/fjords/v6/fd43-o25-085ded4236157f/coast-800.tif) |
| o556 | 260 | 76 | 801 | [50 m GeoTIFF](F:/LP-terrain/terrain/fjords/v6/fd43-o556-bf43e597f2b7e8/coast-800.tif) |
| o3177 | 327 | 24 | 583 | [50 m GeoTIFF](F:/LP-terrain/terrain/fjords/v6/fd43-o3177-f32dbfe557121f/coast-800.tif) |
| o716 | 515 | 67 | 442 | [50 m GeoTIFF](F:/LP-terrain/terrain/fjords/v6/fd43-o716-21f5cf8516909a/coast-800.tif) |
| o3516 | 336 | 63 | 1,652 | [50 m GeoTIFF](F:/LP-terrain/terrain/fjords/v6/fd43-o3516-40ca205ddac542/coast-800.tif) |
| o2469 | 607 | 52 | 1,207 | [50 m GeoTIFF](F:/LP-terrain/terrain/fjords/v6/fd43-o2469-e4525912ea5754/coast-800.tif) |

At the o716–o1598 contact, both crops match the checked neighbour's marine and dry classes at all 64 positions across the 3.2 km edge. Across that edge the 95th-percentile 50 m height step is 9.430 m and the largest is 9.967 m. The existing o1598 source remains fixed. [Seam measurement](verify_r1/out/VERIFIED.json)

At o3516 and o2469 the original missing-cell screen assumed every former gap would become marine. Their wider modeled coast instead places four and two restored cells on positive dry ground. The follow-up verifies the actual wet and dry classes and traces all restored wet cells to sea. Five of the six sites have identical stage and coverage masks across contexts. O3516 has three unpinned stage differences and four support differences outside the detailed land mask. Its fixed controls and restored coverage are exact. These are retained paired local sources. The o57 map remains the five-branch assembled view. [Initial source read](fit_r1/out/BUILT.json) · [Follow-up fit records](fit_r2/out/BUILT.json) · [Regional map](../fm43/REPORT.md)

The place and context lookups carry R94, R122, R125, R135, R137, D-110 and the F3 form under D-126. The o3177 replay reproduces the newer checked deferral before construction. All three owned jobs exited 0 with zero active processes. Each retained precheck alias refers to a byte-identical owner gate report, and the original diagnostic evidence stays in the local round. [o3177 replay](fit_r1/out/SCREEN-o3177.json) · [First fit owner](fit_r1_owner.result.json) · [Second fit owner](fit_r2_owner.result.json) · [Readback owner](verify_r1_owner.result.json)
