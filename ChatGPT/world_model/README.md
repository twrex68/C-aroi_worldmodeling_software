# Maintained world-model foundation

The first implementation milestone supplies reusable world/grid/field contracts, a verified Cëaroi baseline catalogue and a strict completion helper. These are executable foundation components. Terrain generation, extraction, seasonal models and the production runner have not yet been migrated.

Read the [implementation handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF.md>) for current status and the [interface guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/INTERFACES.md>) for schemas, assumptions and migration requirements. The agreed procedure remains the [model update plan](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/REVIEW_AND_PLAN.md>).

## What works now

- `WorldSpec`, `PlanetSpec`, `GridSpec`, `FieldSpec` and `ArrayHeader` validate typed metadata without project-specific imports or filesystem access. Cëaroi and a synthetic second world use different parameters and datum origins.
- `Catalog` selects assets through explicit bundle/field identities, preserving candidate, adopted and installed states. It refuses unadopted inputs in an adopted-reference selection and never chooses the largest version suffix.
- `safe_io` bounds JSON/header reads, streams file hashes, refuses object/structured arrays and rejects paths outside a supplied asset root. Array payloads are not loaded into memory.
- `StageContract` and `validate_completion` bind completion to the exact declared dependency material, expected artifacts, array schemas and typed gates. A valid failed-QA result remains reusable computation while dependent advancement is blocked.
- `publish_completion` validates, flushes and exclusively publishes a new marker, then reads it back. Existing records cannot be replaced. This publication path was tested on this Windows filesystem; whole-machine reboot/power-loss recovery is still unverified.

The current test suite has **35 passing test methods**, with additional parameterized refusal cases inside those methods. The saved [test evidence](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/contract_tests_v7.json>) records cases, runtime and exact source/configuration snapshots. Its 0.237-second test time is a fixture measurement, not a model-run forecast.

## Baselines and authority

The [selected catalogue](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/baselines/cearoi_p0_v2.json>) records **103 references**. Its logical catalogue ID is `cearoi-p0-baseline-v1`, the first successfully issued catalogue; the filename reflects the second adapter pass. The three bundles are:

| Bundle | Meaning |
|---|---|
| `terrain-f80-f81` | Twelve terrain surfaces: the eleven F80 sheets and F81 Farhold. These remain candidates for comparison; they are not a newly accepted terrain release. |
| `climate-r71-v16` | Adopted R71 fields and their original freeze/scenario/code references. Its older geography must not be silently combined with rebuilt terrain. |
| `terrain-installed-repairs` | Installed terrain producers and the working climate loader, retained as migration references. Installation does not prove integrated results. |

The catalogue builder checked **52 original hashes**, including every selected terrain surface, against preserved provenance/freeze records. It streamed approximately **3.03 GB** in 2.27 seconds and inspected array headers within an explicit 1 GiB decompressed limit per archive. The separate catalogue reader verified all 103 references against that saved catalogue. These checks establish byte identity and metadata structure, not terrain drainage or numerical/visual acceptance. See [build evidence](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/baseline_build_v2.json>) and [reader evidence](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/baseline_verification_v2.json>).

The first adapter pass stopped at the known E003 loader mismatch. Freeze v16 records the loader before its default pointer moved from v15 to v16. The preserved code-store source exactly matches the frozen hash; the working source matches E003's separate hash. The resolution profile records both identities and the erratum. No original freeze, producer, generation or registry entry was changed. Archived source is evidence; do not execute it in the code-store directory, where historical relative-path assumptions would differ.

The [Cëaroi profile](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/cearoi_v1.json>) uses the effective author values with explicit SI units and citations. The [policy record](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/cearoi_policy_v1.json>) separates standing rulings from pending decisions. These profiles do not change the inputs of an inherited kernel until its consumer is migrated and tested.

## Run and reproduce

Use the verified interpreter described in the [environment guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/ENVIRONMENT.md>). The commands use `python` as shorthand for that executable. This package uses only the Python standard library and was tested with the existing Python 3.13 installation; no package installation is needed.

From the repository root, save a fresh test record:

```powershell
python ChatGPT/world_model/tools/run_contract_tests_v2.py --report ChatGPT/world_model/evidence/contract_tests_next.json
```

For module commands, use the `ChatGPT` directory as the package parent. The asset root is still supplied explicitly, so no numerical module infers the project location:

```powershell
Set-Location ChatGPT
python -m world_model check-world world_model/profiles/cearoi_v1.json
python -m world_model check-world world_model/profiles/example_world_v1.json
python -m world_model verify-catalog world_model/baselines/cearoi_p0_v2.json --asset-root .. --max-payload-bytes 1073741824 --report world_model/evidence/baseline_verification_next.json
```

Choose fresh evidence filenames for each run. Existing evidence is refused, never overwritten. To reconstruct the Cëaroi catalogue, use the active `tools/build_cearoi_baseline_v2.py` adapter with explicit `--asset-root`, `--catalog-out`, `--report-out`, `--max-payload-bytes` and `--legacy-resolutions` arguments. The resolution file is `profiles/cearoi_legacy_resolutions_v1.json`. Version 1 is retained solely to reproduce the first stopped check.

The active test runner is v2. It snapshots all 17 packet source files and four small profiles before testing, then refuses a passing claim if their bytes change during the run. Early reports' 28 distinct source versions were recovered against their exact hashes and retained in `evidence/source_store/`; [recovery evidence](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/source_recovery_v1.json>) records their basis. Those snapshots are source evidence, not importable modules in their hash-named locations. Replay by reconstructing the listed original paths in a fresh test directory, with the matching profile snapshots; never overwrite the active package to replay a failed historical check.

The separate `ChatGPT/model_update_review_20261009/tools/verify_foundation_v1.py --report <fresh-report-path>` command, run from the repository root, checks saved evidence, snapshots, current tested source and documentation links. It writes a fresh delivery record and preserves its own verification source. This does not rerun array payload checks or replace the test/reader commands above.

`check-completion` accepts a record, `--contract`, `--artifact-root` and `--max-payload-bytes`. Exit zero means the record and its outputs satisfy that contract's gates. It does not grant author acceptance. A valid `COMPUTED_FAILED_QA` result exits nonzero for advancement; its structured result still reports reusable computation.

## Reuse for another world

Keep reusable modules in this package and world-specific values/assets in versioned profiles/catalogues. The Cëaroi adapter is deliberately confined to `tools/`; another world does not import it. Logical IDs are independent of display names, paths are root-relative, and grid sizes come from supplied metadata. The [example profile](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/example_world_v1.json>) demonstrates metadata reuse only. It does not yet demonstrate map extraction or terrain building; that complete second-world test remains the stage 3 exit requirement.

Keep imported data, numerical arrays and authored controls in their existing managed locations. This package contains code, configuration and small evidence records, not a second copy of large datasets. Later operators will sit behind these interfaces and existing entry points through tested adapters.
