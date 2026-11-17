# Foundation interfaces and migration rules

These interfaces version metadata and completion, not governing physical equations. They make missing inputs and invalid reuse explicit before numerical stages are migrated. Validation failures raise `ContractError` at construction/read boundaries; completion validation returns structured refusal reasons.

The [current registration/numerical guide](<REGISTRATION_AND_NUMERICS.md>) additionally specifies `NativeRegistrationChain`, `FittedSouthPolarGrid`, budgeted primitive payload slices and the small `DischargeVolume` worker. Its complete numerical recovery proof applies to that operator only; inherited terrain/climate consumers remain unmigrated.

## Module responsibilities

| Module | Public responsibility | Limits |
|---|---|---|
| `contracts.py` | `WorldSpec`, `PlanetSpec`, `GridSpec`, `FieldSpec`, `ArrayHeader`; exact keys, types and dimensions | No coordinate transforms or physical parameter-range calibration. `FieldSpec` currently covers scalar 2-D fields. |
| `fields.py` | `PhaseAxis`, `AxisSpec`, `TemporalSpec`, `CellIndexSpec`, `TensorFieldSpec` | Explicit duration/axis/index/validity declarations; bounded small index-value checks; no full payload reader or receiver/vector implementation. |
| `geometry.py` | `AffineRegistration`, `GeographicGrid`, `SphericalAEQD`, `great_circle_m` | Scalar spherical/affine support; no ellipsoid/datum conversion, legacy-chain migration or rotated degree-cell area integrator. |
| `safe_io.py` | `load_json`, `relative_asset_path`, `resolve_asset`, `file_identity`, `array_headers`, `write_new_json` | Trusted local metadata inspection. It is not an arbitrary upload sandbox, a model-array loader or a multi-file checkpoint manager. |
| `catalog.py` | `Catalog.from_dict`, `selected_asset`, `verify_catalog` | Explicit reference selection and hash/header checks; no source execution or approval inference. |
| `legacy_identity.py` | `resolve_code_identity` | Exact, explicit preserved/working-code identities plus one named erratum; no hash waiver or automatic fallback. |
| `completion.py` | `StageContract.from_dict`, `validate_completion`, `publish_completion` | Checks declared closure and artifacts; caller must discover complete dependencies and implement independently meaningful scientific gates. |
| `__main__.py` | World/catalogue/completion CLI | Read-only validation, except exclusive creation of a requested evidence report. |
| `tools/build_cearoi_baseline_v2.py` | Cëaroi F80/F81/R71 legacy adapter | World-specific selection is intentional here. Version 1 is the preserved first check, not an active alternative. |
| `provenance.py` | Content-addressed source/small-config snapshots and readback | Exact byte preservation, not scientific adoption; numerical generations still use R73. |
| `tools/run_contract_tests_v3.py` | Bounded fixtures, pre-run source/config snapshots, raw observations and saved evidence | Small disposable synthetic inputs; v1/v2 are historical. Does not certify a model or host hardware. |
| `checkpoint.py` | `publish_bytes`, `CheckpointStore.commit/recover` | Immutable, bounded, contiguous commit chain; caller validates numerical state; process recovery only, no reboot proof. |
| `windows_job.py` | `WindowsJob`, `ExclusiveRunLock`, `assert_previous_job_stopped` | Windows kernel-owned tree; hard private-commit/process/affinity limits; trusted code, no file/network sandbox. |
| `supervisor.py` | `JobLimits`, `verify_dependencies`, `directory_usage`, `run_stage` | Explicit file bindings and attempts; time/disk are polled; complete dependency discovery remains caller responsibility. |
| `tools/build_legacy_bindings_v1.py` | Explicit Cëaroi immediate/implicit read bindings and authorized cold relocations | No latest-version selection or model execution; full recursive closure and phase/vector schemas remain pending. |
| `tools/run_legacy_binding_audit_v1.py` | Bounded supervisor integration for the read-only binding audit | Byte/header and profile gates only; no scientific or author acceptance. |
| `network_first.py` | `construct`: one drainable fluvial component built network first (trunks, least-cost forest, area-scaled channels, slope-weighted hillsides); `interior_minima` | Opt-in arguments with bit-exact defaults. Scalar targets only, no Earth patches, no projector, no calibrated erosion. One landform (rolling dendritic plains). Fixed collar; no tile crossings or district dispatch. Not terrain acceptance. |
| `district_carver.py` (methods `network_first`, `network_first_form`) | Adapter from a hashed profile to the producer: named plains forms only, 18 retained fields, checkpoint and resume; schema `district-carver-real-unit-v3` under explicit one-attempt authority | Runs only the forms listed in `REAL_NETWORK_FORMS` on the one approved inland scope. Every earlier method and schema is unchanged. |

