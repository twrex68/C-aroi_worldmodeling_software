# Cëaroi S10 session record: decisions, discussion, work, and preservation

**Integrator-maintained (R14-5). Opened 2026-09-22; a live log, appended as S10 continues.**

- **Read with:** `CEAROI_S10_HANDOFF_2026-09-22.md` (the start point), `CEAROI_S10_PLAN_2026-09-22.md`,
  and the rulings `AUTHOR_RULINGS_2026-09-22_R52.md` … `R69.md`.
- **Full working:** derivations 28–37 in `v3_new_world/modeling/derivations/`.
- **Conversation of record:** the S10 transcript
  `~/.claude/projects/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4b7668d9-b728-49a8-a81b-fc8b64981b2b.jsonl`.

---

## 1. Decision log: the author's words, and the ruling each produced

Quotes are verbatim. Where the author picked from offered options, the option label is quoted.

| # | Author (verbatim) | Ruling / outcome |
|---|---|---|
| 1 | *"read this, access the full project folder, and create a plan to continue. Ask me for clarification at any point needed"* | S10 plan written (`CEAROI_S10_PLAN_2026-09-22.md`) |
| 2 | R47 hold: *"Ocean solve only"*; ADQ-39: *"A, explanation is the lesser density due to a lower fraction of heavier metals above silicon in cearois crust..."*; ADQ-38: *"Show me the audit first"* | R52 |
| 3 | ADQ-38: *"Mark the file head"*; *"re-derive and note that updates will need to be made after full climate pass and sign off"*; *"One pass, plus an early habitability read"* | R52-3/4/5 |
| 4 | *"for adq 39 the recorded explanation is that the crust is comparitively metal poor to earth on frequency... magnetic field ~1.2x earths strength... Illiriac isotopes of metals do not drift lower then the upper mantel... Any portion of this written explanation that does not support the numbers ... is to be handwaved, this is one of the areas the harder sci fi drops and the softer scifantasy takes over"* | R52-1a/b |
| 5 | Planet-calculator block pasted: *"confirm these, point out unseen implications against author habitability, climate, and other goals, and ask questions to resolve."* | planet-block reconciliation doc |
| 6 | *"The sheet — 3.261 / 4.000 / 1.198 g"*; albedo *"keep .31, but compute from model to see if they differ significantly, more for defensibility then anything else"*; pressure *"Decide it at the climate gate"* | R53 |
| 7 | Star: *"we had decided in an earlier step this is a fast spinning energetic star that came from exotic star formation... longer lifespan due to mixing... more energetic UVa/b... help defend the illirium presence/creation..."*; *"Canon's star stands — regenerate the sheet at 1.233"* | R53/R54 |
| 8 | Target: *"the real goal was to produce a slightly cooler earth, the slightly increased greenhouse effect flattens the temperature gradient slightly but not wildly from earths... tropics and deserts with less extreme average and peak temperatures... broad subtropics, continental, temperate, and oceanic climate, and a large scandinavia type climate at the north of LP. targets given were ~1 degree c cooler then earth, but the above narrative description is the tuning target"* | R53-6 (the T1–T6 pattern target) |
| 9 | *"Neither — drop the multiple, set the greenhouse directly"*; *"Re-run the reef case first, then decide"* → *"Switch to the sheet's star (F5.6V, 2.215, a 1.520)"* | R54 |
| 10 | *"why did you not observe rules of the prompt?"* (a §3a failure: greps scoped to pre-chosen files) | a repo-wide search was run; the lesson is recorded |
| 11 | *"1.05 and 1.15 were tunes. run those and 1.1 so we settle at the right temperature and gradient to satisfy habitability goals."* → *"lock 1.05 and proceed"* | R55 (greenhouse 1.05, D_mid 0.80 provisional) |
| 12 | *"plate looks good proceed"* (bed v7 gate 10); *"b"* (F01: fix the port only, freeze the legacy); *"Promote all of F09"*; then *"proceed"* for each of F02, F08 and D03/D04 | R56–R61 |
| 13 | *"release gate proceed"* (the R47 hold on the ocean solve) | R62 |
| 14 | *"yes continue"*; *"Core first, then rebuild overflow"*; Sea Walls: *"Decide after the core baseline"* | R63/R64 |
| 15 | *"Three sectors as the three seas"* | R65-1 |
| 16 | ADQ-40: *"Physics, then your levers"* | R66-1 |
| 17 | *"Keep 0.80"* (D_mid; T2 knowingly marginal); *"Finish the physics first"* | R66-5, R66-6 |
| 18 | *"Explain legacy's 7.6% D first"* | R68-3 |
| 19 | *"whats the best solve to raise the temperature profiles slightly from what you found, my presumption says insolation or distance from the star. 1.4877 AU brings us to a 600 day year but may change insolation too much and warm too high, brightening the star slightly should deliver a tunable increase without changing distance. I dont mind the colder winter world, I would like to bring temperatures up across the globe modestly, 5-10% to reduce the area of truly harsh winters and slightly increase tropics."* | R69-1 (screen) |
| 20 | *"+0.4% → L 2.224"*, then interrupted: *"lets balance them instead. .2% to star and then increase greenhouse from 1.05 to 1.08"*, then interrupted: *"if that's earth then lets do .2% star and 1.065 earth on GH"* | R69-2 |
| 21 | *"Adopt + edit canon"* | R69-4 (canon edited) |
| 22 | *"begin, make sure you are preserving all scripts, full data sets, and a log of decisions and discussion"* | this record; §5 preservation; step 9 begun |

