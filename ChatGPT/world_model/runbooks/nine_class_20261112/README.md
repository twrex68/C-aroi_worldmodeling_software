# Codex runbooks: eleven banks for the nine missing LP classes

Prepared 12 November 2026. The author's latest instruction is **"prepare runbooks for codex"**, followed by the supplied **"full instruction set"**. This package prepares the work. It does not start runners, acquire screening data, create rosters or render plates.

Start with [00_FULL_INSTRUCTIONS.md](00_FULL_INSTRUCTIONS.md). It contains the complete operating instructions, including the author decisions, the PR #58 failure, holds, source rules, resource controls and publication requirements. [ADOPTION_REVIEW.md](ADOPTION_REVIEW.md) explains corrections to the preserved supplied prompt. The [policy draft](PRODUCTION_POLICY_DRAFT.json) records production decisions without changing the executable manifest or producer pins.

## Ready-to-paste integrating-session task

> Read `ChatGPT/world_model/runbooks/nine_class_20261112/00_FULL_INSTRUCTIONS.md` and this README. Execute the prepared nine-class roster Stages 1 to 3 when the author resumes this task. Use Codex runner roles and the file ownership below. First validate the current ledger, this package's preparation checkpoint and the eleven scoped roster-layout permits; do not treat old replacement renders as free or seek repeat approval of the already requested eleven deliverables. Prepare and review signature cards, then longlists and bounded screening, then one roster and one review plate for each of the eleven banks. Deliver one batch for author approval and stop before fine acquisition. No terrain attempt, no additional layout and no production guard change. Keep source screening separate from source qualification and preserve the held full LP plate.

## Dispatch order and ownership

All paths below are relative to `ChatGPT/world_model/`. `RUN_ID` must be a fresh identifier selected by the integrator, not a reused completed folder. It is written into each brief before dispatch.

| Role | Runbook | Writable paths | Release dependency |
|---|---|---|---|
| Integrator | This index, full instructions and [05_INTEGRATION.md](05_INTEGRATION.md) | Shared ledger, root pointers, `evidence/RUN_ID/CONTROL.json`, final package and Git | Author continuation; current resource preflight |
| Signature runner | [01_SIGNATURES.md](01_SIGNATURES.md) | `evidence/RUN_ID/signatures/BANK_ID/` only | Integrator gives exact bank IDs and source identities |
| Catalogue runner | [02_LONGLISTS.md](02_LONGLISTS.md) | `evidence/RUN_ID/catalogue/BANK_ID/` only | Integrator accepts that bank's signature card |
| Screening runner | [03_SCREENING.md](03_SCREENING.md) | `evidence/RUN_ID/screening/BANK_ID/`, its owned work and receipt paths | Catalogue and payload manifest reviewed; one serial token |
| Plate runner | [04_PLATES.md](04_PLATES.md) | `evidence/RUN_ID/plates/BANK_ID/`, its owned work and receipts | Complete source screen, integrator-issued one-layout permit |
| Independent checker | Acceptance checks in [05_INTEGRATION.md](05_INTEGRATION.md) | `evidence/RUN_ID/verification/` only | Saved package exists; read producer outputs without modifying them |

The [bank task cards](BANK_TASKS.md) specify all eleven assignments. At most three research runners may work concurrently on disjoint banks. No runner edits shared code, another bank's folder, source files, profiles, ledgers, the branch or the index. Only one owned compute or payload-fetch job runs at a time; four CPUs is an aggregate ceiling, not four per runner. The integrator may assign several banks sequentially to one runner. A runner does not spawn further agents.

## Proposed bounded execution allocation

This is a reservation to check at continuation, not a new allowance. Read exact remaining balances from the ledger. The current preparation and advisory reconciliation also consume resources.

| Stage | Maximum owned seconds | Output reservation |
|---|---:|---:|
| Preflight, retained metadata and reusable-worker checks | 60 | 20 MB |
| Eleven bank screens, serial, no automatic retries | 220 | 300 MB screening payload shared across all banks |
| Eleven final plates, at most 10 seconds each | 110 | 110 MB total, 10 MB per image |
| Independent readback and package checks | 60 | 20 MB |
| Required full local suite | 300 | 50 MB |
| Closure and diagnosed non-terrain failures | 150 | Within the same 500 MB total |
| **Total** | **900** | **500,000,000 bytes** |

Reserve **300,000,000 response-body bytes maximum for all screening downloads**, including partial/failed transfers, metadata and retries that use the download worker. This is an exact interpretation of the approved "few hundred MB". State it again before the first fetch. Deduplicate by identity and actual footprint before transfer. Retained sources are preferred. Browser research is not a substitute for an accounted bulk-download job. No fine source payloads, installers or whole global layers.

This package authorizes no terrain attempts. It plans exactly **eleven new roster layouts**, one per bank, as requested in the source handoff. The preparation checkpoint separates that prospective scope from the historical D3 render overrun. Before execution the integrator records an explicit scoped permit register and current baseline; historical excess remains reported, not retroactively approved. No internal contact sheet, replacement or unrelated review layout is covered.

Jobs use at most 4 GiB for screening/tests and 2 GiB for rendering unless an existing measured worker requires a smaller cap. Remain within four aggregate CPUs, one numerical thread and 64 GiB free on C:. D5's 60% production allocation does not apply to roster work. No F: write or data move is needed for this task. Before each launch, require actual remaining time and bytes to cover that job's full cap and later mandatory checks. Stop with completed evidence if it cannot fit; do not truncate the research, lower quality, hide failures or acquire more allowance implicitly.

## Completion contract

Each bank delivers `SIGNATURE.md`, `LONG_LIST.json` with 15-20 candidates or an evidenced shortage, `SCREENING.json`, `ROSTER.md`, one `REVIEW.png` and its `RENDER.json`. The integrated package includes eleven banks, eleven image hashes, provider/continent/region counts, cross-bank reuse, missing evidence, exact footprints, access risks and a single author response table. Longlists may exceed 15; proposed selected rosters normally contain 7-15. T6 is conditional and does not turn candidates into qualified examples.

The author receives one question per bank: **Approve / Approve with edits / Hold**, in that order. All eleven are presented together. No Stage 4 acquisition, mask admission, calibrated envelope, carver generation, fill proof, 43-district binding plate or marine render is included in this execution package.
