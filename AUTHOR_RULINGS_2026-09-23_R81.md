# Author rulings R81 (2026-09-23): the second L4–L8 pass

The author: *"second l4-8 pass"*. All four feedback levers were approved (all recommended):
- **A. Lake surfaces:** L8's water bodies become L6's evaporation sources and lake-effect areas.
- **B. Land evaporation:** L8's actual evapotranspiration replaces L6's fixed 40% land recycling.
- **C. Snow albedo:** L8's snow cover sets reflectivity in air2d.
- **D. Lake storage routing** in L8.

**Method (one lever at a time, R81 order A → B → C → D).** Each lever is measured before the next:
- the deficit-lake table (the R79-1 target);
- the Köppen classes;
- the endorheic share, runoff and largest rivers;
- a habitability read.

Every run is tracked (R73-1); each lever has its own generations and experiment freeze.

## Lever A build

- **Lake field:** `c1_l8_lake_field_v1` → `l8_lake_field_20260923_v1`.
  - Freshwater is **13.77 M km², 3.41% of land**; the physics mask gave 8.61 M km² (2.13%).
  - The components are ruled, standing, valley and terminal lakes from the pass-1 L8 generations.
- **L6:** `c1_l6_precip_v9 --lake-field` → `l6_precip_20260924_v9_p2a`.
  - Land precipitation is **1,397 mm per Cëaroi year** (pass 1: 1,335, +4.6%).
  - It completed on attempt 14; the host crashes are covered in the next section.
- **Downstream chain:** `c1_pass2_leverA_chain_v1.ps1`.
  - Experiment freeze `climate_stage_freeze_20260924_exp_p2a_v1`.
  - Then L7, stage A, and L8 on all eleven sheets.
  - Comparison by `c1_pass2_compare_v1.py`.

## Host

- During this run the machine's crash rate rose sharply: most Python launches died within seconds, on attempts 4–11.
- The fault types were access violations, MemoryError during imports, and 0xC0000409.
- L6's phase checkpoints kept the progress.
- The author has been told. Results are protected by the internal checks (mass closure, acyclicity, residuals)
  and by retries that set failed attempts aside. Silent corruption cannot be fully excluded without re-runs.

## Lever A result (`l8_pass2_leverA_compare_20260923_v1`)

- Deficit great lakes 18 → 17; only Alturasia lake 3 crosses (inflow/evaporation 0.965 → 1.007).
- Runoff ratios rise 1–3 points; the endorheic share falls (ET 13.4 → 9.0%, LP 8.6 → 6.0%).
- Köppen A 8.8 → 8.9, B 26.5 → 24.8, C 21.9 → 22.6, D 39.9 → 40.7, E 3.0 → 3.0.
- The Carrand rises from 117k to 132k m³/s.

## Lever B build

- **L6:** `c1_l6_precip_v10 --lake-field --land-et` → `l6_precip_20260924_v10_p2b`. Lever A is retained.
  - Each land cell becomes a moisture source: esat(T) · β_k · (1 − f_lake), where β_k = AET/PET per phase. It comes
    from the lever-A stage A (`l8_water_balance_20260923_v2_p2a`); the land-mean β is 0.408.
  - The fixed 40% recycling discount on the land sink is removed.
  - It completed on attempt 2.
  - Land precipitation is **1,775 mm per Cëaroi year** (lever A 1,397, **+27%**). The interior-to-coast gradient
    flattens.
  - The 55–70° band p50 is 1,339 mm per 360 Ed (Earth ~450). This is flagged.
- **Earth check:** `c1_l6_recycling_diag_v1` → `l6_recycling_diag_20260924_v1_p2b`. It is a tagged solve with
  land-only sources on the same operator, which reproduces the checked moisture to within 6e-4.
  - The share of land precipitation recycled from land evaporation is **0.448** (Earth ~0.40; v9 assumed 0.40).
  - By |lat|: 0–10 0.47, 10–25 0.58, 25–40 0.34, 40–55 0.43, 55–70 0.40, 70–90 0.34.
