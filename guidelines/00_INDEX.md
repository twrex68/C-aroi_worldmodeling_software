# Cëaroi Physical-Model Guidelines — Index & Foundations

**What this folder is.** A working rulebook for building the Cëaroi physical model, layer by layer. Where `references/` holds *per-source* notes (one file per guide/site), `guidelines/` holds the *cross-source synthesis* organized **by pipeline layer** — the doc you open mid-layer to check a formula, a heuristic, a validation test, or which tool to reach for. Everything here is distilled from the community guides (rollforfantasy, worldbuildingpasta/Hersfeldt, Artífexian, Madeline James), Tyler's academic bibliography (~50 sources), and established Earth science, then reconciled against Cëaroi's own constants.

**Precedence (from the master prompt, do not override):** author's explicit statements → planetary/layer reference docs → drawn maps → derived model output. When a lower level contradicts a higher one, the higher wins and the contradiction is flagged, not silently resolved.

**This is guidance, not canon.** These docs tell you *how* to build and *what to watch for*. The authoritative state of the model lives in project memory: `project_cearoi_map` (constants, map frame, locked decisions), `project_cearoi_layers` (pipeline state + bug list), `project_cearoi_extraction_limits`, `project_scripts_inventory`, and the derivation docs in `modeling/derivations/`. When a guideline and a state doc disagree about a *number*, the state doc wins — tell me and I'll fix the guideline.

---

## How to use this set

| You are working on… | Open |
|---|---|
| Planetary constants, star, orbit, day/year, gravity, atmosphere | `L0_planetary_constants.md` |
| Reading the drawn maps into masks/fields; grid registration | `L1_map_analysis.md` |
| Plate boundaries, mountain belts, volcanism, hotspots | `L2_tectonics.md` |
| Elevation + bathymetry, relief bands, erosion | `L3_topography_bathymetry.md` |
| Ocean currents, gyres, upwelling, thermocline | `L4_ocean_currents.md` |
| Winds, pressure belts, three-cell circulation, ice sheets | `L5_winds_polar_sheets.md` |
| Rainfall — orographic/convective/frontal, aridity | `L6_precipitation.md` |
| Köppen classification; Pasta bioclimate upgrade path | `L7_koppen_climate.md` |
| Rivers, watersheds, endorheic basins, deltas, runoff | `L8_hydrology.md` |
| Storms — TCs, thunderstorms, tornadoes, polar vortex, oscillations | `L9_storms.md` |
| Biomes, minerals, nations (out of scope — the handoff) | `L10plus_handoff.md` |
| Every source, annotated, by topic | `REFERENCES.md` |

Each layer doc has the same shape: **Purpose & I/O → Physics/geology it rests on → Method (steps, heuristics, validation, pitfalls) → §2a material-property flags → ASK-don't-decide choices → Habitability read-out → Tools → Sources.**

---

## The four standing rules (they govern every layer)

These come from the master prompt. They are repeated in each layer doc where they bite, but the canonical statement is here.

### Rule 1 — ASK, don't decide (art vs. physical geography)
The maps are hand-drawn Inkarnate artifacts. Every mark is an *artistic representation* of a physical feature, and the translation is almost never unique. Whenever what was drawn could reasonably mean more than one thing on the ground, **stop and ask** — present (a) what the drawing shows, stated literally with the measurement; (b) 2–4 candidate readings, named; (c) the physical implication and rebuild cost of each; (d) a recommendation with its reason. The author's answer is canon; my inference is not. Do not bundle a translation choice into a status report.

