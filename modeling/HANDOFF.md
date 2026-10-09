# Cëaroi v12/v13 Physical-Model Pipeline — Handoff

**As of 2026-09-13, end-of-session.** The prior handoff (2026-09-11) is superseded. A fresh session should read this first, then `modeling/derivations/00_README.md` and `modeling/derivations/SESSION_LESSONS_2026-09-13.md`, then `prompts/CEAROI_MASTER_PROMPT_physical.md`.

---

## 1. Where things stand

**L4 → L9 pipeline is fully built and running at global 2625×5250 resolution** (with monthly fields at 656×1312 for wind, currents, precipitation, temperature, and their derivatives). The full cascade completed cleanly this session and produced habitability metrics within canon tolerances.

### Completed layers (all at 2625×5250 or their design resolution)

| Layer | Script | Output | Status |
|-------|--------|--------|--------|
| L0 constants | `00_constants.py` | shared module | ✓ |
| L1–L3 | (from prior sessions) | g9_land, g9_elev, g9_masks | ✓ (see §Open Items for L3 re-extract) |
| EBM v0 | `01_ebm.py` | step1_ebm_v0.npz | ✓ |
| L5 winds v0.1 | `02_l5_winds_v0_1.py` | (superseded by v1) | archived |
| L4 Stommel v12 | `05a/b/c_l4_*.py` | step3_l4_currents_v12.npz | ✓ 656×1312→upsampled |
| L4 narrative analysis | `06_l4_narrative_analysis.py` | audit maps | ✓ |
| L5 winds v1 pressure | `07_l5_winds_v1_pressure.py` | step2_l5_winds_v0.npz | ✓ |
| SST feedback | `08_sst_feedback.py` | step1_ebm_v0.npz | ✓ iter1 kept |
| 1.5-layer ocean | `09_1p5layer.py` | thermocline h added to L4 | ✓ |
| L5 monthly winds | `10_l5_winds_v2_monthly.py` | monthly τ_u, τ_v | ✓ |
| L6 precipitation | `11_l6_precip.py` | l6_precip_v12.npz | ✓ |
| L7 Köppen | `12_l7_koppen.py` | l7_koppen_v12.npz | ✓ |
| L8 hydrology (basic) | `13_l8_hydrology.py` | (superseded by Option C) | archived |
| L9 storms | `14_l9_storms.py` | l9_storm_v12.npz | ✓ |
| Derived diagnostics | `15_derived_diagnostics.py` | derived_diagnostics_v14.npz | ✓ |
| Ocean-plume advection | `16_ocean_land_advection.py` | Tmon_ocean_advected in EBM | ✓ |
| Continental summer heat | `17_continental_summer_heating.py` | Tmon boost baked in | ✓ (A=60) |
| L8 hydrology (Option C) | `18_l8_hydrology_c.py` | l8_hydro_v12.npz | ✓ pysheds full-res |
| Tier 1 extractions | `19_tier1_extractions.py` | surface P, monthly DTR, upsampled | ✓ |
| Basin registry | `20_named_basins.py` | basin_registry.json | ✓ 798 basins (282 unknown continent) |
| Query tool | `query_location.py` | interactive | ✓ |

### Achieved metrics vs canon

| Metric | Cëaroi | Canon | Delta |
|--------|--------|-------|-------|
| Köppen A | 28.0 | 24.4 | +3.6 (positive drift) |
| Köppen B | 39.4 | 41.8 | −2.4 (positive drift) |
| Köppen C | 16.7 | 17.4 | −0.7 (in tolerance) |
| Köppen D | 5.1 | 5.6 | −0.5 (in tolerance) |
| Köppen E | 10.7 | 10.8 | −0.1 (matched) |
| Habitable land | 78.8% | 68.7% | +10.1 pts (positive drift, per bias rule) |
| Sill Dfb at 60°N/105°E | ✓ 6-month GS | expected | matched |
| Sill Dfc at 65°N/100°E | ✓ 4-month GS | expected | matched |
| Pann land-mean | 980.7 mm/yr | 980.6 | matched (calibrated) |
| ψ peak (Sv) | 300 | ~300 | matched |
| Surface speed p50 | 13 cm/s | ~13 | matched |
| WBC intensification | 4.8× | ~5+ | close |
| L8 peak Q | 1.36M m³/s | Amazon-scale | matched |
| L8 continental rivers | 5634 cells | expected | ✓ |
| L8 deltas | 2070 | expected | ✓ |

