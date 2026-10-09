# Cëaroi S10, part 2: the complete record (2026-09-23)

**Integrator-maintained (R14-5).** This record covers the second half of S10, 2026-09-23:
- M1, the byte-identical R71 replay;
- R73-1, the provenance system;
- L8 hydrology, from method through pilot to pass 1 on every sheet;
- the Riftlands rim and hydrology;
- pass 2 of L4–L8 (levers A–D);
- the preservation pass.

The author asked: *"document all work and write a comprehensive session description including all discussions,
mistakes, successes, findings, data, and files."*

**Companion documents:**
- **`CEAROI_S10_COMPLETE_RECORD_2026-09-22.md`** covers S10 part 1: planning, canon repair, the ocean heat chain,
  R69 warming and step 9 (L6/L7). This record does not repeat it.
- **`CEAROI_S11_HANDOFF_2026-09-23.md`** is where the next session starts.

**Paths.** `rf1/` = `v3_new_world/modeling/intermediates/rf1/`; `scripts/` = `v3_new_world/modeling/scripts/`;
`registry/` = `v3_new_world/modeling/registry/`.

**Conversation of record:** the session transcript
`~/.claude/projects/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4b7668d9-b728-49a8-a81b-fc8b64981b2b.jsonl`.
The author's words are quoted verbatim in `CEAROI_S10_SESSION_RECORD_2026-09-22.md` §7, entries 29–56 and later.

---

## 1. Where to look

| you want | read |
|---|---|
| the next steps | `CEAROI_S11_HANDOFF_2026-09-23.md` |
| the current state in one table | `CEAROI_CURRENT_STATE_MANIFEST.md` (⭐ CURRENT box) |
| why each decision was taken | `AUTHOR_RULINGS_2026-09-23_R72.md` … `R81.md` |
| the physics and numbers | derivations 40–44 (`v3_new_world/modeling/derivations/`) |
| the author's words, in order | session record §7, entries 29 onward |
| every file, hash, code version and generation | `registry/GENERATION_REGISTRY_20260923_v8.json` (+ `.md`, `GAPS_*`, `FILE_INVENTORY_*`, `CODE_INDEX_*`) |
| why a folder is named `_FAILED_aN` / `_NOPROV_aN` | `registry/SET_ASIDE_REGISTER.json` |
| every patcher, probe and record writer | `scripts/_s10_patchers/` (README + `PATCHER_MANIFEST.json`) |
| the L8 method as proposed | `CEAROI_L8_DOSSIER_2026-09-23.md` |

---

## 2. The model as it now stands, layer by layer (how to run each)

**Production freeze:** `rf1/climate_stage_freeze_20260922_v16.json` holds the R71-2 baseline (39 inputs). The loader
`scripts/cearoi_climate_loader_v1.py` points at v16.

**Pass 2 is EXPERIMENT status.** Its generations live under `_exp_` freezes; §2.3 says which ones carry the pass-2
state. Nothing from pass 2 is in a production freeze yet. Adopting it is an author decision (handoff §0).

### 2.1 Standing mechanics

- **Tracked runs (R73-1):**
  `python c1_tracked_run_v2.py --authority "<ruling>" --why "<reason>" -- <producer.py> <args>`.
  - It writes `PROVENANCE.json` into every new generation: why, command, code and closure hashed into
    `registry/code_store/`, freeze, inputs with hashes, seeds, environment, outputs.
  - It appends to `registry/RUN_LEDGER.jsonl`.
  - **Never run two tracked runs at once:** each claims every new rf1 entry in its window.
- **Retries:** chains retry up to 12–20 times, because the host is unstable (§6).
  - Failed generation folders are renamed `<gen>_FAILED_aN`; a complete output without provenance becomes
    `<gen>_NOPROV_aN`.
  - **Never deleted.** Listed in `registry/SET_ASIDE_REGISTER.json`.
- **A chain's done-check requires `PROVENANCE.json`,** not just the npz (§5, mistake M-17).
- **Experiment freezes:** `python c1_climate_stage_freeze_v6.py --out rf1/climate_stage_freeze_<date>_exp_<tag>.json
  --override name=relpath@version ...`.
  - Freezes made outside the wrapper get a backfilled `<file>.provenance.json`
    (`scripts/c1_provenance_backfill_pass2_v1.py`).
- **Replay of the R71 production chain:** `python scripts/c1_replay_r71_v1.py`, scenario
  `releases/R71/scenario_r71_replay_v1.json`. It reproduces seven stages byte-identically (derivation 40).
