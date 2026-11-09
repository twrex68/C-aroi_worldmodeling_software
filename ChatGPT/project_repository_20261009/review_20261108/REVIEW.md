# Repository audit, 8 November 2026

Two reproducible P2 validation defects remain in the production-readiness manifest. Repair them before relying on its subclass/source coverage results for production integration. The current manifest stays blocked, and this review found no evidence that these defects authorized or altered terrain.

Reviewed canonical GitHub `main` at `7c79f50af001cb920b87a29d498bf234cb16bcdc`, confirmed with `git ls-remote`. Local HEAD matches. Applied the requested code-development-best-practices skill and its testing guidance. Tracked files were clean before review and remain unchanged.

## Findings

### 1. [P2] Verify bank asset identities against the checked inventory

Location: `ChatGPT/world_model/production_readiness.py`, lines 107-125, particularly 115-120.

`audit_manifest` checks code, gate evidence, district binding evidence and, when requested, `local_assets`. It never traverses `reference_banks[].examples[].assets` or checks those records against `local_assets`. The compiler currently emits each example asset in both places, so the two copies can diverge without detection.

Reproduction: change only the first bank example's first asset to `nonexistent-bank-source.npz` with a zero SHA-256, leaving the separate local inventory unchanged. Run `audit_manifest(..., verify_local_assets=True)`. It returns `manifest_valid: true`, `local_assets_verified: true` and 96 checked identities despite that bank asset not existing. This is a structural identity-checking gap, independent of scientific interpretation of the source.

Impact: an edited or regenerated source-bank mapping can point to missing, changed or unverified data while the local-verification report remains green. Source qualification cannot safely consume that mapping on the strength of this result.

Recommended repair: establish one canonical asset identity mapping, require every bank asset reference to match it, and validate every referenced path and digest even when bulk data reads are disabled. In local verification mode, hash the referenced files. Add regressions for mismatched hashes, missing paths and unsafe bank paths, alongside a valid matching reference. Keep the portable CI option that does not require large GIS files.

### 2. [P2] Enforce district membership in each referenced bank

Location: `ChatGPT/world_model/production_readiness.py`, lines 70-74.

The validator separately checks that a bank's district IDs exist and that a district's bank IDs exist. It never verifies that the district belongs to the referenced bank's declared `district_ids`.

Reproduction: in an in-memory copy, assign `rolling_dendritic_plains` to mountain district `LP-E001` (class `D01`), mark the district `verified`, and supply an existing hash-bound qualification record as binding evidence. The bank still declares only `LP-E024`. `audit_manifest` accepts the document and removes `LP-E001` from `unverified_districts`. The probe is not a claim that the qualification record scientifically supports that mountain; it demonstrates that an explicit structural contradiction is missed even with readable, correctly hashed evidence.

Impact: a mistaken bank assignment can reduce the reported unverified coverage and eventually contribute to an unsupported readiness claim. The current manifest's ten open gates continue to block readiness.

Recommended repair: verify each district-to-bank relationship against the bank's declared scope. Treat a scope extension as an explicit, separately evidenced manifest change. Add wrong-district and valid-district regressions without inferring scientific subclass suitability from names.

## Verification

- Full existing suite: 204 tests passed, zero failures, errors or skips. Runner elapsed time: 21.024 seconds. Report: `test-results/audit-20261108-01.json`.
- Existing manifest: default audit passed with 69 identities; local-asset verification passed with 96 identities. The local asset inventory totals 239,377,216 bytes. Both return `production_ready: false` and `production_authorized: false`.
- Both independent mutation probes reproduced in 0.583 seconds. See [script](reproduce_manifest_findings.py) and [results](manifest_probe_results.json). Only in-memory document copies were changed.
- Exact-commit [push CI](https://github.com/twrex68/C-aroi_worldmodeling_software/actions/runs/42514160158) passed on Windows and Linux. The [PR CI run](https://github.com/twrex68/C-aroi_worldmodeling_software/actions/runs/42511685827) also completed successfully. Saved push job metadata: [github_ci_jobs.json](github_ci_jobs.json).
- `git diff --check` passed. No production source, manifest, approved arrays or controls were changed.

Reproduce from the repository root in PowerShell with the approved interpreter:

```powershell
$env:PYTHONPATH = Join-Path $PWD 'ChatGPT'
$env:PYTHONDONTWRITEBYTECODE = '1'
& 'C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe' -B ChatGPT/project_repository_20261009/review_20261108/reproduce_manifest_findings.py
```

The probe asserts the current incorrect acceptance behavior so it can preserve the finding. After a repair it should fail and be replaced by normal refusal regressions in the existing test module. It is audit evidence, not an added production harness.

## Scope and handoff

This was a bounded review of the active production manifest/compiler, testing contract and CI, plus sampled recovery, completion, supervisor, runner-binding, numerical fitting and water-accounting code and tests. The recent phase-zero commits primarily preserve historical evidence; this is not an exhaustive review of every historical script, source snapshot or published asset. Existing earlier review findings were read, and their corresponding regression tests are included in the passing suite.

Scientific source quality, imagery, licensing, full subclass coverage, actual shared-terrain fitting, full 25 m production runs, GIS acceptance and host power-loss recovery were not qualified here. The 105 currently unverified district bindings and ten open scientific gates are explicit existing integration work, not newly discovered defects. Green CI does not resolve them.

Next action: repair these two checks in the existing validator, add the focused regressions to `test_production_readiness.py`, run the complete required suite, and follow the staged commit/push CI workflow. No terrain launch or changed resource scope is needed for those software repairs. This audit made no commit, push, merge, or external review/comment.

Wall-clock spent: not instrumented for the full review; local verification elapsed times are recorded above.
Compute and disk consumed: bounded tests and read-only hashes only; no terrain computation. Exact process-tree CPU and peak temporary disk were not measured; retained review artifact sizes are in `RESOURCE_RECORD.json`.
Files added: four review files plus `RESOURCE_RECORD.json` and one test report; temporary fixture/cache activity is not claimed as a complete file-event inventory.
Product value: identified and reproduced two coverage-reporting defects before production integration can rely on those reports.
