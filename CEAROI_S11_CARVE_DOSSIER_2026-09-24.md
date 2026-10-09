# S11 high-detail carve: analysis dossier and questions (2026-09-24)

**Authority:** the author's S11 brief (handoff head) and today's instruction: *"analyze their findings and
recommendations … finalize the topology with the high detail dendritic and fractal patterns seen in natural
geography … Ask questions of me as you plan and execute."* This is the master-prompt §3a step: search → analyse →
report → **wait**. **Nothing is built.** No generation, freeze, canon or pointer changed. The only new files are
this dossier, the ADQ batch-2 rows, and read-only probe plates in `Review/overlays and ai output/S11_carve_probe_v1/`.

**Documents analysed:** `CEAROI_S10_COMPLETE_RECORD_2026-09-23.md`, `CEAROI_S11_HANDOFF_2026-09-23.md`,
`AUTHOR_DECISION_QUEUE.md`, `ChatGPT/environmental_gap_audit_20260923/AUDIT.md` (+ the terrain/hydrology reviewer),
`ChatGPT/map_style_synthesis_20260923/STYLE_GUIDE.md` + `styles_v1.json` + the Colorado previews, the master
physical prompt, the current-state manifest, rulings R15/R22/R23/R25/R28/R29/R32/R35/R40/R78/R81, the high-detail
build plan, the terrain-detail proposal rev 2, the exception ledger, the operator/engine/render/geometry libraries,
the L8 p2d products, and all 88 images in `Review/3rd party Reference images/` (the 41 topo/bathy images through the
Codex contact sheets; the 47 thematic images through new contact sheets, §6).

---

## 1. What the four documents say (and what I hold against source)

| document | what it establishes | held against source |
|---|---|---|
| S10 complete record | Production = R71-2 / freeze v16 + pass-1 L8. Pass 2 (levers A–D) complete, EXPERIMENT status, wetter than the Earth anchor (runoff 0.50, B 17.5%, 55–70° band ~3× Earth), 10 deficit great lakes. Method rules that bind S11: one lever, null regression, tracked runs one at a time, plates before tables, host instability → bit-exact re-runs. | consistent with the registry, the manifest ⭐ box and the p2d reports (ET p2d: runoff ratio 0.514, endorheic 5.0%, 1,636 lakes level-pool routed, 0 unconverged) |
| S11 handoff §1 | The carve = valleys under the L8 rivers (hydraulic geometry by Q and Strahler), lake beds, the Riftlands floor, optional deltas/fans, fine fabric. Gate: *"routing on the carved field must give back the same rivers."* Cosmetic class undefined (ADQ-54); profiles deferred since R15-10 (ADQ-55). Stitch stale for LP. | **the gate as written cannot be the gate** — see §2: on every plain the L8 rivers are parallel combs *because* the surface is a plane; a carve that gives the reference look must change those rivers |
| ADQ-53…59 | the S11 questions; none answered | unchanged; batch 2 below refines 54/55 and adds 60–66 |
| Codex environmental audit | G01–G08 verified/known defects; G09–G29 methods/data gaps; §8 data contract (four named surfaces: approved elevation, routing-conditioned, physical bed, **cosmetic illustration relief**); step order A→G (preserve → repair → reconcile → local support → variability → ecology → atlas) | **G01 VERIFIED at source:** `c1_l5_winds_v7.py` l.220 defines `interior = tanh(d_coast/900)` (land factor), l.265 **redefines** `interior = sub & ~eastland & ~westland` (an ocean-only subtropical mask), l.283–290 multiply the seasonal and annual land terms by that mask, then `np.where(land, …)` → both land thermal terms are identically zero. The adopted winds carry no land–sea seasonal pressure mechanism. **G02 plausible at source:** l.316–318 apply one fixed rotation (`ekman_turn_deg`) in both hemispheres; a single sign cannot turn toward low pressure in both. Needs the synthetic-gradient fixture to settle the sign. **G03 confirmed:** the ET p2d report records `p0_kPa 101.3` against the authored 1.15 atm. G04–G08 not re-verified today. |
| Codex style synthesis | three render styles (Living Atlas / Sculpted Copper & Teal / Prismatic Survey), exact palettes, a sound array-to-image recipe (metric gradients, three-scale masked shading, fixed transfer, tiling halos, contours from the field). It is art direction; no renderer exists. | correct that `cearoi_render_v1.hillshade01` normalises per image at the 1/99 percentiles — **the probe plates in §2 use it, so a 0.1 m corduroy on a flat plain shows at full contrast; read the numbers, not the contrast** |