### Rule 2 — Material properties may not be Earth's (§2a)
Illiriac isotope compounds are ~30% of the planet's metals, in crust and mantle (not the core), following normal geochemical partitioning. They give rock, ice, wood, bone, shell and metal strength/lightness/resilience beyond terrestrial equivalents. **Whenever a derivation leans on a material property — a strength, a load, a span, a height, a speed — stop and ask whether illiriac chemistry changes it before using the Earth value.** Don't silently assume Earth materials *or* illiriac ones. Known bites: peak-height ceiling & slope stability (rock), ice-sheet flow & dome profile (ice), reef/shell-building (ocean chemistry), metallurgy. Current canon figure: material strength peak **1.10× above the gravity-only limit**; max tree height **1.5× Earth** (biology, downstream — flag only if a physical derivation depends on it). Always check `CEAROI_WORLD_REFERENCE.md` §3 for the live number before using one.

### Rule 3 — Habitability read-out at every step (§2b)
Every layer that changes the physical world ends with a plain-language account of **what it would be like to live there** — for a human-like being and the ecosystem — at each major point on the planet. Not a table: what the air does, what the year does to you, what grows, what can kill you, whether you could farm, sail, or winter there. Name explicitly: where a person would *want* to live and why; where they'd survive but not choose to; where they couldn't and what kills them; where a §2a flag changed the answer; and — the whole point — **which outcomes trace to a drawing decision the author could revisit by moving something on the map.**

**Drift-flag convention (§2c):** drift *toward* habitable/temperate/friendly geography → default positive, just inform and keep going. Drift *toward* arid/hot/inhospitable → flag with mechanistic diagnosis + proposed fix, wait for a decision. Certain features are *designed* for habitability (e.g. the Sill at ~60°N/100°E delivering a Norway-effect warm coast); physics that removes the design intent is a negative flag even if numerically "correct."

### Rule 4 — Provenance & no invented numbers
One grid square = 200 miles; the maps are age-of-sail in-world artifacts. Fine detail below the grid is licence; the *position and existence* of features is not. Fractal elaboration of coastlines/terrain is welcome; moving or inventing a landmass is not. **Never invent a figure** — every number traces to a computation, a source, or an explicit authorial statement; estimates are labelled as estimates. When a constant changes, sweep every derived figure that depends on it and say which moved.

---

## Cëaroi L0 constants — quick-reference (authoritative copy in `project_cearoi_map`)

Use these everywhere. **Do not use Earth defaults, and do not use v2 values** (v2 is retired — see the SUPERSEDED block below).

| Quantity | Cëaroi value | vs. Earth | Notes |
|---|---|---|---|
| Radius | 6,530 mi / 10,509 km | 1.65× | |
| Surface gravity | 1.215 g / 11.915 m/s² | 1.215× | drives relief ceiling |
| Mass / density | 3.306× / 4,062 kg/m³ | — / 0.74× | |
| Circumference | 41,029 mi / 66,030 km | 1.65× | 113.97 mi per degree at equator |
| Sidereal day | 28 hr | 1.17× | |
| Year | 620 Earth days = 531 sidereal / ~530.4 solar | 1.70× | |
| Rotation rate Ω | 6.233e-5 rad/s | **0.855×** | **Coriolis 0.855× at every latitude; weather systems ~17% broader** |
| Axial tilt | **24° provisional** | (Earth 23.5°) | v2 was 21°; LOCK empirically at climate stage (sweep 22/24/26°) |
| Star (Anas) | F5.6V, 1.220 M☉, 1.120 R☉, 2.215 L☉, 6658 K, age 3.2 Gyr | hotter, bluer | |
| Semi-major axis | 1.520 AU | — | HZ 1.42–2.04 AU (inside) |
| Insolation | 1,304 W/m² | **0.958×** | slightly less than Earth |
| Atmosphere | 1.15 atm, 1.435 kg/m³, GH 1.05 | 1.171× density | N₂77.74 / O₂21.25 / Ar0.95 / CO₂0.0565%; scale height ~6,815 m |
| Lapse rate | 4.46 °C/km | — | used for temp-elevation across L6/L7 |
| Relief ceiling | **8,011 m** (26,286 ft) | — | h_max ∝ σ/(ρg), with illiriac 1.10× boost |
| Global-mean-T target | ~13.9 °C (~1 °C cooler than Earth) | — | author design goal |
| Canon annual precip | 980.6 mm/yr | — | L6 calibration target |

