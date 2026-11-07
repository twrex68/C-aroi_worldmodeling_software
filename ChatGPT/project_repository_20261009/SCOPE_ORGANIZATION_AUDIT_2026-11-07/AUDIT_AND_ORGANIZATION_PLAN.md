# Cëaroi World Modeling Software — scope and organization audit

**7 November maintainer correction after PR #1 review:** the author approved correcting the four reporting/test defects and these recommendations, staged commits and merge after CI. This authorizes the focused organization repair, not later terrain execution, new resource limits or every proposed B/C package. The original audit's observations below remain dated evidence. Corrected guidance distinguishes static observations from execution, preserves active unbound candidates, and reuses the existing cold-move ledger. Accepted terrain detail, references, carving, outlet and all visual/scientific gates remain unchanged.

Audit time: 7 November 2026, 20:00–21:00 UTC. Auditor: Claude (Opus 5.5), read-only. Subject: project scope, code/model organization, local-to-GitHub relationship and reproducibility, reviewed against the README review prompt. **This is an audit and plan only.** Nothing was moved, renamed, deleted, staged, committed, pushed, installed or launched. The only writes are inside this folder; scratch checks ran in the session scratchpad.

Supporting files: [MODEL_INVENTORY.json](MODEL_INVENTORY.json) · [FILE_DISPOSITION.csv](FILE_DISPOSITION.csv) · [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) · [IMPLEMENTATION_HANDOFF.md](IMPLEMENTATION_HANDOFF.md) · machine scans in [inventory/](inventory/).

---

## 1. Recommendation

**Do minimal stabilization now, then incremental consolidation after the LP integration milestone. Do not split the repository and do not move code yet.**

Most organizational risk is in the *records*, not the folder layout:

- There is no single executable record of which producer each stage actually runs.
- The navigation guides are a month stale and their links break on GitHub.
- Some code behind recent evidence exists only on this machine.
- `profiles/` mixes configuration with thousands of generated run records.

All four can be fixed without changing a path that provenance, checkpoints or imports depend on. Physical moves of producers should wait until the LP chain is qualified. Moving 900+ versioned scripts now would mean re-proving import, CLI, hash and checkpoint identity during active integration, and it would not make a single result more correct.

A split is not justified. The reusable package (`ChatGPT/world_model/`) and the Cëaroi producers share one runner, one provenance system and one CI. No licensing or access requirement currently separates them. The real boundary to enforce is *configuration and data versus code*, and that works inside one repository.

---

## 2. Scope and status matrix

Status columns are kept separate on purpose: **Impl** = code exists; **Tested** = automated tests exist and pass (CI or recorded); **Sci-valid** = compared against references/physics for this use; **Accepted** = author acceptance on record; **Released** = in a signed-off release. "Partial" means some instances, not the capability as a whole.