## 2. Rulings index (S10)

| Ruling | Subject |
|---|---|
| R52 | ADQ-38/39 accepted; the metal-poor crust cause; the handwave seam declared |
| R53 | the planet sheet adopted (3.261 M⊕ / 4.000 g/cm³ / 1.198 g); albedo 0.31 held and also computed; pressure deferred |
| R54 | the F5.6V star; the 2.310 L☉ brightening retired |
| R55 | greenhouse 1.05 locked; D_mid 0.80 provisional; T2/T5 opposition found |
| R56–R61 | bed v7 gate 10; F01 island-rule orientation; winds v3 (F09/D01); passages applied (F02); the F08 input graph and loader; D03/D04 physics mask |
| R62–R63 | the R47 hold released; ocean v6 baseline (net circumpolar 176.7 Sv, ACC gate 132.2 Sv) |
| R64 | thermal core v2; the "14 fragments" premise corrected (3 sectors at canon scale) |
| R65 | overflow on the three sectors: 20.6 Sv; **canon's 9.5–11.3 °C north traced to legacy v15, which the legacy itself retired as inflated**; ADQ-40 |
| R66 | the ocean–EBM coupling; D_mid kept at 0.80 by the author; the mouths lever saturates; finish the physics |
| R67 | the D08 ridge is not load-bearing; homogeneous f/H rejected (ACC 840–1,560 Sv); D-ACC debt |
| R68 | the 2-D seasonal air field; a D-dominated world; the legacy discrepancy explained (¾ geography) |
| R69 | star +0.2% (2.2194 L☉) and greenhouse 1.065; the 14.40 °C baseline; **canon edited** |

## 3. Work, derivations and generations (all preserved)

| Derivation | Work | Generations (`v3_new_world/modeling/intermediates/rf1/`) |
|---|---|---|
| 28 | configuration sweep | `polar_bands_20260922_v1`, `star_reef_test_20260922_v1`, `hypsometry_20260922_v1` |
| 29 | greenhouse tune | `greenhouse_tunes_20260922_v1` |
| 30 | bed v6/v7 | `bathymetry_20260922_v6`, `_v7` |
| 31 | island rule (F01) | `test_island_rule_v1` fixtures |
| 32 | winds v3 | `l5_winds_20260922_v3` |
| — | physics mask; freezes v1–v5 | `physics_mask_20260922_v1`, `climate_stage_freeze_20260922_v1..v5.json` |
| — | ocean ports v5/v6 | `l4_ocean_20260922_v5_base`, `l4_ocean_20260922_v6_{base,rb05,rb20}` |
| — | thermal core | `l4_thermal_core_20260922_v1` (defective, kept), `_v2`, `_v3_regress` |
| 33 | overflow | `l4_overflow_20260922_v1_bsea03` (SUPERSEDED), `_v2_{bsea03,bsea15}` |
| 34 | coupling + D_mid + mouths | `l4_ocean_ebm_couple_20260922_v1_{bsea15,bsea03,bsea15_d075,bsea15_d070,*_lever_m2,*_lever_m3}` |
| 35 | D08 ridge + f/H | `bathymetry_20260922_v8_exp_ridge`; `l4_ocean_20260922_v7_{flat_regress,fh_uniform_test2,exp_*,diag_*}`; `_superseded_v7_tests/`; `climate_stage_freeze_20260922_exp_{ridge,noridge}_v1.json` |
| 36 | 2-D air | `l4_air2d_20260922_v1` (SUPERSEDED), `_v2` |
| 37 | R69 warming | `warming_screen_20260922_v1`, **`l4_ocean_ebm_couple_20260922_v2_r69_star1002_gh1065`**, **`l4_air2d_20260922_v3_r69`**; the last two are **the current baseline** |