- **Downstream chain:** `c1_pass2_leverB_chain_v1.ps1`.
  - Experiment freeze `climate_stage_freeze_20260924_exp_p2b_v1`.
  - L7 `l7_koppen_20260922_v3_p2b`; stage A `l8_water_balance_20260923_v2_p2b`.
  - L8 `l8_routing_20260923_v15_p2b_<slug>` on all eleven sheets.
  - The Maris wrapper crashed after the producer finished, leaving no provenance. That folder was set aside as
    `..._p2b_maris_NOPROV_a1` and Maris was re-run tracked; all 17 arrays are **bit-identical**.

## Lever B result (`l8_pass2_leverB_compare_20260923_v1`, against lever A)

- **Deficit great lakes 17 → 11.**
  - Crossing: Alturasia 2 and 4, Karas Guran 2 and 4, Kethara 2, Maris 1.
  - Still in deficit: Arisca 1–5 (nearly unmoved, 0.35–0.94), Alturasia 1 and 5, Karas Guran 1, 3 and 5, and LP 4.
- **Köppen:** A 8.9 → 8.9, **B 24.8 → 18.0**, C 22.6 → 27.0, D 40.7 → 43.0, E 3.0 → 3.0.
- **Land water balance (stage A):** P 1,397 → 1,775 mm; AET/P 0.585 → 0.518; runoff ratio 0.415 → **0.482**
  (Earth ~0.35–0.40).
  - By sheet: Maris 0.70, Sironia 0.71, Kal Torith 0.66.
- **Largest rivers:**
  - Ela Tarëm 40.8k → 66.4k m³/s; Maris 5.7k → 10.5k m³/s.
  - The Carrand is unchanged at ~131k m³/s.
  - LP lake 3's outflow falls from 16.0k to 12.7k m³/s. This is flagged for inspection.
- **Endorheic share:** ET 9.0 → 5.0%, LP 6.0 → 4.3%, Alturasia 4.0 → 2.4%.
- **Feedback:** β recomputed on the lever-B climate is 0.456 (was 0.408). The loop is positive but damped: the next
  iteration adds roughly another ~5% of land precipitation. It is carried to the convergence pass.
- **Read:** the recycling physics is on the Earth anchor, but the land is now **wetter than Earth's balance**: runoff
  ratio above the anchor, B below Earth's ~30%. The R45 §2c arid drift is reversed and overshot. It is tuned when all
  four levers are in (R79-2).
- **Author decision (entry 54):** lever B CARRIES into C and D; the wet overshoot is tuned in the convergence pass.

## Lever C method (author, entry 55: "Seasonal only")

- **Finding:** the annual EBM's ice ramp (planetary albedo 0.29 → 0.50 centred at −2 °C, `c1_greenhouse_tunes_v1`) is
  part of the locked calibration. Explicit snow therefore REPLACES it on land; it cannot be added to it.
- **Scope:** `c1_l4_snow_albedo_scope_v1` → `l4_snow_albedo_scope_20260924_v1_p2b`, on the land column, p2b snow cover,
  SWE_FULL 40 mm.
  - FULL (explicit snow albedo): annual −3.3 to −3.6 °C at 35–65°; global −0.77 °C before ocean and advection moderation.
    The land is more reflective than the ramp assumed; A had absorbed the difference.
  - NEUTRAL: annual change 0; seasonal range +1.8 / +2.4 / +2.3 / +2.1 °C at 35–45 / 45–55 / 55–65 / 65–75°.
- **Adopted for pass 2:** NEUTRAL. `c1_l4_air2d_v5 --snow-wb`: alpha_land = ramp + (0.50 − 0.29)·(f_snow − <f_snow>_q),
  so the annual absorbed shortwave is exact per latitude.
- **Deferred:** the full energy effect, to the tuning pass (it would reopen the R71-2 star/greenhouse calibration).

## Lever C build

- **air2d v5:** `c1_l4_air2d_v5 --snow-wb l8_water_balance_20260923_v2_p2b`, patcher `_s10_patchers/make_air2d_v5.py`.
  - **Null regression:** v5 without snow (`l4_air2d_20260924_v5_p2c_null`) reproduces the adopted `v4_r69_sth`,
    **12/12 arrays identical**.
  - **Lever run** (`l4_air2d_20260924_v5_p2c`): land-column albedo 0.223 to 0.561. The change in annual absorbed
    shortwave is 3.3e-16 (energy-neutral, asserted), and the seasonal-mean regression holds at 9.6e-7 °C.