| Capability | Toolkit role (reusable) | Cëaroi release obligation (charter 29 Oct + AGENTS 1–7 Nov) | Impl | Tested | Sci-valid | Accepted | Released | Selected producer / config (executable evidence) | Remaining integration |
|---|---|---|---|---|---|---|---|---|---|
| Planetary setup, grids, units, cell areas | Core | Custom sphere R=10,512.07 km, 0–360 lon, polar records | Yes | Yes (CI 181) | Partial (oracles) | n/a | No | `world_model/{contracts,fields,geometry,cell_area}.py`; `profiles/example_world_v1.json` | Second-world *workflow* unproven; only a profile-contract check exists |
| Map registration / authored controls | Core | Authored geography and prescribed drainage are fixed obligations (2 Nov rule) | Yes | Partial | n/a | Partial (S13 compositions, R-series) | No | `world_model/registration.py`, `legacy_registration`; LFS controls `control_*-b1_full.json` | 105 LP district instances still `needs_binding` (manifest) |
| Earth reference banks | Toolkit mechanism, world-configured count | **6–12 qualified, varied references per affected subclass**, fine multi-source GIS, no ETOPO role | Partial | Partial | Partial (one subclass) | Plains bank only (6 sources, rolling dendritic plains) | No | `l3_source_support_v26.py`; manifest `reference_banks` (1 bank) | Mountains, fjords, coasts, plateaus, lake/river margins: no bank |
| Terrain shaping (uplift, LEM, seams, glacial, plains, interiors, spikes, sea-cliff) | Core operators, Cëaroi-tuned | **Actual 25 m land retained** through processing and export | Yes (many versions) | Partial (kernels, F125→F126) | Partial (pilot windows) | Specific pilot details/carving/outlet only | No | Runner v59 executes C v34, D v44–v63 by flag, seam v7, glacial v10, plains v11 (fine review: v58–v95 cascade), interiors v11 | Manifest candidates (seam v15, glacial v12, plains v126, interiors v14, integrity v14) are **not wired**. See F01 |
| Drainage / hydrology | Core | Connected rivers and basins, outlets, lakes on the accepted stitch | Yes | Yes (routing, water-budget contracts) | Partial | Small-catchment repair evidence | No | Runner: `l3_drainage_integrity_v6`; L8 `c1_l8_route_sheet_v16`, `c1_l8_water_balance` | Fine-path lifecycle (diffusion pits), cross-unit interfaces |
| Bathymetry / marine | Core | Final bathymetry and fjord bed on one stitch; likely coarser than land (spacing unselected) | Partial | Partial | No | No | No | `c1_bathymetry_stageb_v7`, `l3_fjord_extension_v1` (historical) | Spacing plan; rebuild on new land |
| Ocean, temperature, winds, precipitation, Köppen (L4–L7) | Core | New-geography L4–L7 with **16-phase** precipitation/winds | Yes (S10) | Partial | Yes for Sept-2026 geography | R71-2 baseline, old geography | No | Loader pinned to `climate_stage_freeze_20260922_v16.json` (`cearoi_climate_loader_v1.py:61`) | Recompute on rebuilt terrain/bathymetry; 16-phase axis output |
| L9 hazards | Core (future-ready) | Cyclone/convection/monsoon likelihood or frequency on 16 phases | Historical only | No | No | No | No | None selected (charter: existing L9 is historical) | Calibration contract (ADQ-56), build |
| GIS export | Core | Lossless GeoTIFF/COG + GeoPackage with persistent IDs, custom-sphere WKT, ArcGIS Pro readback gating | Pilot | Pilot readback (99 rasters) | n/a | No | No | `gis_conversion_pilot_20261002_v1/run_pilot_v3.py`, `crs_adapter_v2.py` | Whole-world export, vector package with persistent IDs, 25 m production qualification |
| Offline interactive globe | Core | Offline browser bundle; query, pins, great-circle distance, routes, profile, 16-phase slider, 3 styles | **No code found** | No | n/a | No | No | Charter and prompts only | Entire build |
| Provenance, checkpoints, supervision, resources | Core | Operating Law, 50 GB retention audit, recovery | Yes | Yes | n/a | n/a | n/a | `cearoi_provenance_v1`, `c1_tracked_run_v4`, `world_model/{checkpoint,supervisor,owned_process_v3,windows_job}` | Same-command production interruption/resume proof |
| Biomes, ecology, resources | **Future toolkit** | **Not in the Cëaroi release** | — | — | — | — | — | — | Deferred |
| Culture, novel, TTRPG | Separate tracks | Outside the physical release | — | — | — | — | — | `novel/`, `ttrpg/`, `wiki-notes/`, sibling prompts | Out of scope |

**Reconciliation notes**

- **25 m and 6–12 references.** The 1 November AGENTS entries supersede the 31 October 250 m statements still present in `AGENTS.md:12,15`. The README Cëaroi addendum (`README.md:183`), the integration plan and the manifest (`land_spacing_m: 25`) agree.
- **Identification tiers.** The charter's 4 km / 1 km identification tiers are acceptance criteria. They do not conflict with retained 25 m data.
- **Polar boundary.** The charter's ±84.375° raster boundary describes the b1 datum, and the charter requires the final release to verify its successor. The project memory records ±84.375° as an export artifact; new grids span ±90° via Polnaria's native field. The release manifest should state which applies. This needs no new decision.

---

## 3. Local versus GitHub

