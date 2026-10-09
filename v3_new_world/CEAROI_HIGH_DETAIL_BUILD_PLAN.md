# Cëaroi v3 — High-Detail Build Plan: L0–L9 + Renders + Globe

**v1.0 — 2026-09-16. Master execution plan for the v3 high-detail rebuild.**
Architected at Opus level for execution by Opus (planning/validation/physics) and Sonnet
(mechanical fan-out) sessions. Read alongside — not instead of — the operating law and the
detailed method docs it references:

- `prompts/CEAROI_MASTER_PROMPT_physical.md` — the law. Every rule there binds every phase here.
- `v3_new_world/CEAROI_V3_CONSTANTS.md` — the numbers (ceiling **8,424 m**, tilt **24° provisional**).
- `v3_new_world/CEAROI_L3_EXTRACTION_HANDOFF.md` — the detailed method for Phases A–C.
- `v3_new_world/CEAROI_L3_LESSONS_LEARNED.md` — mistakes not to repeat.
- `v3_new_world/modeling/derivations/10_render_engine.md` — the render engine (style **C** locked).
- `guidelines/` — per-layer physics/method docs (L0–L9), plus the project skills
  (energy-balance, hadley-cell, ocean-gyre, precipitation-aridity, koppen, hydrology-biome,
  storms-and-variability, spherical-geometry, handdrawn-map-extraction, map-to-globe).
- Project memory: `project_cearoi_map`, `project_cearoi_layers`, `feedback_debugging_patterns`.

## 0. Author decisions locked 2026-09-16 (this plan's governing choices)

1. **Climate physics grid: 1024×481** (~64 km at equator; same grid as the hires DEM downsample).
   Consumable fields are then downscaled onto the per-continent native frames (Phase E).
2. **Seasonal axis: 16 phases**, 4 per season, anchored to solstices/equinoxes (~33 local days
   each). All monthly-class fields, L9 storms, the query tool, and the globe season slider use it.
3. **Globe v1 ships all four overlay families**: Climate (T/P/Köppen), Dynamics (winds/currents),
   Weather (storms/snow/sea-ice), Hydrology (rivers/basins) — plus base relief, graticule, pins +
   great-circle distance.
4. **Local VM has the full stack** (installed 2026-09-16, `pip --user`): scipy 1.15.3,
   numba 0.67.0 (+llvmlite 0.49), pysheds 0.5 (+rasterio/pyproj/scikit-image), with
   Pillow 12.3.0 and cv2 5.0.0 already present. Compute-locality now applies to *everything*
   bounded: terrain, erosion, hydrology, physics solves, rendering. The cloud container is for
   subagent fan-outs and cloud-only steps. Local VM ceiling: **3.9 GB RAM / 2 CPU / 180 s per
   device_bash call** — chunk long jobs into resumable steps; row-tile anything at 8K.

**Standing v3 rules that bite hardest here:** no inherited fields (the 256×120 climate sketch in
`modeling/climate/` informed the renderer's style A and is *prior art only* — every L4–L9 field is
re-derived at 1024×481); render-and-look at every layer; run outer loops to convergence and report
per-pass movement; ASK-DON'T-DECIDE (registry in §9); habitability read-out ends every layer;
habitability-drift protocol; backup-before-overwrite; `_meta` on every npz; derivation doc ships
*with* each empirical script; visual sign-off gates on extraction and erosion.

## 1. Architecture: three data planes

```
P0 SOURCE ART      Review/*.png — 8K flat no-grid sheets (11 continents + world), annotated LP sheet
      │  Phase A: extraction at native res (RF1)
P1 DETAIL PLANE    per-continent native frames (~8192 px; Ela Tarëm reduce=2):
                   masks (land/ranges/foot/lakes/pass [+ LP rift/drain/falls]) + cont_elev_<slug>.npy
                   → stitched global E 8192×3848 + bathymetry + Polnaria  (Phases B–C)
      │  area-weighted downsample (masks by majority/fraction)
P2 PHYSICS PLANE   1024×481 global equirect, ±84.375° — L4–L9 + diagnostics, 16 phases  (Phase D)
      │  Phase E: downscale (lapse rate, orographic, coastal) back onto P1 frames
P3 CONSUMPTION     per-continent climate packs + query_location v3 + render engine + globe textures
                   (Phases E–G)
```

