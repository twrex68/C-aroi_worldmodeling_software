# Cëaroi — model state after the star/shelf revision

Handover note. Every constant, what it was fitted against, and what is still open.

## Layer 0 — star and energy budget

| | value | note |
|---|---|---|
| Anas | 2.310 L☉, 1.233 M☉, 1.126 R☉, 6,706 K, ~F3V | was 1.743 / 1.149 / 1.082 / 6,379 / F7.4V |
| orbit | 1.52 AU, e 0.0167 | **unchanged** |
| insolation | 1,361.2 W/m² = 1.000 × Earth | was 0.754 × |
| Bond albedo | 0.31506 | unchanged |
| greenhouse factor | 1.658 | Earth 1.653; was 2.187 |
| global mean surface T | 14.20 °C | was 13.80 |
| year | 616.5 Earth days = 528.4 local | was 638.6 / 547.3 |
| habitable zone | 1.450 – 2.088 AU | Nairus now outside it, Reza now inside |
| reference profile | `T = 24.140 − 22.275 s² − 56.801 s⁴ + 166.860 s⁶ − 212.432 s⁸ + 94.599 s¹⁰`, s = sin φ | max residual 0.119 °C; equator 24.14, pole −5.91, 0 °C at 62.2° |

## Layer 3 — elevation and bathymetry

| | value | fitted against |
|---|---|---|
| `PEAK_MAX` | 27,641 ft | illiriac ×1.10 ceiling, master prompt §2a |
| crest curve | `2500 + 18100·clip(W/0.96,0,1)` | canon hypsometry — peak 22,540 ft. **Calibrated, not derived.** |
| `AGE_L` | 8.0 | re-fitted after the distance metric went spherical. **Do not restore 15.0.** |
| shelf profile | `depth = 590 ft · (D2LAND/1.35)^1.15`, break at 180 m | Earth's shelf hypsometry (60 m contour at 38% of shelf width) |
| strait cut | 1,050 m sill, 100 km trough at lon 0.5–21.5°E / lat 52.3–54.7°N | see the strait limitation below |

Resulting: peak 22,553 ft; abyssal plain −20,607 ft; ocean <200 m **63.75 M sq mi** (Earth 10.4);
ocean <60 m **27.96** (Earth ~4); tropical <60 m **13.60** (Earth ~3.1); deep >1,000 m **75.3%** of ocean.

**Two bugs were fixed here and both mattered.** The ridge-crest ceiling was being applied to every
sea cell, flooring the entire shelf and slope at −6,300…−8,100 ft — that, more than the flat
terrace, is why the planet had no shelf. And `edt_deg` measured distance in raster pixels, so a
degree of longitude counted the same at 89° as at the equator; it is now a spherical KD-tree.

## Layer 4 — ocean

| | value | fitted against |
|---|---|---|
| `R_CHAN` | **1.47e-6** | southern circumpolar transport 232 Sv ± 15 |
| form-drag weight | `w = 1 / (1 + (land_fraction/0.13)^6)` | replaced a step cutoff at 5.5% land that switched the brake off on partly-blocked circles |
| bathymetry | `arc_elev_R2` / `arc_land_R2` | island arc as a shallow sill cut by three deep gates |

Southern circumpolar transport **231.8 Sv**. All nine validation checks PASS.

`R_CHAN` and the weight law are **not independent** — R_CHAN only means anything relative to the
profile it multiplies. Change either and refit the other.

## Layer 5 — climate

| | value | fitted against |
|---|---|---|
| `A` (OLR intercept) | **235.4** | global mean 14.20 °C. dT/dA = −0.148 °C per W/m² |
| `K_LAND` | 6.0 | tropical land–sea contrast, Earth's +1..+3 °C band |
| `NU_Y` / `NU_X` | 8.0e6 / 4.0e5 | unchanged |

Global mean **14.19 °C**. Max SST **27.93 °C**; warmest-month max **24.52**. Ocean in the 23–29 °C
reef band **17.42%** (was 0%). Ocean above 26.5 °C: **0.03%**.

## Open items

1. **Tropical land–sea contrast is +3.6 °C**, outside Earth's +1..+3 band. `K_LAND` sets it, but
   refitting K_LAND moves `A` and therefore the global mean. Needs a joint refit, not a single one.
2. **No tropical cyclones.** Nothing reaches 26.5 °C in its warmest month. The cause is not the star
   or the bathymetry — it is L5's ocean coupling: the surface is pulled toward the atmosphere at
   `K_EX_OCN = 25` but toward the Layer 4 SST at only `LAM_O = 8`, so L5's ocean runs ~1.9 °C below
   L4's SST and its warmest phase lands below L4's annual maximum. Closing it means touching that
   ratio. **Arguably this is the world the author asked for** — reefs without Earth's extremes.
3. **The barotropic solver cannot represent a strait restricting flow.** Transport through the
   northern strait moved only 118 → 122 Sv across a 26-fold change in cross-section: the gyre sets
   it, the strait does not. Deepening buys cross-section, not restraint, so that strait's *speed* is
   a modelling choice rather than a derived result. It now runs 121.9 Sv at 60.8 cm/s.
4. **`fbm()` still smooths with an isotropic pixel sigma**, inflating noise variance poleward of ~88°.
   0.042% of ocean area, 3 ft on the ocean mean. Fixing it changes every noise field at once and
   would invalidate the crest calibration.
5. **Equator-to-60° drop is now 23.8 °C** against the old canon of 16. The canon figure is dead —
   it belonged to the flat-profile world. `NU_Y` was not touched.
6. **`L0_NUMBERS.txt`'s hand-written tail still quotes the old star.** The generated part is in
   `L0_NUMBERS_new_star.txt`.