| Fact | Value | How established |
|---|---|---|
| Local root / branch | `Cëaroi Worldbuilding`, `codex/carrand-input-inventory-20261010` | `git rev-parse`, live |
| Local HEAD | `1417a4112e9f…` | live |
| Live remote | `origin` = github.com/twrex68/C-aroi_worldmodeling_software; symref HEAD → `main` = `1417a4112e9f…`; remote also has `codex/carrand-input-inventory-20261010` at the same commit | `git ls-remote --symref`, live, 20:01 UTC |
| Other worktree | `~/.codex/worktrees/phase1-main-integration` on `main` @ `1417a411` | `git worktree list` (not entered) |
| Other local branches | `foundation/world-contracts-2026-10-09` @ `23af00ac`, `review/model-update-plan-2026-10-09` @ `0cc8ea61` (both absent from remote) | live |
| Index | **Nothing staged** | `git diff --cached` |
| Unstaged modified tracked | 13 files, including **`AUTHOR_DECISION_QUEUE.md` (+/−2,281 lines)**, `CEAROI_CURRENT_STATE_MANIFEST.md` (+122), the LFS control `range rough side descriptions.ods`, three sibling master prompts and `RUN_LEDGER.jsonl` | `git diff --stat` |
| Untracked (not ignored) | 24,251 files; 882 are source code (`_scratch` 537, `world_model/evidence/source_store` 292 [hash store, partly tracked], `registry/code_store` 48, Carrand postpass tools 6, others) | scan |
| Ignored in-tree runtimes | `ChatGPT/.python-packages` (301 MB) and the GIS pilot `.venv` (273 MB), correctly ignored | `git check-ignore` |
| Committed tree | 57,474 files, 2.60 GB of blobs (pack 128 MB): `world_model/evidence` 1.68 GB / 42,485 files; `registry` 573 MB; `profiles` 167 MB | `git ls-tree -l` |
| LFS | 46 pointers, `git lfs fsck --pointers` OK, 335 MB local objects; `git lfs push --dry-run origin main` lists nothing pending | live (server-side object presence inferred from pre-push negotiation, not downloaded) |
| CI | Workflow on push/PR/dispatch, Windows + Ubuntu, Python 3.13, `lfs: false`. Recorded run **42407092586**: Windows 181/181, Linux 165 + 16 platform skips | Workflow file read; **run result from local record only** (repo is private, `gh` absent, API returned 404 unauthenticated) |
| PRs | Unverified | No authenticated API access used |

**Classification of drift**

- **Governing records are ahead of GitHub (unresolved, high consequence).** The decision queue, the state manifest and an LFS author control differ locally. Anyone reading GitHub sees older author decisions. Their owner (Codex/author) must commit or record them. The audit must not.
- **Ongoing uncommitted work.** This covers `_scratch` probes and the November evidence folders, and is expected during active cycles.
- **Unpublished reusable or replay-relevant source.** This covers scratch scripts named by saved evidence (`earth_source_inspection_20261031_v16/v27`) and the Carrand large-owner postpass tools (build/prepare/verify). See F02.
- **Intentional external data.** Arrays, checkpoints, GIS banks, Review plates and the Pictures library (4.9 GB) are external. The Pictures library is read by no producer. Only three cataloguing/delivery scripts mention it.
- **Remote-only work.** None. The remote has no branch absent locally.

---

## 4. Current architecture and dependency picture

```
author inputs ─────────► authored controls (LFS JSON, ODS) ───────┐
(Pictures lib, rulings)   districts v9 (local array, hash-bound)   │
                                                                   ▼
fine GIS reference banks ─► l3_source_support_v26 ──► runner c1_s12_medium_chain_v59 (HOLD on general path)
 (local npz, hash-bound)                                  │  executes via c1_tracked_run_v2/v3/v4 + PROVENANCE
                                                          ├─ C  l3_uplift_field_v34 (native) | v26
                                                          ├─ D  l3_mountain_lem_v44|45|61|62|63 (flag cascade)
                                                          ├─ seam v7 → glacial v10 → plains v11 → integrity v6
                                                          │   → interiors v11 → spike v1 → sea-cliff v1 → routing QA v4
                                                          ├─ plates_* / review sites / sea-cliff check
                                                          └─ --fine-review: plains v58|75|78|93|94|95 (cascade)
manifest lp_production_manifest_v1 ── names *candidates* (seam v15, glacial v12, plains v126, interiors v14,
                                       integrity v14) + 69 hash-pinned code files + 27 local assets
                                       └─► world_model.production_readiness (CI gate: identity, not science)
reusable package ChatGPT/world_model ── contracts, geometry, routing, water/lake budgets, checkpoint,
                                        supervisor, provenance; tested in CI (181)
downstream (historical geography): L4–L7 freeze v16 ─► L8 ─► (L9 none) ─► GIS pilot v3 ─► (globe: none)
```

Static and runtime dependencies were traced by reading the runner source (`c1_s12_medium_chain_v59.py:69-80, 475-1000, 1300-1600, 1742-1784`). It launches producers as subprocesses from `cwd=HERE` (scripts dir), and from `PROJECT/ChatGPT` for `world_model.owned_process_v3`. It refuses to run under `CEAROI_PROJECT` overrides for several stages. Both cwd and the project root are therefore part of each stage's identity: `cearoi_provenance_v1.py:44` derives `PROJECT` from `__file__`.

---

## 5. Findings (ranked)

