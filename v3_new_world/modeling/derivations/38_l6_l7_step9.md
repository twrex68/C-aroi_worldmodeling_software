# Derivation 38: L6 precipitation and L7 Köppen on the new map (S10 step 9)

**2026-09-22. Ruling R70.** Baseline R69 (freeze v6).

## Scripts and generations

| script | generation |
|---|---|
| `c1_l6_precip_v1.py` | `rf1/l6_precip_20260922_v1/` |
| `c1_l6_precip_v2.py` | `rf1/l6_precip_20260922_v2/` |
| `c1_l7_koppen_v1.py` | `rf1/l7_koppen_20260922_v1/` |
| `c1_l7_koppen_v2.py` | `rf1/l7_koppen_20260922_v2_l6v2/` |

Every generation carries its own `run.log`. Plates: `l7_koppen_20260922_v1_plate.png` and
`l7_koppen_20260922_v2_l6v2_plate.png` (`c1_koppen_plate_v1.py`).

## 38.1: What was ported (§3a), including the later log entries

The source is **legacy l6_precip.py (v23 → v26) and l7_koppen.py (v23/v24)**, together with the
lessons their VERSION_LOG entries recorded.

**L6 mechanisms:**
- directional solved moisture: u·∇M + λM = E, τ 9.1 d
- land recycling 0.40 (v23: without it, a desert planet)
- orographic rainout with H_q 2.5 km (v23: without it, a 1.2× rain shadow)
- the subtropical trough counted once (v23: it had been counted twice)
- the asymmetric monsoon, 2.0 wet / 0.6 dry, with the contrast taken from the local equilibrium
  (v26: from the solved field the gate never opens)
- spherical distances

**L7 rules:**
- Earth-standard thresholds
- the piecewise summer-fraction aridity rule
- aridity as a RATE, and month counts as DURATIONS (v24)

## 38.2: Changes, each named

1. **F07 removed.** The legacy rescaled the whole field to canon's old-map 980.6 mm land mean
   (α 0.8784 in v24). No rescale is applied here. The α that would have applied is 0.787 (v1) and
   0.744 (v2).
2. **P_base read as an Earth-analog RATE** (mm per 360 Ed), tested rather than asserted.

   | | v1 | v2 | Earth |
   |---|---:|---:|---:|
   | land rate | 723 | 765 | ~789 |
   | legacy reading of the same field | 331 | | |

   On land this reading **passes**. The legacy's reading was a units-driven desert bias, 0.42×
   Earth. The ocean rate comes out 1.5× Earth, because P_base is a land-climate profile and ocean
   rainfall is not otherwise modelled. **Stated limitation: ocean rain is not a model output.**
3. **16 phases** with the per-phase winds v3, and an ITCZ at 15·sin(Ls), as L5 has it.
4. **Freshwater** from the physics mask (2.13% of land area) acts as an evaporation source and a
   lake term, and is excluded from the class fractions (audit F11).
5. **The calendar (audit F11).** Classification uses twenty 30-Ed windows plus one 20-Ed
   remainder, 620.0 Ed exactly. Window values are exact time-means of the piecewise-linear phase
   series. Monthly tests use 30-day-equivalent totals; duration tests count days, with the
   remainder weighted 2/3. The summer half is exactly 8 phases. Annual aridity uses P per
   365.25 Ed. **Window alignment:** a +15 Ed offset leaves 99.2% of land in the same main class.
6. **v2, a defect fix.** v1's orographic terms used cell-scale (~30 km) slopes, which printed a
   speckle of sub-100 mm cells across every mountain belt (v1 plate). Slopes now come from
   elevation smoothed at 100 km, which matches the scale of a real rain shadow. This is v2's only
   change.

## 38.3: Results

| % of dry land | L7 v1 (L6 v1) | **L7 v2 (L6 v2)** | legacy v26 (old map) | old canon |
|---|---:|---:|---:|---:|
| A | 7.8 | **7.8** | 16.8 | 24.4 |
| B | 32.2 | **27.3** | 45.3 | 41.8 |
| — BW (true desert) | 5.8 | **2.9** (BWk 2.8, BWh 0.0) | 28.9 | — |
| — BS (steppe) | 26.3 | **24.5** | 16.4 | — |
| C | 23.4 | **25.4** | 19.1 | 17.4 |
| D | 35.8 | **38.6** | 7.6 | 5.6 |
| E | 0.9 | **0.9** | 11.2 | 10.8 |

