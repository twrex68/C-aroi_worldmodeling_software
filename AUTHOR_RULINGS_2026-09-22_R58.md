# Author rulings — 2026-09-22 (R58)

Recorded by the integrator (S10). Chain: R51 → … → R57 → **R58**.

> *"lets handle promotion"* … *"Promote all of F09"*

---

## R58-0 — A correction to R57-3 before anything else

R57-3 claimed the port's zonal-wind broadcast made the island-rule right-hand
side *"exactly zero"*, and that this made F09 load-bearing. **The first half is
true only of the OLD expression. R57-1 had already repaired it.**

Measured on the real geometry with the real zonal wind, across all 84
significant islands:

| | max \|RHS\| | median |
|---|---:|---:|
| old expression | 4.1456e+03 | **0.0000e+00** |
| **repaired (R57-1)** | **1.3014e+06** | **1.6224e+04** |

**The repair alone restores real island forcing from a purely zonal wind.**
F09 was therefore **not** blocking the ocean solve, and the urgency argument
R57-3 gave was wrong. It is corrected here rather than left standing.

**F09 was promoted anyway, on the author's decision, for reasons that turned
out to be better than the one I gave.**

## R58-1 — What measuring actually found: the port was running 23–29% high

The L4 port consumed `taux_annual`, which is exactly `ρCd·|u_annual|·u_annual`
— the stress computed **from the annual-mean wind**, the error audit F09 names.

| field | area-weighted \|τ\| | vs correct |
|---|---:|---:|
| what the port consumed (`taux_annual`) | 0.08195 | **+28.8%** |
| correct (mean of per-phase ρCd\|u\|u) | 0.06363 | — |
| naive "stress at the mean of snapshots" | 0.03647 | −43% |

Two further findings fell out:

- **`u_annual` is NOT the mean of the seasonal snapshots** — they differ by up
  to 5 m/s. That is why the two wrong answers sit on *opposite* sides of the
  right one.
- **In the seasonal-reversal zones the nonlinearity is severe**: the correct
  mean stress is **17.5×** the stress-at-mean-wind at 25° and **5.2×** at 60°,
  because the mean wind nearly cancels there while `|u|u` does not.

**And the port was on winds v1, not even v2** — built at **21° obliquity**.
That is debt D01, open since R51-3.

## R58-2 — Winds v3: 2-D, 16-phase, phase-integrated

`c1_l5_winds_v3.py` → `rf1/l5_winds_20260922_v3/`.

- **16 phases** on R51-2's axis (38.75 Ed each), each phase's solar longitude
  taken from the **real Kepler orbit** rather than assumed uniform in angle.
- **A true 2-D VECTOR field.** R51-3's approved belt structure is carried
  **unchanged** as the base state; the land-sea contrast is added as a
  thermally-driven perturbation, porting `l5_winds_v20`'s chain (2-D
  temperature → surface pressure → geostrophic + friction wind) onto the new
  map. Carrying the belts rather than re-deriving them keeps R51-3 intact.
- **Stress integrated as mean over phases of ρCd|U|U, as a vector.**

**Constants corrected against the legacy source**, which is stale on four:
it carries the old radius (10,509 km), the old gravity (1.215 g), an ITCZ
amplitude of 17°, and the old `g9_land_v11b.npy` map. v3 uses **10,512.07 km
(R53-3), 1.198 g (R53-1), ±15° (R51-3)** and the stitched world.

**Result:**

| diagnostic | value |
|---|---:|
| phase-integrated \|taux\| (field of record) | **0.06642** |
| stress at the mean wind (the wrong construction) | 0.03907 — **ratio 1.700** |
| **\|tauy\| — v2 had NONE** | **0.00801 = 12.1% of \|taux\|** |
| \|tauy\| over land vs ocean | **0.00740 vs 0.00061 — 12× stronger over land** |
| max seasonal reversal of tauy | 0.1325 |

The land/ocean ratio is the monsoon the zonal field could not represent.

**A defect in my own first v3 run, caught and discarded before use:** `amp_K`
and the elevation-lapse term were multiplied by `0.0`, so two **declared**
parameters did nothing — the annual land-sea contrast and the orographic
thermal signal were both absent, and |tauy| read 2.3% instead of 12.1%. Caught
by reading the script's output against its own parameter block. Nothing
consumed that run. **A declared parameter that does nothing is worse than an
absent one**, because the report asserts it is live.

## R58-3 — The port re-pointed (D01 CLOSED)

`c1_l4_ocean_repointed_v4.py` now consumes **bed v7** (F03+F10+D13, gate 10
signed at R56) and **winds v3**, regridding the true 2-D `taux`, `tauy` and
`curl` onto the solver grid. The three lines it replaces —
`taux_annual` broadcast, `tauy = np.zeros_like(taux)`, and a 1-D curl — are
each recorded at the site with the defect they carried.

**Still held by the R47 hold. Not run.**

---

**Open after R58:** F02 (passage contracts as solver inputs), F08 (the input
graph), F10b/D03 and D04 (the adapters) — then **Gate A**.
