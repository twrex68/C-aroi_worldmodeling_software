# What is in `profiles/`

This folder holds two different kinds of file:

- a small number of **world and policy configurations**;
- several thousand **pilot contracts and run records** produced during the Carrand, Saral and LP pilots.

[INDEX.json](INDEX.json) classifies every file by its recursive, POSIX relative path. `tests/test_profiles_index.py` fails if any file is left unclassified, including nested files. Only the root `INDEX.json` and `INDEX.md` are excluded.

The index is classification only. No file has been moved, and no approval status changes. Tools and hash-pinned records reference the existing paths, so existing files stay where they are.

| Category | Files (pattern) | Use |
|---|---|---|
| World profile | `example_world_v1.json`, `cearoi_v1.json` | World definitions. `python -m world_model check-world <file>` validates the profile contract. |
| World/host policy | `cearoi_policy_v1`, `cearoi_registration_reference_v1`, `cearoi_legacy_resolutions_v1`, `bounded_host_policy_v1`, `numerical_recovery_policy_v1` | Policies, reference registration and recorded resolutions. |
| Source-use policy | `reference_use_*_v*.json` | Source-specific permitted uses, datum/accuracy limitations, terrain-role rules and author authority consumed by the reference qualifier. |
| Production manifest | `lp_production_manifest_v6.json` | Current eight-area inventory with use-specific comparison qualification, validated in CI. Earlier versions remain historical evidence. None is terrain acceptance. |
| Pilot system contract | `carrand_system_contract_v1…v144`, `lp_verified_native_source_contract_v1` | Versioned pilot configuration (author decisions, lakes, connectors, sources), written and read by pilot tools. |
| Pilot run record | All other `carrand_*`, `saral_*`, `lp_stamp_bed_completion_*`, `lp_lone225_carve_review_*`, `kal_ushar_historical_payload_audit_*` | Historical bounded-run contracts, preservation records and verifications. Keep these immutable. |

Conventions for **new** files (7 November 2026):

- Put new world definitions at `profiles/worlds/<world_id>/world_v<version>.json` and policies at `profiles/worlds/<world_id>/policy_v<version>.json`.
- Write new run records under `evidence/<run>/`, not here.
- When a new family is added here, add a rule to `INDEX.json` in the same commit.
