# Derivation 29 — the greenhouse tune, locked at 1.05

**2026-09-22. Ruling R55.** Script `c1_greenhouse_tunes_v1.py`; artifact
`rf1/greenhouse_tunes_20260922_v1/`. Full findings in `AUTHOR_RULINGS_2026-09-22_R55.md`.

## Method

Implements the **design recipe** — `Claude outputs/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md`
§4.5/6/7 — rather than a fresh construction:

    S(phi)(1-alpha) = A + B*T - d/dx[D(x)(1-x^2) dT/dx]      B = 2.09

S₀ 1303.9 W/m² (0.958× Earth, the adopted F5.6V star at a = 1.5205), obliquity
24°, e 0.0167, perihelion 337.5°; latitude-dependent D (0.42 deep tropics →
0.88 midlatitude); smooth-ramp ice-albedo 0.29→0.50 centred at −2 °C, solved
by iteration; **the greenhouse multiple sets the target mean and A is bisected
to it** — `target = T_airless(−21.3 °C) + g × 33.4 K`, which is the spec's own
construction.

**The convention, which this settles:** the multiple applies to Earth's
greenhouse **temperature increment**, not a flux ratio. `CEAROI_STAR_AND_CLIMATE_v13.md`
§3 adopted the flux reading "pending confirmation" and was never confirmed;
it is withdrawn, and its §4/§5 figures rest on it.

## Validation — five checks

1. insolation P2 coefficient **−0.4767** vs literature −0.477
2. constant-D analytic `T₂ = Q₂/(B+6D)` drop **21.14** vs numeric **20.93**
3. airless reference at albedo 0.30 → **−21.28 °C** vs the spec's −21.3
4. S₀ **1303.9 = 0.9581×** vs the spec's 1304 (0.958×)
5. **regression against the dense-solve implementation it replaced — worst
   deviation 0.0042 °C**

## Result

| g | mean | equator | 60° | drop | 0 °C iso | LP north | albedo |
|---|---:|---:|---:|---:|---:|---:|---:|
| **1.05** | **13.77** | 23.57 | 2.97 | 20.60 | 68.1° | **1.60** | 0.3017 |
| 1.10 | 15.44 | 24.98 | 4.99 | 19.99 | 76.6° | 3.70 | 0.2964 |
| 1.15 | 17.11 | 26.50 | 6.86 | 19.65 | 85.9° | 5.63 | 0.2933 |

**1.05 locked.** Only tune passing T1 (mean) and T3 (tropical mean 21.50, i.e.
3.5 °C below Earth's ~25). The model's own albedo **0.293–0.302** against the
authored 0.31 is the R53-4 comparison, and confirms R54-3's prediction that it
would fall on the smaller Polnaria.

**The greenhouse is the MEAN knob:** g 1.05→1.15 moves the mean **3.34 °C** and
the gradient only **0.95 °C**. The gradient knob is D. The spec's D_mid 0.88
over-flattens (20.60 vs the 21–25 target); **0.80 gives 21.92 and is adopted
provisionally**.

**Structural finding (R55-4): T2 and T5 oppose each other through atmospheric
transport.** Only D_mid ≈ 0.80 satisfies both, and only just (LP north +0.59 °C).
The resolution is ocean heat delivery — which gives the **D08 ridge** a concrete
job: buy the north enough warmth that D_mid can sit near 0.70–0.75 where the
gradient is right. Canon's own intent profile reproduces at D_mid ≈ 0.70, which
fails T5 in the atmosphere alone — **canon's profile and its Scandinavian north
always implied ocean transport.**

## Two defects found and fixed during the run

1. **scipy `lu_solve` SEGFAULTED** (scipy 1.18.1) after tens of thousands of
   calls. Replaced with a cached explicit inverse — safe because B = 2.09 on
   the diagonal makes the operator strictly diagonally dominant (an M-matrix).
   The lesson: the bottleneck was never the linear algebra, it was reassembling
   the matrix in a 400-step Python loop inside every iteration.
2. **A concurrent background run of the superseded code path clobbered the
   report**, overwriting the complete artifact with a pre-sweep version. Caught
   by inspecting the file rather than trusting the write. That run also gave an
   **independent confirmation** — it reproduced every printed digit from a
   different code path.

## Declared choices and caveats

**Not pinned by the spec, held identical across all runs:** the D(lat)
transition shape (smoothstep 10°–45°) and the ice-albedo ramp half-width
(5 °C). Comparisons are matched; absolute values carry that uncertainty.

**Caveats:** annual-mean and zonal, no seasonal cycle; the LP figure is
zonal-mean air temperature **before** the elevation lapse and maritime warming;
no precipitation, so **T3's desert-extremity half and T4's Köppen test are NOT
evaluated here.**