## 4. Mistakes and corrections (S10)

| # | What went wrong | How it surfaced | What changed |
|---|---|---|---|
| 1 | §3a: greps scoped to pre-chosen files, so the build spec was found late | the author: *"why did you not observe rules of the prompt?"* | repo-wide searches before building |
| 2 | R59's ×1.623 passage factor computed on the wrong grid | measured on the solver grid it is ×0.745 | R59-4 |
| 3 | v5 ocean BC pinned the polar hole and sub-floor landmasses, forcing zero circumpolar flow | diagnosed from the result | v6 |
| 4 | the ACC diagnostic used minimum transport (a spurious 8,307 km channel) | the report contradicted the geography | min-width gate |
| 5 | thermal core v1 produced sub-freezing SST | maximum-principle check | v2 floors at −1.9 °C and reports ice |
| 6 | the "14 fragments" premise | re-measurement | R64-2 correction |
| 7 | overflow v1 first draft used a Dirichlet mouth, the legacy's documented ratchet | reading `sea_temperature_v20` before running | flux mouth mu = Q/(A·h) |
| 8 | overflow v1 fed the limb through only the host basin (52% of sector A) | the limb mass check read 4.4 of 6.3 Sv | v2 uses every mouth-touching basin; v1 kept SUPERSEDED |
| 9 | the ADQ-40 option text called the D_mid re-match "step 8" | my own re-read against the plan | corrected in R66-3 |
| 10 | the f/H uniform test changed the friction form too (a second lever): ACC 177 → 54 | the uniform-depth regression failed | friction reverted to v6's form; test passes to 1.6e-6 |
| 11 | capped f/H runs appeared lost after a shell `exit 1` | processes checked; the outputs had in fact completed | proper background tasks from then on |
| 12 | air2d v1 ported C_land = 2.0e7, which the legacy L7 v24 had already rejected against an Earth benchmark | coasts came out at a 50 °C range (Bergen 15) | v2 uses 6.0e7 with the Earth benchmark in-script; saved to memory |
| 13 | in-process SuperLU segfaulted; BiCGSTAB broke down | a silent exit after phase 5; info −10 | one factorisation per subprocess, with checkpoints |
| 14 | `c1_l4_overflow_v1.py` was patched and renamed in place, destroying the exact v1 source | preservation audit (§5) | **reconstructed** from the transcript as `scripts/_superseded/c1_l4_overflow_v1_RECONSTRUCTED.py`; rule going forward: never edit a generation-producing script in place |

## 5. Preservation audit (2026-09-22)

- **Data:** no generation has been deleted. Superseded generations stay where they are and carry a
  `SUPERSEDED.txt` note. The one exception is the first f/H uniform test, moved to
  `rf1/_superseded_v7_tests/` with its note.
  - **Deleted, stated here:** only intermediate solver checkpoints (`_ckpt_l4_air2d_*`, per-phase
    linear-solve outputs whose results live in the final npz) and the per-phase `A_/b_` scratch
    matrices.
- **Scripts:** every S10 script is in `v3_new_world/modeling/scripts/`. The scratchpad patchers
  and one-offs were copied to `scripts/_s10_patchers/` (with a README).
  - **Edited in place after producing a generation, with defaults still reproducing the
    generation:** `c1_l4_ocean_ebm_couple_v1.py` (added `--d-mid` and `--n-mouths`),
    `c1_l4_ocean_repointed_v7.py` (added the diagnostic `--island-weight`), `c1_climate_stage_freeze_v1.py`
    (added `--override`, for experiment freezes only), `cearoi_climate_loader_v1.py` (added the
    `experiment` purpose; 15/15 fixtures), `test_climate_loader_v1.py` (+3 fixtures).
  - **Not reproducible from a live file:** overflow v1, now reconstructed (mistake 14).
- **Run logs:** copied to `v3_new_world/modeling/logs/s10_run_logs/` (36 files).
- **Going forward (S10 practice from step 9 on):**
  1. A script that has produced a generation is never edited in place; changes go into a new
     version.
  2. Each run's console log is written into its own generation directory.
  3. This record is appended at each decision.