- **Wind lags move** (`c1_l5_lag_check_v1` → `l5_lag_check_20260924_v1_p2c`): land 107.6 → 119.5 Ed and circulation
  123.9 → 127.1 Ed. Snow delays the spring warm-up. That is a third of a phase, so the whole L4 loop was re-run.
- **Loop** (`c1_pass2_leverC_chain_v1.ps1`, the R71 replay order; stage freezes `climate_stage_freeze_20260924_exp_p2c_f0…f7`):
  - winds v7 p2c (`--lag-entry air2d`), ocean v7 `p2c_ocean`, thermal core v3 p2c;
  - coupling v3 p2c: A 199.5765 against 199.5765 at baseline, ice unchanged in the fourth decimal, target mean 14.40 °C;
  - air2d v5 `p2c_loop`.
  - **Fixed point:** the lags from `p2c_loop` equal those from p2c to 0.01 Ed, so no second loop is needed.
- **Downstream:** L6 v10 p2c, with lever A's lake field and lever B's p2a land evaporation carried unchanged so only
  C moves. Then L7 p2c, stage A p2c, and L8 `v15_p2c_<slug>` on all eleven sheets. Every step was tracked, and the
  done-check requires PROVENANCE.

## Lever C result (`l8_pass2_leverC_compare_20260923_v1`, against lever B)

- **Deficit great lakes 11 → 10** (Arisca 5 crosses, 0.94 → 1.02).
  - Still in deficit: Arisca 1–4, Alturasia 1 and 5, Karas Guran 1, 3 and 5, and LP 4.
- **Köppen:** A 8.9 → 9.1, B 18.0 → 17.5, **C 27.0 → 25.4, D 43.0 → 45.3**, E 3.0 → 2.6. Colder snow-season
  winters move C to D; warmer summers shrink E.
- **Land water balance:** P 1,775 → 1,819 mm; PET 1,633 → 1,604; AET 920 → 902; Q 855 → 918; runoff ratio
  0.482 → **0.504**.
  - More snow storage and a later melt make runoff more efficient.
  - The 55–70° band's P p50 rises again, 1,339 → 1,426 mm (Earth ~450).
- **Rivers:** the Carrand 131k → 150k m³/s; runoff ratios up 1–5 points on every sheet.
- **Read:** lever C sharpens the seasons as designed. The land keeps moving wetter than the Earth anchor, so the
  wet-side tuning (entry 54) carries more weight.

## Preservation pass (author, entry 56: "Preserve every generation, its exact source and its reasoning")

- **62 scratchpad scripts** were archived into `scripts/_s10_patchers/`, hash-verified (`PATCHER_MANIFEST.json`,
  README catalogue).
- **44 backfilled provenance sidecars** (`c1_provenance_backfill_pass2_v1`): the 10 pass-2 experiment freezes (exact
  overrides diffed against v16) and the chain logs.
- **Lever A Kal Ushar** had no PROVENANCE (wrapper crash). It was re-run tracked; **17/17 arrays identical**; the
  original is set aside as `_NOPROV_a1`.
- **Erratum E003:** the loader's v16 hash was reconstructed exactly (the FREEZE-pointer re-point) and stored.
- **`registry/SET_ASIDE_REGISTER.json`** (`c1_set_aside_register_v1`) records all 25 set-aside folders with their
  ledger runs and reasons.
- **Registry v5** (`c1_generation_registry_v5`, tolerant of code-less sidecars) → `GENERATION_REGISTRY_20260923_v5`:
  714 generations; every pass-2 generation is grade A/B.

## Lever D build (level-pool lake storage routing, L8 only)

