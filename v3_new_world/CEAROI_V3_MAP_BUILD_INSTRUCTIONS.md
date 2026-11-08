**1 November — GLOBAL LAND RESOLUTION CONFIRMED:** Author: “25m is a fine global limit for land. we will likely do a coarser resolution on bathymetry as details are less important.” Actual retained 25-m land remains the production standard; no 12.5-m production change. Bathymetry is likely coarser, with spacing still to be selected in its own plan. Preserve finer native GIS, accepted geography/carving/outlet and existing pilot approvals. Canonical clarification: final dated section of ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md. Existing sampling-field review remains open.

**1 November author resolution decision — ACTIVE: retained 25 m fine terrain.** Author: “Approved, use 25m for fine terrain. Prepare the revised repair plan and realistic resource limits, preserving the accepted references, carving and outlet, and fixing the placement detail loss.” This supersedes 75 m as the fine-terrain target. Retain actual 25-m data through shaping, hydrology, downstream operations, assembly and GIS/viewer export; coarser regional representations are derived products. Preserve native GIS references, all prior arrays/approvals, accepted carving/outlet and the 6–12-example/no-exact-copy contract for every terrain subclass. Resolution approval is not full rollout, final terrain acceptance or approval of newly proposed numerical limits. The revised complete-tributary scope and pending execution allowance are in the final section of ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md.

# Cëaroi v3 — Map Build & Render Instructions (all layers)

**Draft for your approval — 2026-09-16.** This is the standing method for rebuilding the v3
map chain, synthesized from the master physical prompt, the L1–L5 layer docs, the
`modeling/derivations/` and `cearoi_model/derivations/` derivations, the coast/habitability
audits, the session-lessons / rebuild-risks files, and the two extraction skills. Every rule
below is traceable to one of those. Nothing is built until you approve this and rule on the
open decisions in §Z.

---

## 0. Global conventions (apply to every layer)

**Scale (v3 chain, replaces the old 200-mi/square).** Circumference 41,029 mi (66,030 km);
113.97 mi per degree at the equator; model grid 256×120 (1.40625°/cell); equatorial cell
160.3 mi. Render grid 8192×3848 (8K) from the world map, downsampled to 481×1024 and 256×120
for the physics where compute demands it. Sub-cell coastline/terrain detail is licence; the
position and existence of features is canon and never moves (master §3).

**Governing process rules (master prompt):**
- **ASK, don't decide** on every translation choice — present the measurement, 2–4 readings,
  each one's physical implication, a recommendation. Your answer is canon; my inference is not.
- **Pre-flight before any subagent fan-out or long/wide compute** — scope, assumptions vs open
  questions, rough cost — and wait for go-ahead.
- **Show intermediaries and look at them.** Every extraction and every field is rendered and
  shown for your sign-off before anything is built on top of it.
- **Compute-locality:** bounded batch renders / re-runs / re-classifications run on your machine
  via `device_bash` (state est. time first; ask before installing a package). The cloud
  container is only for cloud-only libraries, Sonnet/Haiku fan-outs, or builds the VM can't host.
- **Backup-before-overwrite:** copy any data file to a `_pre-rerun/` sibling before regenerating;
  never discard computed data without asking.
- **Reproducibility:** every helper (land mask, spherical distance-to-coast, elevation gradients)
  is saved as a versioned named script referenced in the layer doc — two ad-hoc implementations
  drift a few % and L6 orography amplifies that to 10–15% precip drift.
- **Derivation doc + `_meta` string:** any empirical/parametric script ships a
  `derivations/NN_topic.md` written at the same time, and every data file carries a one-line
  `_meta` summary (producer + key params + canon comparison).
- **Habitability read-out** at the end of each layer (where to live / survive / die; which
  outcomes trace to a movable drawing decision). Habitability-positive drift: accept and note.
  Habitability-negative drift: flag with diagnosis + proposed fix, wait for ruling.
- **Canon precedence:** your words > planetary/layer docs > drawn maps > derived output; newest
  author statement wins and older docs get flagged, not silently reconciled.

**Sheet set per layer (author, 2026-09-16):** one global equirectangular sheet + per-continent
crops + (for seasonal variables) a 2×2 seasonal panel + **front/back hemisphere sheets** (front
0–180°E, back 180–360°E). Every thematic layer is drawn over the shared topo relief base.

