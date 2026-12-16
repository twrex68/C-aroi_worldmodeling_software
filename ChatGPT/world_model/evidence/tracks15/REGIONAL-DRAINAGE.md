# LP-E031 • Regional drainage check • 15 December 2026

## Decision

Keep C-050 drainage, C-051 as the visual baseline and C-053 as a comparison. Use the three exits below to test the regional connection before any further valley shaping. Do not direct every southeast tributary to the visible river. An edge exit may legitimately lead to a neighbouring drainage system. The panel alone cannot say which.

## Where the water goes

The original D8 check follows the steepest descending neighbour on the full 1,281 × 1,281 grid at 50 m. As in C-049, the wet mask and the outside perimeter are terminals. Counts exclude terminals. Each smaller window selects starting cells after tracing on the full grid.

| Starting area | Dry cells | Reach modeled water | Reach outer edge | Distinct edge exits |
|---|---:|---:|---:|---:|
| Full 64 km panel | 1,633,915 | 423,782 | 1,210,133 | 3,941 |
| Central 40 km | 639,675 | 384,762 | 254,913 | 15 |
| Southeast quarter of central view | 159,834 | 21,254 | 138,580 | 3 |

Across C-050, C-051 and C-053 the recomputed receivers, contributing areas, stored network, channel donor elevations, terminal elevations, axis, water stages and masks agree exactly. This is an engineering check. It does not establish visual improvement or a link to the authored R06 river. The December river trace lies outside this benchmark.

## Whole tributaries

Selected on the C-050 drainage graph alone. The primary is the largest direct dry tributary with a centroid southeast of the center and at least 2 km between its catchment and the panel edge. The comparison is the largest outside that quadrant whose catchment stays over 4 km away. The two 2 km buffers do not intersect. Both are internal to an already reviewed landscape, so independent geographic transfer remains open. Small single-cell entries are included in the raw count of 2,667 water contacts.

| Basin | Area | Dry outlet to river, row and column | Protected channel donors |
|---|---:|---|---:|
| Primary | 17.2175 km² | (791, 611) → (790, 610) | 231 |
| Reserved comparison | 96.0475 km² | (586, 646) → (587, 647) | 1,202 |

Each mask has exactly one outgoing link and no incoming dry link. Each count matches independent upstream accumulation. The primary straddles the center column and covers only part of the southeast. Keep the comparison out of fitting.

## What failed before C-053 enforcement

Following the archived proposal on the same 6,887 primary cells changes 2,577 downhill choices. All 231 protected donor heights remain exact, but 86 donor directions change. Of the starting cells, 6,279 end at 36 dry stops and 608 reach other wet cells. None reach the original wet cell. Dry stops include flat cells without a lower neighbour. The final saved C-053 restores all 6,887 original destinations. The result rules out adopting the raw proposal. It does not show that preserving every hillslope receiver is necessary. No relaxed routing was run.

## Reuse and evidence

[Original 40 km view at normal light](../sides51/verify_r2/out/restored.png) · [64 km context](../sides51/verify_r2/out/context.png) · [Readback](basin_r1/out/readback.json) · [Basin masks](basin_r1/out/masks.npz) · [Terminal counts](dest_r1/out/destinations.json) · [Reference scale comparison](SCALE-CHECK.txt)

Reused wide49, e024rake47 routing and accumulation, reach55 terminal conventions and the saved C-053 proposal. The hierarchy of connected drainage and subsidiary terrain is also explored by [Génevaux et al. (2013)](https://www.cs.purdue.edu/cgvlab/www/resources/papers/Genevaux-ACM_Trans_Graph-2013-Terrain_Generation_Using_Procedural_Models_Based_on_Hydrology.pdf). All numbers above are local measurements. No generated candidate, acceptance, new layout or harness change.

## Regional outlet check

[Three source traces and heights](ports_r1/out/ports.json) use the same local transform, C2 parent and survey.drainage as the existing benchmark. Coordinates are zero-based row and column. Nearest native samples are spaced about 2.2 km apart. They cannot resolve an individual 50 m crossing.

| Panel exit | Southeast cells | Nearest native cell | First downhill step | Direction relative to panel |
|---|---:|---|---|---|
| East (575, 1280) | 79,542 | (5843, 5330) | (5842, 5331) | outward |
| South (1280, 674) | 47,442 | (5858, 5317) | (5857, 5317) | inward |
| South (1280, 972) | 11,596 | (5858, 5323) | (5857, 5323) | inward |

All three coarse traces reach the same mapped ocean cell (5758, 5112). The two southern starts have 25 and 23 coarse samples inside the panel footprint along their routes. Their edge heights are within 0.003 m of interpolated C2. A height match alone does not establish flow continuity. The mismatch affects 59,038 southeast starts. No fine-scale connection to the ocean is proven.

For the next regional test, establish the incoming and outgoing watershed routes on the larger parent landscape first. Follow the two southern paths across the footprint and back out, then check the high-resolution join in both directions. Preserve the internal river, stages, named controls and dry divides. Test the whole catchment before clipping the view. Use the separate primary tributary as an exact-routing control. An area where most flow ends at the frame is a poor stand-alone test of river integration. The check does not assign a cause to the visual shortcomings.