## 6. Current state and open items

- **Baseline:** R69.
  - **Settings:** star 2.2194 L☉, greenhouse 1.065, D_mid 0.80, B_SEA 15.
  - **Inputs:** ocean v6 (flat bottom), winds v3, bed v7.
  - **Results:** mean 14.40 °C, overflow 27.9 Sv, thermal Köppen A 7.5 / C 37.6 / D 54.1 / E 0.7.
- **Open for the author:**
  - regenerate the planet-calculator sheet at 2.2194 L☉
  - canon's D_mid line (R66-5 settled it at 0.80; not yet written into canon)
  - the ridge as geography (R67-1)
  - ADQ-31, 32, 33 (decided at L6/L7) and ADQ-26
- **Open debt:**
  - D-ACC (R67-3)
  - the §3c gyre tension (R63-4)
  - B_EFF and resolution sensitivity
  - kal_ushar 2.568 against R44's 7.31
  - freshwater 3.34 against canon's 2.62
  - no seasonal snow/ice albedo in air2d
- **Next:** S10 step 9. L6 precipitation and L7 Köppen on the R51-2 basis: 16 model phases,
  classified on twenty 30-Ed windows plus a weighted 20-Ed remainder, with BW reported separately.
  Remove or declare the F07 precipitation rescale, and decide ADQ-33.

---

## 7. Running log (appended)

- **2026-09-22: step 9 begun** at the author's direction (entry 22), after the preservation
  audit above.
- **2026-09-22: freeze v6 issued** (`c1_climate_stage_freeze_v2.py`; v1 of the script is kept).
  It registers the R69 baseline as approved, under R69-4: `climate_coupled` = coupling v2 r69, and
  `air2d` = air2d v3 r69. The loader pointer moved v5 → v6, and the loader fixtures stay 15/15
  green. **v5 is kept.**
- **2026-09-22: L6 v1** (`c1_l6_precip_v1.py` → `rf1/l6_precip_20260922_v1/`, with `run.log` inside).
  - **F07 removed.** No rescale is applied; the α it would have applied is 0.787.
  - **P_base read as an Earth-analog rate** (mm per 360 Ed). Units test: land 723 against Earth's
    ~789, **supporting the reading**. The legacy reading would give 331, a units-driven desert bias.
    The ocean rate is 1.5× Earth, because the parametric profile is land-oriented; this is recorded
    as a limitation.
  - Windward/leeward ratio 1.97×.
- **2026-09-22: L7 v1** (`c1_l7_koppen_v1.py` → `rf1/l7_koppen_20260922_v1/`). R51-2 calendar,
  exact window weights, freshwater excluded.
  - **Main classes:** A 7.8 / B 32.2 / C 23.4 / D 35.8 / E 0.9.
  - **Desert:** BW 5.8%, **outside R14's 0.5–3%**.
  - **Summer-dry:** Csa 15.8% and Ds 15.1%, i.e. summer-dry on 31% of land.
  - **Window alignment:** a +15 Ed offset leaves 99.2% of land in the same main class.
  - Plate: `l7_koppen_20260922_v1_plate.png`.
- **Diagnosed from the v1 plate:**
  1. **A defect:** cell-scale orographic speckle. Being fixed as L6 v2, with slopes taken from
     100-km-smoothed elevation as the one change.
  2. **A model-structure signature for the author:** P_base shifts rigidly with the ±15° ITCZ,
     storm track included. At 35–45°N rainfall therefore swings 2.6–3.8× over the year with a
     summer minimum, which produces the widespread Cs/Ds. The legacy had the same signature.
- **2026-09-22: L6 v2 + L7 v2.** v2 carries one change: orographic slopes from 100-km-smoothed
  elevation.
  - **Main classes:** A 7.8 / B 27.3 / C 25.4 / D 38.6 / E 0.9.
  - **BW 2.9%, now inside R14.**
  - Summer-dry climates on 31% of land.
  - L7 v2 takes `--l6` / `--tag` (L7 v1 is untouched).
  - Derivation 38, R70. Plate: `l7_koppen_20260922_v2_l6v2_plate.png`.
  - **Awaiting the author:** ADQ-33, and the storm-track treatment.