## World profile v1

Required keys are `schema`, `_meta`, `world_id`, `display_name`, `planet`, `vertical_datum`, `sea_level_m` and `parameter_authority`. The schema is `world-profile-v1`. Unknown keys require an intentional schema extension rather than silent acceptance. All seven physical/datum fields have exactly one nonempty citation.

| Planet parameter | Unit and validation |
|---|---|
| `radius_m` | Metres; finite positive |
| `gravity_m_s2` | Metres per second squared; finite positive |
| `surface_pressure_pa` | Pascals; finite positive |
| `sidereal_day_s` | Seconds; finite positive |
| `year_s` | Seconds; finite positive; time basis belongs in the authority citation |

`sea_level_m` is a finite datum-origin value and may differ between worlds. Bed elevation, water surface and conditioning surface will be separate fields; a datum string alone does not perform a datum conversion. Cëaroi's 11.751 m/s² is the explicitly rounded R53 value. Its year is 620 Earth days, not 620 local days. Orbit, insolation and calibration parameters remain pinned in the R71 scenario until their typed consumers are migrated.

Positive/finite metadata validation does not establish support for arbitrary planetary physics. Each numerical operator must declare and test its supported geometry and parameter range. It must refuse unsupported capabilities without substituting Earth or Cëaroi defaults.

## Grid and field contracts

`GridSpec` requires a world ID, grid ID, `(rows, columns)` tuple, coordinate-adapter ID, registration-asset ID and an explicit `center` or `corner` convention. No map shape or Earth metric is built into the class. The registration adapter must prove centers, bounds, vector orientation and metrics; the metadata class cannot do that proof.

`FieldSpec` requires a field/grid identity, physical quantity, units, datum when applicable, mask-asset identity and primitive numeric dtype. `validate_header` refuses wrong grid ID, shape or dtype; it never reshapes, casts or resamples implicitly. The separate seasonal/indexed extension and implemented scalar coordinate subset are documented with equations, limits and tests in the [field/geometry guide](<GEOMETRY_AND_FIELDS.md>). Vector/hierarchical fields still need subsequent schemas.

`ArrayHeader` records immutable member identity, shape, primitive dtype, storage order and calculated payload bytes. Numeric fields refuse Python objects. The local archive inspector also permits fixed-width string arrays used as legacy metadata; it reads their headers only. Structured/object/complex and other unsupported dtypes are refused. NPY versions 1.0/2.0/3.0 are recognized, with a 64 KiB header limit and at most eight dimensions. NPZ inspection allows at most 512 unique flat NPY members, checks declared lengths and aggregate decompressed payload against the caller's explicit cap, and never extracts files.

The inspector does not read every numerical value or establish finite values, sensible masks or physical behavior. Original content hashes establish identity; later stage-specific validation must establish meaning. ZIP directory parsing still uses the standard library, so uploaded archives require further pre-allocation/upload-boundary protection before this utility can be exposed to arbitrary external files.

Numeric schemas share one definition: floats of 2/4/8 bytes, signed/unsigned integers of 1/2/4/8 bytes, and one-byte booleans. Unsupported types such as float-one-byte, four-byte booleans, complex and object arrays are consistently refused by field contracts, header contracts and the reader.

## Catalogue v1

Required keys are `schema`, `_meta`, `catalog_id`, `world_id`, `world_profile_asset_id`, `assets`, `bundles` and `limitations`; schema `baseline-catalog-v1`. Asset IDs are unique. Each asset supplies root-relative path, role, status, hash, bytes, citations and inspected array headers where applicable. Bundle identities are unique, and every selected/dependency asset must exist in the catalogue.

`selected_asset(bundle, field, require_adopted=True)` accepts only an adopted-reference bundle. Candidate, installed and experimental bundles remain explicit. `verify_catalog` checks every reference and the profile/world identity, retaining all encountered failures. Its `production_ready` stays false: numerical/visual acceptance is a different operation. All selected legacy byte identities and E003's resolution are recorded without editing their historical metadata.

Asset paths use forward slashes relative to a caller-supplied root. Absolute paths, traversal, Windows drive/device/stream names and invalid characters are refused. Resolved symlink/junction targets must remain inside that root. The current boundary assumes trusted immutable local assets; it does not defeat a malicious concurrent filesystem replacement. Future upload adoption needs an isolated import area and verified immutable copies before use.

## Stage contract and completion v1

A `stage-contract-v1` document includes schema/meta; world, release, generation and stage identities; dependency material; expected outputs; expected array headers; and required gate identities. Its canonical bytes are immutable and SHA-256 signed for reuse checks. No cryptographic author signature or approval is implied by that digest.

Dependency material has exactly eight groups:

