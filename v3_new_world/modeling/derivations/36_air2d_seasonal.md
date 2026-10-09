# Derivation 36: the 2-D, 16-phase air temperature field (maritime advection + lapse)

**2026-09-22. S10. Ruling R68.** R66-6 physics item 3.
Script `c1_l4_air2d_v2.py` → `rf1/l4_air2d_20260922_v2/`. The plate is
`l4_air2d_v2_plate.png`, made by `c1_air2d_plate_v1.py`.

## 36.1: Method

The method is ported from **ebm_2d_v20**, keeping its three documented lessons:
- The air sees this chain's own coupled SST field.
- Rows are pinned to the area-weighted land/ocean blend, never to the ocean profile alone.
- The zonal mean stays the EBM's.

The advection term is u·∇θ + λθ = λT_local with λ = 10 m/s ÷ 900 km, which is Earth-calibrated. It
runs upwind on the solver grid using winds v3's 16 phases.

**The seasonal EBM is new.** It runs on the locked operator (D_mid 0.80) with A and Q_zonal taken
from the coupled baseline. Albedo is held at the coupled annual solution, so the system is linear.
**Regression:** the seasonal time-mean reproduces the annual solve to **9.5e-7 °C**. The phases
align with winds v3 to within **0.29°** of solar longitude.

**Solver.** In-process SuperLU segfaulted after five 861k-cell factorisations, with a silent exit
and no traceback. Jacobi-BiCGSTAB broke down (info −10). The run therefore does one factorisation
per subprocess, with checkpoints. Residuals are ≤5.4e-12, and the maximum principle holds in all
16 phases.

## 36.2: Two port errors in v1, corrected in v2 (a §3a miss)

v1 ported ebm_2d_v20's **C_land = 2.0e7**. The legacy's own **L7 v24** had already rejected that
value after benchmarking it on Earth, and applied the lapse on the land *local equilibrium*. v1
gave coasts a 43–54 °C annual range, where Bergen's is 15. v2 reproduces the benchmark on this
operator (Earth orbit, albedo 0.30, A bisected to 14.9 °C):

| band | C_land 2.0e7 | **6.0e7** | Earth observed |
|---|---:|---:|---:|
| 25–40° | 42.6 | 17.0 | 18–22 |
| 40–55° | 54.0 | 22.2 | 25–30 |
| 55–70° | 62.9 | 26.6 | 30–35 |
| 70–90° | 69.2 | 30.0 | 30–35 |

6.0e7 sits at or slightly below Earth, so it slightly **under**-states continentality. The v1
generation is kept and marked SUPERSEDED.

## 36.3: Results

**Continentality**, measured as land range (°C) by distance inland:

| band | 0–200 km | 200–500 | 500–1000 | 1000–2000 | 2000+ |
|---|---:|---:|---:|---:|---:|
| 20–40° | 22.4 | 25.4 | 27.3 | 30.6 | 32.0 |
| 40–55° | 25.3 | 29.7 | 32.5 | 34.1 | 33.6 |
| 55–65° | 31.1 | 35.3 | 37.8 | 38.6 | 35.1 |

- Earth at 40–55°: Bergen 15, Warsaw 22, Moscow 28, Omsk 38.
- This is 1.2–1.7× Earth, the long-year signature the legacy predicted; the legacy measured 24–33.

**The northern shields at 55–65°N:**
- **Coasts:** annual **+2.6 to +3.1 °C**, coldest phase −12 to −13 °C, warmest +15 to +18 °C.
- **L/P interior:** annual +1.6 to +1.9 °C, coldest phase −17 to −18 °C, warmest +20 °C.
- **T5:** LP-north surface annual is **+0.77 °C, a pass** (the target is 0–8). 0% of that land has
  a coldest phase above −3 °C.
- **Character:** Finland / northern Sweden (Dfb/Dfc), with winters about 4–8 °C colder than Oulu's
  or Helsinki's. It is not coastal Norway.

**Temperature-only Köppen, as % of land** (B needs L6):

| class | share |
|---|---:|
| A | **7.1** |
| C | 36.5 |
| **D** | **55.2** |
| E | 1.1 |

- By hemisphere, D is 58% in the north and 53% in the south.
- Tropical land averages 19.3 °C annual; the warmest phase has p99 29.7 °C and a maximum of 30.4 °C.
- **No land exceeds 35 °C in any phase.**