- **Registry refresh:** `python scripts/c1_generation_registry_v5.py` (v5 tolerates sidecars without a code block),
  then `python scripts/c1_set_aside_register_v1.py`.

### 2.2 The chain, and the pass-2 generation of each layer

**The pass-2 state of record is lever D.** It runs on lever C's loop freeze `climate_stage_freeze_20260924_exp_p2c_f7`.

| layer | script (current) | how to run (as used in pass 2) | pass-2 generation | notes |
|---|---|---|---|---|
| L5 winds | `c1_l5_winds_v7.py` | `--tag p2c --freeze <f0> --purpose experiment --lag-entry air2d` | `l5_winds_20260922_v7_p2c` | lags derived from the snow-albedo air2d: land 119.5 Ed, circulation 127.1 Ed |
| L4 ocean ψ | `c1_l4_ocean_repointed_v7.py` | `--run --topo flat --tag p2c_ocean --freeze <f1>` | `l4_ocean_20260922_v7_p2c_ocean` | |
| thermal core | `c1_l4_thermal_core_v3.py` | `--tag p2c --freeze <f2>` | `l4_thermal_core_20260922_v3_p2c` | |
| coupling | `c1_l4_ocean_ebm_couple_v3.py` | `--b-sea 15 --s0-scale 1.002 --greenhouse 1.065 --core <core npz> --tag p2c --freeze <f3>` | `l4_ocean_ebm_couple_20260922_v3_p2c` | A 199.5765 (baseline 199.5765); mean 14.40 °C |
| 2-D air | **`c1_l4_air2d_v5.py`** | `--tag p2c_loop --coupled <coupling dir> --s0-scale 1.002 --freeze <f4> --snow-wb l8_water_balance_20260923_v2_p2b` | `l4_air2d_20260924_v5_p2c_loop` | **lever C:** seasonal snow albedo, energy-neutral |
| L6 rain | **`c1_l6_precip_v10.py`** | `--lake-field <lake_field_v1.npz> --land-et <p2a water_balance_v1.npz> --storm-frac 0.5 --tag p2c --freeze <f5>` | `l6_precip_20260924_v10_p2c` | **lever A** (lake field) + **lever B** (land evaporation) |
| L7 Köppen | `c1_l7_koppen_v3.py` | `--l6 l6_precip_20260924_v10_p2c --tag p2c --freeze <f6>` | `l7_koppen_20260922_v3_p2c` | |
| L8 stage A | `c1_l8_water_balance_v2.py` | `--tag p2c --freeze <f7> --purpose experiment` | `l8_water_balance_20260923_v2_p2c` | kernel `cearoi_hydro_v2`, α 1.26 |
| L8 stage B | **`c1_l8_route_sheet_v16.py`** | `--slug <s> --tag p2d_<s> --freeze <f7> --purpose experiment --lake-storage` | `l8_routing_20260924_v16_p2d_<slug>` | **lever D:** level-pool lake storage; router `cearoi_route_v3` |

**The chain scripts** are in `scripts/`, one per lever; each re-runnable and resumable:
- `c1_pass2_leverA_chain_v1.ps1`;
- `c1_pass2_leverB_l6_v1.ps1`, `c1_pass2_leverB_chain_v1.ps1`, `c1_pass2_leverB_recycling_v1.ps1`;
- `c1_pass2_leverC_air2d_v1.ps1`, `c1_pass2_leverC_chain_v1.ps1`;
- `c1_pass2_leverD_chain_v1.ps1`.

**The comparisons** are `c1_pass2_compare_v1.py` (levers A–C) and `c1_pass2_compare_v2.py` (lever D, adding the
seasonal record).

### 2.3 L8 hydrology in brief (derivations 42–44)

**Stage A.** This is the 16-phase water balance on the 656×1312 climate grid (`cearoi_hydro_v2`):
- TOA insolation, and Priestley–Taylor PET at α 1.26 (R75-2a);
- snow, soil, groundwater and a glacier steady state;
- the correct Fu law as the check (F12);
- an Earth anchor run through the same kernel.

