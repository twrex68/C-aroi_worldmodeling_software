# REFRESHER — Geology & Tectonics

> ⚠️ **DO NOT COMMIT CHANGES WITHOUT THE AUTHOR’S CONFIRMATION.** This is locked canon; propose edits and wait for sign-off before altering.
> **v12 CANON — locked 2026-09-11.** L1–L9 stack (relief → storm cells) fully rebuilt on v3fix9 geography with the physics-repaired L6–L9 cascade. Land 152.03 M sq mi (28.37%); global land-mean precip 980.6 mm/yr; Alturëasia four-lake package placed; Riftlands restored to canon depths. For changes since the previous lock and the full v11→v12 audit trail, see the addendum at the end of this document.


Compact load-in reference. Companion narrative: `02_geology_and_tectonics_NARRATIVE.md`.
Sources: `CEAROI_L2_TECTONICS.md`, `CEAROI_L3_TOPOGRAPHY.md`, `CEAROI_WORLD_REFERENCE.md` §2, `working/g9_elev_shelf.log`.

## Method
- **Landmasses-first / back-derived.** Continents & chains drawn first; plates reconstructed to explain them. Chains with no active boundary = eroded ancient orogenies.
- Scale: 1 grid square = 195.4 mi (legend "200"); 1° lat = 114.01 mi. Position/existence canon; sub-grid detail is licence.

## Nine plates
Lishan (cont, NW-west) · Palantine (cont, NW-east + Riftlands) · Boreal (ocean, N, subducts S) · Median (ocean, central) · Ostral (ocean, E, mostly off-map, subducts W under Kethara) · Kethara (cont, E) · Santhoman (cont, S-west) · Meridian (cont, S-east arm) · Austral (ocean, S, subducts N, runs to S polar continent).
- Names: Kethara/Santhoman from lore peoples; Lishan/Palantine replaced placeholders "Northwest"/"Karo"; "Karo" survives as Karo Region within Palantine.

## Ten boundaries (B#, type, chain)
- **B1 Lishan–Palantine Suture** — cont. collision — NW interior spine; **non-volcanic**; Carrand Sea in trapped basin.
- **B2 Riftlands Ring** — closed-basin collision — arc round the dark circle (see below).
- **B3 Ostral Trench** — W-dipping subduction — Kethara east-coast cordillera (Andean).
- **B4 Median Ridge** — spreading — central ocean spine.
- **B5 Austral Trench** — N-dipping subduction — S continent south-coast range.
- **B6 Meridian Suture** — cont. collision — E–W range, Meridian onto Santhoman.
- **B7 Boreal Trench** — S-dipping subduction — northern coastal uplift + volcanics.
- **B8 Cëaran Transform** — offsets Median Ridge at equator.
- **B9 Sundering Transform** — Lishan/Santhoman differential motion.
- **B10 Kethara Trench** — E-dipping subduction — Kethara west-margin range.
- **Rule:** volcanoes on subduction chains (B3/B5/B7/B10), NOT sutures (B1/B2/B6).

## Riftlands Ring (key synthesis)
Dark circle = **relict ocean basin** (trapped old oceanic crust, **~630 mi across** (author ruling 2026-09-14, measured off the drawn disc in the v11 registration: 0.309 M sq mi; supersedes the earlier ~1,000 mi), ringed by dead subduction, like Black Sea). **Remnant shard** (1–3 mi impact) fell into it; **Silence blight** spread through it; mountain ring **contains** the blight → hard circular edge. Ertu Empire holds the ring = holds the only ways in.
- Basin = sunken plain below sea level, **floor -250 m ±50 m** (author 2026-09-14; a cracked and broken ancient seabed — supersedes the −800 ft ±200 ft figure, which it matches), rim scarp, Num Ri range on N/E rim. Four craters (depth canon, widths ~5–8.5 mi): Sil Eterna 2.10 mi, Sil Noxa 1.40, Sil Inferma 1.25, Sil Arctinis 1.20.

## Ancient orogenies (eroded, rounded, non-volcanic, craton candidates)
NW highland (~25–30°N) · S continent highland (30–38°S) · Kethara interior plateau behind B3 (~22–32°S). Craton = kimberlite/greenstone-gold/BIF hosts, and where deepest-tier illiriac is exhumed.