- **Author, 2026-09-22 (entry 23):** storm track *"Both, one at a time"*; ADQ-33 *"Decide after storm fix"* → R70-5.
- **2026-09-22: both levers run** (R70-6, derivation 38.5).
  - **Storm track ½:** summer-dry 31 → 24%; L/P-north Dfb 7 → 16%.
  - **+ Earth-fit convection:** B 24.8%, BW 3.3%, summer-dry still 24%.
  - **Remainder:** coastal, split west/east 56/44, i.e. the missing subtropical-high asymmetry.
  - **Generations:** `l6_precip_20260922_v3_{sf05,sf0333}`, `_v4_conv_{fit,half,x1p5}`, and L7 v2 on each.
- **Author, 2026-09-22 (entry 24):** L6 baseline *"Storm ½ only"*; third lever *"Build it,
  measured alone"*; ADQ-33 *"After the 3rd lever"* → R70-7.
- **2026-09-22: the third-lever premise failed** (R70-8, derivation 38.7). The ocean has no
  coastal upwelling (debt D-UPW).
  - **The real cause:** a no-lag circulation against a lagged surface climate (124 Ed derived).
  - **Partial screen:** summer-dry 24 → 18%, Cs 15.3 → 9.8%.
  - **Proposed:** lag L5 + air2d + L6 consistently. Awaiting the author.
- **Author, 2026-09-22 (entry 25):** lag *"Consistent lag, full chain"*; upwelling *"Build it
  now"* → R70-9. Order: the lag, then upwelling, each measured separately.
- **2026-09-22: lever A (the circulation lag) done** (R70-10).
  - winds v4 → freeze v7 → air2d w4 → freeze v8 → L6 v6 → L7.
  - **Summer-dry 9.9%, L/P-north Dfb 38%; BW 4.7%, E 3.0%.**
- **Lever B (upwelling)** built in `c1_l4_ocean_ebm_couple_v3.py` → `l4_ocean_ebm_couple_20260922_v3_r69_upw`.
  - The cooling is only −0.7 to −1.3 K and nearly symmetric between coast types (Earth: −4 to −6 K
    on eastern boundaries only). The winds lack the subtropical anticyclones.
  - Being run through the chain as an EXPERIMENT: `climate_stage_freeze_20260922_exp_upw_v9.json`;
    scripts L6 v7 and L7 v3 (with `--freeze`).
- **2026-09-22: lever B (upwelling) measured, and the L6 v8 spoke fix** (R70-11).
  - **A:** B 29.6, BW 4.9, summer-dry 9.9, L/P-north Dfb 37.8.
  - **A+B:** B 28.1, BW 4.4, summer-dry 10.2.
  - **Upwelling:** weak and symmetric, because there are no subtropical anticyclones in L5.
  - **Awaiting the author:** adopt, ADQ-33, and L5 highs.
- **Author, 2026-09-22 (entry 26):** *"build in subtropical highs to lf then re run to see what it suggests about q 1 and 2"* → R70-12.
- **2026-09-22: subtropical highs** (R71, derivation 39).
  - **The chain:** winds v5 (superseded) → v6 (8 hPa, Earth-anchored) → ocean v7 exp_sth (gyres ×2)
    → core v3 sth → coupling v3 r69_sth{,_upw} → air2d v4 → L6 v8 → L7 v3.
  - **Freezes:** exp_sth_v11..v14.
  - **Results:** B 26.5 / 25.1; BW 4.7 / 4.3; Cfa 7.7; L/P-north Dfb 31%.
  - **Suggestion:** adopt lag + highs, keep upwelling experimental, and treat ADQ-33 as authorial.
- **Author, 2026-09-22 (entry 27):** *"adopt lag and highs, keep upwelling experimental, accept
  4.5% desert"* → R71-2. The lag and highs are the production baseline (freeze v15); upwelling
  stays experimental; ADQ-33 is resolved (BW 4.7% accepted).
- **Author, 2026-09-22 (entry 28):** *"record all scripts, data, notes, and a log of the
  conversation, mistakes, lessons learned, successful results and their reason (both what you did
  and what the model did right), and a description of the useful and up to date models, code, and
  scripts with pointers to where they are."* → `CEAROI_S10_COMPLETE_RECORD_2026-09-22.md`.
- **2026-09-22/23: adoption applied.** Freeze v15 (`c1_climate_stage_freeze_v5.py`; loader → v15;
  15/15). Complete record written. Preservation manifest: 444 entries, 3.63 GB. Bash (Git-Bash)
  failed at startup; the remaining work used PowerShell and the file tools.
