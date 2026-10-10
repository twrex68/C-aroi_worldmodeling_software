# Maintained world-model foundation

The maintained foundation supplies reusable world/grid/field contracts, explicit native/polar registration, bounded primitive payload access, sparse/receiver validation, a water-volume ledger, a small seasonal discharge integrator, verified Cëaroi reference catalogues, strict completion, an immutable checkpoint journal and a bounded Windows supervisor. Real historical payload audits and a two-profile numerical recovery pilot have run through the supervisor. Terrain generation, extraction, climate solves and the inherited production runner have not yet been migrated.

Read the [current implementation handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_HYDROLOGY_PAYLOAD.md>) for status, the [interface guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/INTERFACES.md>) for metadata schemas, and the [run-control guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/RUN_CONTROL.md>) for execution, recovery, migration bindings and primary sources. The agreed procedure remains the [model update plan](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/REVIEW_AND_PLAN.md>).

## What works now

- `WorldSpec`, `PlanetSpec`, `GridSpec`, `FieldSpec` and `ArrayHeader` validate typed metadata without project-specific imports or filesystem access. Cëaroi and a synthetic second world use different parameters and datum origins.
- `PhaseAxis`, `TensorFieldSpec` and `CellIndexSpec` declare seasonal duration/meaning, axis order and sparse index coupling. `AffineRegistration`, `GeographicGrid` and `SphericalAEQD` implement the coordinate/metric subset in the [field/geometry guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/GEOMETRY_AND_FIELDS.md>). They are independently tested; inherited numerical consumers still need migration.
- `Catalog` selects assets through explicit bundle/field identities, preserving candidate, adopted and installed states. It refuses unadopted inputs in an adopted-reference selection and never chooses the largest version suffix.
- `safe_io` bounds JSON/header reads, streams file hashes, refuses object/structured arrays and rejects paths outside a supplied asset root. Array payloads are not loaded into memory.
- `StageContract` and `validate_completion` bind completion to the exact declared dependency material, expected artifacts, array schemas and typed gates. A valid failed-QA result remains reusable computation while dependent advancement is blocked.
- `publish_completion` validates, flushes and exclusively publishes a new marker, then reads it back. Existing records cannot be replaced. This publication path was tested on this Windows filesystem; whole-machine reboot/power-loss recovery is still unverified.
- `CheckpointStore` verifies immutable signed commit chains and bounded blobs; interrupted writes cannot advertise completion. The caller independently validates numerical state.
- `run_stage` rehashes declared dependencies, supervises an owned Windows process tree, records bounded attempts and publishes strict completion after independent gates. Resource limits have the scope and polling qualifications documented in the run-control guide.

The current [bounded ordinary selection](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/portable_fixtures_v13.json>) passes **108 test methods**, with 50 maintained source files and eight profiles snapshotted. It excludes allocation/process-cap stress tests. The [real historical hydrology audit](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/jobs/hydrology_payload_v2/report.json>) checks all Kal Ushar river indices, seasonal rates and receiver structure, with independent partial-window cycle checks. A later [complete graph pass](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/jobs/receiver_cycles_v1/report.json>) verifies zero cycles across all 44,744,704 cells within the same operating cap. The [numerical recovery pilot](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/jobs/discharge_recovery_v1/report.json>) passes ten serial attempts, with exact resumed numerical output at four publication boundaries. Earlier fixture generations remain historical; they are not current full-suite claims. Fixture and streaming-audit times do not predict model-run performance.

## Baselines and authority

The [selected catalogue](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/baselines/cearoi_p0_v2.json>) records **103 references**. Its logical catalogue ID is `cearoi-p0-baseline-v1`, the first successfully issued catalogue; the filename reflects the second adapter pass. The three bundles are:

| Bundle | Meaning |
|---|---|
| `terrain-f80-f81` | Twelve terrain surfaces: the eleven F80 sheets and F81 Farhold. These remain candidates for comparison; they are not a newly accepted terrain release. |
| `climate-r71-v16` | Adopted R71 fields and their original freeze/scenario/code references. Its older geography must not be silently combined with rebuilt terrain. |
| `terrain-installed-repairs` | Installed terrain producers and the working climate loader, retained as migration references. Installation does not prove integrated results. |

The catalogue builder checked **52 original hashes**, including every selected terrain surface, against preserved provenance/freeze records. It streamed approximately **3.03 GB** in 2.27 seconds and inspected array headers within an explicit 1 GiB decompressed limit per archive. The separate catalogue reader verified all 103 references against that saved catalogue. These checks establish byte identity and metadata structure, not terrain drainage or numerical/visual acceptance. See [build evidence](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/baseline_build_v2.json>) and [reader evidence](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/baseline_verification_v2.json>).

The first adapter pass stopped at the known E003 loader mismatch. Freeze v16 records the loader before its default pointer moved from v15 to v16. The preserved code-store source exactly matches the frozen hash; the working source matches E003's separate hash. The resolution profile records both identities and the erratum. No original freeze, producer, generation or registry entry was changed. Archived source is evidence; do not execute it in the code-store directory, where historical relative-path assumptions would differ.

