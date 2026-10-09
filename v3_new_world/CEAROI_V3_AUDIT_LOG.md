# Cëaroi v3 — Audit Log

Running chronological record of every decision, calculation, and step in the v3
overhaul. Newest entries at the bottom of each day. This is scaffolding: never
trimmed for tidiness.

---

## 2026-09-16 — Session start: v3 overhaul kickoff

### Scope confirmed with Tyler
- v2 is set aside. Fresh start from new canon maps in `Review\`.
- Re-infer tectonics, topography, bathymetry; full L0–L9 rebuild.
- Geography redrawn to fix desertification (land rebalanced).
- Goals and most canon points unchanged.

### Clarifications answered by Tyler
- **Constants:** PROJECT_AND_GOALS.md values authoritative (radius 6,530 mi,
  1.215 g, 28-hr day, 620 Earth-day year).
- **Map frame:** single sheet, ~170 mi/cell, near-pole coverage confirmed.
- **Ela Tarëm:** files 1 = grid, 2 = no-grid (a pair, not halves).
- **Canon lore:** prior lore still valid for surviving features.

### Grid analysis (world map)
- Autocorrelation on `Cëaroi New World Map Grid.png` (8192 × 3848).
- 32-pixel period in both axes, confirmed across latitude strips y = 0.2–0.65.
- 8192 / 32 = **256 cells wide**; 3848 / 32 ≈ **120 cells tall**.
- Equirectangular: 360° longitude × 168.75° latitude (±84.375°).
- 1.40625° per cell → 160.3 mi per cell E-W and N-S at the equator.

### L0 constants derived
- Full derivation run (see `CEAROI_V3_CONSTANTS.md`).
- Mass 3.306× Earth; mean density 4,062 kg/m³ (0.74× Earth).
- Ω = 6.233 × 10⁻⁵ rad/s (0.855× Earth) → Coriolis 0.855× Earth at all lat;
  weather systems ~17% broader than Earth equivalents.

### Star correction (Tyler, mid-session)
- Old star (F7.4V, 1.149 M☉, 1.743 L☉) gave insolation 0.785× Earth — **wrong**,
  too cold. Tyler supplied updated canon Worldsmith figures.
- **New star Anas:** F5.6V, 1.220 M☉, 1.120 R☉, 2.215 L☉, 6658 K, age 3.2 Gyr.
- Recomputed: semi-major axis 1.520 AU, insolation **1,304 W/m² (0.958× Earth)**.
- Stefan–Boltzmann cross-check: R²(T/T☉)⁴ = 2.221 L☉ vs stated 2.215 — consistent.
- Planet sits inside rough habitable zone (1.42–2.04 AU).

### Atmosphere (canon Worldsmith sheet)
- Pressure 1.15 atm; density 1.435 kg/m³ (1.171× Earth); greenhouse 1.05.
- Composition: N₂ 77.74% / O₂ 21.25% / Ar 0.95% / CO₂ 0.0565%.
- **CONFLICT LOGGED:** goals doc says air "1.5× dense"; sheet says 1.171×.
  Using sheet values as primary (most recent, internally consistent). Awaiting
  Tyler's ruling before freezing wind-stress/drag physics.

### FLAG (habitability, toward cold)
- Crude equilibrium T with greenhouse 1.05: ~264.5 K (−8.7 °C) global mean at
  albedo 0.30. That is glacial. Earth's greenhouse factor is ~1.13, not 1.05.
- **Diagnosis:** the 1.05 factor may be defined differently on the Worldsmith
  sheet than a simple T-multiplier, OR the blackbody estimate ignores ocean heat
  transport and latent effects that the EBM will capture. Not a bug yet.
- **Proposal:** carry the flag to the L4/EBM stage; if the EBM also lands cold,
  revisit the greenhouse treatment with Tyler. Do not tune now.

### Documents created (this session)
- `README_v3.md`, `CEAROI_V3_CONSTANTS.md`, `CEAROI_V3_MAP_INVENTORY.md`,
  `CEAROI_V3_AUDIT_LOG.md`, plus `v3/` folder tree.

### Decisions (Tyler, mid-session)
- **Air density:** Worldsmith sheet authoritative — 1.435 kg/m³ / 1.15 atm. Goals-doc "1.5×" superseded. Flag closed.
- **Axial tilt:** derive a recommendation (see below); provisional until locked at climate stage.
- **Grey disc on NW continent = Riftlands** (canon geological feature: flat cracked plain + four Sil crater-canyons).

### GOAL CLARIFIED (Tyler) — supersedes the old "subtropical planet" framing
Maximize COMFORTABLE habitable land by northern-European / northern-North-American
standards (oceanic + humid-continental, ~40–60°). Minimize true deserts. Keep
sweeping savannahs and tropics. Global mean ~1 °C cooler than Earth (~13.9 °C).
The old "half of land within 25°" design target is DEAD — it described v2 geography.

### L1 world masks — built and verified
- Land/ocean/ice from `Cëaroi New World Map no grid.png`, 256×120 grid.
- Palette measured: ocean (142,171,180), land (151,167,77); no ice drawn (Polnaria
  painted as land — ice is a climate outcome).
- **Area-weighted land: 27.67%** (Earth ~29%).
- Land distribution: within 25° = 24.2% (was ~50% in v2!); within 40° = 51.2%;
  poleward of 40° = 48.8% (Earth-like). Peak land 40–50° (25%), big 30–40° bloc (21%).
- **Land-vs-latitude curve has a MINIMUM at 20–30° (desert band) and PEAK at 40–50°**
  → geography itself minimizes desert surface and maximizes temperate land. The redraw
  achieved its purpose. See `layers/CEAROI_L1_MAP_ANALYSIS.md`.
- Mask verified visually: mountains correctly retained as land; grey-mountain-vs-sea
  trap did not bite on world sheet. For continent close-ups, use colour-distance method.

### Axial tilt — recommendation (re-grounded on real v3 land)
- Old rationale (widen tropics to match "half land within 25°") is void — only 24%
  of land is within 25° now.
- The world is temperate-heavy; comfort is the priority. Levers: tilt sets monsoon
  reach (anti-desert for the 30–40° bloc) vs seasonal extremity (comfort cost at 40–60°,
  already amplified by the 620-day year).
- **Provisional 24°** to proceed with tilt-independent layers (L2 tectonics, L3
  topography). **Lock empirically at the climate stage** by running candidate tilts
  (~22°/24°/26°) through the EBM + precip model and choosing the one that maximizes
  comfortable-land fraction and minimizes true-desert fraction. Non-lazy, model-driven.

### Next steps
- Register each 8K continental close-up to the world grid (colour-distance method).
- Per continent: mountain stamp density → ranges; scattered stamps → foothills/rough
  country; lone peaks; gaps between stamp-segments → saddle passes (flag for winds +
  topography); freshwater lakes; drainage to nearest coast via river valleys.
- Then L2 tectonic inference from the assembled mountain patterns.

## 2026-09-16 (cont.) — LP refinements + generalized extractor

- **Lishan & Palantine finalized:** Riftlands disc detected (grey-flat region, ~870 cells);
  7 saddle passes (gaps flanked by ≥2 substantial range segments); registered by
  Riftlands anchor + coastline fit → lon ~23–110°E, lat ~0–78°N (coarse, ~90 mi median).
- **Relief ceiling recomputed** for 1.215g with illirium 1.10× boost: max peak 8,011 m
  (26,286 ft), higher than v2 (lower gravity). L3 relief bands recorded in constants.
- **Stamp size = relative magnitude (Tyler):** north fjord ranges low, central collision
  ranges high. Automated per-stamp size unreliable here → use author's regional ordering.
- **Generalized extractor** `continent_extract.py` built and tested on Maris (heavy-mountain).
  **KEY FIX:** land/ocean must use **B-R > 15** (blue water), NOT B-G — grey mountain stamps
  satisfy B-G's ocean test and, on dense-mountain continents, whole cells flip to "ocean"
  → false inland lakes over the mountains. B-R keeps grey mountains as land. Maris: 16.4%
  ranges, one real SW lake, 10 passes. Extractor now generalizes across mountain densities.
- **Reconcile later:** LP and the world L1 mask used B-G; re-run with B-R for a consistent
  composite (LP results were visually validated so low-risk; world land fraction may shift slightly).

## 2026-09-16 (cont.) — Global registration + composite

- **World L1 mask reconciled to B-R:** 28.56% land (was 27.65% B-G; +0.9pp, grey mountains reclaimed). Land-by-latitude essentially unchanged.
- **All 11 continents registered** to the 256×120 world grid by optimal shape-assignment, then **Tyler corrected the correspondence** (the redraw repositioned continents vs old canon):
  - LP → NW (Riftlands anchor); Kethara → lon 239–291°E lat 20–77°N; Sironia → lon 322–346°E lat 53–79°N; Maris → lon 122–146°E lat 52–80°N; Kal Torith → lon 186–219°E lat 45–84°N; **Karas Guran → SOUTH, lon 211–292°E lat −65 to −10°N** (was "eastern" in old canon — moved); Kal Ushar, Arisca+Ulthwain, Alturëasia, Ela Tarëm as auto-placed. Details in registration_all.json.
  - Lesson: auto shape-IoU + Hungarian assignment mis-slotted 5 continents (similar shapes, and old canon positions void after redraw). ASK-DON'T-DECIDE resolved it — Tyler gave the correspondence.
- **Global terrain composite built** (global_feature_map.npy: 0 ocean/1 land/2 foothills/3 ranges/4 lake/5 Riftlands). Cos-weighted over land: ranges 4.7%, foothills 0.8%, lakes 0.9%. Fine features (passes, small foothills) are coarsened at world-grid scale — detail lives in per-continent masks. See renders/global_composite.png.
- NEXT: L2 tectonic inference (plate boundaries from the assembled mountain belts), then L3 topography with the 8,011 m ceiling + relief bands.

## 2026-09-16 (cont.) — Faithful coastline-warped composite (Tyler chose option B)

- Replaced bbox-stretch placement with **per-continent ICP similarity fit** (scale+rotation+
  translation) of each close-up coastline onto its assigned world-landmass coastline, at
  1024×481. Coastline residual median 3.8 px (~1.3 cells); per-continent 2.2–8.6 px (higher
  where the coast was redrawn). Features rasterized via the fitted transform, masked to the
  world landmass, downsampled to 256×120 (global_feature_map.npy) with a hi-res version kept
  (global_feature_hires.npy). Fits in faithful_fits.json. Render: renders/global_faithful.png.
- Continents now follow their true drawn coastlines; mountains/lakes sit in proper positions.
- NEXT: L2 tectonics (plate boundaries / range typing) then L3 topography.

## 2026-09-16 (cont.) — REGISTRATION FIX (Tyler caught rotation/scale errors)

Tyler: interior LP ranges undersized, roughness missed, ALL island mountains dropped, and
mountains misdetected on Maris/Kal Torith/Kethara/Alturëasia/Karas Guran. Root cause: the
close-up zooms are at inconsistent grid scale AND shown at different rotations (some) vs the
world map — my earlier coastline-NN ICP found "shrink-inside" false minima.
- **Fix:** area-matched scale + IoU scoring + rotation(15°)/reflection search per continent.
  Result (reflect=False all; rotation): LP 0°, Maris 90°, Kethara 15°, Karas Guran 30°,
  Kal Ushar 0°, Arisca+Ulthwain 0°, Alturëasia 15°, Sironia 45°, Kal Torith 330°, Ela Tarëm 0°.
  IoU 0.70–0.91 (median 0.82). LP=0° confirms the Riftlands anchor was right.
- **Composite rebuilt** with these transforms applied to feature masks; features placed on ALL
  land in each continent's region (islands now included). Ranges 15.7% land (was 4.7% broken),
  foothills 4.9%. global_feature_map.npy / _hires.npy overwritten.
- LESSON (reusable): hand-drawn close-ups can be rotated/reflected/rescaled vs the world map;
  register by area-matched IoU with rotation+reflection search, NOT coastline-NN (shrink-cheat).
- STILL TODO: verify placements with Tyler; re-check LP extraction completeness (roughness);
  rebuild L3 on corrected features; new bathymetry spec (below).

### Bathymetry spec (Tyler 2026-09-16, for L3/L4 redo)
Deeper-than-Earth average ocean with lots of floor variety. Broad continental shelves that drop
off SLOWLY. Large reefs. Some deep trenches; ridges where they make sense. The **Libera Sea**
(between Lishan/Palantine and Ulthwain/Arisca, on the WEST side) is SHALLOW and WARM like the
Caribbean. Island arcs: lower average seafloor BETWEEN the arc islands (back-arc basin), dropping
off outside the chain bounds.
