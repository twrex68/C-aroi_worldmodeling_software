# Cëaroi S11 handoff (written 2026-09-23, end of S10)

**Integrator-maintained (R14-5).**

**The author's brief for S11:** *"take this finalized work and do one more high detail cosmetic carve into the topography
layer before preserving everything for layer 9 build, creation of the ~30k world map, and the associated continent
images, and building the 3d multilayer globe artifact with data overlays, and point to point route measuring on the
surface."*

**The S11 order is §0 → §1 → §2 → §3 → §4 → §5.** Each section says what exists, what to build, the rules that bind it,
the gates and the open author questions. The questions are already in `AUTHOR_DECISION_QUEUE.md` as ADQ-53…59.
**Ask them; do not decide them** (master prompt §2).

**Read first:**
1. This handoff.
2. `CEAROI_S10_COMPLETE_RECORD_2026-09-23.md`: what S10 part 2 did, how to run every layer, mistakes and lessons.
   Part 1 is `CEAROI_S10_COMPLETE_RECORD_2026-09-22.md`.
3. `CEAROI_CURRENT_STATE_MANIFEST.md` (the ⭐ CURRENT box).
4. `prompts/CEAROI_MASTER_PROMPT_physical.md`: §2 ask, §3a search prior work first, **§3d provenance**, §6 layer order,
   §7 sheets.
5. The memory index (`~/.claude/projects/…/memory/MEMORY.md`), for the host pitfalls and the preservation-gap routine.

**Paths.** `rf1/` = `v3_new_world/modeling/intermediates/rf1/`; `scripts/` = `v3_new_world/modeling/scripts/`.

---

## Standing reflexes (every step of S11)

1. **Every producer runs tracked:**
   `python c1_tracked_run_v2.py --authority "<ruling>" --why "<reason>" -- <producer> <args>`.
   - **One tracked run at a time.**
   - A chain's done-check requires `PROVENANCE.json`.
   - Failed folders are renamed `_FAILED_aN` and never deleted.
2. **Never overwrite a generation. Never edit a producer in place** (a new `_vN` via a patcher).
   - Write patchers as Python files, in the session scratchpad.
   - **Copy them into `scripts/_s10_patchers/`** (or a new `_s11_patchers/`) with `archive_scratchpad_v1.py`
     **at the end of each work block**.
3. **A null regression for every new code path.** With the new option off, the new version must reproduce its
   predecessor bit-for-bit.
4. **The host is unstable** (i9-14900F: random native crashes). Retry, and adopt only what a second run or a reference
   reproduces exactly. Heavy sparse solves go in a subprocess per factorisation.
5. **End every block with the preservation routine:**
   1. archive the scratchpad;
   2. backfill sidecars for anything made outside the wrapper (freezes, logs, images);
   3. run `_s10_patchers/provenance_audit_pass2.py` (adapt its start time);
   4. run `c1_generation_registry_v5.py`, then `c1_set_aside_register_v1.py`.
6. **Plates:** the 1:1 crop rule (R28 addendum) and tint × hillshade (R38-2). The author signs off terrain and maps on
   plates, not tables.
7. **Canon is edited only in the one-pass update after sign-off (R52-5).** No climate number is canon yet.

---

## §0 First: settle the state being carried (ADQ-53)

**What exists.**
- **Production** is still the R71-2 baseline: freeze `climate_stage_freeze_20260922_v16.json`, with pass-1 L8 on
  top of it.
- **Pass 2** (R81 levers A–D) is complete, but every pass-2 generation is **EXPERIMENT** status:
  - the climate state is lever C's loop freeze `climate_stage_freeze_20260924_exp_p2c_f7`;
  - the hydrology is `l8_routing_20260924_v16_p2d_<slug>` (lever D, lake storage);
  - the full table is in the complete record, §2.2.

**Pass 2's standing issues** (complete record §4):
- The land is **wetter than the Earth anchor**: runoff ratio ~0.50 against 0.35–0.40, and Köppen B 17.5% against
  Earth's ~30%.
- The 55–70° band has P p50 ~1,430 mm against Earth's ~450.
- **10 ruled great lakes still run deficits.**
- The author said *"Carry B, tune later"* (entry 54). R79-2 asks for at least two more L4–L8 passes.

**ADQ-53 (ask before anything else).** Which state does S11 carve, render and preserve?
- **(a) Adopt pass 2 as it stands** as production freeze v17 plus the p2d hydrology. The wet side is tuned later, and
  re-render once it is.
- **(b) Run the convergence/tuning pass first** (pass 3: wet-side tuning plus a β re-iteration), then adopt.
  About 1–2 sessions.