- **Router `cearoi_route_v3`** (patcher `_s10_patchers/make_route_lib_v3.py`). It is v2 plus `lake_level_pool` and
  `accumulate_phases_storage`; v2's pass-through path is unchanged.
  - At each SPILLING lake: dS/dt = I − E − Q, with S = A·h.
  - The outlet is a broad-crested weir, Q = 1.7·w·h^1.5, with w = 5·Q̄^0.5 (hydraulic geometry; W_COEF declared).
  - The periodic steady state over 16 phases is solved by backward Euler (24 sub-steps per phase, Newton per step),
    then rescaled so annual out = annual net.
  - Annual decisions (spill, endorheic, deficit) are untouched.
- **Earth anchor** (`earth_anchor_level_pool`, Ladoga → Neva, A 17,700 km², Q̄ 2,500 m³/s, a stylised ±100% May
  snowmelt inflow). Observed Neva: ±15–20%, peak July–August.

  | w_coef | outflow half-range | peak month |
  |---|---|---|
  | 2.5 | ±19% | Aug |
  | **5 (declared)** | ±30% | Jul |
  | 10 | ±44% | Jul |

  The timing is right throughout. The amplitude is bracketed; the Neva's measured ~350 m source width alone would
  imply ~7. W_COEF 5 is carried as the middle.
- **Driver `c1_l8_route_sheet_v16 --lake-storage`** (patcher `make_route_v16.py`).
  - **Null regression:** v16 without storage (`l8_routing_20260924_v16_p2d_null_kal_torith`) reproduces
    `…v15_p2c_kal_torith`, **17/17 arrays identical**.
- **Chain** `c1_pass2_leverD_chain_v1.ps1`, on lever C's freeze of record `climate_stage_freeze_20260924_exp_p2c_f7`.
  - Output `l8_routing_20260924_v16_p2d_<slug>` on all eleven sheets. Every step is tracked; the done-check requires
    PROVENANCE.
  - Annual mass is identical to lever C on every sheet.

## Lever D result (`l8_pass2_leverD_compare_20260924_v1`, `c1_pass2_compare_v2`, against lever C)

- **17,054 spilling lakes are level-pool routed.** Every sheet converges except LP (next bullet). Pre-rescale closure
  is ≤ 2.4e-5.
  - Median seasonal level range: 1.7–2.3 m (Polnaria 0.8 m); the largest 9–17 m.
  - **LP: 3 of 5,359 lakes did not reach periodicity in 400 spin-up years** (closure residual up to 6.6% before
    rescale). These are century-scale lakes whose outflow is nearly constant. Annual mass is conserved by the rescale.
  - *Debt:* a Newton-on-periodicity initialisation.
- **Great-lake outlets now flow year-round:**
  - the Carrand 0–349,389 → **144,525–152,760 m³/s**;
  - ET-61's lake 1: 11,870–121,123 → 42,837–49,904;
  - Kal Ushar 1: 2,223–24,419 → 13,010–14,582;
  - Alturasia 2: 0–7,061 → 1,573–2,111;
  - Kethara 1: 1,587–49,359 → 10,772–29,312;
  - LP 3: 4,198–61,379 → 13,265–14,792.
- **Large rivers (Q̄ ≥ 1,000 m³/s) with a phase below 10% of their mean:** Kal Ushar 65 → 42%, Alturasia 84 → 64%,
  LP 88 → 77%. Dry-phase river cells: Polnaria 1.3 → 0.0%, LP 0.1 → 0.0%.
- **Unchanged by design:** deficit lakes (10), Köppen, runoff ratios, endorheic shares, annual discharges.
- **Finding for tuning:** rivers that no lake feeds stay very flashy. ET's largest river runs 621–184,654 m³/s, and
  Sironia and Kethara are 100% / 88% "weak-phase". L8 moves each phase's runoff to the mouth in the same phase: there
  is no channel travel time and baseflow is thin. Earth's large rivers swing about 2–5× between low and high flow,
  not about 300×.
  - *Debt:* channel routing delay (a Muskingum or linear-reservoir reach) and groundwater baseflow.

## Pass 2 complete

**Levers A–D are done.** The state of record is **experiment** status:
- climate: `climate_stage_freeze_20260924_exp_p2c_f7`;
- hydrology: `l8_routing_20260924_v16_p2d_<slug>`.

Adopting it (freeze v17) is ADQ-53 (`CEAROI_S11_HANDOFF_2026-09-23.md` §0).
