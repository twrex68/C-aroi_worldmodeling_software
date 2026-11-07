# Implementation handoff — organization work packages

**Status updated 7 November:** the author approved fixing PR #1's four reporting/test issues, correcting this guidance, staged commits and merge after CI. Preserve prior approved stabilization work. Remaining B/C proposals are not authorized merely by this correction. **No terrain producer bytes change, no asset moves, terrain/climate/GIS runs or installs.** Reuse the current PR branch, review diffs and pass CI before merge. Preserve concurrent edits and existing terrain approvals. No new author decision is needed for these four fixes; production rollout and unresolved scientific/resource decisions remain separate.

Roles: **record owner** = author/Codex integrator for root governing files. **Maintainer** = whoever holds the repository task. **LP owner** = whoever holds the LP integration plan.

## Phase A — no-move stabilization

### A1. Publish governing records (record owner) — F03
- **Files:** `AUTHOR_DECISION_QUEUE.md`, `CEAROI_CURRENT_STATE_MANIFEST.md`, `range rough side descriptions.ods`, plus any other modified governing file the owner confirms.
- **Steps:**
  1. Review `git diff` for each file.
  2. Commit as one "governing records" commit.
  3. Confirm the LFS pointer with `git lfs ls-files`.
  4. Push.
- **Acceptance:** an empty diff against `origin/main` for these paths, and an empty `git lfs push --dry-run origin main`.
- **Rollback:** a revert commit.
- **Stop if:** the diff contains content the owner does not recognize. Diagnose it first.

### A2. Make the navigation layer work on GitHub (maintainer) — F04
- **Files:** CODE_MAP, MODELS, DATA and ENVIRONMENT in `ChatGPT/project_repository_20261009/`, and README, INTERFACES, GEOMETRY_AND_FIELDS and RUN_CONTROL in `ChatGPT/world_model/`.
- **Steps:**
  1. Rewrite the 92 absolute links as relative links. The audit's `inventory/link_check_head.json` lists them by file.
  2. Add a dated banner to MODELS and CODE_MAP: "State as of 9 Oct 2026; for the current chain see the LP integration plan and manifest".
  3. Do not rewrite their historical content.
- **Acceptance:** the link checker reports 0 absolute and 0 missing links across the 13 docs at the new commit, and README links still resolve.
- **Cost:** under 1 hour. Basis: mechanical edits plus one checker run.
- **Rollback:** a revert commit.

### A3. Refresh the source catalogue safely (maintainer) — F04
- **Change:** add `--out DIR` to `inventory_project.py`, keeping the default behaviour unchanged. Write `catalog_20261107/` and leave `catalog/` intact.
- **Acceptance:** the new summary counts are within the audit's scan (about 10,061 source files). The old catalogue's bytes are unchanged.
- **Cost:** about 3 minutes of runtime.

### A4. Index `profiles/` (maintainer) — F06
- **Change:** add `profiles/INDEX.json` (machine) and `INDEX.md` (human). Classify every file family as `world_configuration`, `production_manifest` or `generated_run_record`. Record the convention for new files: `profiles/worlds/<world>/` and `evidence/<run>/`.
- **Acceptance:** every recursive relative file path in `profiles/` is classified, excluding only the root index files. Nested unknown files must fail coverage. New definitions use `worlds/<world>/world_v<version>.json`, policies use `policy_v<version>.json`; existing paths remain unchanged.

### A5. Mark superseded clauses (record owner) — F05, F12
- Annotate `AGENTS.md:12,15` (the 250 m clauses) as superseded on 1 Nov.
- Decide whether to publish or archive the two local-only branches.
- Document which interpreter uses `ChatGPT/.python-packages`.

## Phase B — interfaces and records (coordinate with the LP owner)

### B1. Runner binding extractor — F01 (**first executable task after approval**)
- **New file:** `ChatGPT/world_model/tools/runner_bindings_v1.py`.
- **What it does (corrected):** repair `world_model/runner_bindings.py` and its CLI in place. Parse with `ast`, never import/execute the runner. Report fixed and conditional literal selections, including branch reassignments. Compare explicitly mapped stages and full producer paths bound to the command directory. Preserve conditions and holds; mark unsupported/dynamic forms unresolved. Other command lists are observations, not proven launches.
- **Output:** `runner-bindings-v2` JSON. `candidate_observed` is true for an exact static match, false for no match among resolved observations, or null for unresolved comparison. None of these values proves execution or integration. The unsafe `runner_can_execute_candidate` field is removed; CLI/tests migrate together. Tracked-run version, contract file, reachability and import safety are explicitly unresolved metadata, not delivered capabilities.
- **Test:** `tests/test_runner_bindings.py`. On the v59 fixture, the expected table is:
  - Stage C: v34 or v26
  - Stage D: v63, v62, v61, v45 or v44
  - seam v7, glacial v10, plains v11, integrity v6, interiors v11, spike v1, sea-cliff v1, routing QA v4
  - fine-review plains: v95, v94, v93, v78, v75 or v58

  A mutated copy of the runner must change the extracted result.
- **Acceptance:** CI green on Windows and Linux, and a reviewed diff.
- **Cost:** about 2–4 hours. Basis: an AST walk over one 1,784-line file plus fixtures.
- **Rollback:** delete the tool and its test.

