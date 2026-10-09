# Derivation 44: the second L4–L8 pass, feedback levers A–D (2026-09-23)

**Authority:** R81 (the author: *"second l4-8 pass"*; all four levers, run in order, each measured before the next).
Also R79-2, and entries 54, 55 and 57. Every run is tracked (R73-1).

**Status:** complete, **experiment** status. Adoption is ADQ-53.

**Full build notes and tables:** `AUTHOR_RULINGS_2026-09-23_R81.md`.

**Comparisons:**
- `rf1/l8_pass2_leverA_compare_20260923_v1`
- `rf1/l8_pass2_leverB_compare_20260923_v1`
- `rf1/l8_pass2_leverC_compare_20260923_v1`
- `rf1/l8_pass2_leverD_compare_20260924_v1`

## 1. Lever A: lake surfaces into L6

**Method.**
- `c1_l8_lake_field_v1` maps the pass-1 L8 water bodies (ruled, standing, valley and terminal lakes) onto the
  656×1312 grid as a freshwater fraction f_lake: **13.77 M km², 3.41% of land**. The physics mask gave 8.61 M km².
- `c1_l6_precip_v9 --lake-field` uses f_lake as the lake evaporation source (esat·f_lake) and for the lake-effect
  enhancement. Nothing else changes.

**Result:**

| quantity | before | after |
|---|---|---|
| land P, mm per Cëaroi year | 1,335 | 1,397 |
| deficit lakes | 18 | 17 |
| Köppen B | 26.5 | 24.8 |
| endorheic, ET | 13.4% | 9.0% |
| endorheic, LP | 8.6% | 6.0% |

## 2. Lever B: explicit land evaporation

**Method** (`c1_l6_precip_v10 --land-et`):
- Each land cell is a moisture source: esat(T)·β_k·(1 − f_lake), where β_k = AET_k/PET_k per phase from the lever-A
  stage A.
- β averages **0.408** over land; the ratio of Earth's land ET to its ocean evaporation is ~0.4.
- The land sink loses v9's fixed recycling discount: λ = 1/τ (+ orography).

**Earth check** (`c1_l6_recycling_diag_v1`): a tagged solve with land sources only, on the same operator.
- The operator reproduces the checked moisture to 6e-4, float32.
- By linearity, the share of land P recycled from land evaporation is **0.448**, against Earth's ~0.40 (van der Ent
  et al. 2010).
- By |lat|: 0.47 / 0.58 / 0.34 / 0.43 / 0.40 / 0.34.

**Result:**

| quantity | before | after |
|---|---|---|
| land P, mm per Cëaroi year | 1,397 | **1,775 (+27%)** |
| deficit lakes | 17 | **11** |
| Köppen B / C / D | 24.8 / 22.6 / 40.7 | **18.0** / 27.0 / 43.0 |
| land runoff ratio | 0.415 | 0.482 |
| AET/P | 0.585 | 0.518 |

**Feedback:** β on the lever-B climate is 0.456. The loop is positive and damped: about +5% land P per further
iteration.

## 3. Lever C: seasonal snow albedo in air2d

**The scope** (`c1_l4_snow_albedo_scope_v1`) runs the land column on p2b snow cover (SWE_FULL 40 mm).
- **FULL snow albedo:** annual −3.3 to −3.6 °C at 35–65°, and −0.77 °C global before moderation. The calibrated ice
  ramp had under-represented land snow, and A absorbed the difference.
- **NEUTRAL:** annual change 0; seasonal range +1.8 to +2.4 °C at 35–75°.
- The author chose NEUTRAL (entry 55).

**Method** (`c1_l4_air2d_v5 --snow-wb`):
- α_land(φ,t) = ramp(T_ebm) + 0.21·(f_snow(φ,t) − ⟨f_snow⟩_q(φ)). The annual absorbed shortwave is exact, 3.3e-16.
- The seasonal-mean regression holds at 9.6e-7 °C.
- **Null regression:** v5 without snow equals v4, 12/12 arrays.

**The loop:**
- The lags move: land 107.6 → **119.5 Ed** and circulation 123.9 → 127.1 Ed (`c1_l5_lag_check_v1`).
- The full L4 chain is re-run in the R71 replay order under freezes `…exp_p2c_f0…f7`: winds v7 → ocean → core →
  coupling → air2d `p2c_loop`.