- **(c) Carve and render on pass 2 as an explicitly provisional release,** tagged so that re-generation after tuning
  is mechanical.

The recommendation is **(c)** if the maps are wanted soon, else **(b)**. "Finalized" in the brief suggests (a) or (c).

**If adopting:**
1. Issue freeze v17 (`c1_climate_stage_freeze_v6.py`, production, all pass-2 entries).
2. Re-point the loader (and add a new E-series erratum if the loader line changes after the cut, as E003 did).
3. Run a release dossier like `releases/R71/` (`c1_release_dossier_r71_v1.py` is the template).
4. Build a replay scenario and show a byte-identical replay (M1 pattern, `c1_replay_r71_v1.py`).

---

## §1 The high-detail cosmetic carve into the topography (ADQ-54, ADQ-55)

### 1.1 What exists

**The heights of record** are native sheets, float32 metres, with `.json` sidecars. `scripts/cearoi_sheet_geom_v2.py`
`elev_path()` sets them:

| sheet | generation | shape | cell km (dy, dx) |
|---|---|---|---|
| lp | `heights_v16_20260923_v12` (R78-2 authored rim) | 7572×8192 | 2.25, 1.84 |
| ela_tarem | `heights_v14_20260921_v2` (R39 corrected) | 8192×4914 | 1.93, 1.59 |
| alturasia | `heights_v14_20260920_v1` | 8192×8088 | 1.59, 1.39 |
| arisca_ulthwain | same | 4722×8192 | 2.40, 1.81 |
| kal_torith | same | 6790×8192 | 0.90, 0.56 |
| kal_ushar | same | 5462×8192 | 1.43, 1.05 |
| karas_guran | same | 8192×6768 | 1.86, 1.70 |
| kethara | same | 8192×8156 | 1.93, 1.61 |
| maris | same | 8192×8192 | 0.26, 0.63 |
| sironia | same | 8192×8192 | 0.53, 0.58 |
| polnaria | same (azimuthal equidistant) | 8192×8192 | 1.23 |

**How they were made:** v13 base, then v14 detail recipe A (`l3_detail_sheets_v1.py`: seeded fabric → erosion
engine v4 incision → authored-ceiling clamp → gates; R40), then v15 Sil craters (`l3_sil_craters_v1.py`, R40-2), then
the LP v16 rim (`l3_rift_authored_v6.py`, R78-2).

**The operator toolkit** is `cearoi_operators_v1.py` (`op_fabric`, `op_carve` for dendritic dissection, `op_floor`,
`op_ridge`, `op_cone`). The erosion engine is `cearoi_erosion_v4.py`, with `erode()` at l.515.

**L8 products the carve can consume**, per sheet in `rf1/l8_routing_…/<slug>_l8.npz`:
- `Q_ann_m3s`;
- `river_class` (1–5 at 5 / 50 / 500 / 5,000 / 50,000 m³/s);
- `strahler`;
- `river_idx` + `river_Q_phase_m3s` (16 phases);
- `reservoir`, `terminal_lake`, `valley_lake`, `breached`;
- `F_filled` (the conditioned flood level);
- `rcv` (the receivers);
- `dest_kind` (sea / endorheic / Riftlands aquifer).

**No land lake-bed or channel carve exists.** L8 never writes heights (R74-1, R75-1). Its courses, meander noise, falls
and breaches live only in a routing copy.

**⚠ The world stitch is STALE for LP.** `rf1/world_stitch_20260921_v1` (481×1024, about 65 km per cell) was built on
LP v15, before the R78 rim. It is also coarse and has the ANY-rule coast inflation (R43-5, ADQ-29). The stitch must be
rebuilt from the carved sheets (§1.4).

### 1.2 What "cosmetic" must mean (ADQ-54)

No ruling yet defines a cosmetic layer class. **Propose to the author** a new height generation (for example
`heights_v17_cosmetic_<date>_v1`) with these properties:
- It is used **only for rendering, the maps and the globe**.
- The climate, L8 physics and every gate keep reading the approved v14/v16 heights.
- It is derived deterministically from the approved heights plus the L8 products, seeded through `cearoi_seeds_v1`.
- It is fully tracked.