**Map frame:** single equirectangular sheet, **256 × 120 cells**, 360° × 168.75° (±84.375° lat), **1.40625°/cell = 160.3 mi/cell** at equator (N–S constant). Bottom strip = south-polar Polnaria.

**Design goal (2026-09-16, supersedes "subtropical planet"):** maximize *comfortable* habitable land by N-European / N-American standards (oceanic + humid-continental, ~40–60°); minimize true deserts; keep savannahs and tropics. Land is temperate-heavy (peak 40–50°, minimum 20–30°), 27.67% area-weighted.

> **Constant-precision note:** the pipeline scripts use `RHO_A = 1.42 kg/m³` (1.16×) as a rounded working value; canon is **1.435 kg/m³** (1.171×). Immaterial at model precision, but cite canon in prose. If a derivation is sensitive to air density (wind stress, storm energetics), use 1.435.

---

## Open L0/global flags to carry (from `project_cearoi_map`)

- **Axial tilt** not yet locked — provisional 24°; decide at climate stage by max-comfortable-land / min-desert sweep.
- **Greenhouse-toward-cold flag:** crude equilibrium T with GH 1.05 lands ~−9 °C; likely the blackbody estimate ignores ocean/latent transport. Carry to the EBM; report-don't-tune; revisit only if the EBM also lands cold.
- **Moon block** (3.21 lunar masses, v2 spring tides ±3.157 m) must be **recomputed for v3** before use.
- **device_bash / local Linux VM FAILS TO START on Tyler's machine** — move files with `device_stage_files` / `device_commit_files`, not local shell. (Affects the compute-locality rule — see `TOOLS` inside each layer doc.)

---

## Pipeline order & cross-track boundary

L0 constants → L1 map analysis → L2 tectonics → L3 topography/bathymetry → L4 ocean → L5 winds & polar sheets → L6 precip → L7 Köppen → L8 hydrology → L9 storms. **Modeling stops at L9 + globe.** L10+ (biomes, minerals, nations, peoples) is *authored*, not derived, and belongs to the **Setting & Culture** prompt, which consumes this pipeline's `canon_final` as ground truth. The **illiriac ability system** (TTRPG mechanics) and the **novel manuscript** are separate prompts too. If work starts drifting into any of those, say so and suggest switching prompts.

Later layers may send corrections upstream; an upstream correction **invalidates downstream products and they get re-run, not patched.**

---

## Working method (division of labour)

- Plan & validate at Opus level; hand mechanical sub-tasks (fetches, batch renders, numeric sweeps, re-classifications) to Sonnet/Haiku subagents. **Subagents produce material, they do not ratify it** — every piece of subagent output carries inline sourcing (layer doc + section, reference figure, or "derived" with the formula shown); Opus spot-checks citations and logic, and rejects uncited claims rather than fixing them.
- **Pre-flight before an expensive fan-out or long run:** post scope + assumptions-vs-open-questions + rough cost, and wait for a go-ahead. (Separate from Rule 1: Rule 1 is translation choices inside the work; pre-flight catches a wrong direction before it's expensive.)
- **Empirical sweeps** get the ASK treatment too: present the physical range, the criterion, and the sweep resolution *before* running; report the discarded values, not just the winner.
- **Middle-ground / invest-upfront preference:** default to the pragmatic full-featured option over minimum-viable or maximum-fidelity, and lean higher-fidelity when the fidelity is needed downstream. Present options with disadvantages explicit, not just advantages.
- **Track debt, don't skip forever:** name what's deferred, what the current approximation misses, and where it's documented (e.g. `project_future_l3_reextract`).

The full compute/reproducibility discipline (estimation calibration, meta-strings, helper-script reproducibility, backup-before-overwrite, derivation-doc rule, data-preservation rule) lives in **each layer's Tools section** and is collected in `REFERENCES.md` → "Compute & reproducibility discipline."