**Where the audit and the handoff disagree, and my read.** The audit puts "repair demonstrated defects" (its step B) before any downstream extension; the handoff schedules carve → preserve → L9 → maps → globe with tuning "later". The carve does not depend on the wind or PET defects (its valley *network* is terrain-driven; only valley *width/depth scaling* reads Q, and that scaling is a mechanical re-run). The maps' climate overlays do depend on them. So: carve now on a tagged provisional state (ADQ-53c), and make G01–G04 the first item of pass 3 (ADQ-65). The audit's §8 contract is adopted into the carve design (§3): every surface is named, and the globe/route/query declares which one it samples.

---

## 2. The finding that changes the plan: the current sheets are much further from the reference character than the record implies

Read-only probe (`S11_carve_probe_v1/`, script archived in `scripts/_s11_patchers/carve_gap_probe_v1.py`): the heights of record (LP `heights_v16_20260923_v12`, ET `heights_v14_20260921_v2`) rendered at 1:1 (512 px) and at 4× (2,048 px) in mountain / plain / coast / Riftlands-floor windows, with the p2d L8 river classes overlaid, beside native crops of the six R28 reference maps (`probe_reference_crops.png`).

**Band relief (RMS of the Gaussian band-pass, metres) and drainage density on the 1:1 windows:**

| window | 2–6 km | 6–15 km | 15–40 km | L8 class≥1 density (km/km²) | what the plate shows |
|---|---|---|---|---|---|
| LP mountain (3300,2600) | 21 | 33 | 111 | 0.036 | flat-topped massif "plateaus" with scalloped skirts; a faint fabric on the flanks; no valleys; the plain beside them is featureless and its rivers are a parallel comb |
| LP plain (4800,5200) | 6 | 6 | 10 | 0.011 | the R23-2 elevated-plateau patch reads as a radial "scallop-shell" striation (the fabric operator on a circular ramp); the kron/block raster is visible; comb rivers |
| LP coast (5600,1200) | 5 | 10 | 39 | 0.064 | islands are smooth blobs; the lone mountain is a smooth cone |
| LP Riftlands floor (2900,5350) | 15 | 20 | 30 | 0.022 | low-frequency bumps with a strong grid moiré; the floor rivers run in **straight orthogonal/diagonal lines** (the derivation-43 defect) |
| ET mountain (5200,3890) | 31 | 63 | 227 | 0.022 | the best window: real ridge-spur-ravine dissection at 1:1; massif tops still smooth domes |
| ET plain (2600,2000) | **0.1** | **0.1** | **0.5** | 0.066 | a planar coast-distance ramp with visible **pie-slice facet seams**; rivers are perfectly parallel diagonals; the visible corduroy is sub-metre (percentile-normalised) |
| ET coast (1200,1400) | 0.3 | 0.3 | 0.6 | 0.109 | same: facets, zero relief, comb rivers |

For orientation only (to be measured on a DEM analogue before any band is fixed, proposal §1.1 caveat): alpine
valley-to-ridge relief over 5–10 km is of order 1,000 m; Appalachian ridge-and-valley 300–500 m; Kansas-class
plains 30–100 m over 10–40 km with complete low-amplitude drainage veining. **The plains of record carry
0.1–6 m; the mountain interiors 20–110 m.** The v14 recipe's own gate numbers say the same thing: LP valley cut
mean 6.8 m / p90 24.1 m (derivation 25) — invisible at any map scale.

**What this means.**
1. The author-approved v13/v14 macro-form (coastlines, range placement, envelopes, lakes, channels, R40) is
   good and stands. Everything *inside* a range or a plain is, at 1:1, a ramp or a plateau.
2. The reference character (S1–S8) cannot be added as "valleys under the existing rivers": on the plains there
   is nothing to organise a river network, so L8's D8 rivers are combs by construction. The carve has to create
   the relief that organises the network, and the network must then be **re-derived on the carved surface**.
