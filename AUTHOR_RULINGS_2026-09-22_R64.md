# Author rulings — 2026-09-22 (R64)

Recorded by the integrator (S10). Chain: R51 → … → R63 → **R64**.

## R64-1 — Step 7a DONE: the portable thermal core, run without the overflow

`c1_l4_thermal_core_v2.py` → `rf1/l4_thermal_core_20260922_v2/`. The
thermocline, advection-relaxation SST and EBM coupling, ported with every
constant re-derived:

- **h₀ = 264 m** from W_e 23.3 m/yr, L_x 7,381 km, g′(25°N) 0.0407 — the
  scaling passes its Earth benchmark (357 m, observed 300–500). The legacy
  old-map 318 m is **not reused**.
- **g′(φ)** from a temperature-dependent expansion coefficient, T_abyss
  −1.90 °C, haline floor engaging poleward of 38°.
- Advect-relax residual 6.2e-13; **maximum principle holds**; gross ocean heat
  redistribution **2.67 PW** (net 0 by construction).

**Two traps in a naive port, both handled.** (A) LPS depends on the
*absolute* ψ, whose zero is a gauge; ψ is referenced to each basin's eastern
boundary, and **no false outcrop appears in the subtropics** (0%, where a
naive port would outcrop the whole southern hemisphere). (B) The EBM's D
already carries the zonal-mean transport, so the ocean enters as a **zonal
anomaly only**.

**A defect in v1, fixed in v2:** removing the zonal mean *after* the bounded
solve broke the maximum principle and produced sub-freezing SSTs (−2.5 °C).
v2 floors at −1.9 °C and reports ice (14.7% of ocean).

**Result — as pre-declared, the north is far too cold without the overflow:**

| coast | 55–65°N | ice | 65–75°N | ice |
|---|---:|---:|---:|---:|
| L/P west | +0.90 °C | 13% | −1.84 | 94% |
| L/P east | −0.29 | 17% | −1.89 | 97% |
| Sironia | +2.34 | 0% | −0.62 | 30% |
| Maris | +1.21 | 5% | −1.79 | 89% |
| Kal Torith | +1.68 | 0% | −1.02 | 31% |

Norway's coast runs ~7–10 °C annual. **The core gets the direction right** —
L/P's west coast is **+1.19 °C warmer** than its east at 55–65°N, matching the
transport read (R63-3) — **but not the magnitude.** This is the structural
limit the v3 build method states, not a finding.

## R64-2 — CORRECTION: canon's three walled seas DO exist on the new map

**My framing that "the 3-sea partition doesn't exist on the new map — it has
14 fragments" was wrong**, and it is the premise on which the author was asked
the Sea Walls question.

Mapping the fragments by latitude:

| tier | fragments | deep area |
|---|---:|---:|
| south of the 56°N wall | 5 | 7.84 M sq mi |
| **walled annulus 56–75°N** | **7** | **16.77 M sq mi** |
| polar lid north of 75°N | 2 | 6.18 M sq mi |

and the annulus by the three meridional sectors bed v7 built:

| sector | deep area | canon |
|---|---:|---:|
| A · 160–272°E | **5.64** | 5.5–6.0 |
| B · 272–360°E | **5.92** | 5.5–6.0 |
| C · 0–160°E | **5.21** | 5.5–6.0 (5% short) |
| **annulus** | **16.77** | **16.5–18.0** |

**"14 versus 3" was a counting artifact.** Bed v7's partition test counted
deep water in all three latitude tiers, and counted the 2–3 sub-basins that
intruding land splits each sea into as separate seas. **Caveat:** the ridges
were placed at equal-area thirds, so the *equality* of the three sectors is
partly by construction; the *total* matching canon is geography.

**Three records carry the wrong premise and are corrected:** R63-6's
step-7 table ("3-sea partition absent (bed v7: 14 fragments)"), R56-2's
gate-10 caveat ("the Sea Walls still fragment the northern basin into 14
seas"), and `CEAROI_CANON_VALIDITY_AUDIT_2026-09-22.md` §3a ("the 3-sea
partition does not reproduce on the new map").

**The Sea Walls question is re-put to the author on the corrected evidence.**