## Relief (canon set — v3 rebuild, area-weighted, internally consistent)
- **Land 155.29 M sq mi = 28.96%** — **R108-2 (2026-10-01): the native per-cell measure of the S12 build** (`rf1/land_area_canon_20261001_v1`; inland lakes counted as land, as R44 did; lakes 3.42 M sq mi) — +0.10% on R44, which it supersedes. *R44's line follows:*
- **Land 155.13 M sq mi = 28.9%** (2.65× Earth) — **R44-4/R44-5, measured from the drawn sheets**; supersedes 152.66 / 28.5% (and the header's 152.03 / 28.37%). The change is +1.6%, inside R23's ±3%.
- Land mean **1,849 ft**; **median 1,054 ft (area-weighted)**; **below 500 ft 33.2%**; above 10,000 ft **1.21%**.
- **Highest ground 27,641 ft** (a handful of summits placed at the illiriac ceiling on the highest ranges). **Ocean mean −3,834 m (−12,579 ft), band −3,760…−3,870 m; deepest trench −12,000 m (−39,370 ft), with three targets −12,000 / −11,800 / −11,500 m** (**R43-2 / R43-3, 2026-09-21 — author-confirmed update to this locked file**; the build-brief figures are correct and the v3 L3 build was made to them — derivation 09 realized ocean mean 3,836.5 m, deepest 11,800 m). *Superseded, do not reuse: ocean mean −11,649 ft (−3,551 m); deepest trench −31,190 ft (−9,507 m) — the latter would put Cëaroi's deepest trench shallower than Earth's −10,935 m, against the stated 5–10%-deeper intent.*
- Mountain belts (montane crest) **13.66 M sq mi (8.95% of land)**; dissected upland/foothill **24.88 M sq mi (16.3%)**.
- High saddle passes **0.31 M sq mi (0.20%)**; enclosed mountain valleys **0.25 M sq mi (0.17%)**. Lakes 2.62 M sq mi (incl. Carrand); ice cap ~~15.10 M sq mi~~ **NEEDS RE-DERIVATION (R44-5)** — that figure was keyed to a 14.4 M sq mi Polnaria. It is not rescaled here because it is not a simple ratio: it must come from the measured Polnaria plus the `glacial_overlay_20260920_v1` shares and the northern shields, at the L6/L7 climate pass.
- Relief re-derived in v3 from the clean texture-and-passes sheets (old mis-scaled rivers removed); median rose 411→1,054 as real roughness/upland was added. Glyph reading: dense stamps=high ranges, spreading=foothills/dissected upland, through-gaps=saddle passes, enclosed gaps=mtn valleys.
- *Superseded (do not reuse): pre-rebuild g9 152.07 M / mean 1,151 / median 411 / below-500 54.9% / modelled max 22,540; g6-era 148.33 M / 27.66% / mean 1,668 / median 666.*

## Peak-height chain (SETTLED)
- Ceilings: **gravity-only 25,128 ft; illiriac ×1.10 → 27,641 ft** (both under Everest 29,032).
- Highest ground now **27,641 ft** — a few summits placed at the ceiling on the highest ranges in v3 (rare; bulk of ranges far below).
- **Superseded (don't reuse):** 22,540 (pre-v3 modelled max); 17,700 (early cap, too low); 21,222 (pre-polar-rebuild max); 25,199 (stale variant of 25,128).

## Illiriac rock (see illirium doc)
**Sea cliffs stand at most 1,100 m before the rock crumbles (R107-7, 2026-10-01 — a world constant; higher drops collapse to the limit with a talus slope behind, R108-1).** 1.10× peak ceiling; steeper slopes, taller cliffs, standing canyon walls, sharper fjords → landscape reads **more angular/freshly-cut** than Earth of same age. No elevation figure changes from this beyond the ceiling.

## Named terrestrial continents — MEASURED (R108-2, 2026-10-01, native per-cell)

The S12 build's partitions (the Stage G feathered coasts), every cell's own spherical area; a continent includes its inland lakes (R44's convention). `v3_new_world/modeling/intermediates/rf1/land_area_canon_20261001_v1/land_area_canon.json`; per island: `rf1/island_areas_20261001_v2/ISLAND_AREAS.md`.

| continent | M sq mi (incl. its lakes) | R44 | change | of which lakes | its sea islands |
|---|---:|---:|---:|---:|---:|
| **Lishan & Palantine** | **35.073** | 35.05 | +0.07% | 1.766 | 2.079 |
| **Ulthwain + Arisca** | **22.250** | 22.24 | +0.04% | 0.173 | 0.978 |
| **Karas Guran** | **20.976** | 20.96 | +0.08% | 0.606 | 1.393 |
| **Ela Tarëm** | **19.147** | 19.14 | +0.04% | 0.343 | 0.598 |
| **Alturëasia** | **16.977** | 16.97 | +0.04% | 0.265 | 0.276 |
| **Kethara** | **13.021** | 13.01 | +0.09% | 0.134 | 2.430 |
| **Kal Ushar** | **7.317** | 7.31 | +0.10% | 0.136 | 0.143 |
| **Kal Torith** | **3.441** | 3.44 | +0.03% | 0.000 | 0.102 |
| **Sironia** | **1.700** | 1.70 | -0.02% | 0.000 | 0.448 |
| **Maris** | **1.665** | 1.66 | +0.31% | 0.000 | 0.015 |
| **Polnaria (S polar, ice cap)** | **4.315** | 4.33 | -0.34% | 0.000 | 0.003 |

**Continents (ten) 141.569** + their sea islands **8.464** + Polnaria **4.318** + the Farhold world islands **0.941** (Stage H outlines) = **155.29 M sq mi = 28.96%** (R44: 141.48 + 8.46 + 4.33 + 0.86 = 155.13). Lakes 3.42 M sq mi (the canon's 2.62 below predates the S12 lake lobes and feather).

## Named terrestrial continents — MEASURED (R44-4, 2026-09-21) — superseded by R108-2 (every figure within ±0.35%)

**Replaced from the drawn sheets** on the author's ruling (*"yes, replace, this was a new mapping exercise"*). Mainland areas, area-preserving measurement of the frozen partition (`rf1/land_attribution_20260921_v1.json`); islands are listed separately below, as the old list did.

| continent | M sq mi | old (v3 list) | change |
|---|---:|---:|---:|
| **Lishan & Palantine** | **35.05** | 25.0 | +40.2% |
| **Ulthwain + Arisca** | **22.24** | 16.9 | +31.6% |
| **Karas Guran** | **20.96** | 26.3 | -20.3% |
| **Ela Tarëm** | **19.14** | 13.1 | +46.1% |
| **Alturëasia** | **16.97** | 13.1 | +29.5% |
| **Kethara** | **13.01** | 20.8 | -37.4% |
| **Kal Ushar** | **7.31** | 7.5 | -2.5% |
| **Kal Torith** | **3.44** | 2.2 | +56.2% |
| **Sironia** | **1.70** | 2.2 | -22.8% |
| **Maris** | **1.66** | 2.2 | -24.3% |
| **Polnaria** (S polar, ice cap) | **4.33** | 14.4 | -69.9% |

**Mainland total 141.48** + islands of the ten sheets **8.46** + Polnaria **4.33** + world-only islands **0.86** = **155.13 M sq mi** (+1.6% on the old 152.66; inside R23's ±3%).

Character notes carried from the old list: Lishan & Palantine — NW, one mass split along B1; holds Carrand Sea + 2 lakes · Karas Guran — back-hemisphere · Ulthwain + Arisca — S, equal halves split along the Ridgeline = B6; Ulthwain W / Arisca E · Kethara — E, wettest, tropical · Ela Tarëm — far E, tropical/monsoon · Alturëasia — central-S, driest, 33% desert · Kal Ushar — N-central, N–S belt with 2 passes · Kal Torith — N shield, boreal · Maris — N shield, boreal · Sironia — N shield, boreal.

> **Why the list moved so far while the total barely did.** The old figures predate the redraw. Measured against them the ten mapped continents run **+16%** while **Polnaria runs −68%**, and the two nearly cancel (R43-5). The separate **+10.7%** the stitched raster appeared to show was **89.3% coastline-dilation artifact** in the world-frame land mask, not geography — see `rf1/land_attribution_20260921_v1.json` and the world-stitch manifest row.

## Landmarks
Carrand Sea (**~1.87 M sq mi**, Lishan-Palantine collision basin; **freshwater** (author-confirmed); **avg 700 m / max 1,500 m**; drains N via mile-wide falls; area +88% in v3 border re-analysis — flagged) · Two northern great lakes (W+E freshwater, combined **~0.36 M sq mi**, **avg 500 m / max 1,000 m**, split by a mtn isthmus, on the Carrand→ocean staircase) · S ice sheet (Polnaria, **4.33 M sq mi — R44-5, the drawn sheet is the truth; ~14.4 M was pre-redraw**, dome ~19,300 ft over bedrock, inside circumpolar current) · N shields (3 glaciated landmasses 51–79°N) · The Northern Sea Walls (ring ridges at 56°N and 75°N, crests ~2,000 ft, + meridional ridges between; partition the polar ocean into the Marisian, Torithic and Sironian seas, each ~5.5-6 M sq mi, entered over a ~1,400 ft mouth; gate 32 Sv of N overturning; nothing breaks the surface) · fjords N&S · rias.

## Open items
0c. **Updated 2026-10-01 by R108 / R107** (author-confirmed): land 155.29 M sq mi = 28.96% by the native per-cell measure (R108-2); the per-continent table above; the illiriac sea-cliff limit 1,100 m (R107-7). Lakes now measure 3.42 M sq mi against the canon's 2.62 (+31%) — a §3b item, the lake figure to be re-derived with the relief figures at the stitch.
0b. **Updated 2026-09-21 by R44** (author-confirmed): per-continent areas REPLACED from the drawn sheets (*"this was a new mapping exercise"*); Polnaria takes its measured 4.33 M sq mi (option a); world land becomes 155.13 M sq mi / 28.9%. **Derived figures now needing re-derivation, not rescaling:** the ice-cap area (was 15.10), and every *percent-of-land* in the Relief set (mountain belts 8.95%, dissected upland 16.3%, passes 0.20%, valleys 0.17%) — their absolute M sq mi stand, their shares move with the new denominator.
0. **Updated 2026-09-21 by R43** (author-confirmed): ocean mean depth and deepest trench now carry the build-brief figures (see Relief above). Land fraction is NOT changed — the stitched world's apparent +10.7% is 89.3% coastline-dilation artifact (R43-5, `rf1/land_attribution_20260921_v1.json`); the real residual is +1.1%. **But the per-continent distribution is open**: the ten mapped continents measure +16.0% against the figures below while Polnaria measures −68% (4.67 vs 14.4 M sq mi) — ADQ-27/ADQ-28.
1. **Tectonics-tab gravity: 1.215 g or retired 1.263 g?** If 1.263 → gravity ceiling ~26,100 ft, illiriac ~28,710. Only open number on physical planet.
2. **Land-fraction — RESOLVED, now v3.** L2 23.5% → L3 29.8% → pre-rebuild g9 28.4% (152.07M) → **v3 canon 28.5% (152.66M)**; <1% change (kept 95%+ geography). The old "54.9% below-500 vs 892 ft median" contradiction was a reporting bug (fixed in `g9_elev.py`).
3. Minerals/metallurgy layer unbuilt (illiriac ore concentration, currency/trade).
4. **Deltas/floodplains/discharge/rain-shadow now expressed** (v3 hydrology — see oceans doc); flood basalts + hotspot calderas still await later layers.
5. **Carrand Sea area +88% (≈1.0→1.87M)** in v3 border re-analysis — flagged for author confirmation. (Salinity RESOLVED: freshwater, author-confirmed.)

---

## v11 → v12 audit-trail addendum (2026-09-11)

**What v12 is:** the current cascade run, on the v3fix9 geography (post-Alturëasia lakes, post-Riftlands restore) with the physics-repaired L6→L9 stack. Supersedes v11 wherever they disagree.

**Physics repairs (L6 precipitation):**
- **Divergence sign-bug fixed** — moisture-convergence term now differentiates against +lat_rad, not −lat_rad. Sign of subtropical convergence corrected.
- **Seasonally-migrating PHI_SUB** — the subsidence belt now tracks with the subsolar point instead of sitting fixed at the annual-mean latitude. Widens seasonal precip range in the subtropics; pushes the wet season poleward in high summer.
- **K_CONV held at 1.43e5**, landing the global land-mean at **980.6 mm/yr** (physics-repaired cascade coasted slightly above the earlier 954 mm target; not re-tuned, since the deviation is small and every downstream layer was built on 980.6).
- **Lake radiator added** — additive moisture source at every inland-lake cell, decay length scaled by √(area / Lake Superior). Strength coefficient LAKE_RAD_STRENGTH = 0.30, calibrated so the largest Cëaroian lakes reproduce Lake-Superior-scale downwind humidity plumes.

**Geography (L1/L3, v3fix8 → v3fix9):**
- **Alturëasia four-lake package placed** — α SW (0.12 M sq mi, avg 300 m / max 500 m), β N (0.15, 450/800), γ NE (0.05, 100/200), δ SE (0.08, 200/400). Drainage rivers carved to nearest coast with natural valley geometry.
- **Riftlands restored to canon** — the −800 ft ± 200 ft blight floor and the four named craters (Sil Eterna −11 088 ft, Noxa −7 392 ft, Inferma −6 600 ft, Arctinis −6 336 ft) were accidentally flattened by an earlier hygiene sweep and are now reinstated.

**Known drifts and residuals:**
- **Karas Guran reads +12.9% wetter in v12 than v11** — traced to two independent subagent implementations of the coarse-land / distance-to-coast / elevation-gradient helpers (`land_c`, `dist_km_coast`, `dEdx`, `dEdy`) differing by a few percent in mountain-front cells, and the orographic term amplifying it. Not a physics change. The reproducibility rule in `CEAROI_MASTER_PROMPT.md` §1 (helper scripts must be saved as versioned files and referenced by name in each layer's state doc) was added in response.
- No other continent shifted by more than ~3% between v11 and v12.

**What numbers here are current, and what to check:** figures dated "v3" that predate the v11 cascade — hypsometry, land fraction, pre-physics-repair Köppen splits — stand. L6/L7/L8/L9 figures (precip, climate zones, hydrology, storms) were rerun under v12 physics; the current values live in `reference/data-archive/v12/` and its manifest, and supersede any earlier figure in this document.