3. Therefore the handoff's gate ("same rivers") is replaced by: **the carved surface, re-routed, must preserve
   every authored/ruled hydrographic fact bit-exactly** (protected beds, lake rings and ports, ET-61, the Carrand
   falls, the Riftlands divide/falls/aquifers, breached valleys) **and must change everything else toward
   dendritic**: branching statistics, sinuosity, drainage density measured against the reference bands (the
   F5 metric suite in `cearoi_f5_metrics_v1`).
4. That makes the carve **physical for L8** whatever it is called. Which is ADQ-60.

---

## 3. What "cosmetic" should mean (proposal for ADQ-54 → ADQ-60)

Adopt the audit's four named surfaces, each a tracked generation:

| surface | generation | who reads it | rule |
|---|---|---|---|
| approved physical elevation | v14/v16 (unchanged, kept) | history; the null regression | never modified |
| **detail carve (heights v17)** | `heights_v17_carve_<date>_vN`, native resolution, all 11 sheets | **L8 stage B (re-routed), the stitch v2, the maps, the globe, the query** | derived deterministically from v14/v16 + seeds + the climate runoff; protections bit-exact; beds only descend; floors lift ≤ 8 m off-protected (as `op_floor` already does); the 50-km climate-cell mean elevation conserved to a measured tolerance, reported |
| routing-conditioned surface | `F_filled` in each L8 product | L8 only | unchanged role |
| lake beds | `lake_bed_<date>_v1` (separate field) | maps/globe only (lake-bathymetry view) | render-only until a hydraulic use is asked for; routing needs level surfaces (R11/R12, L8 reservoirs) |
| **cosmetic fabric** | computed at render time for the 707 m pyramid and the 1:1 continent images | renderer only | strictly **below the native pixel** (sub-km octaves), seeded, clamped so no class boundary or coastline moves; **never persisted into heights of record** — so by construction it cannot change routing |

**Why not render-only (handoff option a).** The map's rivers would then be either L8's combs (contradicting the
carved valleys beside them) or a second river set routed on the cosmetic surface — two truths, which R51-5
("maps, sheets, globe and query answer identically") and audit G12/§8 forbid.

**Why L4–L7 are not re-run for the carve.** L6 reads elevation from the air2d climate grid (656×1312, ~50 km;
`c1_l6_precip_v10.py` l.181) and smooths it further for the orographic slopes (l.248–257); L8 stage B lapses
temperature in 50 m bands from the climate cell's elevation (`c1_l8_route_sheet_v16.py` l.571–590). A carve that
conserves each climate cell's mean elevation to within a few metres changes none of those inputs materially. The
delta is measured and reported, not assumed; the rebuilt stitch is what pass 3 consumes anyway.

---

## 4. The carve as I would build it (for discussion; the pilot decides the numbers)

**Toolkit that exists** (`scripts/`): `cearoi_operators_v1` (`op_fabric`, `op_carve` graph-constrained dendritic
dissection, `op_floor`, `op_ridge`, `op_cone`), `cearoi_erosion_v4.erode()` (DT-repaired kernels; 21.5 s per warm
step on LP), `cearoi_noise_v1`, `cearoi_seeds_v1`, `cearoi_f5_metrics_v1` (band relief, branching, ridge
continuity), `cearoi_channels_v1` (R25-4 meanders), `cearoi_sheet_geom_v2`, `cearoi_render_v1`. Measured today:
fill + steepest receivers + accumulation on a 2,048² window runs in well under a second (numba); a full sheet is
seconds per pass.

**What is missing:** a *runoff-weighted, multi-scale, province-recipe* dissection driver at native resolution
(the v14 recipe ran one weak pass); plains **pre-relief** (rivers cannot branch on a plane); valley
cross-sections by order; the Riftlands floor meander; the stitch v2; the L8 re-route; the gates.

**Steps (each a tracked producer; pilot on LP + Ela Tarëm first, R21/R37 pattern):**

1. **Freeze the inputs**: v14/v16 heights, partitions, protection masks (channel beds, lake rings, ports, craters,
   coasts, R78-2 band), districts v10, OP-STRUCT direction fields, the p2c/p2d runoff, seeds.
