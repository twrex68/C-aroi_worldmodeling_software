# Author ruling R9 — Riftlands rim and lone-peak skirt refinements

**Given 2026-09-18**, after the author reviewed the v6 height render. Chain: ... R7 -> R8 -> R9 -> R10.
*(File written retroactively 2026-09-19 in S6; the content was previously recorded only inside
`v3_new_world/modeling/derivations/18_heights_r7.md` §"R9 refinements". The S5 audit confirmed
the rulings' authority with the author; this file makes them citable.)*

## R9-1 — Fractal Riftlands rim

The rift mask is a drawn circle and rendered as a perfect disc at a uniform floor. Its boundary
is perturbed by fractal noise on the signed distance field, then re-thresholded, with the
displacement scaled to the basin's own mean radius. The canon rim lift (+300 m over plain) is
applied in a band outside the new boundary. Nothing but the basin outline is deformed. A small
central horst survives where the noise left high ground.

Implementation constants (recorded in derivation 18): `RIFT_EDGE_FRAC = 0.09` (boundary
displacement as a fraction of basin radius), `SEED = 20260918` (reproducible rim).

## R9-2 — Lone-peak skirt blending

The lone-peak profile met the plain abruptly and rendered as a collar or ring around each peak.
A skirt band — never the peak itself — is blended toward a smoothed copy, grading the join
without touching summit heights. (`LONE_SKIRT_STAMPS = 1.6`.)

## Scope note

These are render/field refinements to the R7/R8 height pass; they change no classification,
membership, or water rule. First applied in generation `heights_r7_20260918_v7`.