- `inputs`, `code`, `configuration`, `geometry`, `controls`: mappings from logical IDs to SHA-256 hashes. Inputs/code/configuration are nonempty. A stage without geometry or controls records an explicit empty mapping for those groups.
- `parameters`: finite JSON configuration, not a formatted command string.
- `seeds`: integer seeds, with the seed algorithm/schema recorded among configuration/code dependencies.
- `environment`: explicit runtime/version strings. A frozen environment inventory and relevant numerical runtime are the producer's responsibility.

The caller must build these groups from the full declared import/input closure and reverify immutable inputs before reuse. A hand-picked incomplete dependency list cannot be made complete by hashing it. The supervisor now hashes explicit bindings before launch and after successful execution; complete closure discovery and production runtime preflight remain P0/P1 work.

The contract requires 1–512 unique output paths and 1–128 unique gates. Every array output has an expected header schema. Output paths are checked before computation; publication remains inside the supplied artifact root. A `stage-completion-v1` record contains those same stage identities, the expected signature, explicit status, a complete artifact hash/size list and exactly the required gates. Each gate has an actual boolean `passed` and a declared evidence artifact. Strings such as `PASS`/`FAIL`, numbers, nulls, missing outputs/gates and contradictory statuses are refused.

| Completion verdict | Meaning |
|---|---|
| `record_valid=false` | Malformed/stale/incomplete/corrupt; refuse reuse and advancement |
| `record_valid=true`, `computation_reusable=true`, `may_advance=false` | Preserved `COMPUTED_FAILED_QA`; reuse its computation for diagnosis, block dependents |
| `record_valid=true`, `may_advance=true` | `COMPUTED` artifacts satisfy the declared schemas and recorded gates; applicable author acceptance remains separate |

File hashes and expected headers are checked against actual artifacts. JSON evidence must parse under the strict JSON reader. The generic helper does not interpret every model's scientific report or prove that a boolean truthfully measures the final terrain. Registered stage validators must provide independent raw measurements and reject a false-success report; that integration remains required before production.

Publication first validates, writes/fsyncs private temporary metadata, then creates an exclusive hard link as the final marker and reads it back. It refuses existing markers and unsupported filesystems. Temporary metadata is the utility's own cheap fixture/record; model arrays and recovery inputs are never removed. A crash may leave temporary metadata or uncommitted filesystem state: restart must revalidate records and outputs. No reboot or forced-power-off certification is claimed.

## Migration and documentation requirements

The [run-control guide](<RUN_CONTROL.md>) specifies journal schemas, module calls, resource scope, attempt semantics and evidence. `supervisor-dependencies-v1` saves the contract plus root-relative file identities; immutable `stage-attempt-start-v1` records actual argv/limits and unique job ownership; `stage-supervision-v1` records outcomes and accounting. Checkpoint blobs are bounded raw bytes; `checkpoint-commit-v1` records sequence, signature, previous commit, blob identity and caller state. The `cearoi-legacy-bindings-v1` report labels verified immediate reads while explicitly refusing a full-closure claim.

Retain historical numerical producers. Introduce compatibility adapters that accept world/catalogue/stage contracts, extract one responsibility at a time, and compare promised null paths and intended repairs against independent fixtures. Numerical code must not import the Cëaroi catalogue builder, infer an input from the newest filename, or obtain a planetary value from an embedded constant. Keep existing R73 numerical-generation provenance and source closure until its equivalent is independently verified.

For every migrated operator, document its public inputs/outputs, equations and units, assumptions, parameter authority, limits, allowed changes, failure modes, resource budget and replay evidence. A second world must run import → extraction → preview → test approval → topographic build → terrain/water reader without Cëaroi assets or engine edits. The present metadata fixture is preparation for that stage 3 proof, not its completion.

## Network-first district construction (added 16 November 2026)

Order of construction, which every later district carver should keep: (1) fixed cells and authored points with their levels; (2) a trunk from each authored point to lower fixed support; (3) a least-cost drainage forest over all editable cells, with noise as routing cost only; (4) drainage area and a channel threshold solved from the hillside length the targets imply; (5) channel floors from an area-scaled gradient, following the coarse surface where the form says so; (6) hillsides from a slope-weighted climb with a measured upland ratio; (7) limits, float32 strict descent and a final raw check that no interior cell is without a lower neighbour.

Layering: `network_first.construct` owns the construction; the producer `l3_plains_stage_v151` owns registered noise, control distance, metric geometry and the table of named forms; `district_carver.execute` owns profiles, authority, custody and the retained fields. A new form is one table entry made by a patcher that appends to the previous producer. A new landform is a new module, not a setting.

Known structural limits, each an open item in the [16 November handoff](../../CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-16.md): one district class per frame, a fixed 1 km collar in place of trunk-rooted overlapping tiles, no crossings between tiles, and no Earth-seed input.