2. **Plains pre-relief (ADQ-62)**: seeded, mean-zero, multi-octave fractal relief on quiet classes only,
   amplitude ±10–30 m at 5–60 km, gated off protected cells and off the ±3 px lake/coast margins. Purpose: a
   surface that routes dendritically. The facet seams become divides (physically fine) and are broken up visually.
3. **Routing-weighted dissection**: fill (drain mode, marine depressions untouched) → steepest receivers →
   accumulation weighted by native runoff (`runoff_mm_yr` from the L8 product, or re-derived) → carve depth and
   width by accumulation *and* province (mountain V; plateau-edge canyon; plains trough + floodplain), tiers by
   Strahler order, feathered heads; iterate erode() steps with the F5 metrics measured per step against the
   target bands, stopping when the argued band stops moving (master prompt §1). R24's 8–12% crest magnitude
   emerges from dissection, never from smoothing (R28).
4. **Ridge coherence** (`op_ridge`, no new summits; envelopes authoritative) and **slope fabric** (`op_fabric`,
   S1, physical wavelengths) inside mountain provinces; trellis fabric from OP-STRUCT where districts say folded.
5. **Valley floors** (`op_floor`) and **the R25-4 meanders realised in the bed**, not only in the routing copy.
6. **Riftlands**: meandering floor channels toward the four aquifer windows and the R80 falls notches at sites
   1/2/4, inside the R78-2 band; canyon walls (R35-1) and the Sil floors (R40-2) bit-exact.
7. **Deltas / fans (ADQ-64)** at class-4/5 mouths and steep fronts, geometry only, declared as heuristics.
8. **Lake beds (ADQ-63)** as a separate field.
9. **Gates** (all hard): protection bit-exact; authored courses downhill-connected; envelopes zero exceedance;
   climate-cell mean delta ≤ tolerance; no realised bed rises (derivation 25); F5 band relief inside the target
   band per province; quiet controls stay quiet; exception ledger row for anything dramatic (R32-3).
10. **Plates**: fixed-light 1:1 + 4× + long profiles at the R21 anchor sites and the probe windows, before/after
    and reference side-by-side; the three ADQ-55 amplitude candidates on the same frozen windows.
11. **Rollout** to the nine sheets at the signed-off settings → **stitch v2** (`c1_world_stitch_v2`, LP v16
    lineage + the carve) → connectivity + Titha datum rechecks → **L8 stage B re-route on all eleven** on the
    chosen climate state → registry, set-aside register, preservation routine.

**Compute (calibrated, not guessed):** one recipe pass ≈ 20–40 engine steps ≈ 8–15 min per LP-size sheet; eleven
sheets ≈ 2–3 h wall, sequential tracked runs; L8 stage B ≈ 2.5 min (ET) to ~10 min (LP) per sheet; stitch minutes.
The pilot plates for ADQ-55 are the long pole (three candidates × two sheets ≈ 1–1.5 h plus review).

---

## 5. Binding rules carried unchanged

Authored ceilings and lone tiers (R22); Sil floors exact (R40-2); R78-2 band and everything outside it
bit-identical except where carved; coastal cliffs (R23-3); ±3% variance on authored numbers (R23-1); lake
surfaces level (R11/R12); protected-bed carryover (derivation 25); channel naturalness (R25-4); dendritic
creation not smoothing (R28); no global smoothing (R29); exceptional geography stays exceptional (R32-3, the
ledger); tracked runs, one at a time, new versions never in-place edits, null regression for every new code path,
preservation routine at the end of every block (R73-1, handoff reflexes 1–5).

---

## 6. The thematic-layer style references (the 8 subfolders, reviewed today)

The Codex study covered only `topography and bathymetry` (41 images). The other eight subfolders (47 images) set the
style for the high-detail *layer* maps. Contact sheets: `S11_carve_probe_v1/contact_<layer>.jpg`. My reading, for
confirmation (ADQ-66):