- The coupling's A moves from 199.57653 to 199.57650.
- **The fixed point is reached in one loop:** the lags from `p2c_loop` equal those from p2c to 0.01 Ed.
- L6 carries levers A and B unchanged.

**Result:**

| quantity | before | after |
|---|---|---|
| deficit lakes | 11 | 10 |
| Köppen A / B / C / D / E | 8.9 / 18.0 / 27.0 / 43.0 / 3.0 | 9.1 / 17.5 / **25.4** / **45.3** / 2.6 |
| land P | 1,775 | 1,819 |
| PET | 1,633 | 1,604 |
| Q | 855 | 918 |
| land runoff ratio | 0.482 | **0.504** |
| 55–70° band P p50 | 1,339 | 1,426 (Earth ~450) |

## 4. Lever D: level-pool lake storage routing (L8 only)

**Method** (`cearoi_route_v3`; driver `c1_l8_route_sheet_v16 --lake-storage`). At every spilling lake:
- dS/dt = I − E − Q, with S = A·h;
- Q = 1.7·w·h^1.5, with w = 5·Q̄^0.5;
- the periodic steady state over 16 phases is solved by backward Euler with Newton, 24 sub-steps per phase, and
  rescaled so annual out = annual net.

**Null regression:** v16 without storage equals v15, 17/17 arrays.

**Earth anchor** (Ladoga → Neva): the peak comes 2–3 months after the inflow's (observed July–August).

| w_coef | outflow half-range |
|---|---|
| 2.5 | ±19% |
| 5 | ±30% |
| 10 | ±44% |

Observed: ±15–20%.

**Result:**
- **17,054 lakes are routed.** Median seasonal level range is 1.7–2.3 m.
- **LP:** 3 century-scale lakes did not reach periodicity in 400 years (rescaled; declared).
- **Outlets:** the Carrand 0–349,389 → **144,525–152,760 m³/s**, and every great-lake outlet flows year-round.
- **Unchanged by design:** annual flows, deficit lakes, Köppen and endorheic shares.

## 5. Pass 2 in one table

| | pass 1 | A | B | C | D |
|---|---|---|---|---|---|
| deficit great lakes | 18 (+LP 4) | 17 | 11 | 10 | 10 |
| Köppen B % | 26.5 | 24.8 | 18.0 | 17.5 | 17.5 |
| land runoff ratio | 0.403 | 0.415 | 0.482 | 0.504 | 0.504 |
| Carrand outflow, m³/s (annual; phase range where measured) | 117k; phase min ~3 | 132k | 131k | 150k; 0..349k | 150k; **144.5k..152.8k** |

## 6. Findings and debts carried

1. **The explicit physics reproduces Earth's recycling (0.448), yet overshoots wet.**
   - The runoff ratio is 0.50, against Earth's 0.35–0.40.
   - The 55–70° band is 3× Earth.
   - This is the tuning target (the author: *"tune later"*).
   - Candidates: P_base's habitability-biased mid-latitude peak (1,500 mm; logged in part 1); the β iteration; and
     the Earth-anchor gap in the ET kernel (R75-2a).
2. **Ten deficit lakes remain.** Arisca 1–4 barely respond to any lever, because they sit in dry-regime basins.
3. **Rivers without lakes are too flashy**, for example 621–184,654 m³/s. There is no channel travel time and
   baseflow is thin. A Muskingum or linear-reservoir reach delay, and groundwater baseflow, are for the tuning pass.
4. **The snow albedo's full energy effect (−0.77 °C)** is deferred. Applying it reopens the R71-2 calibration.
5. **The level-pool initialisation** needs Newton-on-periodicity for century-scale lakes.

## 7. Host and preservation

**The host:**
- L6 v9 needed 14 attempts; Ela Tarëm D needed 3.
- Two wrapper crashes after a completed producer left generations without provenance. Both were re-run and are
  bit-identical.

**The preservation audit** (entry 56): 62 archived scripts, 44 backfilled sidecars, E003, the set-aside register, and
registry v5 (complete record §3.7).