Severity reflects consequence for correctness, reproducibility and completion. Each finding gives evidence, consequence, action and verification. **Fact** marks something verified now; **Hypothesis** marks an inference.

### F01 — High — The production manifest and the runner disagree on what each stage runs, and nothing records the runner's actual binding
- **Evidence (fact).** `lp_production_manifest_v1.json` `stages[*].candidate_path` names seam v15, glacial v12, plains v126, interiors v14 and drainage integrity v14. Runner v59 executes seam v7 (`:1511`), glacial v10 (`:1514`), plains v11 (`:1518`), integrity v6 (`:1531`) and interiors v11 (`:1534`). The driver is chosen by a five-way flag cascade (`:1488-1492`). The fine-review plains producer comes from a six-way cascade, v58…v95 (`:1756`). The manifest's `runner_gap` records only the entry, the hold, v95 and v126. The manifest itself says candidates are not adopted, so it is honest, but no record states "stage X currently executes file Y under flags Z".
- **Consequence.** Readers, CI and future agents cannot tell executed producers from candidates without re-reading 1,784 lines. "Integration" has no testable definition, and the risk of switching blindly to the largest suffix (forbidden by `automatic_latest_version_switch_allowed: false`) stays manual.
- **Action (corrected).** Extend the existing static binding extractor in place. Compare exact stage aliases and repository-relative producer paths; preserve selection conditions and holds. Fixed commands and branch reassignments must not disappear. Unknown syntax or dynamic selections remain unresolved, not evidence of absence. Its v2 report records static observations only; tracked-run version, contract file, reachability and import safety remain explicitly unresolved. Before a future manifest v2 can claim integration, separately bind the actual owner/wrapper, command scope, contract identity and qualified run evidence. A static match alone never clears that gate; v1 stays immutable.
- **Verification.** A unit test on v59 reproduces the table above. A mutated copy of the runner changes the extracted binding.

### F02 — High — Some code behind saved evidence and recent work exists only on this machine
- **Evidence (fact).** 882 untracked source files. Saved evidence JSON names scripts that are **untracked only**: `_scratch/earth_source_inspection_20261031_v16.py` and `_v27.py`, `build_/prepare_/verify_carrand_large_owner_postpass_v1.py`, `prepare_carrand_large_owner_postpass_verified_v1/v2.py`, and `evidence/.../driver_at_failure.py` (scan `inventory/evidence_script_references.json`). `evidence/source_store` has 292 untracked hash-addressed source files next to 1,266 tracked ones, and `registry/code_store` has 48 untracked entries. The repair plan cites further `_scratch` scripts as diagnostic producers.
- **Consequence (corrected).** These files were absent from the inspected Git history, so replay closures referencing them are incomplete in that clone. The audit did not inspect other devices and cannot establish whether off-machine backups exist. **Hypothesis:** the 340 untracked store entries belong to November runs whose provenance names them by hash.
- **Action.** First, verify each untracked store file's name equals its SHA-256. Commit those as immutable provenance; they are small, about 15 MB. Then classify each `_scratch` script as replay-relevant (named by evidence or a ruling), reusable, or disposable probe. Commit the first two classes with an index. Keep probes local until their owner rules. Do not move or rename anything.
- **Verification.** Rerun `inventory/evidence_script_references.json` generation: zero `untracked_only` first-party scripts. A fresh `git archive` resolves every hash-store reference in the November `PROVENANCE.json` files.

### F03 — High — Governing author records on GitHub are older than the local copies
- **Evidence (fact).** `AUTHOR_DECISION_QUEUE.md` (2,281 changed lines), `CEAROI_CURRENT_STATE_MANIFEST.md` (+122) and the LFS-tracked control `range rough side descriptions.ods` are modified and unstaged. The README sends readers to the decision queue as the source of current author decisions (`README.md:194`).
- **Consequence.** GitHub readers and fresh clones act on superseded decisions. The changed ODS is an author control, so its LFS object would also be missing remotely until committed.
- **Action.** The record owner reviews the diffs and commits them in a dedicated "governing records" commit, with the LFS pointer checked. This is not an audit action.
- **Verification.** `git diff --stat HEAD -- AUTHOR_DECISION_QUEUE.md CEAROI_CURRENT_STATE_MANIFEST.md "range rough side descriptions.ods"` is empty after the push. `git lfs push --dry-run` is empty.

