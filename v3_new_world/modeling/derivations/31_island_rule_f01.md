# Derivation 31 — F01-verify: the island rule, and a defect the audit suspected

**2026-09-22. S10 step 2.** Suite: `test_island_rule_v1.py`.
**Status: RESOLVED. R57 — option (b): the port is repaired, the legacy chain is
frozen, and its transports are withdrawn as a benchmark.**

## 31.1 — What was asked

Audit F01 confirmed the port evaluated island drag on the LAND side (~34×
too much) and `c1_l4_ocean_repointed_v2.py` repaired that. But the audit
refused to accept the repair on inspection alone:

> *"The old tangent/sign expression deserves its own verification; blindly
> copying it back is not enough. Require a rectangular-island fixture with
> uniform and latitude-varying stress, wet-side coefficients, contour
> orientation, and a periodic-seam case."*

**The audit was right to insist.**

## 31.2 — The physics

Godfrey's island rule equates the frictional circulation around an island
contour to the wind-stress circulation around the same contour. `t̂` is the
**tangent**: for a face whose ocean→land normal is `n̂`, `t̂ = ẑ × n̂`. So

- normal **+x** (island to the EAST) → tangent **+y** → `τ·t̂ = τ_y`
- normal **+y** (island to the NORTH) → tangent **−x** → `τ·t̂ = −τ_x`

**A face perpendicular to x carries the Y component, and vice versa.**

The production expression, in both `c1_l4_ocean_repointed_v2.py` and the
legacy `l4_ocean_v20_islands.py`, is

    wind += tau_x[i,j] * (-dj) * dl  +  tau_y[i,j] * (-di) * dl

For an east/west face (`dj = ±1`, `dl = dy`) this takes **τ_x**, where the
geometry calls for τ_y — and for a north/south face it takes τ_y where the
geometry calls for τ_x. **The two components are systematically swapped.**

## 31.3 — The fixtures, and the decisive one

| # | fixture | result |
|---|---|---|
| 1 | uniform stress, equator-straddling island | PASS — bounded by cos asymmetry |
| **2** | **latitude-varying zonal stress** | **production FAILS, geometric exact** |
| 3 | contour orientation (reversing τ reverses circulation) | PASS |
| **4** | **meridional stress varying with longitude** | **production FAILS, geometric exact** |
| 5 | periodic seam (island straddling 0°/360°) | PASS |
| 6 | wet-side drag coefficients (the original F01 repair) | PASS |

**Fixture 2 is decisive.** With `τ_x = T₀·sin(lat)`, `τ_y = 0`:

| | value |
|---|---:|
| analytic (N and S faces only) | **+2.680036e+05** |
| **production** | **+0.000000e+00** |
| geometric (`τ·t̂`) | **+2.680036e+05** (ratio 1.0000) |

The production form cancels the east and west faces exactly — at a given row
they carry the same `τ_x` with opposite `dj` — and picks up nothing from the
north and south faces, because those use `τ_y = 0`.

> **The island-rule wind forcing is IDENTICALLY ZERO for any purely zonal wind
> that depends only on latitude.**

Fixture 4 confirms it from the other side: with a longitude-varying `τ_y`, the
analytic answer is −2.005e5, geometric matches it exactly in magnitude, and
production returns +1.42e4 — about 7% of the right size, wrong sign.

## 31.4 — Why this matters, stated at the right strength

**For the port: fatal.** R47-5 records the port's own declared debt that *"the
L5 wind is zonal (1-D) and is broadcast to 2-D"*. With a purely zonal wind, the
island-rule right-hand side is **exactly zero**, so the wind drives **no
circulation around any landmass at all** — including the circumpolar path. The
island constants would be set entirely by friction balancing nothing.

**For the legacy chain: its island numbers are not trustworthy.**
`l4_ocean_v20_islands.py` carries the identical expression. It was fed a true
2-D wind, so its RHS was not zero — but it was built from the wrong components,
so the magnitude and sign of every island circulation it produced are
unverified. **This bears on the published ACC 210 Sv and gyres 102/68/137.**

**What I have NOT established:** whether correcting this raises, lowers or
reverses those transports. That needs the assembled solve, not the wind term
alone. I am not claiming the legacy results are wrong in a particular
direction — only that the term that sets island circulation was computed with
swapped components.

## 31.5 — Orientation, closed by fixture 7

An earlier draft of this derivation left the overall contour orientation open,
because fixtures 2 and 4 compare only MAGNITUDES — the analytic integral's own
traversal direction had been chosen arbitrarily, so a globally flipped
right-hand side would have passed both.

**Closed by derivation and then by fixture.** `(di, dj)` points from the wet
cell INTO the island, so the inward normal is `(dj, −di)` in (x, y) and the
outward normal is `n̂ = (−dj, +di)`. The left-hand side assembles
`∮ r ∂ψ/∂n dl` with that **same outward normal**, so `t̂ = ẑ × n̂ = (−di, −dj)`
and `τ·t̂ = −(τ_x·di + τ_y·dj)`.

**Fixture 7 pins it empirically:** a wind circulating counter-clockwise around
the island has an unambiguous expected sign. The corrected form returns
**+1.867e6** against a 2.31e6 perimeter reference — positive and the right
order. The old form returns **−5.3e3**: negligible, and negative.

## 31.6 — Repair applied (R57, option b)

**The port is fixed.** `c1_l4_ocean_repointed_v3.py`:

    wind += -(taux[i, j] * di + tauy[i, j] * dj) * dl / RHO_W

**The legacy chain is frozen untouched**, verified still carrying the original
expression. **Its transports — ACC 210 Sv, gyres 102/68/137 — are withdrawn as
a benchmark (R57-2)** and may not be used to validate any S10+ result.

**Fixtures 2 and 4 are kept FAILING deliberately.** They document the old
form's defect and will fail for as long as it is on record.

## 31.7 — A consequence worth carrying forward

R47-5 recorded as declared debt that the port's L5 wind is zonal and broadcast
to 2-D. Under the old expression that was not merely approximate — the
island-rule right-hand side was **exactly zero**. **The F09/D02 2-D seasonal
wind port is therefore load-bearing in a way the audit's F09 entry did not
state**, and should land before the ridge experiment is read.