The principle from the lessons doc governs: **detail lives in the data (P1), physics lives at the
resolution it's honest at (P2), and everything user-facing consumes P3.** Never render or answer a
query from P2 directly when a P3 product exists; never claim P1-scale precision for a P2 quantity.

Latitude frame: all planes cover ±84.375°. The EBM runs on its own 1-D grid to the true poles;
the south cap is Polnaria (prebuilt `polnaria_elev_hires`); the north cap has nothing drawn —
fill is an ASK (§9-A2) before the globe texture is padded to ±90°.

## 2. Phase A — native-resolution extraction (the accuracy baseline)

Method: `CEAROI_L3_EXTRACTION_HANDOFF.md` §1 (B−R>15 land test, full-res local-contrast mountains,
density classes, enclosed-water rule, LP falls-channel rule, Riftlands −250 m dry basin). Current
RF2 masks are the reference implementation; this phase re-runs at **RF1 native** so coastlines,
stamps, lakes and rivers carry full source detail.

- **A1 (Opus):** RF1 extraction of **LP** + one dissimilar continent (recommend Alturëasia — arid,
  15° rotation). Overlay renders on source art → **author visual sign-off (hard gate)**.
- **A2 (Sonnet fan-out, after A1 sign-off):** remaining 9 continents, one subagent each, using the
  exact A1 script (`continent_extract_rf1.py`, versioned). Each returns its overlay PNG + cited
  stats; Opus spot-checks vs A1 acceptance numbers; author sign-off per continent (batched fine).
- **A3:** re-verify registration at RF1 (transforms in `registration_all.json` / `rotate_fits.json`
  are geometric and reusable — confirm IoU holds at native scale; do NOT re-run unconstrained fits).
- Memory-safety: an 8K RGB sheet is ~800 MB as float; process in uint8, tile the local-contrast
  pass in row bands, keep masks as uint8/bool. Ela Tarëm (10496×16384) at reduce=2.

**Acceptance:** per-continent land fraction within ~1% of RF2 value; no dropped archipelagos; LP
freshwater system reproduces the falls-channel topology; overlays signed off.

## 3. Phase B — per-continent high-detail elevation

Method: handoff §2 (plains → cluster-density crests with author's regional ordering → grassfire
piedmont flow with √2 diagonals → cliffs → carve) with the §4 erosion upgrade, now unblocked by
local numba:

- Droplet hydraulic erosion (numba kernel, ~11 M droplets ≈ 1.5 min/continent measured) from a
  rougher ridged base, brush radius 2–3, multiple passes, eroding piedmont flanks too.
- Then a **stream-power pass** (fill → D8 → accumulation → incise) to pull trunk valleys into
  continuous dendritic networks.
- Relief bands per `CEAROI_V3_CONSTANTS.md` (8,424 / 6,740 / 4,640 / 2,950 / 1,680 m); northern
  shields + LP north of 55°N capped at the 2,950 m dissected band (author ordering).
- Riftlands: floor −250 m, rim scarp, Sil pits at canon depths, land-below-sea-level mask carried.
  (The stale "flat 450 m" line in `CEAROI_L3_TOPOGRAPHY.md` gets corrected — §9-A6.)

- **B1 (Opus):** tune on **LP** until it reads clean dendritic against the four references →
  **author sign-off (hard gate)**. Ship `modeling/derivations/11_continent_elevation.md` with the
  script (constants table, sensitivity, alternatives) — not retroactively.
- **B2 (Sonnet fan-out):** 10-continent rollout at frozen settings (~2 min each local). Per-continent
  hypsometry table + relief render returned for Opus spot-check.

**Acceptance:** ceiling respected (max ≤ 8,424 m, crest cells reach their band); hypsometry
plains-heavy per design; passes survive as cols (check against `*_pass` masks); no isolated-bump or
diamond artifacts; erosion texture dendritic not granular at 1:1 zoom.