### F04 — Medium-High — The navigation layer the README depends on is stale and does not work on GitHub
- **Evidence (fact).** README links resolve in HEAD (61/61). The second-level guides do not:
  - They contain **92 absolute `C:/Users/...` links**: CODE_MAP 12, MODELS 6, DATA 3, ENVIRONMENT 3, world_model README 49, INTERFACES 3, GEOMETRY 5, RUN_CONTROL 11 (`inventory/link_check_head.json`).
  - `MODELS.md` (9 Oct) describes runner v3 with C25/D43/seam7/glacial10 as the pipeline.
  - `CODE_MAP.md` points to the Carrand pilot handoff as the next milestone.
  - The source catalogue is from 9 Oct: **5,277 of 10,061 current source files are not in it**.
- **Consequence.** The README's own "find existing work before adding code" rule cannot be followed from GitHub, and the model guide misstates the active chain.
- **Action (no moves).**
  - Convert the absolute links to relative ones.
  - Put a dated "historical as of 9 Oct; current status →" banner on MODELS/CODE_MAP.
  - Refresh the catalogue through a new `--out` option on `inventory_project.py`. The tool currently overwrites `catalog/` in place (`inventory_project.py:25,162-226`), so keep the default unchanged and write dated snapshots.
- **Verification.** The link checker reports zero absolute and zero missing links. The catalogue summary date is newer than the latest producer commit.

### F05 — Medium — The runner's executable hold message contradicts the current resolution decision
- **Evidence (fact).** `c1_s12_medium_chain_v59.py:70-76` says "native 250 m workflow are not qualified". The current decision is retained 25 m (AGENTS, 1 Nov). `AGENTS.md:12,15` likewise still state 250 m inside entries marked "active". The newer entries above them supersede these only by position.
- **Consequence.** An agent reading the executable or AGENTS literally can apply the wrong spacing. That is low probability but high cost.
- **Action.** In the next runner version, which is hash-pinned so v59 must not be edited, correct the message and source the spacing from the manifest (`land_spacing_m`). In AGENTS, have the author/Codex mark the 31 Oct 250 m clauses "superseded 1 Nov by 25 m".
- **Verification.** `grep -n "250 m" ` finds no active instruction or live runner message.

### F06 — Medium — `profiles/` mixes configuration with generated run records
- **Evidence (fact).** 7,847 files, 211 MB, 7,688 `carrand_*`. For example, `carrand_system_contract_v1…v144` are each ~0.5 MB. 5,596 are tracked (167 MB of the committed tree). The two files the README names (`example_world_v1.json`, `lp_production_manifest_v1.json`) sit among them.
- **Consequence.** World configuration is hard to find. The "configuration versus data" boundary that the toolkit goal depends on is blurred. Every clone carries 144 contract snapshots.
- **Action.** Do not move existing files, because hash-pinned paths reference them. Add `profiles/INDEX.md` (or JSON) classifying each family as *world configuration*, *production manifest* or *generated run record*. Write future generated records under `evidence/<run>/`. Put new world configurations under `profiles/worlds/<world>/`.
- **Verification.** The index covers 100% of `profiles/`. New commits add no `carrand_*` files to `profiles/`.

### F07 — Medium — Clean-checkout reproduction is proven only for the bounded tests, with the existing interpreter
- **Evidence (fact).** HEAD was exported with `git archive` to scratch, and the three advertised commands were run there with `PYTHONPATH` pointing only at the export. Results: manifest validation OK (not ready, as intended), `check-world` valid, **181/181 tests passed in 23.4 s**. No project-root absolute paths appear in `world_model` source or tests. Limits:
  - The local Python 3.13.9 and its existing packages were used. No fresh venv was created (installation would need approval).
  - `git archive` ran the LFS smudge filter, so this is not identical to CI's `lfs: false`. CI's recorded pass covers that case.
  - The selected producers' own environment (numba, pyamg, clarabel and others) is pinned only by CI's 7-package file and by historical PROVENANCE. There is no producer-chain environment spec.
  - `ChatGPT/.python-packages` contains numpy/scipy/cv2 and a cp312 wheel, which suggests a second interpreter lineage, probably the ArcGIS Python.
- **Consequence.** "Fresh clone runs the tests" is well supported. "Fresh clone can run a producer" is not established.
- **Action (corrected).** Record a producer-chain environment lock derived from the selected chain's tracked-run PROVENANCE and document which interpreter uses `.python-packages`. Inspect dependency imports and top-level effects before a bounded, allowlisted import smoke check. B1 does not analyze import safety; importing a module can execute work even when it has a `__main__` guard. Do not import every historical producer or infer safety from a binding observation.
- **Verification.** The new job passes on Windows and Linux. A fresh-venv rehearsal is recorded when installation is approved.

