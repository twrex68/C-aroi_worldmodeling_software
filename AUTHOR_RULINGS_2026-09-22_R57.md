# Author rulings — 2026-09-22 (R57)

Recorded by the integrator (S10). Chain: R51 → … → R56 → **R57**.

Author, choosing between three options on the F01 island-rule defect:

> *"b"*
> — *fix the port only, leave legacy frozen as a historical artifact and stop
> treating its transports as a benchmark.*

---

## R57-1 — THE PORT IS REPAIRED

`c1_l4_ocean_repointed_v3.py` corrects the island-rule tangent expression:

```
old:  wind += taux*(-dj)*dl + tauy*(-di)*dl        # components SWAPPED
new:  wind += -(taux*di + tauy*dj)*dl              # tau . (z x n_out)
```

**Derivation of the sign, not a guess.** `(di, dj)` points from the wet cell
INTO the island, so the inward normal is `(dj, −di)` in (x, y) and the outward
normal is `n̂ = (−dj, +di)`. The left-hand side assembles `∮ r ∂ψ/∂n dl` with
that **same outward normal**, so the tangent must be `t̂ = ẑ × n̂ = (−di, −dj)`
and `τ·t̂ = −(τ_x·di + τ_y·dj)`.

**Proven, not asserted** — `test_island_rule_v1.py`, seven fixtures:

| # | fixture | verdict |
|---|---|---|
| 1 | uniform stress, equator-straddling island | PASS (bounded by cos asymmetry) |
| **2** | **latitude-varying zonal stress** | analytic **+2.680036e+05**, old form **0.000000e+00**, corrected form **exact** |
| 3 | sign antisymmetry | PASS |
| **4** | **meridional stress varying with longitude** | analytic −2.005e5, old form +1.42e4 (7%, wrong sign), corrected exact |
| 5 | periodic seam | PASS |
| 6 | wet-side drag coefficients | PASS (ratio 40.0 on synthetic 4000/100) |
| **7** | **orientation: counter-clockwise wind must give a POSITIVE integral** | corrected **+1.867e6** against a 2.31e6 perimeter reference; old form **−5.3e3** |

**Fixture 7 closes the gap derivation 31.5 left open.** Fixtures 2 and 4 could
only compare magnitudes, because the analytic integral's own traversal
direction was chosen arbitrarily. A wind circulating counter-clockwise around
the island has an unambiguous expected sign, and it pins the convention
against the left-hand side.

**Two fixtures are expected to FAIL and are kept failing deliberately** — 2 and
4 document the old form's defect and will fail for as long as it is recorded.

## R57-2 — THE LEGACY CHAIN IS FROZEN, AND ITS TRANSPORTS ARE NO LONGER A BENCHMARK

`modeling/cearoi_model/scripts/l4_ocean_v20_islands.py` is **left untouched**,
verified still carrying the original expression. It stands as a historical
artifact.

**Consequence, recorded so it cannot be forgotten:** the legacy transports —
**ACC 210 Sv and gyres 102/68/137** — were computed with an island-rule
right-hand side built from swapped stress components. **They are withdrawn as
a benchmark.** Nothing in the re-pointed chain may be validated by comparison
against them, and no S10+ result may be called "confirmed" or "reproduced"
because it lands near them.

This closes a loop R47-5 had already half-opened: it recorded that the prior
benchmark was *"not expected to reproduce"* because Polnaria is 4.33 M sq mi
against the 14.81 those numbers were solved with. There is now a **second,
independent reason** — and unlike the first, this one means the old numbers
were not right for the old map either.

**What is NOT claimed:** the direction or magnitude of the correction's effect
on any transport. That needs the assembled solve. The finding is that the term
setting island circulation was computed wrongly, not that any particular
number moves a particular way.

## R57-3 — Consequence for the port's own zonal-wind debt

R47-5 recorded as declared debt that the port's L5 wind is **zonal (1-D),
broadcast to 2-D**. Under the old expression that combination was not merely
approximate — the island-rule right-hand side was **exactly zero**, so the wind
drove no circulation around any landmass at all, including the circumpolar
path. **The F09/D02 2-D seasonal wind port is therefore load-bearing in a way
the audit's F09 entry did not state**, and should land before the ridge
experiment is read.

---

**Open after R57:** F02 (passage contracts as solver inputs), F08 (the input
graph) + D01, F10b/D03 and D04 (the adapters) — then **Gate A**.