**Seasonal convention (your choice, 2026-09-16): 4 snapshots + annual.** The year is 620
Earth-days ≈ 20.67 fixed 30-Earth-day months; a season ≈ 155 Earth-days. The four snapshots are
the two solstices (N-summer, S-summer) and the two equinoxes, tied to the subsolar latitude
(0° at equinox, ±24° at solstice). Annual = mean. Which layers get seasonal treatment:

| Layer | Annual | Seasonal (4) | Notes |
|---|---|---|---|
| L3 topo/bathy | ✔ | — | static |
| L4 currents | ✔ | ✔ | seasonal = equatorial counter-current, monsoon drift; needs seasonal ψ |
| L5 winds | ✔ | ✔ | ITCZ + subtropical highs + monsoon reversal migrate with subsolar point |
| L4.5 temperature | ✔ | ✔ | seasonal from subsolar insolation + continentality amplitude |
| L6 precipitation | ✔ | ✔ | ITCZ migration + monsoon by season |
| L7 Köppen | ✔ | — | one classification, derived from seasonal T/P stats |
| L8 hydrology | ✔ | ✔ (hi/lo flow) | drainage static; discharge shown at wet-season vs dry-season |
| L9 storms/hazards | ✔ | ✔ | storm tracks, monsoon, convection, blizzard risk by season |

**Data-basis rule (critical, from v23/v24):** aridity/Köppen and any rate use the **Earth-year
(360-day) precip basis**, not the Cëaroi-year (620-day) total — the Cëaroi-year total is 1.72×
larger and using it makes the planet look far wetter than it is. Report both bases in `_meta`.

**Render house style (from `render_maps_v12.py` + the v3 exemplars you supplied):**
- Every thematic layer is drawn **over the same detailed topo relief base** (hypsometric tint +
  hillshade), with the layer's data as a semi-transparent overlay or a masked recolor — so
  Köppen, precip, hydrology, storms all sit on the same readable terrain.
- Paper background `#f2efe9`; ocean flat neutral `#B4C8D7` for thematic layers (or bathymetric
  ramp for the topo sheet); coastline stroke `#1E1E1E`; graticule every 30° lon / 15° lat, thin
  black `lw≈0.3, alpha≈0.25`, aspect equal; degree labels on the frame.
- Bold continent + feature labels (`Sironia, Maris, Lishan, Palantine, Kal Ushar, Kethara,
  Kal Torith, Karas Guran, Alturëasia, Arisca, Ulthwain, Ela Tarëm, Polnaria`; plus `Carrand
  Sea, Libera Sea, Riftlands, Freshwater Great Lakes`) with a white/dark semi-transparent bbox.
- Bold title + italic subtitle; **live canon-comparison numbers baked into the title** (house
  convention, e.g. "endorheic 4.9% (canon 4.5%)").
- Deliverables per layer: **one global equirectangular sheet + per-continent crops** (bbox dict);
  seasonal variables as a **2×2 panel** (the four snapshots) plus the annual sheet. 8K render,
  saved at 2× where the v12 pixel-art upscale is wanted. A proper **Patch legend** for every
  categorical layer (Köppen, hydrology classes, storm/hazard classes) — the v12 script never
  built one; we will.

---

## 1–2. Extraction (the verification gate — L1 land/coast, L2 mountains & tectonics)

**This is where I failed last time (silent extraction). It is now a hard gate: I show you each
continent's extraction before anything is composited or built on.**

- **De-grid first** on any gridded sheet (detect the periodic lattice, inpaint) or grid lines
  read as mountain hatching. Test each sheet for a grid rather than trusting its filename.
- **Land/ocean = blue water: ocean where B−R > 15**, so grey mountain glyphs stay land (never
  B−G). Coastline is canon at cell scale, fractal within ~1 cell (rias, fjord inlets, small
  islands added; ~0.16% land↔inlet, ~0.09% shelf↔land).
- **Islands kept** (no min-blob filter that deletes archipelagos); sub-cell islets in strait
  corridors dropped per your ruling.
- **Mountains detected by full-resolution local contrast** (local brightness std), never after
  downscaling; then block-averaged to a density field. Classes from **stamp density**: dense
  contiguous coverage (>0.30 in ~12-cell window) = **range**; scattered = **foothills /
  roughness / dissected upland**; a lone stamp = **lone peak**. Split from each sheet's own
  density distribution, not a fixed constant.