| layer folder | images | what to carry into the layer map |
|---|---|---|
| Hydrology (6) | Oregon and Washington "hydrological map" posters (Strahler-width white/blue on a dark field), Canada drainage lines, two US river maps, California relief + water | **a standalone hydrology sheet**: every L8 reach drawn at Strahler/discharge width, light on a dark (or blue-on-paper) field, no relief; plus the usual rivers-over-relief on the atlas sheets |
| Köppen (4) | Beck et al. 2018 world/Asia/US maps | the **standard Beck palette** (Af…EF), hard class boundaries, class legend; US-style crop shows how it reads over relief |
| Ocean currents (6) | classic warm-red/cold-blue arrow charts; the earth.nullschool streamline texture; Gulf of Maine regional circulation on isobaths; Mediterranean eddy field | **two products**: a schematic arrow chart (warm/cold, named currents) and a streamline texture from ψ for the globe; regional plates draw currents *with* isobaths (R30-2 BREF-09 format) |
| Temperature (6) | China June map (banded multihue + isotherm labels), Australia daily anomaly panels, US now-vs-2060 seasonal strips, world mean-T ramp, NOAA January normals, "peak summer date" categorical | **smooth multihue ramp + labelled isotherms** for the phase sheets; a **2×2 seasonal strip** (house rule) and anomaly/diagnostic panels in a diverging ramp; a categorical "timing" map (date of peak) is a good L9/comfort product |
| Winds (6) | nullschool globe and equirectangular streamlines; US mean wind speed (categorical multihue); Global Wind Atlas; Britannica pressure/storm-track chart; jet-stream ribbon map | **streamline texture over a speed ramp** for the phase sheets and the globe; the **Britannica pressure-contour + storm-track arrows** style for the L5/L9 synoptic sheet |
| Ecology overlay (6) | Canada ecozones, Bailey ecoregion provinces, LANDFIRE vegetation, CEC North America ecoregions, two world biome maps | **muted categorical province palette with thin black boundaries** (Bailey/CEC style); this is an L10+ product on the physical base, reserved for the setting track |
| Precipitation (8) | NOAA contoured multihue (inches), PRISM banded mm, California precipitation *over shaded relief*, two global % change maps (diverging), month-of-maximum categorical, TerraClimate ramp | **banded multihue with contours over relief** (the California example is exactly the house "thematic over relief base"); a **month/phase-of-maximum** categorical sheet; diverging ramps only for deltas between passes |
| Storm map (5) | cyclone genesis zones + track arrows (two versions), tornado-report dots, Britannica cyclone tracks with frequency bars, thunderstorm-days contours | **zones + arrows for genesis/tracks (susceptibility, not frequency)**, contoured thunderstorm-day proxy, a dotted/heat layer for the convective index; labels must say "propensity", per audit G20 |

Common thread across all eight: thematic colour sits on a **quiet relief base**, categorical layers use **thin
boundaries and a real legend**, and seasonal products are shown as **panels**, which is already the house rule in
the build instructions (l.72–79).

---

## 7. Questions for the author (ADQ batch 2; recommendations first)

See `AUTHOR_DECISION_QUEUE.md` rows **ADQ-60…66**. In one line each:

- **ADQ-60** (refines 54): the carve is a **physical detail generation v17 + sub-pixel cosmetic fabric**, with L8
  re-routed and L4–L7 held (recommended); or render-only; or physical with a full L4–L8 re-run now.
- **ADQ-61**: the 1:1 visual target per province, from `probe_reference_crops.png`: mountains Alps vs Washington;
  plains Alabama vs Kansas; trellis PA where OP-STRUCT says folded.
- **ADQ-55** (unchanged ask, now scheduled): three amplitude/profile candidates on the pilot plates.
- **ADQ-62**: plains pre-relief and the facet seams.
- **ADQ-63**: lake beds as a separate render-only field, or not in S11.
- **ADQ-64**: deltas/fans in S11 or not.
- **ADQ-65**: carve on the pass-2 provisional state (ADQ-53c) with G01–G04 as the first pass-3 item, or repair
  first.
- **ADQ-66**: confirm the thematic style reading (§6) and pick the base style (Living Atlas for the atlas; Copper
  & Teal for relief plates; Prismatic for elevation/drainage inspection).
- **ADQ-53, ADQ-57a** stand as queued.

Nothing runs until these are answered; the pilot pre-flight (scope, cost, sheets) is posted before the first
tracked run (master prompt §1).