## 4. Phase C — stitch, bathymetry, global assembly

Method: handoff §3. Outputs are the project's master physical dataset:

- **C1 stitch:** place each `cont_elev_<slug>.npy` via saved reflect/rotation/scale/bbox transforms
  onto the world grid; global E at **8192×3848 float32** (working, local disk) + float16 tiled
  archive; merge Polnaria (capped ~3,200 m).
- **C2 bathymetry:** spherical KD-tree distance-to-coast (never raster EDT); power-law shelf with
  noise-varied width; slope → abyssal (area-mean target 3,760–3,870 m); 3 trenches
  (−12,000/−11,800/−11,500 m) at the L2 arc margins; coherent irregular ridge system; hotspot
  seamount chains; fracture zones; feathered shallow-warm Libera Sea; **submarine Sill bar at
  ~60°N/100°E** + Northern Sea Wall; reef shelves. Riftlands protected by the land mask.
- **C3 physics downsample:** area-weighted 1024×481 elevation + land/lake fraction + feature masks
  → the P2 grid. Save as the single versioned input set for Phase D (`p2_base_v1.npz`, `_meta`).
- **C4:** hypsometry + ocean-stats validation table; world relief render (style C, cloud or tiled
  local); **habitability read-out on the physical geography** (§2b: where the land is, what the
  relief implies, which outcomes trace to drawing decisions).

**Acceptance:** land % ≈ 27.7–29.4 (canon window); ocean mean in target band; deepest −12,000 m;
Sill bar present and gating; global render passes the look test.

## 5. Phase D — the L4–L9 physics chain (1024×481 × 16 phases)