- **Author, 2026-09-23 (entry 29):** *"look at these"* (the Codex catalogue
  `ChatGPT/project_catalog_20260923/`: INDEX, ARCHIVE_PROPOSAL, MODEL_CONSOLIDATION_PROPOSAL,
  PROMPT_GUIDE). The integrator verified its claims at source; all held.
- **Author, 2026-09-23 (entry 30):** *"Correct records + M0 dossier"* and *"Plan the R7 + b1 cold
  bundles"* → R72.
  - Records corrected.
  - M0 dossier `v3_new_world/modeling/releases/R71/`; freeze **v16** (39 inputs; loader → v16).
  - Archive manifests and a plan in `v3_new_world/modeling/archive_plans/`. Nothing moved.
- **Author, 2026-09-23 (entry 31):** destination *"F: Elements"*, *"Plain copy"* → R72-3.
  - The A1 (R7) + A2 (b1) bundles were copied to `F:\Cearoi_cold_archive\S10_R72\`.
  - **All 996 files verified by sha256** (0 mismatches); the sample restore passed.
  - The working copies are untouched; their removal awaits the author.
- **Author, 2026-09-23 (entry 32):** *"m1"* → R72-4.
  - Built winds v7 (interface-only), the replay scenario, and the runner `c1_replay_r71_v1.py`.
  - **The R71 chain replays byte-identically, all 7 stages** (74/74 arrays; derivation 40).
  - The host was found unstable: random Python crashes and memory corruption, on an i9-14900F.
    Four attempts were needed. All fault logs are kept in `releases/R71/replay_rp1/logs/`.
- **Author, 2026-09-23 (entry 33):** *"make sure all of this is being saved as rerunnable code,
  models, seeds, data, scripts, etc. Make sure all data we produce for this project is saved and
  tracked by generation and what drove its creation in the meta data."* → **R73-1 (standing)**.
  - Built `cearoi_provenance_v1`, `c1_tracked_run_v1` (PROVENANCE.json + RUN_LEDGER) and
    `c1_generation_registry_v1..v4`.
  - Registry `GENERATION_REGISTRY_20260923_v3`: 10,110 files hashed, 1,985 code versions stored,
    518 generations; lineage heights → stitch → climate.
  - Errata E001/E002: stale producer strings in L7 v3 and L6 v7.
  - Master prompt §3d added. Derivation 41.
  - The host now crashes plain Python (1/8 stress).
- **Author, 2026-09-23 (entry 34):** *"after this move on to layer 8"* → S10 step 10, L8 hydrology.
- **Author, 2026-09-23 (entry 35):** answered ADQ-41…44 with every recommended option → **R74**:
  - native-sheet routing;
  - a 16-phase snow + soil bucket with Priestley–Taylor PET and the corrected Fu as the check;
  - closed basins by water balance;
  - the Carrand falls outlet added.

  Dossier: `CEAROI_L8_DOSSIER_2026-09-23.md`. The L8 build starts.
- **Running log, 2026-09-23 — L8 stage A and the pilot (derivation 42).**
  - Stage A (`l8_water_balance_20260923_v2_a2`): land runoff ratio 0.403, ET ratio 0.597, Fu ω 2.29.
    The Earth anchor gives runoff 0.246 against 0.35–0.41 observed; calibration is open (ADQ-45).
  - Pilot on Ela Tarëm, runs p1 → p5. Five defects were found and fixed in new versions: two-way lake
    seal, roughness pits, merged lake reservoirs, gapped burned course, lake exit bypass.
  - **L8 pilot p5:** mass balance closes; lake 1 outflows 34,388 m³/s via ET-61 (mouth 36,798);
    17.9% endorheic.
  - Lake 2 deficit flagged. Comb rivers on the smooth plains (ADQ-46).
  - Plate sent to the author.
- **Author, 2026-09-23 (entry 36):** on the L8 pilot plate, the author chose (→ **R75**):
  - seeded meander noise (ADQ-46);
  - calibrate evaporation to the anchor (ADQ-45);
  - keep ET lake 2 freshwater (ADQ-47);
  - keep the 100 km² pit floor.
- **Running log, 2026-09-23:** R75-2 calibration refused (0.35 is unreachable within the physical ranges).
  - **Author: keep α 1.26 (R75-2a).**
  - Pilot p6 (R75-1 meander noise + R75-3): sinuosity p50 1.234 (target 1.15–1.24); endorheic
    17.9% unchanged; mass balance closes.
  - Plate sent for sign-off.
- **Author, 2026-09-23 (entry 37), on the p6 plate:** *"dont fill mountain valleys with water ... almost all
  of which should have drainage paths through passes and down slopes ... pixel resolution is still
  multiple kilometers"* → **R75-5**.
  - Driver v7 (rim/floor test) and v8 (10-km surroundings test).
  - Pilot p8: 1,047 valleys breached; endorheic share 13.4%.
  - The arid-lowland terminal lake along the eastern range (a plains-floored basin) is left to the
    water balance.
  - Plate sent.
- **Author, 2026-09-23 (entry 38):** *"for now this is fine, if this pattern creates large numbers of large volume
  salt basins we will revisit that specific aspect. lets proceed"* → **R76**.
  - The p8 method is approved, with salt basins on the watch list; staged rollout.
  - Stage 1 launched on eight sheets.
- **Author, 2026-09-23 (entry 39):** the canon Carrand falls box now lies in high mountains; the author chose
  *"I'll mark the location"* → **ADQ-48 open**.
  - Locator plate sent.
  - LP waits for the mark.
- **Author, 2026-09-23 (entry 40):** *"marking of falls is correct on the locator plate"* → **R77-1**: the falls are at the natural
  spill, 62.5°N 73.4°E.
- **Author, 2026-09-23 (entry 41):** organic Riftlands rim before LP hydrology (≤ ~5% size change) → **R78-1**.
  - Four tracked attempts. v4 is the candidate: floor area −0.12%, outline std 2.59 → 4.64%.
- **Running log:** L8 stage 1 is DONE on 8 sheets (summary `l8_stage1_summary_20260923_v1`).
  - Endorheic 7.6% (area-weighted); 57 terminal basins ≥ 1 km³/yr, the largest ~56 km³/yr (Aral-scale).
  - **18 ruled great lakes run deficits:** Arisca 5/5, Karas Guran 5/5, Alturasia 5/5, Kethara 1, Maris 1.
    This goes to the author as ADQ-49.
  - Wrapper lesson: overlapping tracked runs fail (tracked_run v2 made).
- **Author, 2026-09-23 (entry 42):** on the rim v4 plate, *"rougher, allow it to deform from a circle slightly more. stronger
  fine-scale bays and promontories (still within the 5% size cap). especially in north west quadrant"*.
- **Entry 43:** on ADQ-49, *"Flag the climate instead"* → **R79**.
- **Entry 44:** *"we were always going to do a re-run of l4-8 at least twice for convergence, feedback, and tuning"* → R79-2.
- **Entry 45:** *"crater rim should deform away from mountains"*.
- **Running log:** rim builds v5 (spiky, rejected) and **v6 (candidate: radius std 5.85%, area −0.62%)**.
- **Author, 2026-09-23 (entry 46):** *"use the outline in yellow on Rift outline_lp_rift_organic_diff_plate.png"* → **R78-2**.
  - `l3_rift_authored_v6`: the floor edge lies on the author's line (p50 0.0 / p95 1.4 px); area −1.96%.
  - `cearoi_sheet_geom_v2` points LP at `heights_v16_20260923_v12`.
- **Author, 2026-09-23 (entry 47):** the Riftlands hydrology specification (R80-1, verbatim in the ruling).
- **Entry 48:** "Eterna + Noxa", "Secondary windows" → R80-2.
- **Running log:**
  - LP L8 on driver v11 (`l8_routing_20260923_v11_r2_lp`): Carrand outflow 117,319 m³/s over the falls; one merged
    rift sink exported 1,796 km³/yr. That result led to ADQ-50.
  - Polnaria L8 (`..._v11_r3_polnaria`): P 208 mm/yr, runoff ratio 0.186, largest river 189 m³/s.
  - Driver v12 (R80) is running on LP.
- **Author, 2026-09-23 (entry 49):** falls sites "1, 2, 4/5" and "Capture a river" → R80-3.
- **Running log:**
  - LP drivers v12 → v15: the divide, the falls capture made binding, distinct rivers.
  - LP `v15_r7_lp`: falls 2,598 / 394 / 117 m³/s; aquifers west 191.9 and centre-east 295.3 km³/yr.
  - World-only islands + Titha done (Titha largest river ~5,900 m³/s).
  - **L8 pass 1 COMPLETE:** endorheic 9.1%; 104 terminal basins ≥ 1 km³/yr; largest 172 km³/yr (ET eastern
    lowland). Derivation 43.
- **Author, 2026-09-23 (entry 50):** *"second l4-8 pass"* → **R81**.
  - Entry 51: all four levers A–D approved, run in order, each measured before the next.
  - Entry 52: *"retry"*, after a session break.
  - Entry 53: *"proceed"*, after a second session break.
- **Running log (pass 2):**
  - **Lever A:** lake field (13.77 M km²), L6 v9 p2a after 14 attempts (host), then the chain → deficit lakes
    18 → 17 and B 26.5 → 24.8.
  - **Lever B:** L6 v10 p2b, recycling diagnostic 0.448 (Earth ~0.40), chain.
    - The Maris re-run was bit-identical.
    - Deficit lakes 17 → 11; B 24.8 → 18.0; land runoff ratio 0.482. The land is now wetter than the Earth anchor.
    - Recorded in R81.
- **Author, 2026-09-23 (entry 54):** on lever B's wet overshoot, *"Carry B, tune later (Recommended)"*.
  Lever B carries into C and D; the wet side is tuned in the convergence pass (R79-2) → R81 lever B.
- **Author, 2026-09-23 (entry 55):** on the lever-C method, *"Seasonal only (Recommended)"*. The L8 snow anomaly goes
  around the calibrated ramp with the annual absorbed shortwave held, so the R71-2 calibration stands. The full energy
  effect (land −3.5 °C on the column, global −0.77 °C) is deferred to the tuning pass.
  - Scope: `l4_snow_albedo_scope_20260924_v1_p2b`.
- **Author, 2026-09-23 (entry 56):** *"Preserve every generation, its exact source and its reasoning"*. This restates
  R73-1. The pass-2 preservation audit it triggered found:
  - **62 scratchpad patchers, probes and record writers** existed only in the session scratchpad. They are copied,
    hash-verified, into `scripts/_s10_patchers/` (`archive_scratchpad_v1.py`, `PATCHER_MANIFEST.json`, README catalogue).
  - **The pass-2 experiment freezes and chain logs** were made outside the tracked wrapper. They get backfilled
    sidecars (`c1_provenance_backfill_pass2_v1.py`): exact overrides diffed against v16, the ruling, and the chain
    script and freeze tool hashed into the code store.
  - **`l8_routing_20260923_v15_p2a_kal_ushar` has no PROVENANCE** (the wrapper crashed after the producer, as with
    lever B Maris). It is re-run tracked and bit-compared. The lever-C chain's done-check now requires PROVENANCE.json.
  - **The climate loader's hash differs from freeze v16.** The cause is the FREEZE pointer re-point v15 → v16 after
    the freeze was cut. The v16-era text was reconstructed EXACTLY (sha 41a6682d…) and stored in the code store;
    this is erratum **E003**.
- **Running log (pass 2, lever C):**
  - air2d v5 passed the null regression (12/12 identical); the lever run was energy-neutral (3e-16).
  - The wind lags moved +12 / +3 Ed, so the full L4 loop was re-run and reached a fixed point.
  - L6–L8 ran on all eleven sheets.
  - Results: deficit lakes 11 → 10; C 27.0 → 25.4 and D 43.0 → 45.3; runoff ratio 0.504; the Carrand 150k m³/s.
  - Preservation pass done (R81); registry v5. **Lever D (lake storage routing) is next.**
- **Author, 2026-09-23 (entry 57):** *"proceed"* → lever D.
- **Running log (pass 2, lever D):**
  - `cearoi_route_v3` (level-pool storage) and driver v16. The null regression is 17/17 identical.
  - The Earth anchor, Ladoga–Neva, has the right timing, amplitude bracketed by w_coef 2.5–5.
  - 11 sheets are done. The Carrand now runs 144.5–152.8k m³/s across the year (was 0–349k); every great-lake outlet
    flows year-round; annual results are unchanged. Non-lake rivers stay flashy (finding: no channel delay or
    baseflow).
  - **PASS 2 COMPLETE.**
- **Author, 2026-09-23 (entry 58):** *"once this is done document all work and write a comprehensive session description
  including all discussions, mistakes, successes, findings, data, and files. then write a handoff for taking this
  finalized work and doing one more high detail cosmetic carve into the topography layer before preserving everything
  for layer 9 build, creation of the ~30k world map, and the associated continent images, and building the 3d
  multilayer globe artifact with data overlays, and point to point route measuring on the surface."*
  - Written: `CEAROI_S10_COMPLETE_RECORD_2026-09-23.md`, `CEAROI_S11_HANDOFF_2026-09-23.md` and derivation 44.
  - ADQ-53…59 were added to the decision queue.

