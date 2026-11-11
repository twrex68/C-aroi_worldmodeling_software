# LP-E024 eight-area qualification round, 10 November 2026

## Author instruction

Verbatim, 10 November 2026:

> Author decision, 10 Nov 2026: "go" on the LP-E024 per-source qualification and exclusion-mask round (replaces the 9 Nov "Not yet"). Codex runs it.
>
> Scope: the eight areas in hand: nebraska_loess, kansas_west, georgia_plain, iowa_till, nz_southland_downs, and the preserved anchors uruguay_lomadas, campina_cordoba, campina_guadalete. Poland (WCS zero artifact, confirmed in fec0c6033) and Japan (31 missing GSI cells) stay out. NSW, IGN France and England stay out as recorded gaps.
>
> Steps: per-source DSM/DTM qualification, imagery screening and the no-copy variety check; exclusion-cut masks following the 31 Oct eligibility and 5 Nov mask precedent; then the confirm plates to the author (R117 conventions; 8 layouts remain). No composition, sampling or fit before the plates are confirmed.
>
> Report back: admitted area per source and per provider, against the 7,774 km2 unit-1 basin under single use. Flag provider concentration (4 of 5 large grids are USGS 3DEP). Acquire more only if this shows a measured shortfall in area, count or variety; no further provider rounds before that.
>
> Also fix production_readiness.py:86 and the TESTING.md boundaries from 6-12 to the 7-15 law (audit TA-020). Push and open a PR for fec0c6033 first.
>
> Audit context: ChatGPT/terrain_progress_audit_20261110/REPORT.md

## Intake

Commit `fec0c603381f70fe87187bf745a288df06f39145` was already pushed and merged through PR #17, merge `a930d22a743243dff88f7fc043d7ac530ed6dae9`; all four push/PR Windows/Linux jobs passed. The proposed compressed-Poland continuation stopped at branch creation and metadata reading. No new owned execution or payload acquisition occurred before the author's redirection.

This instruction releases preparation and review of the eight source masks. It does not approve the resulting masks, admit every square kilometre of a downloaded grid, or release later terrain stages. Raw heights, accepted source identities and previous exclusions remain preserved. Any area figures before confirm-plate approval are proposed qualified capacity, with final admitted capacity stated separately.

The current implementation uses the retained 25 m grids, original source receipts and the established registered-imagery and exclusion-mask paths. A measured shortfall, if any, must distinguish source count, eligible area and variety. Provider concentration is reported; no numerical provider-share cap is invented.