The heart of the build. Opus-led throughout; Sonnet only for embarrassingly parallel per-phase or
per-region computation with sourcing inline. Every step: dimensional analysis in comments before
any PDE (units bugs are the #1 recurring cost), sign-flip check on latitude derivatives, figures
rendered and *looked at*, habitability read-out, drift flags per the bias rule.

**D0 — seasonal insolation + EBM (re-derived).** Analytic daylength/zenith for 24° obliquity,
620-day year, 16 phases; 1-D EBM to convergence with smooth ice-albedo (D and A re-derived; the
sketch's D(x) latitude-dependent transport and its 13.9 °C mean are *hypotheses to retest*, cited
as prior art, not inherited). 2-D T field built per phase from the EBM + continentality + elevation
lapse — **derived on this grid, this version** (v17/v18 inheritance failure must not recur).
→ **TILT SWEEP GATE (§9-A1):** run 22°/24°/26° through EBM+L6-lite; criterion: maximize
comfortable C+D land fraction, minimize BW; present all values and the trade-off, author locks tilt.

**D1 — L4 ocean.** Stommel–Munk barotropic solve on the P2 ocean (sparse LU; ~0.35 M ocean
unknowns — seconds), Munk viscosity re-derived for Cëaroi; 1.5-layer reduced-gravity thermocline
(h₀=350 m, g′=0.036 starting values); Ekman surface drift; ACC through the circumpolar seaway;
SST feedback at **α=0.3**, iterated with per-pass movement reported until ΔT converges (<0.5 °C);
q_ocean-class statistics checked for representativeness before use. Check: Sill delivers its warm
plume (design intent overrides Earth-analog — drift-negative if it vanishes).

**D2 — L5 winds, 16 phases.** Pressure-balance derivation (piecewise-linear zonal p + thermal
continentality, 400 km smoothing, curl clipping), stationary belts + migrating tropical zone.
Hadley terminus ≈ **21°** annual-mean (φ_H ∝ 1/(Ω·a) — radius-dominated compression), summer edge
→ ~39°: validate the belt structure against this before tuning anything. RHO_A = **1.435**.

**D3 — L6 precipitation, 16 phases.** Parametric+physics hybrid (P_base(lat,phase) × oceanicity ×
orographic × ITCZ ± subsidence × lake radiator), now with orography *resolved* at 64 km — the
orographic and shadow terms act on real ridges, not parametrized bumps. ITCZ migration per D2.
Ocean-to-land warmth advection (Gaussian plume, σ≈1,200 km, α≈0.85 starting values) feeds the
2-D T field before L7. Any calibration sweep on a constant: ASK first (range, criterion,
resolution — the A=30→60 mistake does not repeat).

**D4 — L7 Köppen.** Standard thresholds computed from the 16-phase T/P (warmest/coldest phase,
seasonality fractions from phase sums — the month→phase adaptation documented in the derivation
doc); lapse-rate correction from P2 elevation. Validate against the **v3 design goal** (maximize
comfortable oceanic + humid-continental land, minimize BW, keep savannah/tropics; global mean
~13.9 °C) — v2 canon band fractions are context, not the target. Six-point Sill test panel must
deliver Dfb/Dfc.

**D5 — L8 hydrology (the km-scale layer).** Runs on **P1 per-continent native frames** — drainage
never crosses ocean, so per-continent is exact, and this is what makes "the river through village
X" answerable. pysheds (or the proven engine `hydrology.py` D8 stack, numba-fast) per continent:
fill → D8 → accumulation weighted by **downscaled Budyko-Fu runoff** (from D3 P and PET, Phase-E
downscaler) → river network extraction as **vector polylines with discharge class** + basins +
lake in/outflows (lakes finally drain). Outputs both raster and vector; the vector set feeds the
renderer and the globe. Sonnet fan-out per continent after Opus validates LP.

**D6 — L9 storms, 16 phases.** Per the storms-and-variability skill + guideline doc: TC genesis
(SST>26 °C analog adjusted for Cëaroi, shear proxy), storm tracks from the eddy belts, monsoon
domains, tornado-favorable zones, polar-vortex behavior over Polnaria/the northern shields,
ENSO/IOD-analog interannual modes (named, with amplitude), thunderstorm-day climatology.
Cëaroi factors: 0.855× Coriolis (broader, ~17% larger systems), 1.435 kg/m³ air (more force per
wind speed — flag §2a material/impact questions where storms meet structures), 33-local-day phases.

**D7 — derived diagnostics, 16 phases.** RH, snow cover, sea-ice edge, cloudiness, growing season,
frost days, DTR. These complete the query tool and the globe Weather family.

**D8 — canon + convergence audit.** One outer pass of the full chain (SST → winds → precip →
T) with per-pass deltas reported and the contraction ratio stated; full drift-flag table;
`CEAROI_L4..L9` state docs + derivation docs 12–18; habitability read-out **per continent**
(the §2b full treatment — where people live, what kills, what traces to drawing decisions).

**Storage:** 16-phase P2 field ≈ 1 MB float16 → full stack O(200–400 MB) npz on local disk;
`_pre-rerun/` before any overwrite; monthly at P2 res only (downscale on demand).

## 6. Phase E — downscaling layer + query tool v3

A single versioned module (`downscale.py` + derivation doc) that maps any P2 field onto a P1
frame: bilinear base + **elevation lapse** (T: 6.5 K/km environmental — flagged unverified for
1.15 atm, §2a), **orographic/aspect precip modifier** (slope×wind dot product at native ridges),
**coastal-distance modifiers** (maritime damping of DTR/seasonal amplitude). This is the one place
render, query, and globe all get their fine-grained climate from — never three ad-hoc versions.

`query_location_v3.py LAT LON [PHASE]`: reads P1 elevation/masks + P2 fields through the
downscaler + L8 vectors (nearest river/basin/discharge) → 30+ field JSON incl. analytic
daylength. Acceptance: spot-check panel of 8 known locations (Sill pair, Riftlands, Carrand,
Marisian coast, Alturëasia interior, Ela Tarëm tropics, Polnaria edge) reads sane and matches the
layer docs.

## 7. Phase F — render engine completion (arbitrary-resolution images)

Engine: `modeling/render/` (core/terrain/hydrology/styles/render/validate). House style **C**;
A/B remain alternates. Work items, in order:

1. **Row-tile the terrain stage** (3.46 GB peak at 3200 px measured vs 3.9 GB VM) — required for
   8K world and continent sheets locally. Tile with overlap ≥ the largest filter kernel; assert
   seam-free by differencing overlap bands (validate.py check).
2. **Feed real data:** swap the DEM source to the Phase-C global E (and per-continent native E for
   continent/region crops — P1 data, not upsampled P2); protect passes via `*_pass` masks
   (behavior ruling §9-A4); replace provisional drainage with **L8 vectors + runoff-weighted
   incision** (D5) — deletes known-limitations #1/#3/#4 in `10_render_engine.md`.
3. **LAEA continent projection** for continent sheets (equidistant-cylindrical stays for world and
   small regions).
4. **Seasonal styling:** snow line / sea ice / vegetation tint by phase from D7 (style C stays
   relief-first; a `--phase` flag tints, never repaints).
5. **Atlas deliverable (Sonnet fan-out once 1–4 land):** world 8192; 11 continents at native LAEA
   (~4–6K); 4 showcase regions (LP heart, the Sill coast, Riftlands, one tropical archipelago) at
   1–3 km/px. Every JPG ships its `.json` sidecar; provisional-rivers caption dropped once L8 is in.

The CLI (`render.py --region <name|bbox> --width N --styles C [--phase k]`) *is* the
"arbitrary resolution" deliverable: any future session or Tyler request renders any window at any
width from the same data, cached and reproducible (fixed seed).

## 8. Phase G — the 3D globe artifact

Published with the Artifact tool as a **multi-file artifact** (page + textures as supporting
files; budget: ≤16 MB page, ≤15 MB/binary file, ≤64 MB/version total, ≤255 files — fits all four
families). Method per the map-to-globe skill; specifics:

- **Base:** style-C world relief resampled to 4096×2048 equirect JPEG q85 (~3–4 MB), **padded
  ±84.375° → ±90°** (south: Polnaria render; north: §9-A2 ruling) — never stretched. Antimeridian
  seam and pole pixels checked at 1:1 before publish.
- **Overlay textures** (equirect 2:1, sized to content): Köppen 2048×1024 PNG (hard boundaries);
  T and P per phase 1024×512 (16×2 files, ~150 KB each); winds + currents per phase as
  pre-rendered streamline/arrow textures 1024×512; storms/snow/sea-ice per phase 1024×512
  composite. Budget ≈ 25–40 MB. Loaded lazily per selected layer+phase (plain `<img>` →
  `THREE.Texture`), so first paint stays fast.
- **Vectors:** L8 rivers (discharge-thresholded, lat/lon polylines) + basins as JSON files, drawn
  as line meshes at small radius offset (no z-fighting); graticule likewise.
- **Scene:** Three.js UMD + OrbitControls pinned from cdnjs; `MeshBasicMaterial` (pre-shaded art —
  no real-time light); explicit background both themes; thin Fresnel atmosphere rim (§9-A5).
- **UI:** layer toggles + opacity, 16-step season slider labeled by season/phase (naming §9-A3),
  coordinate readout (raycast; verified against Riftlands and the Sill before ship), **pin drop**:
  click to place, name, list; distances via haversine on **R = 10,509 km** shown km + mi;
  optional polyline arc drawn between selected pins. Pins persist per-viewer in localStorage
  (try/catch-wrapped); if Tyler wants pins shared across viewers/devices, upgrade via an Artifact
  state capability in v2 (load `artifact-capabilities` then).
- Record the artifact URL in `project_cearoi_layers` + the state doc; later sessions **update the
  same URL** (read-then-republish), never fork a new one.

**Acceptance:** globe reads correctly at pole/seam; readout matches 3 known landmarks; a
Sill-to-Riftlands pin pair returns the great-circle distance the constants doc implies
(113.97 mi/° equator sanity anchor); all toggles work with storage blocked; total ≤ 64 MB.

## 9. ASK registry (open author rulings) and gates

Rulings needed at the marked points — each presented with readings + implications per §2:

- **A1 Tilt sweep** (D0 gate): sweep 22°/24°/26° (1° refinement optional), criterion = max
  comfortable C+D land / min BW at fixed 13.9 °C target. Confirm range+criterion before running.
- **A2 North polar cap** (C4/G): nothing is drawn above 84.375°N. Candidate readings: open ocean
  with seasonal pack ice (recommended — matches the circumpolar-north geography); permanent ice
  cap; small undrawn land. Affects EBM albedo, L4 gyres' northern closure, globe texture.
- **A3 Phase naming** (D0/G): 16 phases need labels — in-world calendar names if canon has them,
  else "Early/Mid/Late/Turn of <season>". Cosmetic but user-facing everywhere.
- **A4 Pass protection** (F2): how strongly rendered massifs must yield at drawn passes — carve to
  the col band always, or only where the stipple→massif merge closed a drawn gap.
- **A5 Globe cosmetics** (G): atmosphere rim on/off, graticule spacing, day/night terminator (would
  require a lit material variant — recommend off for v1).
- **A6 Riftlands doc contradiction** (B): DEM holds −250 m (author-locked); `CEAROI_L3_TOPOGRAPHY.md`
  still says "flat 450 m" — confirm doc fix, no data change.

**Hard gates (work stops for sign-off):** A1-extraction overlays (LP + Alturëasia) · per-continent
extraction overlays · B1 LP erosion look · tilt lock · D8 drift-flag review · atlas style check on
first world sheet · globe v1 before URL is treated as canonical.

## 10. Session and agent orchestration

| Session | Content | Model split |
|---|---|---|
| S1 | Phase A1 + B1 (LP native extraction + erosion tuning) → two sign-off gates | Opus; Haiku for stat tables |
| S2 | A2/A3 + B2 fan-outs, then C1–C4 | Opus validates; Sonnet ×9–10 continents |
| S3 | D0–D2 (+ tilt gate), start D3 | Opus |
| S4 | D3–D4, E downscaler + query v3 | Opus; Sonnet for per-phase batch runs |
| S5 | D5 (LP validate → fan-out) + D6–D8 | Opus; Sonnet ×10 hydrology |
| S6 | F1–F5 render completion + atlas | Opus tunes; Sonnet atlas fan-out |
| S7 | G globe build + publish | Opus (page) + Sonnet (texture batch) |

Compute honesty (calibration rule): every listed computation is **minutes-scale** on the local VM
(extraction ~1–3 min/continent tiled; erosion ~2 min; L4 solve seconds; 16-phase L6 ~minutes;
per-continent D8 ~1–5 min; 8K tiled render ~10–20 min). Nothing here justifies an "hours" estimate
except full-atlas batch renders. State expected time before each local job anyway.

Subagent law (master prompt §1): subagents produce, Opus ratifies; all output carries inline
sourcing; pre-flight checkpoint posted before every fan-out; no subagent writes canon.

## 11. Provenance and storage

- New derivation docs due: `11_continent_elevation`, `12_seasonal_ebm`, `13_l4_ocean`,
  `14_l5_winds`, `15_l6_precip`, `16_l7_koppen_16phase`, `17_l8_hydrology`, `18_l9_storms`,
  `19_downscaler`, plus updates to `10_render_engine`. Written *with* their scripts.
- Every npz: `_meta` string. Every overwrite: `_pre-rerun/` copy first. Data generated locally
  stays local (no staging round-trips); cloud-generated deliverables commit back beside their
  sources; >20 MB commits go as float16 tiles or stay local-generated.
- End of each session: update the layer state docs + `project_cearoi_layers` memory + this plan's
  §12 scoreboard; new operating rules go into the master prompt, not folklore.

## 12. Scoreboard (update in place)

| Phase | Status | Gate passed |
|---|---|---|
| A native extraction | not started | — |
| B continent elevation | not started | — |
| C stitch + bathymetry | not started | — |
| D0–D8 physics chain | not started | — |
| E downscale + query | not started | — |
| F render engine + atlas | F0 done (style C engine v2.1) | style pick ✓ |
| G globe artifact | not started | — |

*Plan author: Fable-level architecture session, 2026-09-16. Supersedes nothing; extends
`CEAROI_L3_EXTRACTION_HANDOFF.md` from an L3 plan to the full L0–L9 + deliverables build.*
