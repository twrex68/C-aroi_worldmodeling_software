# Development preservation and cleanup, 8 November 2026

This closes local-only development evidence needed by the LP production plan's binding and evidence phase. It adopts no producer, changes no terrain, and grants no production authority.

## Preserved records

The adjacent JSON inventory records SHA-256, byte size and newline counts before staging. The selected files are added at their original paths without rewriting their contents:

- The complete 1 November terrain audit, including its probes, measured results, source annex, chronology and original workspace inventory. The current disposition of its findings is in `ChatGPT/world_model/LP_TERRAIN_AUDIT_RESPONSE_2026-11-08.md`.
- The 8 November manifest review and its reproduction/results. Its mutation probes describe the pre-repair behavior, not assertions that should pass against repaired code.
- The historical `close_production_qualification_20261103.ps1`, explicitly named by the canonical repair record. Its opening unconditional refusal remains intact. It must not be executed or used to replace current accounting.

These are historical evidence, not newly maintained production entry points. Original absolute paths, wording and mixed line endings remain unchanged to preserve identity. Do not run the historical audit scripts in place: some write their reports beside themselves and would overwrite the preserved evidence. Current regression coverage belongs to the maintained suite in `ChatGPT/world_model/tests/`.

## Cleanup boundary

Only byte-identical synchronization backups with usable tracked replacements, and inactive Python bytecode caches with retained source files, qualify for removal. The cleanup record records exact paths and reclaimed bytes. Differing backups, unique scratch scripts, failed records, checkpoint inputs, GIS payloads and accepted terrain remain local and unchanged. Git object stores are excluded.

The 82 other local scratch scripts are listed as unresolved historical classification, not deleted or silently adopted. Lack of a filename mention in the canonical repair record does not establish that a script has no dependencies. Existing source stores and the earlier evidence-script preservation commits remain the primary replay archive.

## Verification and handoff

Required delivery checks are byte-for-byte comparison of staged blobs against this inventory, JSON parsing and Python syntax inspection without executing historical scripts, the repository content guard, manifest validation, the full current contract suite, and exact-commit Windows/Linux CI. Results and resource measurements are recorded in `DEVELOPMENT_CLEANUP_2026-11-08.json` and the local delivery record.

Production decisions remain open: v63/v64 carve-candidate reconciliation, actual district bank bindings, and approval of the proposed production qualification allowance. This maintenance work does not resolve them. The next production task is the integration plan's coverage/binding pass, with missing or contradictory evidence reported as blocked.

### Local delivery results

The preservation commit is `ff7d0875f`: 22 existing files, 2,683,520 bytes, unchanged. Twelve JSON records parse and three Python files pass syntax inspection without execution. The staged content guard passes. The full suite passes all 208 tests in 21.077 seconds (22.423 seconds including runner overhead). The manifest is valid and correctly remains not production ready or authorized.

Cleanup removed six exact duplicate backups and 304 reproducible bytecode files, reclaiming 18,897,084 payload bytes. The two differing backups and cache files without a matching source remain. Free disk after cleanup was 600,463,691,776 bytes, above the unchanged 64 GiB floor. System-wide free-space change is not treated as bytes reclaimed because unrelated activity can change it.

One guard invocation failed before any tests ran because its required mode was omitted. Exact error: `check_repository.py: error: one of the arguments --preflight --staged --controls --catalog is required`. The corrected `--staged` invocation passed; no repository defect or failed terrain attempt was involved. No producer, array, manifest identity, COMPLETE record or approval was edited. The CRLF-aware whitespace check passed; historical CRLF was not normalized. New maintenance prose and metadata contain no machine-specific absolute paths or prohibited punctuation.

Resource accounting covers measured new maintenance files at close. It does not charge existing files a second time merely because they entered Git, subtract reclaimed bytes from historical creation totals, or reset the 50 GB audit baseline. Previously recorded Git/worktree accounting uncertainty remains explicit. The new checkout and Git object overhead must be reconciled before a large production allocation.

Wall-clock spent: this maintenance session; an exact end-to-end timer was not recorded.
Compute and disk consumed: 22.423 seconds for the full local suite; no terrain execution; measured maintenance payload and 18,897,084 reclaimed bytes in the cleanup record.
Files added: 22 historical files added to Git, plus preservation/cleanup records; existing source and terrain bytes unchanged.
Product value: the original LP defect evidence is now reproducible from repository records, with safe cache cleanup and explicit remaining production gates.
