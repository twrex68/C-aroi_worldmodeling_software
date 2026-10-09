# Author ruling R25 — S7 audit adopted; repair phase before erosion; channel naturalness

**Given 2026-09-19** (author answers to the S7 readiness assessment questions, evening
session). Chain: ... R23 -> R24 -> R25.

Context: `ChatGPT/CEAROI_S7_READINESS_AUDIT_2026-09-20.md` (an R14-5 review-and-repair
proposal) found that the S7 handoff's "every P1 healed or gated" claim overstates the
implementation: findings S7-01…S7-07 (P1) and S7-08…S7-10 (P2). The integrator verified
three findings independently against source before asking (no `@njit` decoration in
`cearoi_erosion_v1.py`; process-salted `hash()` seeds at `l3_heights_v12_v1.py:98/157/177`;
the channel cumulative-minimum defect at lines 395–438). The author was asked four
questions; the answers are canon:

- **R25-1 — Audit adopted; re-sequencing accepted.** The readiness-repair phase
  (S7-01…S7-07, plus the P2 status corrections) is inserted **before** the erosion
  benchmark, superseding the S7 handoff's step order. R21/R23 visual acceptance and R24
  erosion authorization are NOT revoked; the sequence is now: repairs → benchmark → LP
  pilot → visual sign-off → remaining sheets → Sil → stitch → climate.
- **R25-2 — Sign-off procedure for regenerated heights: diff plates + author check.**
  The repairs (stable seeds, correct native metric, rebuilt channels) intentionally
  produce a new heights generation that will differ visibly from the signed-off v12.4.
  Before the erosion pilot, render the SAME anchor sites/plates as the R21 set, show
  before/after diff plates, and obtain a light author re-confirmation. v12.4 itself is
  preserved untouched as the approved-appearance reference.
- **R25-3 — Resolve ALL declared debt before the LP pilot.** Both the skirt-blending /
  rough-badlands-amplitude terrain debt (S7-09) AND the ADQ-9 full-basin rift
  re-extraction are resolved **before** the pilot, not documented as approximations and
  not deferred to the stitch. ADQ-9's schedule moves from "stitch" to "pre-pilot."
- **R25-4 — Channel naturalness (translation ruling, master prompt §2).** The author's
  words: drawn channels on LP "should twist more, bend in S-shapes with geography, curve,
  etc. the same for all drainage channels; they should follow general directions
  indicated on maps or in written instructions, but the actual path should follow a
  natural river/canyon structure with the associated curves and bends."
  **Effect:** a drawn channel's pixel path is a DIRECTION indication, not a literal
  centerline — the same authority tier as the below-map-scale overlay rule. Channel
  geometry is regenerated with natural meanders (S-curves, bends responding to local
  terrain/canyon structure) that honor the drawn endpoints, the drawn general course, and
  the R22-2 authored connections (e.g. ET-61's lake-to-sea pass). This applies to ALL
  drainage channels on all sheets. Sinuosity/amplitude parameters are implementation
  values under the R20/R24 precedent — proposed by the integrator, judged at the R25-2
  diff-plate review, revisable there by a word. ±3% naturalness (R23-1) applies.
- **R25-5 — Execution: integrator, sequential.** The Claude-side integrator performs the
  repairs in dependency order with fixtures and a repair log per finding; no worker
  fan-out for this phase. Regeneration runs still take the master-prompt pre-flight
  (scope, cost estimate, go-ahead) before wide compute.

**R25-4 addendum (author, same day, after the LP dev preview):** the realized channel
directions read correctly; **raise the meander amplitude range** — the preview's
sinuosity 1.08–1.18 is too gentle. Amplitude/wavelength remain implementation values
judged at the R25-2 diff-plate review.

Repair order (dependency-driven, accepted with R25-1): output-exclusivity guards +
manifest hashes (S7-06) → stable seeds (S7-04) → native/polar geometry (S7-03, S7-07) →
protection/treatment persistence + ET-61 drainage as data (S7-05) → LP lake/channel graph
with R25-4 meanders (S7-02) → full-basin rift + skirt/roughness debt (R25-3) → erosion
engine integration + adversarial fixtures (S7-01) → benchmark → pilot.
