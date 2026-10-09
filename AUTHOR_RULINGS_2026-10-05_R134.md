# Author ruling R134 (2026-10-05): Kethara fjord-lake collisions — trim or re-route; one or two fjords become the lakes' drainage points

Recorded by the integrator (S13, session ce718594). Chain: … R132 → R133 → **R134**. Source: the author's reply to the
Kethara hidden-lakes finding (R133's lake revision; the author drew KE-F1/F2 before the lakes were visible).

## The author, verbatim

> *"any fjords that intersect the lakes for kethara trim or re-route. one or two can be the drainage points for the
> rivers from those lakes."*

## R134-1 — the reading

1. **Every drawn Kethara fjord stroke that intersects a lake is corrected by the system** — trimmed (cut back short
   of the lake) or re-routed (deflected around it), whichever reads more naturally per stroke; not flagged-only, not
   silently deleted.
2. **One or two of the colliding fjords are instead kept as the lakes' drainage routes**: the fjord head terminates
   short of the lake, and the lake's outlet river runs down that valley into the fjord head — the fjord is the sea
   terminus of the lake's drainage.

*(impl)*
- Candidate selection [PROPOSED]: the 1–2 kept fjords are the collision strokes best aligned with a natural outlet —
  deepest penetration toward the lake, shortest head-to-lake gap, descending terrain from the lake rim toward the
  fjord head; marked `lake_drainage: true` in the control json with the lake id they drain.
- All corrections (trims, re-routes, the kept drainage pair) are drawn distinctly on the Kethara confirmation plate
  with the lakes visible, each labelled, for the author's veto.
- The Kethara lake outlets feed the terrain-derived river pass later in the ruled sequence; the control records the
  linkage so the river stage can honour it.

## Delivered (2026-10-05, builder RET; the seven returns processed end-to-end; integrator-checked and staged)

- **All 7 returned drawings extracted** with the full skeleton-graph extractor; the old 1-px coverage measure was
  shown misleading (strokes are several px wide) and replaced by a component-aware width-dilated measure
  (`coverage_v2`): red coverage 92.9–98.8%, orange 93.8–97.2% across plates; every residual uncovered pixel verified
  to be stroke-edge sliver, **no dropped geometry**. Registration verified against the pre-lake-fix bytes
  (`_superseded_20261005_nolakes/`), byte-exact.
- **Five district controls (-b1 lineage)**: ET 3,564 features / KE 15,943 (post-R134) / AU-F1 248 / AU-F2 292 /
  AU-F3 331 — 20,378 total + 230 R134 removals logged. Two-plate merges (ET, KE) deduplicated with full decision
  lists. Generated subordinates kept sparse per R133 (138 across all districts).
- **R134 applied on KE**: 279 lake-colliding features → 41 trimmed, 6 re-routed, 230 zero-land-anchor sub-branches
  removed (all tributary-level, zero trunks, fully logged in `r134_removed`), and **2 drainage fjords kept:
  KE_trunk_354 → lake 1, KE_trunk_573 → lake 3** (`lake_drainage: true`); lakes 2/4/5/6 got no pick under the
  2-cap — open to veto. Pre-correction control preserved.
- **Carve previews are SAMPLES, disclosed on the plates**: 120/120 sampled runs green through the installed glacial
  v7 (hash-verified). Exhaustive carving of all ~20k features ≈ 5–70 h (KE's full-sheet baseline costs ~56 s/run)
  and is QUEUED with a resumable harness — a dedicated compute session; windowed-baseline cropping is the obvious
  speedup to build first.
- **Staged in `Review/overlays and ai output/S13_compositions/`**: `PLATE_{ET,KE,AU-F1,AU-F2,AU-F3}_confirmation.png`
  (b585133b… / 3e58860b… / 3ea7d035… / 69883937… / fef4d991…) and the six control jsons (incl. KE pre-correction).
- Anomalies flagged: ET-F2's marked file carries a harmless export ghost in the top margin (excluded from
  extraction); 34 stray px on KE-F2; baseline substitution for KE/AU carving (Stage-D LEM arrays — the integrity
  candidates lack the v7 `--lem` contract files).
- **Awaiting the author:** per-district — "carve this in the pilot? Sketch corrections if not" — plus the R134
  drainage-pick veto and the standing D47 (a)/(b) question.