**v2 groups:**

| group | share |
|---|---:|
| Af+Am | 4.7 |
| Aw | 3.1 |
| Cfa+Cwa | 5.1 |
| **Csa+Csb** | **18.2** |
| oceanic Cf/Cw b-c | 2.0 |
| mild continental | 34.8 |
| subarctic | 3.8 |
| tundra/ice | 0.9 |

- **R14 design goal, BW 0.5–3%: v2 gives 2.9%, INSIDE.** Half of v1's desert was the speckle
  artifact.
- **L/P north:** Dwb 35.6 / Dsb 27.5 / Dwa 9.8 / Dfa 9.2 / Dfb 7.3%.

**By continent (v2), % of each continent's dry land:**

| continent | share | A | B | C | D | E | BW | BS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Alturëasia | 11.1 | 4.7 | 35.8 | 27.3 | 32.2 | 0.1 | 3.1 | 32.6 |
| Arisca-Ulthwain | 15.1 | 0.4 | 25.1 | 33.2 | 40.7 | 0.6 | 2.2 | 22.9 |
| Ela Tarëm | 12.4 | 25.8 | 14.0 | 43.3 | 16.3 | 0.6 | 1.7 | 12.2 |
| Kal Torith | 2.3 | 0 | 0 | 5.5 | 91.7 | 2.8 | 0 | 0 |
| Kal Ushar | 4.6 | 0 | 10.8 | 57.4 | 31.9 | 0 | 1.4 | 9.4 |
| Karas Guran | 14.3 | 3.3 | 50.4 | 18.2 | 26.8 | 1.3 | 8.7 | 41.6 |
| Kethara | 10.0 | 2.4 | 26.2 | 18.1 | 52.0 | 1.3 | 1.7 | 24.4 |
| L/P | 23.2 | 10.5 | 31.5 | 18.7 | 38.7 | 0.6 | 2.1 | 29.4 |
| Maris | 1.1 | 0 | 0 | 0.6 | 98.4 | 1.0 | 0 | 0 |
| Sironia | 1.4 | 0 | 0 | 0.6 | 99.1 | 0.3 | 0 | 0 |
| Polnaria | 2.1 | 0 | 5.9 | 0 | 86.8 | 7.3 | 0.1 | 5.8 |
| world islands | 0.6 | 99.8 | 0 | 0.2 | 0 | 0 | 0 | 0 |

## 38.4: The structural signature, for the author

**The finding:** summer-dry climates cover **31.3% of land** in v2 (Csa+Csb 18.2%, Ds 13.1%).
Earth's summer-dry total is about 3%. The Csa and BSk belts run as straight zonal bands across
every continent (v2 plate).

**The mechanism:** P_base shifts **rigidly** with the ±15° ITCZ, and the 50° storm-track peak
moves with it. At 35–45°N, P_base alone therefore swings **2.6–3.8× over the year, with its
minimum at the summer solstice**. The northern 35–55° summer-half fraction is 0.49–0.54, against
Earth continents' 0.55–0.70.

**On Earth:** the storm track migrates only a few degrees seasonally, and interior summer
convection keeps continents summer-wet. **The legacy had the identical signature** (Csa 14% at
17° migration). Its v26 monsoon fixed the coasts only (a 1,500 km reach).

**Options, one lever at a time:**
- (a) the storm track migrating at a fraction of the ITCZ
- (b) an interior convective summer term
- (c) accept

**R70 puts this to the author.**

## 38.5: The two levers of R70-5, one at a time

**The author's ruling:** *"Both, one at a time."*

**Lever 1: the storm track migrates at a fraction of the ITCZ.** Script `c1_l6_precip_v3.py`,
generations `rf1/l6_precip_20260922_v3_{sf05,sf0333}/`. Regression: at a fraction of 1, P_base is
identical to v2 (max |Δ| = 0.0).

**Lever 2: interior summer convection.** Script `c1_l6_convection_v1.py`, generations
`rf1/l6_precip_20260922_v4_conv_{fit,half,x1p5}/`, built on the ½ storm track.
- The rain field does not feed back on the moisture field in this L6, so the convection term is
  applied to the saved phases with no re-solve.