### F08 — Medium — Absolute machine paths are embedded widely, so path moves would silently break replay
- **Evidence (fact).** 411 first-party `.py` files (410 tracked) embed `C:\Users\Zakalwe…`. Examples are `make_comparison_plate.py`, `_s13_carve/carve_lib_patch/null_proof.py` and 60 Carrand `record_*_progress` tools (`inventory/absolute_path_embedding.csv`). Saved inspection records store absolute image paths (for example `connected_soft_profile_view_20261107_r2/visual/INSPECTION.json`). Provenance resolves `PROJECT` from file location.
- **Consequence.** Relocating the checkout or reorganizing folders changes identities and breaks lookups without failing loudly. This is the main technical reason **not** to move code now.
- **Action (corrected).** Reuse `world_model`'s explicit-root conventions and the existing cold-move ledger/binding adapter. Qualify any needed production-reader extension against that authority rather than building a parallel ledger or generic replacement framework. Never rewrite old manifests.
- **Verification.** New code adds no absolute paths (pre-commit guard extension). A relocation dry run on a copy resolves all November PROVENANCE inputs through the ledger.

### F09 — Medium — Release scope with no implementation behind it
- **Evidence (fact).**
  - No globe or viewer code exists (no HTML/JS globe in the tree). The charter is the only artifact.
  - L9 is historical only (charter).
  - The climate loader is pinned to freeze v16 of September geography (`cearoi_climate_loader_v1.py:61`).
  - GIS covers a pilot with 99-raster ArcGIS readback; there is no GeoPackage/persistent-ID producer.
  - There is no 16-phase output producer.
- **Consequence.** The README capability table is accurate, but the organization has no home or interface for these deliverables. Their contracts (IDs, time axis, units) need to exist before terrain finishes, or repackaging will lose precision or IDs.
- **Action.** Define a release-layer interface in `world_model/INTERFACES.md`: persistent-ID schema, 16-phase time axis and COG/GeoPackage layer manifest. Do this as documentation and contract tests only, alongside current work.
- **Verification.** Contract tests round-trip a fixture layer with IDs and a 16-phase axis through the GIS adapter.

### F10 — Medium-Low — Toolkit/world separation is real in the package but absent in the producers
- **Evidence (fact).** `world_model` accepts explicit roots and profiles. The only non-Cëaroi profile is `example_world_v1` ("profile contract only"). The `v3_new_world/modeling/scripts` producers embed sheet slugs, ruling constants, district loaders and absolute paths. Of 494 version families, 26 have ≥10 versions: plains 126, driver 63, runner 59, uplift 35, source support 27 and others, each with matching patcher families in `_s12_patchers/`.
- **Consequence.** "Supports multiple worlds" currently means the contracts layer, not the producers. Second-world claims should stay at that level.
- **Action.** After LP qualification, extract one producer (recommended: drainage integrity or routing QA, the most world-agnostic) behind a profile-driven interface as the first meaningful second-world test. Until then, keep the README wording.
- **Verification.** The same producer runs on the Cëaroi fixture and the example-world fixture with no code change.

### F11 — Low — Repository weight
- **Evidence (fact).** The committed tree is 2.60 GB of mostly JSON evidence and registry inventories (`FILE_INVENTORY_*` ~7–8 MB each, many versions). Git compresses it to 128 MB packed, but a checkout writes 2.6 GB.
- **Consequence.** Slower CI checkout and clones. This is not a correctness issue.
- **Action.** Document `git clone --filter=blob:none` plus sparse checkout for code-only work. Keep committing large evidence as JSON only when it is replay-relevant; move bulk run records to managed storage with hash pointers going forward. **No history rewrite.**

### F12 — Low — Minor hygiene
- 48 `tmp_obj_*` garbage files in `.git/objects` (100 KB) point to interrupted Git writes. They are harmless. Run `git gc` only on approval and with no concurrent Git process, since the Codex worktree shares the object store.
- Two local branches (`foundation/…`, `review/…`) are absent from the remote. Decide whether to publish or archive them.
- The 9 Oct catalogue found 2 AST-unparseable files, and this audit did not re-parse.

---

## 6. Render-versus-data check

Sample: the most recent author-review plate, `evidence/LP_R04_20261025/connected_soft_profile_view_20261107_r2/visual/comparison.png` (2400×2620), against `connected_soft_profile_20261107_r2/profile_guidance.npz`.

- Both SHA-256 values match `INSPECTION.json`.
- All seven panels match the saved array exactly:
  - node counts 199/84/176/237/114/122/394;
  - distances 5.82/2.38/5.27/7.10/3.28/3.66/11.44 km;
  - regional falls, for example Campina Córdoba 139.25 m and Nebraska 42.96→44.29 m;
  - max local changes 0.09/0.66/0.29/1.98/0.11/1.33 m;
  - anchor height 308.086334 m and the 38,471-node total.
