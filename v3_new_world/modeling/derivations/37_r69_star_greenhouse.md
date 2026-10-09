# Derivation 37: the R69 warming, star +0.2% and greenhouse 1.065

**2026-09-22. S10. Ruling R69.**

The author asked for *"temperatures up across the globe modestly, 5–10%, to reduce the area of
truly harsh winters and slightly increase tropics."* After a screen
(`c1_warming_screen_v1.py` → `rf1/warming_screen_20260922_v1/`), the author ruled:
**star +0.2%, greenhouse 1.05 → 1.065.**

## 37.1: The screen

- **Sensitivity is high.** Star +1% gives +1.63 °C global, because the ice-albedo feedback
  amplifies it.
- **The 1.4877 AU orbit (600-Ed year)** gives +4.46% insolation and +6.1 °C. **Rejected.**
- **Star and greenhouse are near-equivalent** at matched warming. The greenhouse gives slightly
  more to winters, the star slightly more to the tropics.

## 37.2: Construction

This is the R55 construction: target = T_airless(S0′) + g·33.4 K.

- The airless temperature is recomputed for S0′ = 1306.55 W/m² (×1.002), giving −21.174 °C.
- **Target: 14.397 °C.** A is re-bisected inside the coupling (199.576), as for the baseline.
- **Unchanged:** winds v3 (prescribed belts, R51-3, independent of the star), ocean ψ v6, and
  u, v, h from core v2 (declared as before).
- **Generations:**
  - `l4_ocean_ebm_couple_20260922_v2_r69_star1002_gh1065` (coupling v2)
  - `l4_air2d_20260922_v3_r69` (air2d v3)
- **Checks:** the coupling converges in 3 passes, and the seasonal mean reproduces the annual
  solve to 9.7e-7 °C.

## 37.3: Results against the R68 baseline

| | R68 baseline | **R69** |
|---|---:|---:|
| global mean | 13.77 | **14.40** |
| tropical zonal (T3) | 21.76 | 22.29 |
| tropical land, annual | 19.32 | 19.85 |
| hottest land phase | 31.5 | 32.2 |
| 45°N / 60°N zonal | 9.44 / 3.10 | 10.08 / 3.88 |
| 0 °C isotherm | 68.1° | 70.7° |
| eq–60° drop (T2 21–25) | 20.68 | 20.41 (flatter; still a marginal fail, accepted in R66-5) |
| overflow / heat | 23.6 Sv / 0.79 PW | **27.9 Sv / 0.83 PW** |
| 55–65°N coastal SST | +1.4 … +3.1 | +2.2 … +3.8 |
| 55–65°N shield coasts, air | +2.6 … +3.1 | **+3.4 … +3.8** |
| LP-north land, annual (T5) | +0.77 | **+1.59** |
| LP-north land, coldest / warmest phase | −17.2 / +19.1 | −16.6 / +20.2 |
| harsh winters (coldest < −15 °C) | 19.8% of land | **18.4%** |
| thermal Köppen A / C / D / E | 7.1 / 36.5 / 55.3 / 1.1 | **7.5 / 37.6 / 54.1 / 0.7** |

**As expected, the warming is modest and even across latitudes.** The world stays D-heavy, for the
geographic reasons in derivation 36.6. T1 moves to about 0.5 °C cooler than Earth, still inside
the "slightly cooler Earth" intent.

## 37.4: Canon impact, NOT applied (R47-1b)

Adopting this would edit canon in three places:
- `canon_final/01`: star L **2.215 → 2.2194 L☉** (+0.2%), which stays within F5.6V; S0 1303.9 →
  1306.55 W/m².
- The greenhouse lock: **1.05 → 1.065**.
- The planet-calculator sheet should be regenerated at the new luminosity. The orbital period is
  unchanged: 620 Ed at 1.5205 AU, with the star's mass unchanged.