**Stage B.** This routes on the native sheets (`c1_l8_route_sheet_v*`, `cearoi_route_v2/v3`):
- the priority flood uses one-way lake gates;
- receivers are steepest-descent (acyclic), processed in Kahn order;
- accumulation is annual plus 16-phase, with Strahler order;
- depressions under 100 km² are filled; larger ones are decided by water balance (R74-3);
- mountain valleys are breached (R75-5), and plains get seeded meander noise on a routing COPY (R75-1);
- ruled lakes are forced-spill (R12);
- LP has the Carrand falls (R77-1) and the Riftlands divide, falls and aquifers (R80).

**Approved heights are never modified by L8.**

**Geometry.** `cearoi_sheet_geom_v2` sets each sheet's heights, partition, canyon and drainage graph:
- LP: `heights_v16_20260923_v12`, the R78-2 authored rim;
- Ela Tarëm: `heights_v14_20260921_v2`;
- the other sheets: `heights_v14_20260920_v1`.

---

## 3. What was done, in order (the conversation, with the reasoning at each turn)

### 3.1 The Codex catalogue, M0 and the cold archive (R72; entries 29–31)
- The author: *"look at these"*, pointing to the Codex catalogue `ChatGPT/project_catalog_20260923/`. Every claim was
  verified at source and held (R72-1):
  - four direct-path reads that bypass the loader;
  - the thermal core missing from freeze v15;
  - winds v6's fixed output directory and unpinned lag seed;
  - a file count of 437 instead of 444;
  - terrain-freeze library drift.
- *"Correct records + M0 dossier"*:
  - the records were corrected;
  - the R71 release dossier was built (`releases/R71/DOSSIER.md`: 17 consumed artifacts, exact parameters,
    26-file code closure);
  - freeze **v16** (39 inputs).
