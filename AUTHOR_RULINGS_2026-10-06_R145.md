# Author ruling R145 (2026-10-06): recompute the authored trunk mouths — depth and width correlate with the MAIN TRUNK's LENGTH

Recorded by the integrator (S13 continuation, the post-crash follow-up session). Chain: … R143 → R144 → **R145**.
Source: the author's reply to the R144 delivery report (the builder's flagged "frozen, not recomputed" design
decision on the authored trunks' mouth depth/width).

## The author, verbatim

> *"recompute authored trunk mouths in line with the general rule on correlating depth and width with the length
> of main trunk."*

## R145-1 — the ruling

1. **The authored trunks' mouth depths and widths ARE recomputed** — the R144 builder's frozen-values decision
   is overruled.
2. **The correlating variable is the MAIN TRUNK's LENGTH.** The author states the general rule as correlating
   depth and width with the length of the main trunk — this clarifies R136-1(2)/R136-2's "drainage size of
   system" rank driver *(impl reading: the rank is by trunk length within the district, replacing the old
   length-plus-attached-network measure; trunk length is invariant under subordinate regeneration, so authored
   mouths never again ripple when generated density changes)*.
3. The R136 bands are unchanged: mouth width **1–15 km**, sea-primary mouth max depth **100–125 m below the
   receiving water**, with the R136 scatter, the monotone mouth-zone taper, and the junction-continuity rule.

*(impl)*
- Rank = each authored trunk's length percentile within its district [PROPOSED: the same γ-skewed mapping and
  ±20% seeded scatter as R136's width formula, applied to both bands]; lake-draining trunks keep the
  R138/R139 receiving-level MARKER and recompute only their depth-below-receiving / width numbers.
- After the trunk mouths recompute, the **parent-first junction inheritance re-runs through every descendant**
  (authored branches and generated features alike) — their inherited mouth depths and backgrades update
  accordingly. This is the ruling's intended consequence, not scope creep.
- Scope: the GENERAL rule — it applies to every -b1 district control. Executed now on **LP** (the control the
  report described, as a fresh pass on the staged r144 control) and folded into the in-flight **KT**
  regeneration (the KE/KT builder re-wires on trunk-length rank instead of preserving the old wiring); ET/KE/AU
  take it in their standing R136 uniformity pass (handoff §7.2).

## Delivered on LP (2026-10-06 night, the LP control builder; three passes, the third STAGED)

- **The rank change works as ruled**: width now correlates with trunk length at **0.892** (was 0.874 under the
  old length-plus-network rank); the top movers are the intended fix (e.g. LP_trunk_631, 159 km, rank 0.073 →
  0.828, mouth width 1.28 → 10.84 km — long trunk, formerly buried by its short attached network).
- **The depth formula took two corrections, both found by the builder's own measurements, root cause diagnosed
  and saved as a reproducible script** (`code/r145_scatter_diagnostic.py` in the builder workspace):
  - **r145** (the integrator's brief: width's γ-skew + ±20% scatter applied to BOTH bands): 43.5% of trunks
    pinned to exactly 100 or 125 m; correlation(length, depth) 0.850 → 0.369. REJECTED, kept as record.
  - **r145b** (linear + scatter): no better (45.1% pinned, 0.329) — the isolation test proved γ was never the
    culprit: **a ±20% RELATIVE scatter on depth's 25 m-wide band is ±20–25 m of noise, comparable to the whole
    band**, and the clip piles the overwhelmed values onto the edges; width's 14 km range tolerates the same
    relative scatter easily. REJECTED, kept as record.
  - **r145c (STAGED): depth = 100 + 25·rank, linear, NO scatter** — the reading R136-2's own text supports (the
    ±20% scatter appears only in the width clause). Correlation **0.898**, floor/ceiling 3/3 trunks (0.5%, the
    literal min/max ranks), percentiles matching the original clean shape. Depth is now a smooth deterministic
    function of trunk length; if the author wants depth jitter, the correct form is ADDITIVE ±5 m (20% of the
    band, not of the value) — offered, not applied.
- **Diff (computed, key- and tier-aware): in scope, 0 violations** — 113,364 of 118,580 features changed, every
  change confined to the mouth depth/width/inheritance keys (+ stations and floor on primaries); feature id set
  identical; the 34 lake-draining trunks' receiving-level MARKERS untouched; one provenance key added
  (`r145_mouth_recompute`); the pre-R136 historical snapshot fields deliberately NOT overwritten.
- **STAGED** in `S13_compositions/`: `control_LPF-b1_full.json` is now the r139+r144+r145c combined control
  (sha 6bcdb052…), the r144 stage kept as `control_LPF-b1_full_PRE_R145.json` (708fb3f1…),
  `diff_report_r145c.json` (026b40bf…). The rejected r145/r145b files and all per-trunk before/after records
  stay in the builder workspace as the record.