**All drift flags addressed** per habitability bias rule (see `SESSION_LESSONS_2026-09-13.md` §4):
- D→E flip (drift-negative) → fixed via continental summer heating
- Hurricanes (drift-negative) → accepted via canon TC-genesis rewrite
- Monsoon (drift-negative) → fixed via ITCZ P_zonal migration
- L8 discharge fix (attempted, backfired) → deferred, current output is good

---

## 2. Documentation state

### New this session

- `modeling/derivations/00_README.md` — index + common threads for the seven derivation docs
- `modeling/derivations/01_l6_precipitation.md`
- `modeling/derivations/02_continental_summer_heating.md`
- `modeling/derivations/03_ocean_advection.md`
- `modeling/derivations/04_PET_and_aridity.md`
- `modeling/derivations/05_1p5_layer.md`
- `modeling/derivations/06_L5_pressure_profile.md`
- `modeling/derivations/07_koppen_thresholds.md`
- `modeling/derivations/SESSION_LESSONS_2026-09-13.md` — session lessons, decisions, patterns
- `modeling/HANDOFF.md` — this file
- `prompts/CEAROI_MASTER_PROMPT_physical.md` — updated with new rules (compute-estimation calibration, derivation-doc rule, meta-string requirement, empirical-sweep ASK extension, habitability bias, middle-ground/invest-upfront preferences, track-debt-don't-skip-forever, removal of 4-hour cap)

### Existing (unchanged this session)

- `prompts/CEAROI_MASTER_PROMPT_novel.md`, `_setting-culture.md`, `_ttrpg.md` — unchanged
- `modeling/notes/L4_ATTEMPTS.md` — kept for historical postmortem reference
- `modeling/notes/PIPELINE_PLAN.md` — description now dated; the pipeline is complete
- `modeling/README.md` — points to this HANDOFF.md

---

## 3. Next-step plan — Tier 2 through Tier 5

The overarching goal restated: **be able to ask about details in almost any location at any point in year and have accurate extrapolated answers.** The Tier 1 extractions (surface pressure, monthly DTR, upsampled monthly fields) are done. Remaining tiers deliver the fields that make per-location per-month queries answerable at production quality.

### Tier 2 — mid-effort, high-value

Directly answers common location queries beyond climate.

**T2.1: L4 monthly currents at 656×1312** (was estimated "~2 hours"; realistic estimate: **10–20 minutes**)
- Rerun 05a/b/c with monthly wind stress instead of annual τ.
- 12 sparse LU solves × 3.4 sec each ≈ 40 seconds compute + I/O.
- Adds monthly seasonal signal to surface currents. Enables answering "what does the current do here in July vs January."
- Save as `pipeline/step3_l4_currents_v12_monthly.npz` (do not overwrite annual).
- Derivation doc required: `derivations/08_l4_monthly.md`

**T2.2: Storm-track density per-location** (realistic estimate: **15–30 minutes**)
- L9 currently gives global storm-track density heatmap. Extract per-cell month-by-month distribution: for each (x,y,mo), probability of TC passing, probability of extratropical storm passing, expected intensity.
- Uses existing L9 fields + a spatial kernel.
- Derivation doc required: `derivations/09_storm_perlocation.md`

**T2.3: Wave/swell fields** (realistic estimate: **30–45 minutes**)
- Wind-driven wave height from L5 monthly winds via Pierson-Moskowitz spectrum (empirical relationship between U₁₀ and significant wave height).
- Swell from mid-lat storm tracks propagating equatorward.
- Enables "how rough is the ocean here" questions.
- Derivation doc required: `derivations/10_waves.md` (Pierson-Moskowitz is empirical → derivation doc needed)

**T2.4: Sea ice thickness per-month** (realistic estimate: **15–20 minutes**)
- From L15 derived diagnostics we have sea ice extent (yes/no); add thickness via freezing-degree-day model: `h_ice = a · √(sum of freezing degree days)`.
- Enables "is the ocean frozen here in March, and how thick" questions.
- Derivation doc required: `derivations/11_seaice_thickness.md`

**Tier 2 total realistic wall-clock**: **1–2 hours** including derivation-doc writing (which is now first-class work, not tacked on at end).

### Tier 3 — depends on Tier 2

**T3.1: Storm-track return periods** (needs T2.2 first)
- 100-year return-period wind gust, precipitation extremes per location.
- Uses generalized extreme value (GEV) fit or Poisson-annual-max on the T2.2 output.
- Estimate: 20-40 minutes.

**T3.2: Coastal exposure index** (needs T2.3 + basin registry)
- For each coastal cell, combine wave height, storm frequency, prevailing wind direction, coastal orientation.
- Enables "is this a sheltered harbor or an exposed coast" questions.
- Estimate: 30 minutes.

**Tier 3 total**: **1 hour**.

### Tier 4 — high-value seasonal detail

**T4.1: Snow depth per-month** (realistic estimate: **20–30 minutes**)
- From Pmon snow-fraction (already in derived diagnostics) integrate accumulation minus ablation.
- Uses degree-day melt model.
- Derivation doc required: `derivations/12_snowdepth.md`

**T4.2: Soil moisture / ET seasonal** (realistic estimate: **30–45 minutes**)
- Bucket model (Manabe-style): monthly P − PET, soil water capacity, runoff excess.
- Feeds vegetation productivity + Köppen refinement.
- Derivation doc required: `derivations/13_soil_moisture.md`

**T4.3: Discharge_lossaware** (realistic estimate: **20 minutes**)
- L8 currently accumulates all upstream P. Add ET loss along channel + evaporation from open water.
- Corrects the "L8 discharge fix attempt" that backfired.
- Derivation doc required: `derivations/14_discharge_lossaware.md`

**Tier 4 total**: **1.5 hours**.

### Tier 5 — refinements

**T5.1: Cloud cover physics** (realistic estimate: **1–2 hours**)
- Depends on humidity, subsidence, convection index. Currently only implicit in precipitation.
- Enables "sunny days per year" questions.
- Derivation doc required.

**T5.2: Tide amplitude per coast** (realistic estimate: **1–2 hours**)
- Lunar tidal potential (Cëaroi moon parameters needed from canon) + basin resonance response.
- May require a Laplace tidal equation solver at coarse resolution.
- Derivation doc required.

**Tier 5 total**: **2–4 hours**.

### Open items (not tier-based)

- **282 basins in "unknown" continent**: their centroids fall outside all continent bounding boxes. Requires proper canon bboxes. Fix: gather bboxes from canon docs or ask user. Estimate: 30 minutes once bboxes are in hand.
- **Kal_Ushar / Palantine bbox overlap**: creates 163 basins misassigned to Kal_Ushar. Same fix path.
- **L3 re-extract at higher resolution**: tracked as future project in memory `/topics/project_future_l3_reextract.md`. Not on critical path.

---

## 4. Dependency chain

    Tier 1 (done) ─────┬── T2.1 (monthly currents) ── (feeds nothing new critical for basic queries)
                       ├── T2.2 (storm-track per-loc) ─── T3.1 (return periods)
                       ├── T2.3 (waves) ────────────────── T3.2 (coastal exposure)
                       └── T2.4 (sea ice thickness)

    T4.1 (snow depth) ─── T4.2 (soil moisture) ─── T4.3 (discharge_lossaware)
                          │
                          └── T5.1 (cloud) ──── (feeds back into T4.2 refinement)

    T5.2 (tides) ── independent

Tiers 2 and 4 can be done in parallel. Tier 3 needs Tier 2. Tier 5 can start any time.

---

## 5. Suggested start-of-session sequence

For a fresh session inheriting this handoff:

1. **Read this file first**, then `modeling/derivations/SESSION_LESSONS_2026-09-13.md`, then relevant `derivations/NN_*.md` for whichever tier is being worked on.
2. **Verify state**: `ls reference/data-archive/v12/pipeline/` should show step1_ebm_v0.npz, step2_l5_winds_v0.npz, step3_l4_currents_v12.npz, l6/l7/l8/l9 npz files. `ls modeling/scripts/` should show 00 through 20. `ls modeling/derivations/` should show 00_README + 01-07 + SESSION_LESSONS.
3. **Pick the tier**: default recommended next is Tier 2 (T2.1 → T2.2 → T2.3 → T2.4 in that order).
4. **Before each substep**: write the `derivations/NN_topic.md` first (physical target, equations, constants, alternatives, planned sensitivity). Then write the script. Then run. Then update the derivation doc with achieved results and sensitivity if run revealed new limits.
5. **Test-point verification** after any change: run `query_location.py` on the six habitability-litmus points (see `SESSION_LESSONS_2026-09-13.md` §10) and confirm they still classify as expected.

---

## 6. Rules the fresh session inherits

Read `prompts/CEAROI_MASTER_PROMPT_physical.md` for the operating law. Key rules that matter most for the tier work:

- **ASK-DON'T-DECIDE** (§2): translation choices and empirical constant sweeps must be asked, not decided silently.
- **Habitability bias** (§2c): drift toward habitable = accept + inform; drift toward inhospitable = diagnose + fix.
- **Derivation-doc rule** (§1): every empirical/parametric script ships with its derivation doc alongside.
- **Data preservation** (§1): no discard without asking; `_pre-rerun/` before overwrite.
- **Meta strings** (§1): every npz output carries a `_meta` field.
- **Compute-estimation calibration** (§1): scipy on <3M-cell grids is minutes, not hours.
- **Middle-ground / invest-upfront preferences** (§7): user prefers the pragmatic full-featured option.
- **Track debt** (§8): deferred features documented, not skipped forever.

---

## 7. What NOT to do in the fresh session

- Don't overwrite `_pre-rerun/` backups.
- Don't skip the derivation-doc-first pattern for new empirical/parametric layers. Retroactive docs are expensive and easy to forget.
- Don't estimate compute in hours by default. Actual is minutes.
- Don't run empirical constant sweeps silently. Ask before starting.
- Don't touch the pipeline scripts 00–20 without saving a backup first (they represent stable state).
- Don't attempt L3 re-extract inline with tier work — it's a separate future project.
- Don't tell the user "this will take 2–6 hours" for a scipy computation. If actual estimate is 10 minutes, say 10 minutes.

---

## 8. If Tyler asks for a full "world query" demo

The `query_location.py` script exists and works. It answers questions about a specific (lat, lon) point:
- Climate class (Köppen)
- Annual + monthly T, P, DTR, humidity, cloud (partial)
- Nearest river, basin membership, distance to coast
- Storm-track proximity, TC risk, monsoon domain
- Sea ice status
- Habitability rating

To try it: `python modeling/scripts/query_location.py --lat 60 --lon 105`

Missing from current output (deferred to tier work):
- Waves / swell (T2.3)
- Storm return periods (T3.1)
- Snow depth (T4.1)
- Soil moisture (T4.2)
- Cloud cover (T5.1)
- Tide amplitude (T5.2)

---

## 9. Canon read-out status (unchanged from prior session)

- `canon_final/HABITABILITY_v12.md` — Northwest region complete; other regions pending re-verification against the fresh L4→L9 output.
- Regenerating those read-outs is a downstream task (Setting & Culture prompt, not physical model).
- The physical model has done its job; narrative habitability read-outs are next-track work.

---

## 10. Session cost summary

**This session** (2026-09-12 → 2026-09-13):
- Wall-clock: ~8 hours across two continuation sessions
- Compute: ~45 minutes total (sum of all pipeline solver runs)
- Files created: 20 scripts + 8 derivation docs + this handoff + updated prompt + session lessons
- Data produced: ~1.3 GB across all intermediate + final npz files
- Habitability metric: 78.8% (+10.1 pts vs canon, per user habitability bias)

**Next session projected** (Tier 2 completion):
- Wall-clock: 2–3 hours
- Compute: 5–10 minutes
- Files: 4 new derivation docs + 4 new scripts + T2 output npz files
- New capabilities: monthly currents, storm-track per-location, waves, sea ice thickness

---

## 11. Physical constants (unchanged, one-page reference)

- Radius 6530 mi = 10 509 km
- Gravity 1.215 g = 11.918 m/s²
- Day length 28 hours → Ω = 6.23×10⁻⁵ rad/s = 0.855× Earth
- β equatorial = 1.19×10⁻¹¹ m⁻¹s⁻¹ = 0.518× Earth
- Insolation S₀ = 1.02× Earth (brightening applied)
- Bond albedo 0.30
- OLR intercept A = 232.44 W/m²K
- OLR slope B = 2.09 W/m²K
- Air density ρ_a = 1.42 kg/m³ (higher than Earth's 1.225)
- Atmospheric scale height H_atm ≈ 8000 m
- Reduced gravity g' = 0.0357 m/s²
- Target global mean surface T: 14.20°C (achieved 14.20°C)
- Land 152.03 M sq mi (28.37% of 535 M sq mi sphere)
- Global land-mean annual precipitation: 980.6 mm/yr (achieved 980.7)
- Hadley annual terminus 21.3°; ITCZ envelope ±17°
- Gyre peak ~300 Sv (5× Earth's 65 Sv)

**Grid**: 2625 rows × 5250 cols (~25 km/cell) for annual fields, 656 × 1312 (~100 km/cell) for monthly fields.