The [relocation-aware binding audit](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/jobs/legacy_bindings_v2/artifacts/bindings.json>) additionally verifies **184 references** including native masks, named implicit terrain reads and exact adopted pass-1 records on `F:/Cearoi_archive/rf1_cold`. Its 325 original/relocation authority comparisons cover 137 assets. Candidate integrity surfaces consumed experimental pass-2 routing; the audit exposes that dependency without adopting it. Full recursive closure, native consumer/vector migration and legacy coordinate-chain integration remain pending. The audit's first version had a datum-label mismatch; preserve its byte evidence but use the corrected v2 mapping.

The [Cëaroi profile](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/cearoi_v1.json>) uses the effective author values with explicit SI units and citations. The [policy record](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/cearoi_policy_v1.json>) separates standing rulings from pending decisions. These profiles do not change the inputs of an inherited kernel until its consumer is migrated and tested.

## Run and reproduce

Use the verified interpreter described in the [environment guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/ENVIRONMENT.md>). The commands use `python` as shorthand for that executable. This package uses only the Python standard library and was tested with the existing Python 3.13 installation; no package installation is needed.

From the repository root, save a fresh ordinary test record under the current [host operating procedure](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/OPERATING_WITH_INSTABILITY.md>):

```powershell
python ChatGPT/model_update_review_20261009/tools/run_portable_tests_v1.py --policy ChatGPT/world_model/profiles/bounded_host_policy_v1.json --report ChatGPT/world_model/evidence/portable_fixtures_next.json
```

For module commands, use the `ChatGPT` directory as the package parent. The asset root is still supplied explicitly, so no numerical module infers the project location:

```powershell
Set-Location ChatGPT
python -m world_model check-world world_model/profiles/cearoi_v1.json
python -m world_model check-world world_model/profiles/example_world_v1.json
python -m world_model verify-catalog world_model/baselines/cearoi_p0_v2.json --asset-root .. --max-payload-bytes 1073741824 --report world_model/evidence/baseline_verification_next.json
```

Choose fresh evidence filenames for each run. Existing evidence is refused, never overwritten. To reconstruct the Cëaroi catalogue, use the active `tools/build_cearoi_baseline_v2.py` adapter with explicit `--asset-root`, `--catalog-out`, `--report-out`, `--max-payload-bytes` and `--legacy-resolutions` arguments. The resolution file is `profiles/cearoi_legacy_resolutions_v1.json`. Version 1 is retained solely to reproduce the first stopped check.

The earlier full fixture runner is v3; the current ordinary selection uses the bounded launcher above. Early reports' 28 distinct source versions were recovered against their exact hashes and retained in `evidence/source_store/`; [recovery evidence](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/source_recovery_v1.json>) records their basis. Those snapshots are source evidence, not importable modules in their hash-named locations. Replay by reconstructing the listed original paths in a fresh test directory, with matching profile snapshots; never overwrite the active package to replay a failed historical check.

The separate `ChatGPT/model_update_review_20261009/tools/verify_run_control_v1.py` checks saved evidence, historical snapshots, current tested source, corrected audit completion/metadata and documentation links with explicit test/audit/report arguments. See the current handoff for its command. It does not repeat payload hashing or grant physical acceptance. The earlier `verify_foundation_v1.py` is retained for the historical milestone and intentionally does not certify this larger current source set.

`check-completion` accepts a record, `--contract`, `--artifact-root` and `--max-payload-bytes`. Exit zero means the record and its outputs satisfy that contract's gates. It does not grant author acceptance. A valid `COMPUTED_FAILED_QA` result exits nonzero for advancement; its structured result still reports reusable computation.

## Reuse for another world

Keep reusable modules in this package and world-specific values/assets in versioned profiles/catalogues. The Cëaroi adapter is deliberately confined to `tools/`; another world does not import it. Logical IDs are independent of display names, paths are root-relative, and grid sizes come from supplied metadata. The [example profile](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/example_world_v1.json>) demonstrates metadata reuse only. It does not yet demonstrate map extraction or terrain building; that complete second-world test remains the stage 3 exit requirement.

Keep imported data, numerical arrays and authored controls in their existing managed locations. This package contains code, configuration and small evidence records, not a second copy of large datasets. Later operators will sit behind these interfaces and existing entry points through tested adapters.

The [hydrology schema review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HYDROLOGY_SCHEMA_REVIEW.md>) defines 203 historical array members and exposes empty historical input lists despite real reads. Generic seasonal/indexed contracts validate eleven historical river table headers; the Kal Ushar trace identifies eight immediate reads. The [payload/water guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/PAYLOAD_AND_WATER_VALIDATION.md>) documents completed Kal Ushar mask/index/receiver/cycle checks and the explicitly missing independent storage-budget proof. Recursive model closure and final consumer migration remain open. The author's terrain/worldbuilding reference index is incorporated in the [source application crosswalk](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/SOURCE_INDEX_APPLICATION.md>).

The [host investigation](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HOST_STABILITY.md>) confirms broader application crashes and five blue screens. The author directed continuation around the instability; the [bounded operating procedure](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/OPERATING_WITH_INSTABILITY.md>) supersedes the previous hold. Root cause is not proven. Small discharge-operator recovery is verified; app interruption, reboot and recovery for larger numerical models remain unverified. See [registration/numerical interfaces and sources](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/REGISTRATION_AND_NUMERICS.md>) before extending these components.
