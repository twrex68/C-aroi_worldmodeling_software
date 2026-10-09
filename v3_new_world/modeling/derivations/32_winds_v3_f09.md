# Derivation 32 — winds v3: the 2-D, 16-phase, phase-integrated stress field

**2026-09-22. S10. Ruling R58. Debt closed: F09/D02, D01.**
Script `c1_l5_winds_v3.py` → `rf1/l5_winds_20260922_v3/`.

## 32.1 — A correction carried at the head

Derivation 31 / R57-3 claimed the port's zonal wind made the island-rule
right-hand side "exactly zero", and that this made F09 urgent. **That is true
only of the OLD expression, which R57-1 had already repaired.** Measured across
all 84 significant islands on the real geometry with the real zonal wind:

| | max \|RHS\| | median |
|---|---:|---:|
| old expression | 4.1456e+03 | **0.0000e+00** |
| repaired (R57-1) | **1.3014e+06** | **1.6224e+04** |

**F09 was not blocking.** It was promoted on the author's decision, and
measuring found better reasons than the one originally given.

## 32.2 — What was actually wrong

The port consumed `taux_annual` = `ρCd·|u_annual|·u_annual` — stress computed
**from the annual-mean wind**, which is precisely the error audit F09 names.

| field | area-weighted \|τ\| | vs correct |
|---|---:|---:|
| consumed by the port | 0.08195 | **+28.8%** |
| correct (mean of per-phase ρCd\|u\|u) | 0.06363 | — |
| "stress at the mean of snapshots" | 0.03647 | −43% |

`u_annual` is **not** the mean of the seasonal snapshots (up to 5 m/s apart),
which is why the two wrong answers straddle the right one. In the
seasonal-reversal zones the nonlinearity is severe — the correct mean stress is
**17.5×** the stress-at-mean-wind at 25°, **5.2×** at 60° — because the mean
wind nearly cancels there while `|u|u` does not.

The port was also still on **winds v1, built at 21° obliquity** (debt D01).

## 32.3 — Method

1. **16 phases** (R51-2, 38.75 Ed each), each phase's solar longitude taken
   from the **real Kepler orbit** (e = 0.0167, perihelion 337.5°) rather than
   assumed uniform in angle.
2. **2-D vector field.** R51-3's belt structure carried **unchanged** as the
   base state; the land-sea contrast added as a thermal perturbation, porting
   `l5_winds_v20`'s chain — 2-D temperature (seasonal + annual continentality
   + elevation lapse) → surface pressure → geostrophic wind → Ekman turning
   and friction. Carrying the belts preserves R51-3's approved structure.
3. **Stress as mean over phases of ρCd|U|U, vector.**

**Constants corrected against the legacy source.** `l5_winds_v20.py` is stale
on four: old radius (10,509 km), old gravity (1.215 g), ITCZ 17°, and the old
`g9_land_v11b.npy` map. v3 uses **10,512.07 km, 1.198 g, ±15°**, stitched world.

## 32.4 — Result

| diagnostic | value |
|---|---:|
| phase-integrated \|taux\| (field of record) | **0.06642** |
| stress at the mean wind | 0.03907 — ratio **1.700** |
| **\|tauy\| (v2 had none at all)** | **0.00801 = 12.1% of \|taux\|** |
| \|tauy\| land vs ocean | **0.00740 vs 0.00061 — 12×** |
| max seasonal tauy reversal | 0.1325 |

The 12× land/ocean ratio is the monsoon signal a zonal field cannot carry.

## 32.5 — A defect in the first v3 run, discarded before use

`amp_K` and the elevation-lapse term were multiplied by `0.0`, so two
**declared** parameters did nothing: the annual land-sea contrast and the
orographic thermal signal were both absent, and |tauy| read **2.3%** instead of
12.1%. Caught by reading the script's own output against its own parameter
block. Nothing consumed that run.

**A declared parameter that does nothing is worse than an absent one**, because
the report asserts it is live. Recorded in the script's caveats.

## 32.6 — Declared choices

Not pinned by any source, held **identical across phases** so phase-to-phase
comparisons are matched: the continentality amplitude and its latitude flip
(45°), the thermal-pressure coefficient (55 Pa/K, the legacy value), the Ekman
turning angle (22°), the friction fraction (0.60), the equatorial
regularisation of f (5°), and the perturbation cap (6 m/s).

**Caveats:** the thermal perturbation is parametric, not a solved 2-D EBM — the
build spec's own seasonal treatment is parametric for the same reason; and
there is no orographic blocking, elevation entering through the thermal
pressure field but not obstructing flow.

## 32.7 — Downstream

`c1_l4_ocean_repointed_v4.py` consumes **bed v7 + winds v3**, regridding the
true 2-D `taux`, `tauy` and `curl`. **D01 closed.** Still held by the R47 hold.