### B2. Production manifest v2 — F01, F07
- **Change:** `lp_production_manifest_v2.json`, which is v1 plus:
  - `stages[*].runner_binding`, produced by B1;
  - `environment_lock`;
  - `acceptance` references;
  - `supported_worlds`.
- **Validator (proposal, not delivered):** an integration claim needs exact stage/path/flag binding plus verified owner/wrapper and contract identity, qualified execution evidence and existing acceptance references. A static match is necessary evidence for supported forms, never sufficient proof; unresolved selections/holds must not silently pass. Coordinate this change with the existing LP integration plan and owner.
- **CI:** switches to v2 only after v2 validates. v1 stays byte-identical.
- **Owner:** the LP owner, in the integration branch, so the two plans do not fork.
- **Rollback:** point CI back to v1.

### B3. Complete the hash stores and classify scratch code — F02
- **Steps:**
  1. For each untracked file in `registry/code_store` and `evidence/source_store`, assert that the filename equals the content SHA-256. Commit the files that pass and report any that fail.
  2. Classify the 537 untracked `_scratch` scripts:
     - **replay-relevant**: named in `inventory/evidence_script_references.json`, a ruling or the repair plan;
     - **reusable**;
     - **probe**.
  3. Commit the first two classes, with an index CSV. Wait for the author on the probes (decision 2).
- **Acceptance:** re-running the evidence reference scan shows zero first-party `untracked_only` scripts in the replay-relevant class.
- **Risk:** scratch scripts may contain absolute paths. Commit them as evidence, not as reusable code.

### B4. Environment lock and import smoke — F07
- **Steps:**
  1. Derive a producer-chain lock from the latest tracked-run `PROVENANCE.json` environment blocks.
  2. Reuse the existing provenance/dependency inventory to inspect selected producer dependencies and top-level effects. B1 does not establish import safety, and a `__main__` guard is insufficient. Qualify a small inspected allowlist in an isolated bounded process before adding import smoke checks to CI; do not import the entire historical producer collection.
- **Acceptance:** the step passes on both operating systems.
- **Separately (needs install approval):** a fresh-venv clone rehearsal.

### B5. Relocation ledger and root resolver — F08
- **Steps:**
  1. Reuse the existing `cearoi_cold_move_ledger_v2` and the approved-root/exact-member-hash adapter in `tools/build_legacy_bindings_v1.py`; inspect its dependencies before extending it. Do not create a second relocation authority by default.
  2. Qualify an opt-in production-reader adapter against the existing ledger. Current `--verify-local-assets` checks paths and hashes; it does not locate assets by hash. Preserve this strict behavior until relocation is explicitly bound and verified.
  3. Extend the pre-commit guard to reject new absolute `C:\Users\…` paths in new or modified `.py` files under `ChatGPT/world_model/`.
- **Test:** use synthetic files and an approved-root ledger fixture: verify exact relocation and hashes, reject unrecorded paths, missing hashes, mismatched bytes and destinations outside the bound root. Do not search arbitrary files for a matching hash.
- **Rule:** no existing manifest is rewritten.

### B6. Release-layer contracts — F09
- **Change:** `ChatGPT/world_model/release/` with three contracts:
  - a persistent feature-ID schema (stable across refinement, with parent links);
  - a 16-phase time axis (620 Earth days, 38.75-day phases);
  - a layer manifest (units, datum, CRS WKT, NoData, lineage).
- **Tests:** round-trip a fixture through `crs_adapter_v2`.
- **Scope:** documentation and tests only. No globe build.

## Phase C — consolidation (only after LP chain qualification)

**Prerequisites:** B1, B2 and B5 are merged, and LP representative units have passed under the integration plan.

Before any move or extraction, run the compatibility battery:

- imports and CLI entry points;
- dynamic loading by filename in the runner (B1 table);
- exact saved outputs on fixtures (bit-exact default path);
- path-sensitive hashes in PROVENANCE resolved through the ledger;
- checkpoint resumption across the change;
- registry resolution;
- docs links;
- GIS/globe consumers.

Packages:

- **C1.** Classify using explicit owner/state and provenance dependencies. Unbound is not synonymous with historical: plains v126, seam v15 and glacial v12 remain active candidates pending integration. Preserve candidate, selected, withdrawn and evidence-dependency distinctions; retire only with supporting evidence. No deletion or move.
- **C2.** Extract one world-agnostic producer (drainage integrity or routing QA) into `world_model` behind a profile interface. Keep the old script unchanged, prove bit-exact equivalence on Cëaroi fixtures, and run it on the example-world fixture as the first meaningful second-world test.
- **C3.** Physical moves are only for a demonstrated need, each with a ledger entry and the full battery.

**Stop conditions:** any hash, output or resume difference not intended by the change.

## Not in scope

Keep the critical path on actual LP readiness: reconcile the existing runner, owner and contracts; qualify retained-25 m shaping/fitting, complete receiving banks, drainage, fidelity/no-copy, recovery and export on the approved representative extent. This organization correction neither launches that cycle nor changes its allowance. Earth-gap reconstruction and temporary-course perfection remain stopped. Accepted detail, carving, physical outlet and authored hydrology stay protected.

Numerical retuning, new terrain or climate runs, deletion of duplicates, history rewriting, repository splitting, and new frameworks or databases.
