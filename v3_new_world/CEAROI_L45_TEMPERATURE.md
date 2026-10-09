# Cëaroi v3 — L4.5 Energy-Balance Temperature (annual mean)

**2026-09-16.** 1-D annual-mean energy-balance model (EBM) on a uniform sin(lat),
equal-area grid (n=181), following the `energy-balance-and-insolation-model` skill.
Consumes L5 insolation geometry (tilt 24°) and the L4 ocean-transport result;
supplies the SST/air-temperature boundary condition for L6 precipitation.

## Governing equation

`S(φ)(1−α) = A + B·T − D·d/dx[(1−x²)·dT/dx]`, x = sin(lat), B = 2.09 W/m²/K.

- **Insolation** S₀ = 1304 W/m² (0.958× Earth), from the revised Anas star + 1.520 AU.
- **Ocean+atmosphere heat transport** D = **0.72** (Tyler's choice, "balanced":
  +10% vs Earth's 0.65, part-way toward the +25% implied by the large L4 gyres
  β = 0.52× Earth). Higher D flattens the equator-to-pole gradient → warmer poles,
  more comfortable high-latitude land.
- **OLR intercept** A = **200.6 W/m²**, bisected so the equilibrated global mean
  returns to the canon **13.9 °C** — i.e. Cëaroi's airless −21.3 °C plus 1.05×
  Earth's 33.4 K greenhouse warming (Worldsmith greenhouse factor 1.05). The mean
  is *derived*, not tuned freely.

## Ice-albedo feedback

Smooth (tanh) albedo ramp, iterated to convergence: α(T) rises from the ice-free
0.29 toward an ice value 0.50, centered at −2 °C with a 5 °C width. The smooth ramp
gives a **stable, unique** solution — a hard albedo step lands on the classic EBM
marginal-branch instability (pole pinned exactly at the threshold, or a snowball
runaway). The equilibrated **planetary albedo is 0.305**, consistent with the 0.30
Bond albedo used in the greenhouse derivation, so the whole chain is self-consistent.

## Result

| Quantity | Cëaroi (D=0.72) | Earth ref (D=0.65) |
|---|---|---|
| Global mean | **13.9 °C** | 14.9 °C |
| Tropical mean (0–23.4°) | 21.5 °C | 23.7 °C |
| Equator | 22.8 °C | 25.1 °C |
| Pole | **−4.3 °C** | −6.4 °C |
| 0 °C isotherm | **65.5°** | 63.1° |
| Annual-mean ice edge | ~73° | — |
| Planetary albedo | 0.305 | — |

Annual-mean temperature by latitude (N hemisphere; S symmetric in this zonal model):

| lat | 40° | 50° | 60° | 70° | 80° |
|---|---|---|---|---|---|
| T (°C) | 12.3 | 7.4 | 2.5 | −1.7 | −4.1 |

## Interpretation (vs the goals)

The world comes out **~1 °C cooler than Earth in the mean** but with a **flatter
gradient**: tropics a touch cooler (no super-hot equator → less desert drive) and
**poles ~2 °C warmer than Earth's**, pushing the 0 °C isotherm ~2.5° poleward. The
50°N annual mean of 7.4 °C (maritime NW-Europe / Pacific-Northwest analogue) and
60°N at 2.5 °C (S-Scandinavia / coastal-Alaska analogue) are exactly the
"comfortable by northern-European / northern-North-American standards" band the
project targets — and there is a lot of L1 land in 40–60°. Meanwhile a genuine
annual-mean ice zone survives poleward of ~73°, anchoring Polnaria.

**Caveats carried forward:** (1) this is zonally symmetric and annual-mean — the
real Polnaria sheet is a *land + elevation + polar-night* phenomenon (a south-polar
continent holds ice far better than this ocean-blind zonal mean), resolved at L9.
(2) The 620-Earth-day year means ~155-day seasons, so continental interiors will
swing much harder seasonally than the annual mean suggests — a 2-D seasonal pass
handles that; the annual mean here is the baseline it perturbs.

## Artifacts

- `modeling/climate/l45_T_lat.npy`, `l45_lat.npy`, `l45_albedo.npy` — profiles.
- `modeling/climate/l45_ebm.json` — all parameters + headline numbers.
- `modeling/climate/l45_ebm.png` — figure (profile + ice extent).
- `modeling/scripts/l45_ebm.py` — the model (Earth-calibrated then Cëaroi).