- *"Plan the R7 + b1 cold bundles"*, then *"F: Elements"* / *"Plain copy"*:
  - 996 files (83.3 GiB) were copied to `F:\Cearoi_cold_archive\S10_R72\`;
  - every one was re-hashed on F: with 0 mismatches, and a sample restore passed;
  - the working copies are untouched, and **removing them is still the author's decision.**

### 3.2 M1: the R71 replay (R72-4; derivation 40; entry 32)
- The author: *"m1"*.
- Built winds v7 (interface-only), the replay scenario and `c1_replay_r71_v1.py`.
- **All seven stages byte-identical, 74/74 arrays.**
- Four attempts were needed. This exposed **the host instability** (§6).

### 3.3 R73-1: provenance for everything (derivation 41; entry 33)
- The author: *"make sure all of this is being saved as rerunnable code, models, seeds, data, scripts, etc. Make sure
  all data we produce for this project is saved and tracked by generation and what drove its creation in the meta
  data."*
- **Built:**
  - `cearoi_provenance_v1` (the schema and code store);
  - `c1_tracked_run_v1` → v2 (v2 skips folders another run owns);
  - `c1_generation_registry_v1…v4`, later **v5**;
  - `PROVENANCE_ERRATA.json`: E001 (L7 v3 labelled v2) and E002 (L6 v7 labelled v6), later **E003** (§5).
- **Master prompt §3d** carries the standing rule.

### 3.4 L8 hydrology: method, pilot, rollout (R74–R80; derivations 42–43; entries 34–49)
- *"after this move on to layer 8"*. The dossier offered ADQ-41…44, and the author took every recommendation (R74):
  - native sheets;
  - the 16-phase snow + soil bucket with Priestley–Taylor PET;
  - closed basins by water balance;
  - the Carrand falls outlet ADDED.
- **Ela Tarëm pilot, p1–p8.** Each run exposed one defect, and each fix is a new driver version (M-4…M-8):
  - p5: mass balance closes; lake 1 outflows 34,388 m³/s via ET-61; 17.9% endorheic.
- **R75, the author on the pilot:**
  - seeded meander noise (sinuosity p50 1.234, target 1.15–1.24);
  - calibrate to the Earth anchor. This proved **unreachable** in the physical range (α 1.00 gives only 0.304
    against 0.35), and the author kept α 1.26 (R75-2a);
  - ET lake 2 stays freshwater through an author-sustained inflow;
  - the 100 km² floor stays.
- **R75-5, the author on the p6 plate:** *"dont fill mountain valleys with water, they should have some rivers, streams,
  and lakes, almost all of which should have drainage paths through passes and down slopes. You've filled every
  mountain valley because the scale of terrain is incorrectly reading them as closed since pixel resolution is still
  multiple kilometers."*
  - Drivers v7/v8 breach them: 1,047 valleys; endorheic 17.9 → 13.4%.
- **R76:** *"for now this is fine, if this pattern creates large numbers of large volume salt basins we will revisit
  that specific aspect. lets proceed"*. This set the salt-basin watch and the staged rollout.
- **R77:** the Carrand falls at the natural spill point, 62.5°N 73.4°E (*"marking of falls is correct on the locator
  plate"*).
- **R78, the organic Riftlands rim:**
  - The request: *"…give some fractal edging … without impacting the size more then ~5%"*.
  - The author's feedback: *"rougher … especially in north west quadrant"*, then *"crater rim should deform away from
    mountains"*.
  - Organic v1–v6 were built, then the author gave an **outline** (*"use the outline in yellow on Rift
    outline_lp_rift_organic_diff_plate.png"*).
  - Authored v1–v6 → `heights_v16_20260923_v12`: the floor edge lies on the author's line (p50 0.0 / p95 1.4 px);
    area −1.96%.
- **R79:** 18 ruled great lakes run deficits. *"Flag the climate instead"*, and *"we were always going to do a re-run of
  l4-8 at least twice for convergence, feedback, and tuning"*.
- **R80, the Riftlands hydrology.** The author's specification, verbatim in R80-1:
  - the rim is a divide;
  - falls at low saddles 1, 2 and 4, each capturing a river;
  - two aquifer systems (west Noxa + Inferma, centre-east Eterna + Arctinis).
  - Built as drivers v12–v15.
- **L8 pass 1 complete** (`l8_pass1_summary_20260923_v1`):
  - endorheic 9.1%;
  - 104 terminal basins ≥ 1 km³/yr, the largest 172 km³/yr;
  - the Carrand ~117,000 m³/s;
  - falls 2,598 / 394 / 117 m³/s; aquifers 191.9 / 295.3 km³/yr.

### 3.5 Pass 2 of L4–L8 (R81; entries 50–55; derivation 44)
- The author: *"second l4-8 pass"*. All four levers were approved, run in order, each measured before the next:

| lever | what | deficit lakes | Köppen A / B / C / D / E | land runoff ratio | notes |
|---|---|---|---|---|---|
| pass 1 | — | 18 (+ LP 4) | 8.8 / 26.5 / 21.9 / 39.9 / 3.0 | 0.403 | |
| **A** | L8 lake surfaces into L6 (13.77 M km² of freshwater) | 17 | 8.9 / 24.8 / 22.6 / 40.7 / 3.0 | 0.415 | L6 v9, 14 attempts (host) |
| **B** | L8 land evaporation replaces the fixed 40% recycling | **11** | 8.9 / **18.0** / 27.0 / 43.0 / 3.0 | **0.482** | recycling **0.448** (Earth ~0.40); author: *"Carry B, tune later"* |
| **C** | seasonal snow albedo in air2d, energy-neutral | 10 | 9.1 / 17.5 / 25.4 / 45.3 / 2.6 | 0.504 | lags +12 / +3 Ed → full L4 loop, at a fixed point; author: *"Seasonal only"* |
| **D** | level-pool lake storage routing in L8 | 10 (unchanged) | unchanged (L8-only) | 0.504 (annual unchanged) | Carrand 0–349k → 144.5–152.8k m³/s; Earth anchor Ladoga–Neva |

- **The recycling diagnostic (lever B)** was a tagged land-source solve on the same operator. It shows the explicit
  recycling reproduces Earth's ~40% (44.8%).
- **The overshoot (lever B):** the land is now **wetter than the Earth anchor** (runoff ratio 0.48–0.50 against
  0.35–0.40), and the 55–70° band has P p50 1,426 mm against Earth's ~450. The author deferred it to tuning.
- **The snow-albedo scope (lever C)** showed explicit snow makes land more reflective than the calibrated ramp assumed.
  The full energy effect would be −0.77 °C globally. The author chose seasonal-only, holding the R71-2 calibration.

### 3.6 Lever D: lake storage routing (entry 57; R81 lever D; derivation 44 §4)
- **The pass-1 flag:** the per-phase lake buffering let the Carrand fall to about 3 m³/s in one phase, and under lever C
  its outlet ran 0–349,389 m³/s across the year.
- **The build:**
  - Level-pool routing at every spilling lake: S = A·h, a weir outlet Q = 1.7·w·h^1.5, w = 5·Q̄^0.5, periodic steady
    state (`cearoi_route_v3`; driver v16 `--lake-storage`).
  - **The null regression:** v16 without storage matches v15, 17/17 arrays.
  - **The Earth anchor, Ladoga → Neva:** the peak lags the inflow by 2–3 months (observed July–August). Amplitude is
    ±19% at w_coef 2.5 and ±30% at 5, against the observed ±15–20%.
- **The result:**
  - 17,054 lakes are routed. The Carrand runs **144,525–152,760 m³/s**; every great-lake outlet flows year-round.
  - Annual flows, deficits and Köppen are unchanged by design.
  - Three century-scale LP lakes did not reach periodicity in 400 years (rescaled; declared).
- **The finding:** rivers that no lake feeds stay far flashier than Earth's (ET's largest river 621–184,654 m³/s),
  because L8 has no channel travel time and thin baseflow. This is a tuning-pass item.

### 3.7 Preservation pass (entry 56)
- The author: *"Preserve every generation, its exact source and its reasoning"*. The audit found and closed four gaps:
  1. **62 scratchpad scripts** were archived into `scripts/_s10_patchers/`.
  2. **44 provenance sidecars** were backfilled, for the pass-2 freezes (exact overrides) and the chain logs.
  3. **Two generations had no PROVENANCE.** Both were re-run tracked and matched **bit-identically** (17/17 arrays).
  4. **The loader hash drift** was explained and the v16 text reconstructed exactly (**E003**).
- Also built: `registry/SET_ASIDE_REGISTER.json` (25 folders) and registry **v5**, with 714 generations; every
  pass-2 generation is grade A/B.
- **End of session:**
  - Registry **v8**: 743 generations; every pass-2 generation is grade A/B; the grade-D entries are only set-aside
    attempts.
  - The set-aside register holds 26 folders.
  - 59 backfilled sidecars in all.
  - v6 and v7 (17:40 and 17:50) were written by a concurrent process, inferred to be the ChatGPT/Codex side, which was
    active in `ChatGPT/map_style_synthesis_20260923/` at the same minutes. They are kept.

---

## 4. Findings (what the model and the measurements showed)

1. **The land water balance matches Earth's partition without tuning.** Pass 1 gives runoff 0.403 and ET 0.597,
   against Earth's ~0.41 / 0.59, while the Earth anchor itself runs dry at 0.246. The kernel is right for Cëaroi, and
   the gap is the crude zonal Earth table (R75-2a).
2. **The endorheic share is an output, 9.1%,** against Earth's ~20–25% (pass 1). Cëaroi's drawn geography drains
   outward more than Earth's.
3. **The deficit great lakes** (18 in pass 1) were a real signal that the drawn lakes imply wetter interiors. The
   feedback levers took the count 18 → 17 → 11 → 10. It is **not** zero.
   - **Arisca 1–4, Alturasia 1 and 5, Karas Guran 1, 3 and 5, and LP 4** remain in deficit.
   - Arisca barely moved under any lever (its lakes sit in dry-regime basins), which is useful to know when tuning.
4. **Explicit land recycling reproduces Earth's ~40%** (44.8%) from first principles. The fixed 40% discount had been
   correct on average but wrong in its geography: interiors were too dry.
5. **Pass 2 overshoots wet.**
   - Runoff ratio 0.504 against Earth's 0.35–0.40.
   - Köppen B at 17.5% against Earth's ~30%, and the 55–70° band at 3× Earth.
   - The loop feedback is positive but damped: β 0.408 → 0.456, and one more iteration adds about 5% land rain.
6. **Snow albedo delays spring,** moving the land lag by +12 Ed. The winds, ocean and coupling respond, and the loop
   reaches a **fixed point in one pass** (lags equal to 0.01 Ed). The coupling hardly moves (A to 3e-5), because
   ocean heat dominates the annual balance.
7. **Explicit snow is more reflective than the calibrated ice ramp.** A had absorbed the difference: the full effect
   would be −3.5 °C on land at 35–65° and −0.77 °C globally.
8. **The Riftlands work as the author specified.** The rim is a divide, three falls capture rivers, and two aquifer
   systems take the floor drainage.
9. **The host hardware is unstable** (§6): results are protected by bit-exact re-runs and internal checks.

---

## 5. Mistakes (this part of S10), how each surfaced, and what changed

Numbering continues from part 1 (which ended at 25) with an M- prefix, for this part only.

| # | mistake | surfaced by | change |
|---|---|---|---|
| M-1 | overlapping tracked runs: the second run's folder was claimed by the first, failing Arisca's complete attempt | the wrapper refused to overwrite PROVENANCE | `c1_tracked_run_v2` (skips owned folders); strictly sequential runs; memory |
| M-2 | pilot p1: the lake seal was a two-way wall (a bowl filled to 4.8 km) | the p1 result | route v2 one-way gates |
| M-3 | pilot p1: 699,579 one-pixel depressions judged as basins (64% "endorheic") | the p1 result | 100 km² significance floor |
| M-4 | p2: ruled lake merged with adjacent depressions; exit misplaced | lake inflow 0.02 km³/yr | driver v3: lakes as their own reservoirs |
| M-5 | p3: the course rasterizer left 2-px gaps | a broken ET-61 channel | driver v4: 8-connected with an assertion |
| M-6 | p4: lake-edge pixels bypassed the exit | ET-61 carried 55,907 m³/s with no lake evaporation | driver v5: reservoirs as nodes |
| M-7 | the rasterizer's global de-dup dropped self-crossing LP courses | an LP course gap | driver v11 (consecutive de-dup) |
| M-8 | mountain valleys filled with water because kilometre pixels read passes as closed | **the author** (R75-5) | drivers v7/v8 breach |
| M-9 | rim organic v1–v5: warp too weak; radius mis-measured through floor holes; blobby; mountain assertion; spiky | plates and assertions | fill_holes; flatter spectrum; B_MIN 0; natural spectrum 0.55 (v6) |
| M-10 | rim authored v1–v5: clipping; hills pinned; vacated strip; slivers; a blend leak outside the band | the outside-band identity assertion caught the leak | linear taper; hills freed; mirror fill; EDT fill; band-confined blend (v6) |
| M-11 | falls v12: 0 lips (no authored pass touches the rim) | the v12 report | computed saddle candidates; the author chose sites |
| M-12 | falls v13: capture not binding; v14: re-pointed by later steps | falls flows stayed small | v14 binding; v15 applied LAST, distinct rivers |
| M-13 | the per-site falls "drop" in the v15 log measures to the canyon-wall top | cross-check with the candidates | crest-to-floor drops quoted from the candidates JSON; open fix |
| M-14 | islands script built its LO grid with W instead of H rows | caught before any output | fixed pre-run |
| M-15 | L6 v9's docstring and producer label were stale | reading the output | fixed by patcher (`fix_l6_v9.py`) |
| M-16 | a PowerShell safety filter blocked a variable named `rm` in inline patch text | a blocked command | patchers always written as Python files |
| M-17 | **the lever A/B chains' done-check looked only for the npz:** two wrapper crashes after the producer left generations without PROVENANCE (A Kal Ushar, B Maris) | the preservation audit (entry 56) | both re-run tracked, **bit-identical**; the originals set aside `_NOPROV_a1`; C/D chains require PROVENANCE |
| M-18 | **62 patchers, probes and record writers lived only in the session scratchpad** | same audit | `archive_scratchpad_v1.py` → `_s10_patchers/` + manifest; archive every block (memory) |
| M-19 | **the experiment freezes and chain logs were made outside the wrapper** (no provenance) | same audit | `c1_provenance_backfill_pass2_v1.py`: 44 exact sidecars |
| M-20 | **the loader's hash drift from freeze v16 went unrecorded** (the FREEZE pointer re-point) | same audit | the v16-era text reconstructed exactly and stored; erratum E003 |
| M-21 | the lever A/B experiment freezes still pointed `koppen` at the pass-1 generation | lineage check before lever C | harmless (L8 reads only air2d and precip); lever C/D freezes carry their own L7 |
| M-22 | PowerShell functions return their printed text: the lever C chain's GAVE-UP guard would have passed | reading the script before launch | status via Write-Host; Step returns only a bool |
| M-23 | registry v4 crashed on the new code-less log sidecars | the refresh | registry v5 (tolerant); provenance files left immutable |
| M-24 | inline Python quoting in PowerShell broke one record writer | a parse error | record writers written as files |

---

## 6. The host

- **The machine:** i9-14900F (Raptor Lake), BIOS 2.25.0, microcode 0x133.
- **The symptoms:**
  - Python crashes at random: 0xC0000005, 0xC0000409, 0xC0000374, and MemoryError with 40 GB free.
  - numba compiler crashes.
  - `ntdll` crashes in system services.
  - 7 Kernel-Power 41 events in 30 days, 6 of them in modern standby.
  - About 2,600 USB-controller errors from the external drives.
- **During pass-2 lever A,** most launches died within seconds (L6 v9 needed 14 attempts). It was quieter afterwards.
- **The suspect is hardware degradation. It is not proven, and it is the author's to test** (Intel diagnostics /
  warranty).
- **How results are protected:**
  - retries, with failed folders set aside;
  - internal checks: mass closure, acyclicity, solver residuals, energy neutrality, maximum principle;
  - **bit-exact re-runs**: the replay, the Maris and Kal Ushar re-runs, and the null regressions for air2d v5 and
    driver v16.

---

## 7. Lessons

1. **Provenance must cover everything, not just the wrapped producers.**
   - Freezes, chain logs, patchers and loader edits each leaked until the audit (M-17…M-20).
   - End every work block with: archive the scratchpad, run the backfill, run the audit
     (`_s10_patchers/provenance_audit_pass2.py`), then refresh the registry.
2. **A "done" check is only as good as what it checks.** Require the provenance file.
3. **A null regression for every new code path** (air2d v5 without snow; driver v16 without storage) proves the new
   version changes only what it claims.
4. **Scope a lever before running it.** The snow-albedo scope found that explicit snow and the calibrated ramp cannot
   both stand. That turned a silent recalibration into an author decision.
5. **Measure the fixed point.** Lever C's lag shift was checked after the loop and found converged, so no second
   loop was needed.
6. **Author feedback on plates found what the tables could not:** mountain valleys (R75-5), the rim's shape
   (R78-2), and the Riftlands' character (R80).
7. **When an Earth anchor cannot be met by physical parameters, say so and ask** (R75-2a), rather than leaving the
   physical range.
8. **Bit-exact re-runs are the integrity check on an unstable machine.**

---

## 8. Successes, and why they worked

### What I did that worked
- **Replay first.** Proving byte-identical reproduction (M1) before building made every later comparison meaningful.
- **Provenance as infrastructure:** one schema, one wrapper, one registry. The pass-2 audit could therefore be exact:
  overrides diffed from the freezes themselves, and a loader version recovered to the byte.
- **One defect per pilot run, one fix per version.** The L8 pilot converged in eight runs, with every intermediate
  kept.
- **Levers in order, each measured,** with the author deciding at the two real forks (B's overshoot, C's method).

### What the model got right (emerged, not imposed)
- the Earth water partition (0.403 / 0.597);
- Earth's land recycling ratio (0.448);
- the spring-delay lag from snow, and the loop's one-pass fixed point;
- Neva-like outflow timing from lake storage (the peak two months after the inflow);
- the Riftlands behaving as the author described once the rim was a divide.

---

## 9. Data inventory (this part of S10; all in `rf1/`, all tracked)

| family | generations |
|---|---|
| replay (M1) | `*_rp1` (7 stages); `climate_stage_freeze_20260923_exp_replay_rp1_{1..6}`; `releases/R71/replay_rp1/` |
| L8 stage A | `l8_water_balance_20260923_v1_a1`, **`v2_a2`** (pass 1), `v3_a3` (the refused calibration, log only), `v2_p2a`, `v2_p2b`, `v2_p2c` |
| L8 pilot | `l8_routing_20260923_v1_p1` … `v8_p8` (the approved pilot) |
| L8 pass 1 | `l8_routing_20260923_v8_r1_<8 sheets>`, `v8_p8` (ET), `v11_r2_lp` → `v15_r7_lp` (LP), `v11_r3_polnaria`, `l8_world_islands_20260923_v1`; summaries `l8_stage1_summary_20260923_v1`, `l8_pass1_summary_20260923_v1`; falls candidates `l8_rift_falls_candidates_20260923_v1` |
| Riftlands rim | `heights_v16_20260923_v1…v6` (organic), `v7…v12` (authored; **v12 of record**), `partition_20260923_v16`, `lp_rift_canyon_20260923_v13`, `drainage_graph_20260923_v3` |
| pass 2, lever A | `l8_lake_field_20260923_v1`, `l6_precip_20260924_v9_p2a`, `l7_koppen_20260922_v3_p2a`, `l8_water_balance_20260923_v2_p2a`, `l8_routing_20260923_v15_p2a_<11>`, `l8_pass2_leverA_compare_20260923_v1`, freeze `…_exp_p2a_v1` |
| pass 2, lever B | `l6_precip_20260924_v10_p2b`, `l6_recycling_diag_20260924_v1_p2b`, `l7_koppen_20260922_v3_p2b`, `l8_water_balance_20260923_v2_p2b`, `l8_routing_20260923_v15_p2b_<11>`, `l8_pass2_leverB_compare_20260923_v1`, freeze `…_exp_p2b_v1` |
| pass 2, lever C | `l4_snow_albedo_scope_20260924_v1_p2b`, `l4_air2d_20260924_v5_{p2c_null,p2c,p2c_loop}`, `l5_lag_check_20260924_v1_p2c`, `l5_winds_20260922_v7_p2c`, `l4_ocean_20260922_v7_p2c_ocean`, `l4_thermal_core_20260922_v3_p2c`, `l4_ocean_ebm_couple_20260922_v3_p2c`, `l6_precip_20260924_v10_p2c`, `l7_koppen_20260922_v3_p2c`, `l8_water_balance_20260923_v2_p2c`, `l8_routing_20260923_v15_p2c_<11>`, `l8_pass2_leverC_compare_20260923_v1`, freezes `…_exp_p2c_f0…f7` |
| pass 2, lever D | `l8_routing_20260924_v16_p2d_null_kal_torith`, `l8_routing_20260924_v16_p2d_<11>`, `l8_pass2_leverD_compare_20260924_v1` |
| set aside | 26 folders (`_FAILED_aN`, `_NOPROV_a1`), all listed in `registry/SET_ASIDE_REGISTER.json` |

**Deleted:** none. Solver checkpoints (`_ckpt_*`) are kept, except where a producer removes its own per-phase
`A_/b_` scratch matrices after solving; those results live in the final npz.

---

## 10. Code (this part of S10; all in `scripts/`, every version kept, all in `registry/code_store/`)

| area | files |
|---|---|
| provenance | `cearoi_provenance_v1.py`, `c1_tracked_run_v1/v2.py`, `c1_generation_registry_v1…v5.py`, `c1_provenance_backfill_pass2_v1.py`, `c1_set_aside_register_v1.py` |
| replay | `c1_l5_winds_v7.py`, `c1_replay_r71_v1.py`, `c1_release_dossier_r71_v1.py`, `c1_archive_bundle_manifest_v1.py`, `c1_archive_copy_verify_v1.py`, `c1_climate_stage_freeze_v6.py` |
| L8 kernels | `cearoi_hydro_v1/v2.py`, `cearoi_route_v1/v2/`**`v3`**`.py` (v3 = level-pool storage + the Earth anchor) |
| L8 drivers | `c1_l8_water_balance_v1…v3.py`, `c1_l8_route_sheet_v1…`**`v16`**`.py`, `c1_l8_lake_field_v1.py`, the world-islands router, `c1_l8_plate_v1…v3.py`, `cearoi_sheet_geom_v2.py` |
| Riftlands | `l3_rift_organic_v1…v6.py`, `l3_rift_authored_v1…v6.py` |
| pass 2 | `c1_l6_precip_v9.py`, **`v10.py`**, `c1_l6_recycling_diag_v1.py`, `c1_l4_snow_albedo_scope_v1.py`, **`c1_l4_air2d_v5.py`**, `c1_l5_lag_check_v1.py`, `c1_pass2_compare_v1/v2.py`, the seven chain `.ps1` scripts |
| patchers | `_s10_patchers/`: every `make_*` / `fix_*` builder, the record writers, the probes, `archive_scratchpad_v1.py`, `provenance_audit_pass2.py`, `recover_loader_v16_state.py`, `errata_e003.py` |

---

## 11. Open items (carried into the handoff)

- **Author decisions:**
  - adopt the pass-2 state as production (freeze v17), with or without first tuning the wet overshoot;
  - the cosmetic carve's rules (handoff §1);
  - removal of the archived R7/b1 working copies (83.3 GiB);
  - the hardware test.
- **Model debt:**
  - the wet overshoot and the 55–70° wet band;
  - the 10 deficit lakes;
  - the Earth-anchor gap;
  - the Riftlands floor meander; the falls-drop metric;
  - the Titha regional tier;
  - plains fans;
  - the snow-albedo full energy effect;
  - M2 (the four direct-path reads);
  - the freeze tool's stale "D08" authority string.
- **Stale pointers:**
  - the world stitch was built on LP v15 and predates the R78 rim;
  - the manifest's "selected heights" row said LP v15 (corrected to v16_v12 at the end of S10);
  - driver v16 keeps a dead local `elev_path` naming LP v15 (unused: `main()` uses the geometry module).
