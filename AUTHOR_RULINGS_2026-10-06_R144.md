# Author ruling R144 (2026-10-06): the LP generated-subordinate rate is CAPPED by the R141 density curve

Recorded by the integrator (S13 continuation, the post-crash follow-up session). Chain: … R142 → R143 → **R144**.
Source: the author's reply to the open LP feature-count question (the last half of blocker item 4: the staged LP
control's 146,885 features are the literal measured-Norway rate, flagged as likely needing a cap).

## The author, verbatim

> *"yes cap that rate based on what i described in the density curve."*

## R144-1 — the ruling

- **LP's system-generated secondaries and tertiaries are regenerated under the R141 density curve**, applied
  along LP's fjord band (region 1's coast axis, the F1…F5 stretch): middle 25% of the band at **0.75–1.0×**
  measured Norway density, the flanking 25% on each side at **0.6–0.8×**, the outer 12.5% on each side at
  **0.25–0.5×**, modulated within each zone by the local authored-stroke density (denser drawn → the zone's
  high end).
- This REALIZES R135-2's authored gradient ("densest on LP-F2/F3/F4" — the band's middle) as a quantitative
  curve, and retires the literal-rate generation (24,689 secondaries + 99,013 tertiaries) that produced the
  flagged 146,885-feature control.

*(impl)*
- Executed by the in-flight LP control builder AFTER its R139 deliverables, on the same working copy (one writer
  on the control; the combined delivery carries r139 + r144 with the diff report split per ruling).
- The 1,239 authored trunks and 21,944 authored tributaries are untouched; only `generated_secondary` /
  `generated_tertiary` features regenerate. The R136 geometry contract is preserved on every regenerated feature
  (shoreline termination, mouth width/depth stations, parent-first junction depth inheritance), deterministic
  seeds, smooth zone transitions.
- LP region 2 (LP-F6) carries no authored fjords (R135/R142) and generates nothing.
- Evidence for the fresh review (R140-6): zone counts along the band, the density map, before/after totals, and
  the branching-vs-length table beside the Norway numbers.

## Delivered (2026-10-06 evening, the LP control builder; integrator hash-verified, diff-verified and STAGED)

- **The regeneration ran as a fresh pass on the r139 delivery**: generated 123,702 → **95,397** (secondaries
  24,689 → 21,019; tertiaries 99,013 → 74,378; −22.9%), total features 146,885 → **118,580**; the 1,239 authored
  trunks and 21,944 authored tributaries byte-identical (computed tier-aware diff: 0 authored content changes,
  0 id-set changes, in_scope true); LP-F6/region 2 confirmed generating nothing. Trunks by zone: middle 414 /
  flank 716 / outer 109; density_fraction 0.259–0.993, mean 0.699; smooth (piecewise-linear) zone transitions.
- **The lake marker propagated by construction**: 3,319 new features inherit the R138/R139 marker string, all
  verified by joins-chain walk to the 34 lake-draining trunks (0 exceptions, 0 stale numerics among the new
  features). The r139 sweep key stays byte-identical as a HISTORICAL record (3,837 of its 4,422 listed features
  were generated-tier and were replaced by this regeneration — noted in the r144 provenance, not hidden).
- **Authored trunk/branch r136_2c values FROZEN, not recomputed** (recomputing rank-driven mouth depth/width
  after regeneration would have changed every trunk — out of scope); new children fill in via the same
  parent-first propagation.
- **[PROPOSED] methods, flagged in the control and on the plate, open to the author's correction:** (a) the
  coast axis is each trunk's mouth-station native x normalized over the F1–F5 window (a linear proxy grounded in
  the plates' contiguous column bands; no true along-coast spine artifact existed); (b) within-zone modulation =
  percentile of (direct authored-branch count / trunk length) across the 1,239 trunks; (c) spacing = the R135-2
  base spacings (4.5 / 5.5 km) divided by density_fraction, so fraction 1.0 reproduces the literal Norway rate.
- **Flagged caveat (pre-existing, surfaced not resolved):** LP trunks (median 104 km) are scaled like whole
  Norway fjord SYSTEMS, not single Norway trunks (median 6.8 km); the branching table compares like-for-like at
  the long end. The mismatch was already in R135-2's base-rate calibration.
- **STAGED** in `S13_compositions/`: `control_LPF-b1_full.json` is now the r139+r144 combined control
  (sha 708fb3f1…), the prior staged control kept as `control_LPF-b1_full_PRE_R144.json` (2681883e…),
  `PLATE_LP_r144_density_evidence.png` (0c96d0fe…), `diff_report_r139.json`, `diff_report_r144.json`. The
  builder's workspace holds the full pipeline code and the r139 input snapshot (571c1e18…).