## 36.4: Why D dominates, and why it is not an artifact

The boundaries on the plate are near-zonal, which raised the question of an artifact. Tested:
at sea-level equivalent, the 2-D coldest phase over land is **warmer** than the no-advection 1-D
land column at every latitude. At 35° it is +3.3 against −0.6 °C, and at 45° it is −3.3 against
−6.8 °C. The maritime advection moderates as intended, and the pin does not push land past its
local bounds.

The zonal structure comes from the EBM's land column itself. At about ±35° its sea-level coldest
phase is near +3 °C, so land above roughly 900 m (the lapse costs 6.5 K/km) crosses −3 °C.

**The driver is the 620-Ed year (R51).** A capacity-limited land slab's seasonal swing grows with
the period: ωC_land is **7.0 W/m²/K here against Earth's 11.9**. At 45° the 1-D land range is 32.5
against Earth's benchmark of 22.2, i.e. 1.46×. Winters are longer, and they go deeper.

**Caveats, each pointing toward colder, not warmer:**
- Albedo is held; there is no seasonal snow or ice feedback.
- 38.75-Ed phase means soften the extremes compared with R51-2's 30-Ed Köppen windows.

**Caveat pointing the other way:** the slab has no snowmelt energy sink, so summers run warm, as
the legacy also found.

**The legacy's L7 v24 had D at 7.6%.** That was on the old map, with the old EBM and its seasonal
ice-fraction feedback. The discrepancy is recorded as **open**, not explained away.

## 36.5: §2b / §2c

Against the R53-6 pattern target:
- **Met:** the tropics and deserts are "less extreme" (no land above 35 °C; tropical land
  +19.3 °C), and the Scandinavian north is met in the Fennoscandian-interior sense.
- **Broad subtropics:** C is 36.5% of land, which is reasonable.
- **Continental:** abundant.
- **Oceanic (Cfb):** confined to narrow coasts.
- **Snow climates:** **D at 55% of land is a large drift toward cold winters.** It is flagged, and I
  am waiting for the author.

## 36.6: Why the legacy had D at 7.6% and this chain has 55% (author: explain it first)

**1. Like with like.** The legacy's 7.6% is *after* B, which took 43.1% of land, including cold
deserts and steppes (BWk 18.5 + BSk 6.3). The same temperature-only split applied to the legacy's
own saved fields (`l7_koppen_v24.npz`) gives **A 24.5 / C 54.2 / D 9.4 / E 11.8**. Both chains use
the **same operator and the same pin** (`l7_koppen.py` against ebm_2d_v20), so the gap is in the
temperatures and the land, not in the method.

**2. Geography, the dominant cause.**

| land share | 0–25° | 25–35° | 35–65° | 65–84° |
|---|---:|---:|---:|---:|
| legacy g9 | **50.7%** | 19.4% | **20.8%** | 9.1% |
| new map | **23.7%** | 17.6% | **51.7%** | 7.1% |

The legacy's per-latitude climate, re-weighted onto the new map's land distribution, gives
**D 21.1%**: geography alone, from latitude placement only. The larger and higher mid-latitude
continents of the new map (mean elevation 717 m at 30–60°, 17.9% of that land above 900 m) supply
most of the remainder.

**3. Obliquity 21° → 24° (R51).** The legacy chain ran at 21°. The seasonal land range scales with
sin(obliquity) (×1.135), and legacy × 1.135 reproduces ours at 25–45° to within 1 °C. Counterfactual
at 21°: coldest phase +1.6 to +1.8 °C, **D 55.3 → 47.4**.

**4. The R55 zonal profile.** 13.77 °C mean against the legacy's 14.2, and the cooler-tropics design
(T3), make this chain 1.6–2.2 °C cooler at 25–35°. Counterfactual with the legacy profile:
**D → 49.4**. With both 3 and 4: **D → 41.3**.

**Attribution, approximate:** 9.4 → about 21 (latitude placement) → about 41 (the new continents'
size and elevation) → about +8 (obliquity) and about +6 (profile) → 55.3.

**About three-quarters is the redrawn map.** The rest is two locked canon choices. **No model flaw
was found.** Canon's Köppen split (A 24.4 / D 5.6) belongs to the old tropical-heavy map and is
invalid under §3b, as the validity audit already recorded.