**The alternative is to make the carve physical.** Then L8 (and L6's orography, if the relief changes enough) would
be re-run on it. That is a bigger decision, because the approved heights would change (R40 sign-offs; protected-bed
carryover, derivation 25).

### 1.3 Candidate carve content (each one a separate, measured lever; plates for each)

1. **River valleys and channels from L8 discharge.**
   - Hydraulic geometry: width ~ a·Q^0.5, depth ~ c·Q^0.4.
   - Most channels are sub-pixel at 0.3–2.4 km/px, so carve a **valley cross-section** (a V in the mountains, a
     flat-floored trough with floodplain on the plains), scaled with Strahler order.
   - Follow the L8 receivers, so the carved channels are exactly the modelled rivers.
   - R25-4 meanders are already in the routing copy (seeded).
   - **R15-10 (channel incision depth) was deferred** pending profiles with alternatives, hence **ADQ-55**: present
     2–3 depth/width profiles on long-profile plates.
2. **Lake beds.**
   - R11-1 gives lake beds to L8. Carve beds below the ruled surfaces with a depth–area law (for example the maximum
     depth scaling with the square root of area, shelving shores), and give valley lakes shallow bowls.
   - Terminal lakes and salt flats go flat to their L8 levels.
3. **The Riftlands floor.**
   - Meandering floor channels to the four aquifer windows (the straight-line floor, derivation 43, is the known
     cosmetic defect).
   - Falls notches at sites 1, 2 and 4.
   - Canyon walls kept (R35-1, R78-2 band).
4. **Deltas and estuaries** at the large mouths (for example the Carrand falls base, ET-61), plus alluvial fans at
   mountain fronts. These are optional, and the author chooses.
5. **Fine fabric / micro-relief** for the renders (`op_fabric` at the sub-km octaves), clamped so no class boundary
   moves.

### 1.4 Binding rules and gates

**What must not change:**
- the authored ceilings and lone-mountain tiers (R22);
- the Sil crater floors, exact (R40-2);
- the R78-2 rim band and everything outside it, bit-identical except where carved;
- coastal cliffs (R23-3, 3–5% of coast, 100–300 m);
- the ±3% variance on authored numbers (R23-1);
- lake surfaces level (R11/R12);
- protected-bed carryover: no realized watercourse bed may rise (derivation 25);
- **the exception ledger** (`CEAROI_EXCEPTION_LEDGER.md`, R32-3), where anything dramatic needs a row.

**Gate: routing on the carved field must give back the same rivers.** Re-running L8's router on the carved heights
(storage off, same freeze) must reproduce the drainage network: the same receivers on every river cell, or a declared
tolerance.

**Then rebuild the world stitch** (`c1_world_stitch_v1.py` → a v2 with LP v16 and the carve), and re-check
connectivity and the Titha peak datum.

**Plates:** 1:1 crops at the R21 anchor sites and at the carved features, as tint × hillshade before/after diff plates.

---

## §2 Preserve everything for the L9 / map / globe build

1. **A freeze of record** for whatever §0 decided: v17 production, or a tagged provisional release. Include the
   cosmetic heights as their own entries if they were built.
2. **A release dossier** (`releases/R81/` or `R82/`) on the pattern of `releases/R71/`: consumed artifacts, exact
   parameters, code closure, and a replay scenario with a proven byte-identical replay.
3. **Preservation routine** (reflex 5), then the registry and set-aside register.
4. **Cold archive** copy of the pass-2 and carve generations to `F:\Cearoi_cold_archive\` with
   `c1_archive_bundle_manifest_v1.py` + `c1_archive_copy_verify_v1.py`: plain copy, re-hash every member, sample
   restore (the R72-3 pattern).
   - **Removing any working copy is the author's decision.** The R7/b1 copies from R72-3 (83.3 GiB) still await it.
5. **Fix the stale pointers:**
   - the manifest's "selected heights" row (corrected to LP v16_v12 at the end of S10; point it at the carve if one is
     adopted);
   - `c1_l8_route_sheet_v16.py`'s dead local `elev_path`, in a v17 if the driver is touched;
   - `CEAROI_PROJECT_AND_GOALS.md`'s "L9 biomes / L8 not started".

---

## §3 Layer 9 (ADQ-56)

**What L9 is:**
- Master prompt §0/§6: L9 is **storms**. L10+ (biomes, minerals, nations) passes to the Setting & Culture prompt
  (`guidelines/L10plus_handoff.md`: the physical pipeline stops at L9 plus the globe).
- S10 plan step 10 / audit F13: a **labelled hazard climatology** that keeps supported seasonal propensity distinct from
  unmodelled event frequency, plus the **F13 comfort diagnostics**:
  - RH, cloudiness, snow, sea ice, frost;
  - growing season, diurnal range;
  - heat/cold duration and drought season (R53-6 T6).
  Each needs its approximation limits.

**Method:** `guidelines/L9_storms.md`.
- **Inputs:** L5 winds and pressure, L4 SST and thermocline, L6/L7 temperature and precipitation. All exist as pass-2
  generations; take the §0 decision's set.
- **Content:**
  - tropical cyclone genesis and tracks (0.855× Coriolis, storms about 17% broader);
  - thunderstorms and tornado-favourable zones;
  - monsoon phases;
  - the polar vortex;
  - ENSO/IOD-type oscillations.
- **Build instructions §9** (`v3_new_world/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md` l.311–334):
  - cyclone genesis at warmest-phase SST > 26.5 °C and |lat| > 5° (author-locked);
  - monsoon domain: wet/dry ratio > 5 and wet month > 200 mm;
  - storm-track proxy from the temperature gradient;
  - blizzards;
  - a convective index and a tornado flag;
  - the render spec.

**Build it in 16 phases on the R51-2 calendar,** as the high-detail plan D6/D7 requires. **The legacy
`14_l9_storms.py` is 12-month and uses an air-temperature "SST"; do not reuse it** (audit F13).

**ADQ-56:** oscillation amplitude, aurora prominence, and the numerical comfort thresholds. These are to be set
openly (the guideline and audit name all three).

---

## §4 The ~30k world map and the continent images (ADQ-57)

**The size.** No document says "30k". The author-accepted size is the **32,768 × 15,360 intermediate**, about
2 km/px over the ±84.375° world frame (R51-5, R50-3). The tiled pyramid (93,368 × 43,766, 707 m/px) is the full target.
**Confirm 32,768 × 15,360 with the author** (ADQ-57a).

**What is missing:**
- **A downscaler/compositor from the native sheets into the equirectangular frame.**
  - Native sheets are the detail source. Polnaria needs the azeq inverse in `cearoi_sheet_geom_v2`.
  - World-only islands and Titha come from the stitch or the island tier.
  - The ocean is the bathymetry, `bathymetry_20260922_v7`.
  - Maps, sheets, the globe and the query must answer identically from identical sources (R51-5).
- **A renderer:** `scripts/cearoi_render_v1.py` (`hypso_tint`, `hillshade01`, `render`, `render_bathy`) is the base.
  The legacy `modeling/render/render.py` uses cv2 (banned, R10) and re-carves; **do not revive it.**

**Map content:**
- hypsometric tint + hillshade relief, with the house palette (build instructions l.72–79);
- rivers by L8 class;
- ruled, valley and terminal lakes;
- labels from `AUTHOR_GAZETTEER_TABLES.md` (world waters, LP lakes), `rf1/island_gazetteer_authored_v3.json`
  (464 islands, 118 named, 52 groups) and `rf1/l2_marine_registry_v2.json` (arcs, hotspot).

**Continent images** (high-detail plan §7): one per continent, 11 in all, at about 4–6K, in LAEA; plus the world at
8192; plus 4 showcase regions at 1–3 km/px. Each image has a JSON sidecar, and 16k exports are available on request
(R15-9).

**Style (ADQ-57b):** the Codex side added Colorado preview renders of all three styles on 2026-09-23
(`colorado_examples_v1/`, `design_board_v2/`). The author picks from the proposals in
`ChatGPT/map_style_synthesis_20260923/` (STYLE_GUIDE,
`styles_v1.json`: "Living Atlas", "Sculpted Copper & Teal", "Prismatic Survey") or keeps the house palette.

**Memory and size:** 32,768 × 15,360 is 503 M pixels; float32 is 2 GB per field. Tile the composite (for example
2,048² tiles), stream per sheet, and never hold every sheet at once.

---

## §5 The 3-D multilayer globe artifact, with overlays and surface route measuring (ADQ-58, ADQ-59)

**Nothing exists yet.** There is no globe code in the project. The only spec is `v3_new_world/CEAROI_HIGH_DETAIL_BUILD_PLAN.md`
§8 "Phase G" (l.235–264):
- a multi-file Artifact;
- a 4096×2048 base, padded to ±90°;
- overlay families Climate, Dynamics, Weather and Hydrology, at 1024×512 per phase × 16, with Köppen at 2048×1024;
- rivers as JSON vectors;
- Three.js with OrbitControls and a 16-step season slider;
- pins, and haversine distances in km and mi with an arc between pins.

**Stale values in that spec, to correct:** R = 10,509 → **10,512.07 km** (R53-3), and 113.97 → **114.003 mi/°**.
- North of +84.375° is ocean (R6-2).
- The south cap's land fraction is 0.99022 (R61).

**Build notes:**
- **Load the `artifact-design` skill** (and `artifact-capabilities` if pins or routes should persist per viewer)
  before writing.
- **Artifact limits:** 16 MB per file, 64 MB per version, at most 255 files.
  - Use JPEG/WebP tiles for the base.
  - Quantize overlays to PNG palettes.
  - Stream phases on demand.
  - If the budget is tight, use an upload asset store.
- **Scripts only from cdnjs / jsdelivr** (Three.js).
- **Layers, stacked:** relief base (from the §4 composite, downsampled); bathymetry; Köppen; temperature
  (annual/phase); precipitation; winds (vectors or streamlines); ocean currents (ψ); SST; rivers and lakes (vectors);
  snow; L9 hazards and comfort.
  - Each layer carries opacity and legend, and phase-aware layers carry the season slider.
- **Point-to-point route measuring on the surface:**
  - The great-circle distance on the sphere of radius **10,512.07 km** is `cearoi_metric_v1.gc_km` (haversine;
    `RADIUS_KM`, `KM_PER_DEG` 183.4703).
  - Port the same formula to JS and **test it against the Python library** at fixed pairs.
  - Also offer multi-point polylines (the summed legs).
  - Optionally, an **elevation profile** along the route from a downsampled height tile.
- **ADQ-58 (routes):** great-circle only, or also terrain-aware routes?
  - For example airship-feasible routes under R15-8: small ships at most ~1,000 ft above terrain; cargo, passenger and
    military ships at most 300–500 ft; climb-angle limits; marked passes as the strategic ones.
  - Or sea routes that avoid land, and travel-time estimates (the stale voyage arithmetic in
    `reference/CEAROI_WORLD_REFERENCE.md` l.425 uses a 616.5-day year; it is 620).
- **ADQ-59 (globe scope):** which overlay families at launch, whether a point query (click → all layer values at that
  point) is wanted, and the acceptance package from audit F14: the 16-phase globe with layers, coordinates, pins and
  distances, polar coverage and river vectors, plus identical readings with the maps and query at known sites.

---

## §6 Open debt register (carried)

- **Climate/hydrology:**
  - the wet overshoot (runoff ratio 0.50, B 17.5%, 55–70° band);
  - 10 deficit great lakes (Arisca 1–4, Alturasia 1/5, Karas Guran 1/3/5, LP 4);
  - the snow-albedo full energy effect (−0.77 °C);
  - the Earth-anchor gap (R75-2a);
  - plains fans;
  - the Riftlands floor meander;
  - the falls-drop metric;
  - Titha's regional tier (R45; D10);
  - coastal Cs/Cfa sidedness;
  - D-UPW;
  - D-ACC.
- **Consolidation:**
  - M2: four direct-path reads;
  - the freeze tool's stale "D08" authority string (a v7 with `--authority`);
  - the terrain-freeze library drift (the metric and noise changed in S10; S8 backup originals).
- **Author decisions still open:**
  - ADQ-6 (gazetteer rounds);
  - ADQ-26 (Northern Sea Wall datum);
  - ADQ-31 / ADQ-32;
  - ~150 gazetteer pass rows asking "airship-viable per R15-8?";
  - removal of the R7/b1 working copies;
  - the host hardware test;
  - regenerating the planet-calculator sheet at 2.2194 L☉.
- **After L9:** the post-L9 terrain feedback (G9, R29); marine stages C–G (D09); the gazetteer rounds (D14); the
  one-pass canon update (R52-5).

---

## §7 Project map (quick pointers)

| what | where |
|---|---|
| rulings (newest last) | `AUTHOR_RULINGS_2026-09-23_R72…R81.md`; the chain is in AGENTS.md |
| derivations | `v3_new_world/modeling/derivations/40–44` |
| registry | `v3_new_world/modeling/registry/` (GENERATION_REGISTRY_20260923_v8, RUN_LEDGER.jsonl, code_store/, PROVENANCE_ERRATA.json E001–E003, SET_ASIDE_REGISTER.json) |
| release + replay | `v3_new_world/modeling/releases/R71/` |
| cold archive | `F:\Cearoi_cold_archive\S10_R72\` (+ `archive_plans/`) |
| plates | `Review/overlays and ai output/` |
| author source maps | `Review/Cearoi reference images/` (8192×3848 flat world maps) |
| gazetteer | `AUTHOR_GAZETTEER_TABLES.md`, `AUTHOR_ISLAND_GAZETTEER_v2.csv`, `rf1/island_gazetteer_authored_v3.json` |
| metric library | `scripts/cearoi_metric_v1.py` (+ `test_cearoi_metric_v1.py`) |
| method skills | hydrology-and-biome-method, storms-and-variability-method, map-to-globe-artifact, topography-and-erosion-method, spherical-geometry-and-bathymetry-pitfalls |
