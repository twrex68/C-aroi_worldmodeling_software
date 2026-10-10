# Implementation handoff — foundation milestone 1

Historical milestone. Continue with the [current run-control handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_RUN_CONTROL.md>); the checks and next-work list below describe the earlier delivery.

Recorded 9 October 2026, local time; evidence records use their actual UTC timestamps. Branch: `foundation/world-contracts-2026-10-09`, continuing the author's agreed model-update procedure and portable-code requirement. Read this alongside the S13 handoff and later effective rulings. It is implementation status, not a replacement canon or production release pointer.

## Delivered and checked

1. Portable typed world/grid/field/array contracts, explicit Cëaroi and synthetic-world profiles, and a separately cited policy record.
2. A Cëaroi catalogue with 103 references in separate F80/F81 candidate-terrain, R71 adopted-climate and installed-code bundles. Twelve terrain surface hashes match their original R73 provenance; 52 original comparisons pass in total. The active catalogue is `baselines/cearoi_p0_v2.json`.
3. Explicit E003 resolution: preserve both the original frozen loader and current pointer version, check each exact hash, and pin the erratum. No frozen/live legacy file was changed.
4. A strict completion replacement with declared signatures, outputs, schemas, evidence and typed gates. It preserves failed-QA computation, blocks dependents, refuses stale/corrupt/partial records and exclusively publishes new markers with readback.
5. Thirty-five test methods pass in `evidence/contract_tests_v7.json`; none skipped. The separate catalogue reader verifies all 103 references in `evidence/baseline_verification_v2.json`. Numerical terrain/climate acceptance and whole-machine recovery are not claimed.
6. The active test runner v2 preserves exact source/configuration snapshots before testing and checks for changes during the run. All 28 historical intermediate source versions missing snapshots were recovered against their original hashes; no version remains missing.

## Phase status

| Package | Current status | Required before closing the package |
|---|---|---|
| P0 / stage 1 | Baseline reference selection and initial world/data contracts implemented and byte-verified | Complete portable bindings for legacy masks, native pass-1 hydrology and full input/code closure; coverage/detail decisions retain proposed status until their pilot review. |
| P1 / stage 2 | Strict completion helper implemented and tested; old helper preserved | Wire actual dependency discovery and runner enforcement; Windows process-tree supervision/resource caps, checkpoint journal/readback and real interruption/resume fixtures; author-scheduled reboot proof. |
| P2 / stage 3 | Reusable boundaries prepared; no numerical operator migrated yet | Repair/document terrain-water code, carry controls through the complete chain, prove physical outlets/depths and run the second-world workflow. |
| P3–P8 | Planned | Continue the agreed independent pilots, sequential rollout, marine/GIS, climate/water and atlas/release gates. |

The current inherited medium runner still uses its old producer selection and directory-existence completion rule. Do not describe R01/R02 as fixed in that runner. The replacement helper is ready for controlled integration, and successful fixture publication is not proof of model-job or reboot recovery.

## Recorded checks and corrections

| Evidence | Outcome |
|---|---|
| `baseline_build_v1.json` | Intentionally stopped on the live loader versus frozen hash. Investigation confirmed existing E003 and exact archived source. Failed record retained. |
| `baseline_build_v2.json` | Issued the catalogue with explicit original/working resolution; 103 assets, 52 original comparisons, 3,030,967,278 bytes streamed in 2.27 s. |
| `contract_tests_v1.json` / `v2.json` | Initial 12 and expanded 15 tests passed. |
| `contract_tests_v3.json` | One test-harness failure: its optional argument substituted a valid default when the intended malformed record was null. Validator itself refused null. The harness now uses a distinct sentinel. Failed record retained. |
| `contract_tests_v4.json` | Corrected 29 tests passed. |
| `contract_tests_v5.json` | Additional publication-root and expected-schema guards; all 31 tests passed. |
| `source_recovery_v1.json` | All 28 previously hash-recorded intermediate source versions recovered exactly from Git and recorded edits; no source executed. |
| `contract_tests_v6.json` | Added automatic source/configuration snapshots and preservation fixtures; all 34 tests passed. |
| `contract_tests_v7.json` | Shared dtype validation with unsupported-type fixtures; all 35 tests passed, 17 source and four profile snapshots retained. |
| `baseline_verification_v1.json` / `v2.json` | All 103 saved references reverified by the separate portable CLI; v2 includes the final stricter dtype reader. |
| `foundation_delivery_v1.json` / `v2.json` | Saved evidence, every reported source/configuration snapshot, current tested files and local documentation links checked. This remains a delivery-consistency check. |

One test command initially used a repository-root relative path while its working directory was already `ChatGPT`, so Python refused the nonexistent doubled path before running tests or producing evidence. The invocation was corrected. The README specifies the two working-directory conventions explicitly.

The early check reports captured source hashes without snapshotting each intermediate change between commits. This was a provenance gap in this session. Recovery reconstructed the exact bytes and verified every recorded hash before storing them. The active runner now snapshots before execution, checks for source/config changes afterward and refuses corrupt existing snapshots. The recovery tool is a historical repair record; normal runs use `run_contract_tests_v2.py`.

All evidence is new, small metadata. No model arrays were overwritten, moved or removed; no dependency was installed and no physical model was run. The test suite uses disposable small synthetic fixtures. The initial contracts/failed baseline evidence were committed as `401f228`; subsequent changes retain source/evidence identity through Git and the saved report hashes.

## Next concrete work

Build a bounded Windows supervisor pilot using this completion contract: explicit owned process tree, memory/time/disk limits, capped retries, immutable dependency snapshot and a verified checkpoint journal. Use a tiny multi-chunk worker first; cancel/kill it at controlled points and compare restarted results with an uninterrupted run. Verify that a process exiting zero with red QA cannot advance and that a corrupt checkpoint causes an explicit refusal. Register all attempts and retain failed diagnostics.

Before terrain pilot compute, finish the remaining P0 bindings from the actual legacy provenance and geometry/mask readers. The new catalogue intentionally does not stand in for an entire recursive dataset closure. Before any heavy run, show the exact scope, affected assets, measured resource budget and remaining acceptance choices. A real reboot test requires a concrete prepared pilot and the author's scheduled approval because it interrupts other work on the machine.

Do not repeat closed approvals such as R139. Do not change F80/F81/R71 selection, apply an experimental climate, edit authored controls or adopt a new physical method merely because a metadata check passes. Keep the configured constrained atlas and more physical comparison paths distinct until their pilot evidence is reviewed.