- **Gaps are passes, not breaks:** link stamps into segments, close gaps up to ~140 mi, raise
  the fill to a high **col/saddle** (a pass stands well above the land on either side). Enclosed
  gaps = mountain valleys. But glyph spacing can just be brush spacing — **through-gap flanked
  by two real segments = pass; ambiguous gaps get asked, not assumed** (COAST_AUDIT §4.3).
- **Stamp drawn size = relative magnitude.** Auto per-stamp size is unreliable inside merged
  chains; where ambiguous use your stated regional ordering (heartland collision ranges high,
  northern dissected/fjord uplands low) — **and ask.**
- **Tectonics (L2), landmass-first / back-derived:** reconstruct plate boundaries to explain the
  drawn chains; a chain with no active boundary = ancient eroded orogeny (lower, rounder,
  river-dissected, non-volcanic). Collision sutures give the tall ranges; subduction arcs give a
  few volcanoes + the trenches; spreading ridges give ridge-parallel island chains; hotspot
  trails give age-graded island chains (big active → eroded → atoll/seamount). **Volcanoes only
  on subduction chains, never on collision sutures.** The **Arisca/Ulthwain B6 boundary is an
  active rift** (author-locked) — rift-flank ranges + divergence carry into L2/L3, not a collision
  suture. Cëaroi is dominantly collisional; volcanics
  and hotspots exist in **low amounts** (your 2026-09-16 ruling) — a few arcs + a few hotspot
  chains, not zero, not many. Hotspot placement is a creative canon call — I propose, you rule.
- **Freshwater on the drawn sheets** is extracted by colour-difference from the base where an
  annotated sheet exists (red = lakes/seas fill, yellow = drainage arrows, black = falls);
  elsewhere lakes are identified from the base and drainage inferred (see L8).

**Gate output shown to you:** per-continent overlay (coastline + ranges/foothills/passes/lone
peaks/lakes on the source art) and the assembled composite (coastlines + terrain classes). You
confirm or flag before L3.

---

## 3. Topography + bathymetry

**Land elevation** from the verified extraction:
- Base plains rise gently inland; **foothills/roughness** moderate; **ranges** get a crest along
  the belt medial axis, height from **tectonic setting (collision vs arc) × drawn belt
  width/density (stamp-size proxy)**, foothills skirting outside. Passes raised to high cols.
  **No per-cell random noise as a stand-in for relief.**
- **Relief ceiling & bands — LOCKED 8,424 m** (REFRESHER illiriac ceiling, 27,641 ft; illiriac
  1.10× the 1.215 g gravity-only limit). Bands rescale to this ceiling: major collision crest
  ≈8,424 m; typical collision ≈6,740; secondary ≈4,640; dissected/fjord upland ≈2,950;
  foothills/rough ≈1,680. Ordering pass < plain < mountain must hold.
- **Riftlands** (grey blight disc, Lishan NW): a **sunken land basin below sea level** — floor
  ≈ −250 m ±50 (author ruling, supersedes −800 ft), rim scarp, **Num Ri** range on N/E rim, four
  canon craters cut into the floor (Sil Eterna, Noxa, Inferma, Arctinis at their canon depths).
  This treatment was once flattened by a hygiene sweep — **explicitly preserve it through any
  re-derivation.** Basin ≈630 mi across (author ruling, supersedes ~1,000 mi).
