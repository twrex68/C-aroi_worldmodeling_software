# Author rulings — 2026-09-22 (R49)

Recorded by the integrator (S9). Authority: the author's instruction to
review the Codex S9 audit, incorporate what is obviously correct, ask where
unsure, and write a synthesizing handoff.

## R49-1 — Codex S9 audit REVIEWED and VERIFIED AT SOURCE

`ChatGPT/CEAROI_S9_L3_L9_READINESS_AUDIT_2026-09-22.md` (15 findings, 11 P1).
Per the standing lesson, every concrete claim checked was reproduced before
adoption. **All eight reproduced**, several to the digit (F01 max drag ratio
55.25 exactly; F03 far-field 4,250.000629 m).

## R49-2 — INCORPORATED (obviously correct, applied today)

- **F01/F02/F08** → `c1_l4_ocean_repointed_v2.py`: island drag moved to the
  **wet ring** with the v20 tangential contour stress; Minith face contract
  **loaded and reported** (loading is not applying - stated); output writes
  **psi and psi_full** with a schema. Still held unrun (R47).
- **F04** → `c1_bathymetry_gates_v2.py`: hardcoded `pass: True` replaced by
  **pass / deferred / not_applicable / pending**. Result: 5 measured pass,
  3 deferred, 1 N/A, 1 pending. "Nine gates green" was an overstatement.
- **F15** → manifest pointer rows corrected to the SELECTED generations
  (LP v15 / ET v14-v2 / nine v14, R40-approved), each annotated with why the
  old row was wrong.
- **F08 correction to my own prior-work survey:** h0 and g-prime do NOT
  travel as values - `thermo_constants` derives them. Methods travel,
  numbers do not.

## R49-3 — QUEUED (correct, needs production work)

Tier 1: bed v6 (F03 far-field repair + the R47-4 trench move together);
island-rule fixture suite; passage contracts as solver inputs; input schema
with stale-input rejection. Tier 2: **strip the old-map calibration from the
legacy chain (F07)** - `ebm_v20` fits to 0.31506 / 14.20 C and `l6_precip`
rescales precipitation to 980.6 every run, so re-pointing without removing
them would reproduce old canon and look like a result; 2-D seasonal winds;
physics mask adapter (31.52% vs 28.9%); native polar adapter. Tier 3: L8
runoff (the legacy Budyko-Fu rises in the dry limit), L9, downscaler/globe,
derivations 28+.

## R49-4 — ASKED, not decided (Q1-Q5 in the handoff)

Constants authority (620 Ed / 24 deg vs canon 616.5 / 21); the ridge test
method limit (no f/H steering); whether the R47-4 trench placement stands
now that the integrator's rationale is weakened; calendar convention; and
delivery scope. **None adopted silently** - in particular the 620/24
clarification recorded in the audit is NOT treated as canon until confirmed
here.

## R49-5 — HANDOFF

`CEAROI_S9_HANDOFF_SYNTHESIS_2026-09-22.md` supersedes
`CEAROI_S9_HANDOFF_2026-09-21.md` for forward work.
