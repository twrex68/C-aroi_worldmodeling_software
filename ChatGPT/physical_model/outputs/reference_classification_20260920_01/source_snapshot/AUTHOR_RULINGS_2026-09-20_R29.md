# Author ruling R29 — terrain-detail rev 2 approved with the four answers

**Given 2026-09-20** (answers to the rev-2 proposal's questions, Q1–Q4).
Chain: ... R27 -> R28 -> R29.

Context: `CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md` rev 2 (23-reference
style contract S1–S8 + B1–B7; ChatGPT review findings F1–F9 adopted, F1/F2
integrator-verified; goals G1–G9). The author answered all four gating
questions, which per the proposal starts implementation:

- **R29-1 — Districts: derive-and-correct.** The integrator derives district
  boundaries from terrain classes, structure and authored notes, and presents a
  colored district-map plate per continent; the author corrects/renames by ID
  (the R22 plate-and-reply pattern). Districts persist as data (raster +
  per-district recipe table) for this run and the post-climate feedback pass.
- **R29-2 — Comparison: full A/B/C on the six land cases.** (A) corrected
  seeded erosion, (B) graph-constrained dissection, (C) hybrid, on identical
  frozen patches: alpine, folded trellis, plateau edge, quiet plain, volcanic
  cone, lake/coastal margin. Fixed candidate count; judged at 1:1 against the
  references with the F5-corrected metric suite.
- **R29-3 — Climate coupling: latitude/altitude proxies only.** Cold-family
  texture where the R8/R15-4 taper latitudes and altitude justify it;
  climate-neutral temperate dendritic families elsewhere. Aridity/monsoon/
  storm-driven texture families are RESERVED for the post-climate district
  feedback pass (after L8 hydrology, L7 Köppen, L9 storms). Nothing baked now
  may contradict a future Köppen result.
- **R29-4 — Bathymetry proofs: during this phase.** The continental-margin
  (shelf/canyon/fan) and ridge/transform/abyssal proof cases run on test grids
  while the land operators are built, plus the Minith Strait profile case
  (R15-3), so no land-only assumption freezes into the operator APIs.

Implementation begins at proposal step 2: engine contract repairs (F1 steepest
receivers, F2 deposition connectivity, F3 local geometry/volume transport,
F4 stability policy), with the review's counterexamples as permanent fixtures.
