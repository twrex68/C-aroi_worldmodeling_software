# Evidence index — scope and organization audit, 7 November 2026

## Identities

| Item | Value |
|---|---|
| Local root | `C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding` |
| Branch / HEAD | `codex/carrand-input-inventory-20261010` / `1417a4112e9fb34ba1f524584f19a0af49bab5ee` |
| Live remote (20:01 UTC) | `refs/heads/main` = `refs/heads/codex/carrand-input-inventory-20261010` = `1417a411…`; symref HEAD → main |
| README blob at HEAD | `77be15c8d752725c207c6196bb8a26d1c77f2d1f`; working README clean against HEAD |
| Manifest checked | `ChatGPT/world_model/profiles/lp_production_manifest_v1.json`: 69 code entries all tracked and hash-equal; 27 local assets all present and local-only |
| Render sample | `comparison.png` sha256 `5ce5470b…b4eb`; `profile_guidance.npz` sha256 `1763ce56…95d8` (both equal recorded values) |
| Python | 3.13.9 (existing project interpreter; no install) |

## Commands run (all read-only for the project)

| # | Command / tool | Elapsed | Output |
|---|---|---|---|
| 1 | `git rev-parse`, `branch`, `worktree list`, `status --porcelain`, `diff --stat`, `diff --cached` | <5 s | §3 of the plan |
| 2 | `git ls-remote origin`, `--symref origin HEAD` | <5 s | Live remote refs |
| 3 | GitHub REST (unauthenticated) | <5 s | 404: private repository; `gh` absent; **CI/PR not verified live** |
| 4 | `scan_v1.py` (scratchpad): walk the root, SHA-256 every source/config/doc file ≤50 MB, Git state, version families, duplicate hashes, absolute-path scan | 157 s | `inventory/scan_summary.json`, `source_config_doc_files.csv`, `version_families.csv`, `duplicate_source_groups_top400.json`, `absolute_path_embedding.csv` |
| 5 | Manifest identity check (hash/tracked status of `code` and `local_assets`) | <5 s | Plan F01 / §3 |
| 6 | `evidence_refs.py`: scan 26,191 evidence/PROVENANCE JSON files for named scripts, resolve them against Git | ~60 s | `inventory/evidence_script_references.json` |
| 7 | `git archive HEAD` → scratch; in the export: `production_readiness`, `run_contract_tests_v4.py`, `check-world` | 94 s export; 0.3 s; 23.8 s; <2 s | 181/181 passed; manifest valid, not ready; profile valid. Report in scratchpad `ct_report_clean.json` |
| 8 | `git count-objects -vH`, `git lfs fsck --pointers`, `git lfs push --dry-run origin main`, `du` | ~2 min | LFS OK; nothing pending; 48 garbage tmp objects |
| 9 | `linkcheck.py`: Markdown links in 13 navigation docs at HEAD | <5 s | `inventory/link_check_head.json` |
| 10 | `git ls-tree -r -l HEAD` size by area | <10 s | Plan F11 |
| 11 | Plate re-derivation from the npz (numpy) | <2 s | Plan §6 |
| 12 | `build_inventory.py` | <1 s | `MODEL_INVENTORY.json` |

The scratch scripts are in the session scratchpad (`C:\Users\Zakalwe\AppData\Local\Temp\claude\c990c001cdfef542\e924b1a1-ddb8-4747-b990-ca3b034bc5fd\scratchpad\`). They import no model code and write only to this folder or the scratchpad. The existing `inventory_project.py` was **inspected but not run**, because it overwrites `catalog/` in place.

## Read and inspection coverage

| Area | Depth |
|---|---|
| README, LP integration plan, TESTING, CODE_MAP, MODELS, DATA, ENVIRONMENT, VERSION_CONTROL, charter (purpose/components/acceptance) | Read in full |
| `LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md` (934 KB) | Headings plus the final 7 Nov entries (lines 3235–3273) |
| AGENTS.md, ChatGPT/AGENTS.md | Read (provided in context) |
| Operating Law, physical master prompt, decision queue, state manifest, RUN_CONTROL, INTERFACES, GEOMETRY | **Not read in full.** Referenced through README/plan/AGENTS; link-checked only |
| Runner `c1_s12_medium_chain_v59.py` | Hold, stage command construction, fine-review branch (lines 60–82, 400–1000 by grep, 1300–1600, 1742–1784) |
| `.gitignore`, `.gitattributes`, hooks, CI workflow, `run_contract_tests_v4.py`, `inventory_project.py` | Read |
| `world_model` package | Module list, tests run; source not line-reviewed |
| Producer families (uplift, LEM, seam, glacial, plains, interiors, integrity) | Selection and binding from the runner; internals **not** reviewed |
| L4–L8 families | Family/version enumeration plus the loader freeze pointer; internals not reviewed |
| GIS pilot | File list plus manifest binding; README not re-read |
| Historical trees (`modeling/`, `Claude outputs/`, archives, code stores) | File-level enumeration and hash grouping only |
| Pictures library | Top-level listing and size (4.9 GB); content not scanned; producer references grepped |

## Catalogue age

The existing catalogue was scanned on 2026-10-09T21:52Z. 5,277 of 10,061 current source files are absent from it, and 2 catalogued files have since changed bytes.

## Access gaps and unperformed checks

- Authenticated GitHub API (CI runs, PRs, branch protection) was not used, and no token was read. The CI result comes from `LP_PRODUCTION_INTEGRATION_VALIDATION_2026-11-07.md` / repair plan, run 42407092586.
- LFS server-side object presence was inferred from `push --dry-run`. No object was downloaded.
- No fresh venv or dependency install was performed.
- The `.githooks`-guarded commit path was not exercised (no commit was made).
- Only one render was rechecked. Map plates, GIS renders and ArcGIS outputs were not.
- Duplicates are grouped by SHA-256 only. No deletion is proposed from them.
- The concurrent Codex worktree was not entered. Recheck `git status` before acting on §3: uncommitted state may change.

## Existing evidence relied on (linked, not copied)

- `ChatGPT/world_model/LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md`
- `ChatGPT/world_model/profiles/lp_production_manifest_v1.json`
- `ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md` (7 Nov entries)
- `ChatGPT/world_model/GLOBE_FINISHED_PRODUCT_CHARTER_2026-10-29.md`
- `ChatGPT/project_repository_20261009/catalog/*` (9 Oct)
- `ChatGPT/world_model/evidence/LP_R04_20261025/connected_soft_profile_*_20261107_r2/`