- **The single amplitude is fitted to an Earth observation, not to Köppen.** Interior land
  (>1,000 km inland, 40–55°) takes 0.65 of its rain in the summer half (Moscow 0.60, Kyiv 0.62,
  Omsk 0.74, Winnipeg 0.74). Before the term it was 0.565. A_conv = 1.869 reaches 0.650.
- The land rate becomes 883 mm / 360 Ed, 1.12× Earth.

**Results (L7 v2), % of dry land:**

| case | A | B | BW | BS | C | D | E | Cs | Ds | summer-dry | Cfa | Cfb | Dfb | Dw | L/P-north Dfb |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v2 (full shift) | 7.8 | 27.3 | 2.9 | 24.5 | 25.4 | 38.6 | 0.9 | 18.2 | 13.1 | 31.3 | 4.4 | 1.9 | 10.8 | 7.5 | 7.3 |
| storm ½ | 7.8 | 27.8 | 3.9 | 23.9 | 23.4 | 40.1 | 0.9 | 15.3 | 8.7 | **24.0** | 5.5 | 2.0 | 14.3 | 6.5 | **15.7** |
| storm ⅓ | 7.8 | 28.1 | 4.3 | 23.8 | 23.0 | 40.2 | 0.9 | 14.7 | 7.4 | 22.1 | 6.2 | 2.0 | 15.5 | 5.8 | 21.9 |
| ½ + conv ×0.5 | 7.8 | 26.2 | 3.6 | 22.6 | 24.5 | 40.7 | 0.9 | 15.5 | 8.6 | 24.0 | 5.9 | 2.0 | 13.8 | 7.6 | 12.3 |
| **½ + conv, Earth-fit** | 7.8 | **24.8** | **3.3** | 21.5 | 25.3 | 41.2 | 0.9 | 15.7 | 8.5 | 24.2 | 5.8 | 2.0 | 13.3 | 8.6 | 9.9 |
| ½ + conv ×1.5 | 7.8 | 23.4 | 2.9 | 20.4 | 26.3 | 41.7 | 0.9 | 15.9 | 8.4 | 24.3 | 5.7 | 2.0 | 12.8 | 9.7 | 7.8 |

**Reading the levers:**
- **The storm track** removes about a third of the summer-dry excess (31 → 24%) and doubles
  L/P-north Dfb. It costs +1 point of BW, because the subtropical margins lose their winter storms.
- **Convection** cuts B by 3 points and BW to 3.3%. **It leaves summer-dry at 24%**, and it lowers
  L/P-north Dfb (wetter summers make winters relatively dry, so Dfb tips into Dw).

## 38.6: The remaining summer-dry climates are a third mechanism

- **Where they sit:** 95% within 1,500 km of a coast (41% within 300 km).
- **Which side:** west-facing 56%, east-facing 44%.
- **On Earth,** Cs is almost entirely on west coasts. The subsidence and cold upwelling of a
  subtropical high's EASTERN flank dry them, while its WESTERN flank drives warm, moist onshore
  summer flow onto east coasts (Cfa: China, the south-east US, southern Brazil).
- **In this model** subtropical subsidence (f_sub) is zonally uniform. It has no east/west
  asymmetry, even though the coupled ocean already carries one: warm western boundary currents,
  and cold upwelling margins.

## 38.7: The third lever's premise FAILED; the real cause is circulation timing

**The approved lever was an SST-keyed east/west asymmetry of the subtropical highs. It was not
built, because its premise failed on measurement:**
1. **The coupled ocean has no cold eastern-boundary upwelling.** West-coast SST anomalies are
   −0.15 °C at 25–35° and **+0.71 °C** at 35–45°, where Earth runs 2–4 °C cold. The legacy chain
   never had coastal upwelling; its only "upwelling" is gyre-scale thermocline thinning.
   Canon's "5 upwelling margins" did not come from the v20 chain. **This is L4 debt, D-UPW.**
2. **Coasts on both sides already take 0.62–0.67 of their rain in summer.** So Cs here does not
   mean dry summers overall.

**What Cs actually is here: an early-summer dry spell.** For northern Csa, rain per 30 Ed bottoms
out at 16–20 mm around Ls ≈ 80°, then peaks in late summer and autumn. Temperature peaks at
Ls ≈ 150°.