- The plate labels itself as guidance, not terrain.

**Result: faithful for this sample.** It is a profile plate, so geographic coverage is node coverage, which matches. One sample is not a survey of all renderers. Map-style plates and GIS renders were not rechecked here; the GIS pilot carries its own readback record.

---

## 7. Target organization

**Conceptual layers, mapped onto existing paths. "Keep" means no move.**

| Layer | Destination | Now |
|---|---|---|
| Reusable numerical/contract core | `ChatGPT/world_model/` (package `world_model`) | Keep. New reusable code goes here |
| Selected producers and runner | `v3_new_world/modeling/scripts/` | Keep. Exact stage/path/condition observations support proposed manifest bindings; owner, contract and actual integration evidence remain separate |
| Version builders/patchers | `scripts/_s1x_patchers/` | Keep. Historical, pinned by parent hashes |
| Scratch/probes | `scripts/_scratch/` | Keep. Commit only replay-relevant/reusable ones (F02) |
| World configuration | `ChatGPT/world_model/profiles/worlds/<world>/` (new subfolder for new files only) | Existing profiles stay; index them (F06) |
| Production manifests | `ChatGPT/world_model/profiles/` | Keep; versions v1→v2 |
| Author controls and rulings | Root rulings, `Review/…/S13_compositions` (LFS), `AUTHOR_*` | Keep |
| Reference-bank metadata | Manifest `reference_banks` + evidence readbacks | Keep; arrays external, hash-bound |
| Tests/fixtures | `ChatGPT/world_model/tests/` | Keep; add binding/import tests |
| Docs | Root README → `ChatGPT/project_repository_20261009/` guides → `world_model/*.md` | Keep; fix links and banners (F04) |
| Immutable evidence | `ChatGPT/world_model/evidence/`, `registry/code_store`, `evidence/source_store` | Keep; complete the hash stores (F02) |
| Generated/external assets | `intermediates/`, `climate/`, `render/`, `Review/` plates, GIS banks, Pictures library | External; hash-bound via manifests |
| Release layer (new) | `ChatGPT/world_model/release/` contracts (IDs, 16-phase axis, layer manifest) | Docs and tests only (F09) |

Only *new files* go to new locations. No existing file moves under this plan. Physical consolidation of producer version families is deferred to Phase C below, after LP integration, and even then only with a relocation ledger.

### Storage and publication policy

| Class | Store | Rule |
|---|---|---|
| First-party source, small configs, rulings, prompts, docs | Git | Byte-preserving (`* -text`); no absolute paths in new code |
| Hash-addressed code stores | Git | Commit complete; never edit; filename = SHA-256 |
| Author controls, review plates chosen for history | Git LFS | Exact-path patterns as now; verify `lfs push --dry-run` empty before ending a session |
| Run records / evidence JSON | Git when replay-relevant and < 10 MB; otherwise managed storage + hash pointer | Going forward only; no history rewrite |
| Arrays, checkpoints, GIS banks, intermediates | Managed local storage; separately verify any backup copy | Recorded paths plus SHA-256 verification; approved relocation support must be explicitly bound |
| Earth reference sources | Managed storage; licence/attribution per example in the bank record | Do not publish raw rasters to Git without licence review |
| Pictures library, culture tracks | Author's personal storage | Not published; only derived, approved inputs enter the project |
| Accepted releases | Immutable release folder + release manifest + tag | Tag only after the acceptance dossier is complete |
| Environment records | Git (lock files, PROVENANCE environment block) | Lock per selected producer chain |
| In-tree runtimes (`.python-packages`, `.venv`) | Ignored | Document which interpreter uses each |

A developer clone runs the bounded tests using its committed source/configuration; completeness of local-only code stores and large assets requires separate verification. `--verify-local-assets` resolves each recorded path and checks its hash. It does not discover relocated files by hash; a missing recorded path fails even if matching bytes exist elsewhere. Identity-based lookup is a proposed extension, not current clone/recovery capability.

### Model registry design

Extend existing mechanisms rather than add a new database:

