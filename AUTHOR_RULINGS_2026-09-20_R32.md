# Author rulings — 2026-09-20 (R32)

Recorded by the integrator (S8). Authority: the author's session instruction of
2026-09-20 — *"read CEAROI_S8_HANDOFF_2026-09-20.md as well as the latest audit
(ChatGPT/CEAROI_DISTRICT_TRANSITION_READINESS_AUDIT_2026-09-20.md), then set up a
plan to incorporate them and proceed with the next steps."* Where a numbered item
below is integrator implementation detail rather than the author's words, it is
marked **(impl)**.

## R32-1 — District-transition readiness audit ADOPTED

`ChatGPT/CEAROI_DISTRICT_TRANSITION_READINESS_AUDIT_2026-09-20.md` (Codex,
2026-09-20; evidence in
`ChatGPT/physical_model/outputs/district_transition_audit_20260920_01/`, immutable)
is adopted, per the same practice as R25 (S7 audit). **Integrator verification
before adoption (impl, per S8-handoff lesson 6):** all eight findings reproduced
at source level against the live scripts —

- DT-01 null contract fields: `l3_districts_v2.py:407-409` (physical_parameters /
  structure / boundary_contract / validation all `None`).
- DT-02 sub-4-block instance skip: `l3_districts_v2.py:365-366, 374-375`
  (`MIN_BLOCKS` guard leaves classified blocks with instance 0); `land > 0.35`
  at line 136; floor-division crop in `block_reduce` (lines 79-81).
- DT-03 diagonal metric: `cearoi_erosion_v3.py:408` (`dg_r = hypot(dy_r, dx_r)`)
  and lines 188-193 (both diagonal families share one per-row length; row-array
  API cannot express a skew/rotated grid's true local metric).
- DT-04 diffusion after deposition with no end-of-step bed-connectivity gate:
  `cearoi_erosion_v3.py:455-459`.
- DT-05 scalar-only `k_eff`: `cearoi_erosion_v3.py:228, 436`.
- DT-06 unconstrained k-means splits: `l3_districts_v2.py:84-95, 368-371`.
- DT-07 latitude misuse: center-column affine at line 134, flat −75° Polnaria at
  line 130, bbox-middle-row cold test at line 417.
- DT-08 unconditional Kethara arc note: lines 385-387; `notes_grid` (line 161)
  never consumed.
- DT-09 existence-conditional correction inputs, no hashes: lines 257, 290,
  304-305.

The audit's evidence bundle self-verified (115 checks, its `verification_v1/`).

## R32-2 — Amended S8 step order

The audit's recommended disposition is adopted as the S8 execution order,
amending the S8 handoff §4 order (which started at OP-STRUCT):

1. Mapping repairs DT-02/06/07/08/09 → **districts v7**, a new generation
   preserving all authored placements, with correction diff plates published for
   author review.
2. Kernel/consumer repairs DT-03/04/05 → new engine generation, with the audit's
   counterexamples added as fixtures and actual JIT results on this host.
3. Boundary worklist (552 pairs) resolved into shared pair-owned structural /
   drainage / protection contracts; frozen inputs, hashes, no-default loader
   refusal, exception policy — all **before OP-CARVE**.
4. OP-STRUCT + OP-NOISE and drainage-graph/port intermediates (handoff §4 items
   1-2), then the six frozen A/B/C cases **with representative joins in their
   crops**. The continent-wide detail rollout is HELD until the six cases pass.
5. Marine proofs P1-P3 under the annex; then LP re-pilot → sheets, as in the
   handoff.

This is a step-order amendment only; it does not revoke R28/R29/R30/R31 or any
standing terrain ruling.

## R32-3 — Exceptional geography stays exceptional

The author's direction (quoted in the audit) is standing: transitions are
natural; grand or extreme departures outside already-identified features require
individual author review and are exceptional. **(impl)** Implemented as the
audit's *exception ledger + rejection gate*: an exceptional candidate needs a
named feature ID, localized geometry/hash, concrete justification, affected
waterways/passes, baseline comparison, 1:1 hillshade + cross-section, and an
explicit author decision tied to that version. A district class label never
grants blanket authority for dramatic features across its footprint. Existing
specific authorities keep their scope (LP Riftlands anomaly local per R16-2; KG
D07 does not inherit it; Titha's volcano authorizes no other cones; LP fjordland
does not open the Carrand lakes to the sea; R23 cliffs and R15 illiriac rules
unchanged).

## R32-4 — Districts v6 standing

Districts v6 remains the current author-reviewed CANDIDATE mapping (R31-5:
silence = approval) **for classes and placements**, and is now recorded as **not
yet safe as direct terrain-generation masks** (audit headline). The v7 repair
generation changes only what the defect fixes require; every class change
appears on the diff plates. Known expected diffs to surface for the author:
KG-E031 loses the erroneous cold-latitude glacial default (its blocks are
42.7-44.1°S — an ancient/high-altitude glacial reading remains available on
request), and cold-selector corrections around LP-E036 and the |lat|>55°
boundary blocks. D04 trellis confirmations still arrive with the OP-STRUCT
plates (R31/handoff §5).