**The circulation has no seasonal lag.** The ITCZ, storm track and Hadley descent follow
15·sin(Ls) (R51-3, winds v3 and L6) with zero lag. The surface climate lags insolation by
**107 Ed (land) to 140 Ed (ocean)**. On Earth, the ITCZ and storm tracks follow the thermal
equator with a 1–2 month lag. So at the solstice this model already has full subsidence and a
storm-track gap, while land is still cool and the monsoon is not yet on.

**Screen** (`c1_l6_lag_screen_v1.py` → `rf1/l6_precip_20260922_v5_lagscreen/`, then L7 v2):
- The circulation timing in L6 is lagged by the **derived** 124 Ed (0.20 yr): the phase lag of the
  15°N land/ocean-blended zonal surface temperature.
- This is an exact rescaling of the saved phases. Winds and moisture are NOT lagged, so the
  screen is partial.

| | Cs | Ds | summer-dry | BW | Cfa | L/P-north Dfb |
|---|---:|---:|---:|---:|---:|---:|
| storm ½ baseline | 15.3 | 8.7 | 24.0 | 3.9 | 5.5 | 15.7 |
| + lag (partial) | **9.8** | 8.2 | **18.0** | 3.8 | 6.0 | 9.3 |

**The consistent fix** lags L5 as well (winds v4), then re-runs air2d, L6 and L7. The annual-mean
stress is invariant to a uniform time shift, so the ocean ψ and the R69 coupling are unaffected.

## 38.8: Lever A, the consistent circulation lag (R70-9)

**Chain:**
- `c1_l5_winds_v4.py` → `rf1/l5_winds_20260922_v4/`. The belt shift is taken at t − 124 Ed and
  the land–sea contrast at t − 108 Ed. Both lags are derived from the R69 seasonal-EBM columns
  (the 15° blended thermal equator, and the 35° land column).
- **The annual stress is unchanged:** |τ| 0.066417 → 0.066443, and the field RMS change is
  0.2–0.5%. **The ocean ψ and the R69 coupling stand.**
- **Freezes:** v7 registers winds v4 (approved, R70-9). v8 registers air2d on winds v4
  (`l4_air2d_20260922_v3_r69_w4`).