1. **Production manifest v2** = v1 plus a per-stage `runner_binding` (F01), `environment_lock`, `supported_worlds` and `acceptance` (links to ruling/review IDs and exact field hashes).
2. **R73 generation registry and PROVENANCE** stay the generation index.
3. **Existing relocation authority:** reuse the `cearoi_cold_move_ledger_v2` adapter in `ChatGPT/world_model/tools/build_legacy_bindings_v1.py`. It binds approved destinations within supplied roots and verifies exact member hashes. Qualify an extension for production readers before adoption; do not introduce a parallel `RELOCATIONS.jsonl` authority without a demonstrated compatibility need. Old manifests remain unchanged.
4. **States** come from MODELS.md (historical / installed / staged / previewed / integrated / numerically verified / visually accepted / superseded). They become an enum in the manifest validator.

### Environment and test plan

| Tier | Scope | Where | Status |
|---|---|---|---|
| T1 portable contracts | world_model units, geometry, routing, budgets | CI (Win+Linux) | Exists (181) |
| T2 numerical regressions | Default-path bit-exact, F125→F126, small oracles | CI | Exists, partial |
| T3 binding and import smoke | Exact stage/path observations with unresolved states; separately inspected, bounded import checks | CI | Binding tests implemented; wrapper/contract and import qualification remain pending |
| T4 scientific/reference checks | Subclass bank comparisons, no-copy, drainage on saved arrays | Local, asset-backed | Per run; manifest gates open |
| T5 asset-backed integration | Representative LP units through the real chain, interrupt/resume | Local, approved allowance | Pending author allowance |
| T6 Windows supervision | Job Object / owner lifecycle | CI Windows + local | Exists |
| T7 GIS application | ArcGIS Pro readback; QGIS later | Local ArcGIS | Pilot only |
| Second world | Example-world fixture through one extracted producer | CI | **New** (F10); not a full second-world workflow |

**Untested here:** a fresh-venv clone, an offline recovery from a separate-device backup, and full LP-unit runtime.

---

## 8. Phased plan

| Phase | Content | Can run alongside current authorized work? |
|---|---|---|
| **A. No-move stabilization** | F03 governing commit (owner); F04 link/banner fixes; catalogue refresh to dated output; F06 profiles index; F05 AGENTS supersession marks; F12 branch decision | **Yes.** Docs/metadata only; no producer bytes change |
| **B. Interfaces and records** | F01 binding extractor + proposed manifest v2; F02 store completion and scratch classification; F07 environment lock + inspected import checks; F08 existing-root/ledger adaptation; F09 release contracts | **Coordinate with the LP integration owner.** The current correction approves reporting repairs, not automatic adoption of every later package |
| **C. Consolidation** (after LP chain qualification) | Classify from explicit state and evidence dependencies; preserve active unbound candidates. Retire only with provenance/owner evidence; move nothing without authorized relocation and compatibility checks | **No.** Wait for a stable integration milestone |
| **D. Physical asset moves** (optional) | Only if storage pressure or backup requires it, via the existing cold-move ledgers | Separate approval |

Numerical retuning is excluded from every phase.

### Decision points for the author

1. Approve Phase A and B as scoped. Phase B's manifest v2 should be done by whoever owns LP integration, so the two efforts do not diverge.
2. For F02: should replay-relevant `_scratch` scripts be committed in place (recommended) or kept local-only, with an off-machine backup instead?
3. For F11: should generated run records continue to be committed to Git going forward, or go to managed storage with hash pointers? The recommendation is pointers for new bulk records, with no change to history.

### Verification and rollback

Every Phase A/B change is additive (new files, new manifest version, doc edits) and reverts with a normal revert commit. The stop condition for any step: a test, hash or link check differs from its pre-change state on files the step did not intend to touch. Phase C requires the full compatibility battery in `IMPLEMENTATION_HANDOFF.md` §C.

---

## 9. Self-review against the README review prompt

- **Toolkit versus release versus implementation:** separated in §2 by column.
- **Selections from executable evidence:** runner line citations, not suffixes or prose. The manifest is shown as candidates (F01).
- **Live GitHub, local commits and uncommitted work:** distinguished in §3. CI and PR state is marked as coming from the local record.
- **Proposals preserve:** authored features, approvals, interfaces, provenance and paths. No moves, no retuning.
- **Render claims:** one sample checked against saved data, and its limits stated (§6).
- **Immutable provenance:** v1 manifest, v59 runner and old records are never edited. The relocation ledger replaces rewriting.
- **Phases:** each states its files, tests, rollback and stop conditions (handoff).
- **Not done:**
  - authenticated CI/PR reads;
  - a fresh-venv install;
  - content review of every historical family (grouped by version family and hash; see EVIDENCE_INDEX coverage);
  - map/GIS render rechecks;
  - L4–L8 internals beyond the selection pointer.
- **Stopped at audit and plan:** yes.
