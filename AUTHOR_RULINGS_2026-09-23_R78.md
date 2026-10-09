# Author rulings R78 (2026-09-23): the organic Riftlands rim

**R78-1: give the LP Riftlands an organic (fractal) outline before L8 routes LP. Its size may change by at
most ~5%.**

The author: *"one note on LP first, in a prior iteration we gave some fractal edging to the riftlands so it
wasn't a exact circle that looked artificial, can we do so here to give it a more natural/organic shape
without impacting the size more then ~5% before we run hydrology on LP?"*

**Prior work, measured:**
- v13's R9 rim (single-scale noise at r/6, RIFT_EDGE_FRAC 0.09) survives in v15.
- The floor outline's radius standard deviation is 2.55% (383–442 px about 417).
- One long wavelength gives a few smooth lobes, which still read as a circle.

**Method** (`l3_rift_organic_v1.py`):
- A seeded multi-octave 2-D domain warp (octaves 160 / 80 / 40 / 20 / 10 px), confined to ±80 px of the
  rim.
- Mountain classes are frozen (Num Ri does not move).
- Fold-free and mean-zero.
- The same warp is applied to the rift class and to the R35-1 canyon mask.
- Everything beyond the band is bit-identical, including the Sil craters.

**Outputs:**
- LP heights **v16** (`heights_v16_20260923_v1`);
- LP partition **v5** (`partition_20260923_v5`);
- canyon **v2** (`lp_rift_canyon_20260923_v2`);
- a diff plate.

v15 and every earlier generation are kept.

**Follow-up (declared):**
- The world stitch and the climate chain were built on v15. The rim moves at most ~2 world cells, so this
  is not re-run unless the author asks.
- L8 routes LP on v16.

## Build record (2026-09-23; all tracked, every generation kept)

| script | outputs | result |
|---|---|---|
| `l3_rift_organic_v1.py` (2-D domain warp) | heights_v16_20260923_v1, partition_20260923_v5, canyon v2 | the fold constraint cut the amplitude to 3.5 px; outline unchanged (2.59 → 2.60%). **Ineffective** |
| `l3_rift_organic_v2.py` (radial remap) | heights_v16_20260923_v2, partition v6, canyon v3 | rim radius mis-measured (332 vs ~417 px, from interior floor islands). **Defective** |
| `l3_rift_organic_v3.py` (radius fixed) | heights_v16_20260923_v3, partition v7, canyon v4 | lobes only (std 4.74%, perimeter +0.2%). Blobby |
| **`l3_rift_organic_v4.py`** (flatter spectrum, 20-px octave) | **heights_v16_20260923_v4, partition_20260923_v8, lp_rift_canyon_20260923_v5** | outline std 2.59 → 4.64%, perimeter 2,629 → 2,804 px, **floor area −0.12%**, rift class −0.04%. Mountain sectors (Num Ri) and Sil craters unchanged. **Candidate for the author's sign-off** |

Diff plate: `Review/overlays and ai output/R78-1_lp_rift_organic_diff_plate_v4.png`.
| `l3_rift_organic_v5.py` (terrain-fitted band, retreat from mountains, flat spectrum) | heights_v16_20260923_v5, partition v9, canyon v6 | the author on the v4 plate: *"rougher ... especially in north west quadrant"*; mid-build: *"crater rim should deform away from mountains"*. Its first six attempts stopped at the new mountain assertion (band minimum 25 px) and wrote nothing. The successful run was a spiky sunburst (perimeter ×1.9, radial streaks). **Rejected** |
| **`l3_rift_organic_v6.py`** (natural spectrum 0.55, octaves 650…24 px, AMP 10%, NW ×1.6 on 40–120 px) | **heights_v16_20260923_v6, partition_20260923_v10, lp_rift_canyon_20260923_v7** | radius std 2.59 → **5.85%**, perimeter 2,629 → 2,963 px, **floor area −0.62%**, rift class −0.14%. The NW is the roughest, and the rim retreats from the northern range. Every mountain pixel, the Sil craters and everything outside the band are bit-identical. **Candidate** |

## R78-2 (2026-09-23): the author's AUTHORED Riftlands outline

The author: *"use the outline in yellow on Rift outline_lp_rift_organic_diff_plate.png in the rf1 intermediates folder"*.
The yellow line was drawn on the right (v6) panel. It is now the Riftlands FLOOR outline: authored geometry, with no
added noise.

**Built by `l3_rift_authored_v1…v6.py`** (tracked; all outputs kept). Each version fixed what the previous check plate
showed:
- v1: cosine taper clipped 25% of rays.
- v2: linear taper.
- v3: hills (class 6) may deform; they are variance, not mountains.
- v4: vacated strip where the room before a true mountain is short.
- v5: sliver clean-up, capped strip heights.
- **v6:** the remap weight is flat between the old rim and the target, so the edge lands ON the line; fill zones are
  blended.

**Result (v6):** `heights_v16_20260923_v12` + `partition_20260923_v16` + `lp_rift_canyon_20260923_v13`.
- Match to the yellow line: **p50 0.0 px, p95 1.4 px**. The 67 px maximum is the frozen NW authored pass corridor
  (R15-8), which still cuts the rim.
- Floor area −1.96% vs v15 (the drawn region is −2.11%).
- Every mountain pixel, the Sil craters and everything outside the band are bit-identical.
- The author's PNG is copied into the generation (`author_rift_outline_input.png`) and hashed in PROVENANCE.json.

Check plate: `Review/overlays and ai output/R78-2_lp_rift_authored_check_plate_v6.png`.
`cearoi_sheet_geom_v2` points LP at it (heights, partition, canyon).