- **Polnaria** coastline + your drawn orogeny, capped ~3,000 m ±200 (this session's ruling); ice
  dome is a climate/L9 overlay, not L3 terrain.
- **Ice is an overlay, not terrain** — reconstruct what's under each ice pixel; restrict ice
  detection to a polar belt so coastal glow isn't misread as ice.

**Bathymetry** (use the bathymetry-pitfalls skill):
- **Spherical distance metric** (KD-tree / haversine over unit-sphere coords), **not raw
  `distance_transform_edt`** on the lat/lon raster — plain EDT overcounts longitude by 1/cos(lat),
  inflating polar depths and painting phantom polar ridges. (This was one of my bugs.)
- **Shelf = smooth power-law ramp**, `depth = shelf_max·(D2coast/shelf_width)^exp`, break to
  slope then abyssal at the shelf-break — a real photic-zone shelf/reef band, **not a flat
  terrace and not a wide white halo**. Refit exp/shelf_max to the hypsometry target.
- **Abyssal plain** as a smooth broad floor at the v3 target mean depth (**2–5% deeper than
  Earth's 3,688 m ≈ 3,760–3,870 m**) — **not random mottled noise** (subtle large-scale variation
  only). **3 trenches at −12,000 / −11,800 / −11,500 m** (5–10% deeper than Earth's deepest), at
  subduction/arc margins.
- **Mid-ocean ridges** as coherent swells with a **latitude-scaled (1/cos φ) kernel — subtle and
  irregular, never literal sine waves**; any ridge-ceiling formula restricted to ridge cells only
  (or it floors the whole ocean).
- **Libera Sea** = a natural shallow warm shelf sea (Caribbean-like, W between Lishan/Palantine
  and Arisca/Ulthwain, roughly lon <46°, lat −16 to +22°, −90 to −650 m) shaped by real coast and
  depth — **not a painted ellipse**.
- **Tropical reef shelves** (|lat| <24°, within a few cells offshore, −10 to −70 m). **The Sill**
  and **Northern Sea Walls** are bathymetry only (submarine ridges gating northern overturning) —
  never on surface sheets. **Deep separations you specified stay deep** — verify continent
  isolation by 8-connected flood-fill of sub-threshold-depth cells.

**Render (topo, the relief base for all layers):** hypsometric land ramp (green→tan→brown→white)
+ bathymetric ocean ramp (deep navy→pale blue) via `TwoSlopeNorm(vcenter=0)`, **plus hillshade**
(`matplotlib.colors.LightSource(azdeg=315, altdeg=45)`, `blend_mode='soft'`, ~0.4–0.6 blend) —
this is what turns scattered range cells into readable coherent mountains and is **the piece the
prior code lacks and I must add**. Contours (land 1,500 ft / sea 3,000 ft optional). Graticule,
labels, legend, title with land-fraction/hypsometry numbers. Global sheet + per-continent crops.

---

## 4. Ocean currents (annual + seasonal)

- **Barotropic Stommel vorticity balance** `r∇²ψ + β∂ψ/∂x = curl(τ)/ρ`, solved on a coarse grid
  (≈656×1312) with direct sparse LU, upsampled — raw iterative solvers fail (24-order matrix) and
  full-res OOMs the VM. **Island rule (Godfrey 1989): every landmass/island gets its own ψ
  constant** (net-torque-vanishes closure), or circumpolar/throughflow is forbidden.
- Wind stress from the L5 pressure field first (denser air 1.435 kg/m³ scales stress).
  **Depth-dependent bottom drag** r=R_b/H (constant-r over-damps interior 2×). Circumpolar current
  needs **parameterized channel/form-drag braking** or it runs away (~2,800 Sv).
- **1.5-layer reduced-gravity** post-process (LPS) converts ψ to thermocline depth h and a
  concentrated surface velocity: `h² = h₀² + 2f ψ/g'`, h₀≈318 m (derived), `g'(φ)` latitude-varying
  (0.024–0.065), ocean T floored at seawater freezing −1.9 °C, h clipped [100,1500] m; **outcrop
  where h²≤0 is the real subpolar front — flag it, don't clip-and-hide.** **Two Ekman velocities
  kept separate:** skin drift (2.5% wind, for surface-speed maps) vs layer-mean transport M/h (for
  heat advection) — conflating them was a major v12 bug.
- **Features to render:** subtropical + subpolar gyres (≈2× Earth from weak β, wide basins);
  warm western-boundary currents (Palantine "Gulf Stream" +3 °C, Kethara +2.9, a third +2.8);
  equatorial drifts; **5 cold eastern-boundary upwelling margins** (−2.7 to −3.3 °C, drive coastal
  aridity); the Austral circumpolar current (≈200–232 Sv through the 939-mi strait at lon 38.5°);
  **no northern circumpolar current** (northern land closes every circle) — closed N subpolar
  gyres + the Sea-Walls-enclosed Marisian/Torithic/Sironian seas with ~32 Sv overturning.
- **Annual vs seasonal:** the current model is presently annual-mean only. **Seasonal (4
  snapshots) requires driving ψ with the seasonal wind field** — the equatorial counter-current
  appears in the summer hemisphere; monsoon-driven coastal drifts reverse. This is a build-out
  step (seasonal τ → seasonal ψ), flagged in the derivations as not yet delivered.
- **Overturning caveat:** a barotropic + 1.5-layer model structurally cannot make the Norway-style
  northern warming — do **not** tune gyre/sill constants to force it; the northern coastal warmth
  is delivered by the Sea-Walls overflow parameterization (absolute coastal temps ≈9.5–11.3 °C
  annual), not by anomaly-chasing.
- **Render:** streamlines / arrows colored by speed over the topo+bathy base; warm currents warm
  tint, cold-upwelling margins cool tint; gyre ψ contours; Sv labels on major currents; annual
  sheet + 2×2 seasonal panel.

---

## 5. Winds (annual + seasonal)

- **Pressure-balance derivation** (chosen over direct Hadley prescription for realistic curl
  asymmetry): `p = p_zonal(φ) + p_thermal(x,y)`; momentum `r_a·u − f·v = −(1/ρ)∂p/∂x`, etc.
  (geostrophic at midlat, cross-isobar near equator). Zonal breakpoints (|lat|,hPa):
  (0,−1)(10,+2)(25,+12)(40,+12)(55,−18)(70,−18)(90,−2), amplitudes 1.17–1.5× Earth for the weaker
  Coriolis; thermal anomaly from continent T deviation (scale 0.3, clip ±20 K, Gaussian σ≈400 km).
  **Gaussian-smooth before differencing and hard-clip curl** (piecewise-linear p makes spiky curl).
- **Belts (v3):** Hadley terminus 21.3°, subtropical high 25.3°, polar front 58°, ITCZ mean +3°.
  Trades / calm subtropics / westerlies (strongest 35–50°) / polar easterlies. Denser air raises
  wind stress at fixed speed. Broader, slower, straighter systems than Earth (28-h day, 1.65× R).
- **Seasonal (4 snapshots):** ITCZ + subtropical highs + monsoon low migrate with the subsolar
  point (ITCZ to +22.2° / −16.2° at solstices, 0° at equinox); the summer-hemisphere continental
  thermal low draws the **monsoon** onshore. Note the current L5 field is annual-repeated — true
  seasonal winds are the build-out (seasonal pressure → seasonal wind), and they feed both L4
  seasonal currents and L6 seasonal precip.
- **Render:** streamlines/barbs colored by speed over the base; belt boundaries + ITCZ line
  marked; pressure-anomaly shading optional; annual sheet + 2×2 seasonal panel showing the belt
  migration and monsoon onset/retreat.

---

## 4.5 / 6 / 7. Temperature → Precipitation → Köppen

**Temperature (EBM 2-D).** `S(φ)(1−α) = A + B·T − D d/dx[(1−x²)dT/dx]`, B=2.09. v3: obliquity 24°,
S₀=1304 W/m² (0.958×), **latitude-dependent transport** D≈0.42 deep tropics → 0.88 midlat (warms
the equator for rainforest while preserving the comfortable band), A bisected to the canon global
mean **13.9 °C** (= airless −21.3 °C + 1.05× Earth's 33.4 K greenhouse). Smooth-ramp ice-albedo
(0.29→0.50, center −2 °C). 2-D field = zonal EBM − **6.5 °C/km lapse × elevation** + maritime
high-latitude warming (excluded over glaciated Polnaria). **Seasonal (4 snapshots):** half-amplitude
`Ah = f(lat)·continentality·1.2` (small in the deep tropics — ramp only past ~12° — large in
continental interiors; the 1.2 is the 155-day season), from the subsolar insolation;
`T_season = T_ann ± subsolar-driven anomaly`. Elevation lapse and land/sea contrast applied per
season. (Full dynamical seasonal integration is a later refinement; parametric amplitude is
adequate for Köppen.)

**Precipitation.** Zonal base (ITCZ peak / subtropical trough / midlat storm track / subpolar /
baseline) placed on the L5 belts, × geographic factors: **moisture advection** (upwind fetch with
a continental recycling floor — Cëaroi levers: L_MOIST 2400 km, MOIST_FLOOR 0.42), **orographic**
(windward uplift / leeward shadow from L3 along the wind; denser air carries ~16% more moisture),
**ITCZ enhancement**, **subsidence** (subtropical highs, migrating seasonally with the subsolar
point — not fixed at annual mean), **monsoon** (asymmetric: summer moist-convection gate
A≈1.9–2.0 self-amplifying, winter dry A≈0.6; keyed to local-equilibrium land−sea ΔT, decaying
inland; MONS_REACH 2800 km), **coastal-current** (warm coasts wetter, cold-upwelling coasts
drier), **lake effect**. **Seasonal (4 snapshots):** ITCZ migration + monsoon per season; keep
each season's field. **Basis rule: Köppen uses the Earth-year (360-day) precip total.** Habitability
levers are biased toward low-desert (your standing preference) and each must be logged.

**Köppen.** Standard thresholds — A (T_cold≥18), B (arid, `P < 20·T_ann + 280·f_summer`; BW if
<½ threshold, BS below full), C (−3≤T_cold<18, T_warm≥10), D (T_cold<−3, T_warm≥10), E (T_warm<10);
second letter s/w/f from the seasonal precip fields (dry-summer / dry-winter / no dry season) using
**30-day months**; third letter a/b/c/d by warm-month count and T_warm. Thresholds stay Earth-
standard (they track vegetation physics, not planetary physics). **Render every layer over the
topo base**; Köppen as the standard categorical palette with a full Patch legend; temperature and
precip as their ramps (annual sheet + 2×2 seasonal panels). **Target (author-locked): v3
low-desert / continental-heavy with more rainforest — true desert (BW) above 0.5% but below 3%
of land; maximize comfortable temperate; push tropics/rainforest up. Old canon %s superseded.**

---

## 8. Hydrology (after precipitation)

- **Runoff (Budyko-Fu):** `Q = P·(1 − φ(P/PET))`, parametric PET, `runoff_frac` clipped [0,0.7].
- **Flow routing: full-resolution pysheds** (fill_depressions → resolve_flats → flowdir D8 →
  accumulation weighted by local discharge) — the invest-upfront choice for km-scale rivers. Runs
  ~8 min full-res (~1.5–2 GB), fits the VM; **run it on your machine** per compute-locality.
- **Rivers by discharge (line weight = stream order):** L1≥5, L2≥50, L3≥500, L4≥5000,
  L5≥50000 m³/s. Deltas where a ≥L3 river meets ocean; floodplains on low-gradient major-river
  cells.
- **Lakes & drainage:** large freshwater bodies drain to the nearest coast via carved valleys.
  **Endorheic basins** (interior minima that don't reach the ocean) washed ochre; **salt-lake
  playas** where endorheic & P<400 mm. Canon endorheic target ≈4.5% of land.
- **Below-map-scale connections (author rule, general):** where a river/channel/connection is
  marked on an **overlay** but not on the base map, it is a real feature below Inkarnate's minimum
  draw scale — **topography + hydrology create it in the direction the overlay indicates**; where
  no overlay marking exists, route by the **nearest-coast rule**.
- **Lishan special (canon override):** the **Carrand Sea is the central dominant freshwater
  body**, standing above sea level, fed by glacier/snowmelt. It connects to the **northern Great
  Lakes** via large (drawn) water systems, and to the **western lake** via a **broad river valley
  below map scale** (marked on the overlay → create it per the rule above). It drains **north over
  the falls** (step-drop staircase, mile-wide, ~41.5–44.3°N/51.9–53.1°E); SW of the falls fresh,
  NE brackish→ocean. It is **not ocean** (excluded from the marine solver). Lake count follows the
  drawn + overlaid set; total area measured off the annotated sheet and reported (not forced to a
  prior canon number).
- **Seasonal:** drainage network is static; show **wet-season vs dry-season discharge** on the
  hi/lo panels (monsoon rivers swell, endorheic/playa expand-contract).
- **Render:** river network weighted by discharge over muted hillshaded relief; freshwater lakes
  dark blue, endorheic ochre, playa pale yellow, deltas accented; legend + discharge scale bar;
  global sheet + per-continent crops + wet/dry seasonal panel.

---

## 9. Storms & weather hazards (annual + seasonal) — the final layer

Prior L9 (v12/v13) exists but is **stale and partly contradicted by newer canon** — rebuild on v3.
- **Governing character (canon):** slow rotation (28-h day) + large radius → **broad, slow,
  straight-tracked systems; few tight violent centres; a depression sits ~2 days.** This shapes
  every hazard map.
- **Tropical cyclones (author-locked: Cëaroi HAS them):** genesis where warmest-month SST >
  26.5 °C, |lat| >5°, over ocean. Compute frequency, intensity and location from the v3 SST + wind
  shear + ITCZ/monsoon — do not suppress them; report where and how many.
- **Monsoon domain:** land where wet/dry precip ratio >5 and wet month >200 mm — map the monsoon
  regions and their onset/retreat by season (the L6 monsoon term already localizes these).
- **Storm-track / baroclinic zones:** proxy from the normalized meridional temperature-gradient
  magnitude per season (real eddy-resolving is out of scope) — the mid-latitude westerly storm
  belts, strongest in each hemisphere's winter. **Blizzards** where winter storm-track intersects
  sub-freezing continental/high-elevation land. **Thunderstorms/convection:** a convective index
  from warm-season T×P over land (ITCZ, monsoon interiors, summer mid-latitude continents).
  **Tornado-favorable zones:** where strong seasonal low-level thermal/moisture contrast meets the
  westerly shear belt (summer continental interiors leeward of ranges) — a qualitative flag, not a
  resolved model.
- **Seasonal (4 snapshots):** each hazard shown by season (ITCZ/monsoon convection in the summer
  hemisphere; storm tracks/blizzards in the winter hemisphere).
- **Render:** convective-intensity fill (pale→yellow→orange→red→maroon) over the base; monsoon
  domain as a purple boundary outline; storm-track density contours; TC-genesis (if any) tinted
  over ocean; hazard legend; annual sheet + 2×2 seasonal panel.

---

## Z. Decisions — RESOLVED by author 2026-09-16 (now canon for the v3 rebuild)

1. **Peak elevation ceiling = 8,424 m** (REFRESHER illiriac ceiling, 27,641 ft). Locked. Relief
   bands rescale to this ceiling (major collision crest ≈8,424 m, and proportionally below).
2. **Bathymetry = v3 numbers.** Mean ocean depth ≈3,760–3,870 m (2–5% deeper than Earth);
   deepest ≈−12,000 m; 3 trenches (−12,000 / −11,800 / −11,500 m) at subduction/arc margins.
3. **Carrand Sea system.** The **Carrand Sea is the central dominant freshwater body.** It is
   connected: to the **northern Great Lakes** via large water systems (drawn), and to the
   **western lake** via a **broad river valley that is below map scale** (marked on the overlay,
   not the base). **GENERAL RULE (author):** where a river/channel connection is marked on an
   *overlay* but not the base map, it is a real feature below Inkarnate's minimum draw scale —
   **topography + hydrology must create it in the direction the overlay indicates; where no
   overlay marking exists, use the nearest-coast rule.** Carrand drains **north over the falls**
   to the ocean (freshwater SW of the falls, brackish→ocean NE). Lake count follows the drawn +
   overlaid set (Carrand + northern Great Lakes + western lake …). Area measured off the
   annotated sheet and reported, not forced to a prior number.
4. **Köppen target = the v3 low-desert / continental-heavy direction, with more rainforest.**
   Concrete desert target: **true desert (BW) above 0.5% but below 3% of land** (not ~0.1%).
   Maximize comfortable temperate + push rainforest/tropics up; keep the cool green continental
   character. Old canon %s (A24/B42/…) are superseded.
5. **Cëaroi HAS tropical cyclones.** Frequency, intensity, and location fall out of the layers
   below (warmest-month SST, wind shear, ITCZ/monsoon) — compute them, don't suppress them.
6. **B6 = active rift** (Arisca/Ulthwain divide). Carry rift-flank ranges + divergence into
   L2/L3; it is not a collision suture.
7. **Sheet layout:** per layer — **one global equirectangular sheet + per-continent crops +
   (for seasonal variables) a 2×2 seasonal panel + front/back hemisphere sheets.** Front =
   0–180°E, back = 180–360°E.

---

*Nothing gets built until you approve this document and rule on §Z. Then the order is: verify
extraction (gate) → L3 topo/bathy → L4 currents → L5 winds → L4.5 temperature → L6 precipitation
→ L7 Köppen → L8 hydrology → L9 storms, each shown for sign-off, each on the shared relief base.*