- `c1_l6_precip_v6.py` (storm ½, rain-belt shift at the winds' lagged longitudes) →
  `rf1/l6_precip_20260922_v6_sf05/`, then L7 v2 → `l7_koppen_20260922_v2_l6v6_sf05/`.
- Land rain rate: 737 mm / 360 Ed (Earth ~789).

| % of dry land | storm ½ | lag screen (L6 only) | **consistent lag** |
|---|---:|---:|---:|
| A | 7.8 | 7.8 | 8.1 |
| B (BW / BS) | 27.8 (3.9 / 23.9) | 27.1 (3.8 / 23.3) | 29.4 (**4.7** / 24.7) |
| C | 23.4 | 23.7 | 22.1 |
| D | 40.1 | 40.5 | 37.3 |
| E | 0.9 | 0.9 | **3.0** |
| Cs / Ds / **summer-dry** | 15.3 / 8.7 / 24.0 | 9.8 / 8.2 / 18.0 | 6.3 / 3.5 / **9.9** |
| Cfa / Cfb / Dfb | 5.5 / 2.0 / 14.3 | 6.0 / 2.0 / 12.6 | 6.4 / 1.4 / 16.2 |
| **L/P-north Dfb** | 15.7 | 9.3 | **38.0** |

**Summer-dry climates fall to 9.9% of land**, down from 31% at the start of step 9 (Earth ~3%).
L/P's north becomes Dfb-dominated, the Scandinavian type.

**Why E and BW moved:**
- **The seasonal cycle is milder.** Winters warm at every band, and summers cool at 60–90°
  (warmest phase 19.1 → 16.9 °C). This is what correctly timed maritime air does.
- **E grows on high-latitude and high-altitude land:** Arisca-Ulthwain 0.6 → 6.7%, Karas Guran
  1.2 → 5.0%, Sironia 0.3 → 3.5%.
- **BW rises to 4.7%, outside R14's 0.5–3%:** L/P 3.3 → 4.9%, Ela Tarëm 2.6 → 4.1%.

## 38.9: Lever B, coastal Ekman upwelling (R70-9, D-UPW)

**The term:** `c1_l4_ocean_ebm_couple_v3.py --upwelling` → `rf1/l4_ocean_ebm_couple_20260922_v3_r69_upw/`.
- The offshore Ekman transport (τ×ẑ)/(ρf) comes from the annual winds v4 stress, projected on the
  offshore coast normal.
- w = M_off·e^(−d/L_R)/L_R, with L_R = 50 km.
- μ = w/H_mix pulls SST toward T_sub = T_abyss + (T_env − T_abyss)·e^(−100 m / h), using core v2's
  thermocline thickness h.
- The operator stays an M-matrix. |lat| < 5° is excluded.

**Measured against Earth, not fitted:**
- **Upwelling velocity:** p50 0.13, p95 1.05 m/day (Earth coastal ~1–10). The annual-mean stress
  undersells the peak season.
- **Coastal SST cooling:** −1.1 to −1.2 K on eastern boundaries, but also −0.7 to −1.3 K on
  western boundaries. Earth runs −4 to −6 K on eastern boundaries only.
- **Why:** winds v4 are zonal belts plus a thermal perturbation. They have **no subtropical
  anticyclones**, whose equatorward eastern flanks drive Earth's eastern-boundary upwelling. This
  is audit F09's prescribed-wind limit, and it is also why the remaining Cs sits equally on both
  coast types.

**Chain run as an EXPERIMENT.** Freezes `climate_stage_freeze_20260922_exp_upw_v{9,10}.json`,
then air2d `l4_air2d_20260922_v3_r69_w4_upw`, then L6 v7 `l6_precip_20260922_v7_sf05_upw`, then
L7 v3 `l7_koppen_20260922_v3_l6v7_upw`. Scripts: L6 v7 and L7 v3 (v6/v2 plus `--freeze/--purpose`).

| | lever A | A + B |
|---|---:|---:|
| B (BW / BS) | 29.4 (4.7 / 24.7) | 27.1 (4.0 / 23.1) |
| C | 22.1 | 24.5 |
| summer-dry | 9.9 | 10.4 |
| land rate | 737 | 807 (Earth ~789) |

The upwelling mostly strengthens the monsoon: the cooler coastal sea gives a larger land–sea
contrast.

## 38.10: The "spoke" defect (fixed in L6 v8)

The v7 plate showed straight radial spokes in the rain field. They are faint in v6 as well. The
monsoon contrast was referenced to the single **nearest** ocean cell (legacy NEAR_OC), which
jumps across the Voronoi boundaries between coastal cells.

**L6 v8** (`c1_l6_precip_v8.py`) references the **surrounding** ocean instead: ocean T_loc
smoothed over 500 km by normalized convolution and extrapolated inland. That is its only change.
It is re-run on both chains (A: `v8_sf05_lag`; A+B: `v8_sf05_lag_upw`).

**L6 v8 results** (L7 v3; the spokes are gone, per plate `l7_koppen_20260922_v3_l6v8_lag_upw_plate.png`):

| % of dry land | A lag (v6) | **A lag (v8)** | A+B (v7) | **A+B (v8)** |
|---|---:|---:|---:|---:|
| A | 8.1 | 8.1 | 7.6 | 7.6 |
| B (BW / BS) | 29.4 (4.7/24.7) | **29.6 (4.9/24.7)** | 27.1 (4.0/23.1) | **28.1 (4.4/23.7)** |
| C | 22.1 | 22.0 | 24.5 | 23.7 |
| D | 37.3 | 37.4 | 37.8 | 37.7 |
| E | 3.0 | 3.0 | 3.0 | 3.0 |
| summer-dry | 9.9 | 9.9 | 10.4 | 10.2 |
| L/P-north Dfb | 38.0 | 37.8 | 37.0 | 36.9 |

Land rates are 738 (A) and 772 (A+B) mm / 360 Ed, against Earth's ~789. The windward/leeward
ratio is 1.82×.

## 38.11: Where step 9 stands

From the start of step 9, summer-dry climates have fallen **31% → 10%** and L/P-north Dfb has
risen **7% → 38%**.

**What remains is one missing mechanism: the subtropical anticyclones.** Winds v4 carry zonal
belts and a thermal perturbation, but no ocean highs. Without them:
- upwelling is weak and symmetric (38.9)
- the leftover Cs sits on both coast types
- the steppe belts at 30–40° run as straight zonal bands

**That is an L5 build** (a pressure field with subtropical highs, strongest in summer), audit F09.
