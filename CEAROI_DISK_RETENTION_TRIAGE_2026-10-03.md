**1 November 2026 — current retention authority:** Apply Operating Law §7's author-approved 50-GB audit and verified routine consolidation/discard protocol. The inventory and move/delete proposals below are historical, not a fresh authorization to execute stale paths or move data to another drive. Refresh dependencies, sizes and live-process status before acting. Duplicate removal now requires full content-hash verification, not the historical spot-check proposal. No deletion or move was performed by this policy update.
# Cëaroi — disk retention triage (2026-10-03)

The integrator (session ce718594), at the author's request: *"document what is necessary in terms of files, data,
artifacts, code, models, documents, and audits and mark the rest for removal. we need to free disk space."*

**Nothing has been deleted or moved.** This document classifies; the author decides; a Haiku bookkeeping runner then
executes the approved moves with a hash manifest (R15-11 / the master prompt's data-preservation rule: never discard computed
data without asking). Machine-readable companions: `v3_new_world/modeling/registry/RETENTION_TRIAGE_20261003_v1.csv` (every
rf1 entry, class, size, reason), `…_archive_sizes_v1.csv` (every archive entry, size), produced by the read-only
`scripts/c1_s13_retention_triage_v2.py`.

---

## 1. Where the space is

| location | size | notes |
|---|---|---|
| project root (C:) | **790 GB** | C: has 177 GB free of 1.97 TB |
| `v3_new_world/modeling/intermediates/archive_s12_20260925/` | **452 GB** | the S12 cold archive, still on C: |
| … of which `session_4a6a0a52_20261001_03/` (the 1–3 Oct session scratchpad) | 263 GB (364 GB by its own catalogue's apparent sizes) | `agent_I` 120 GB, `agent_N` 41 GB, `agent_M/L/F/K/J` ~10 GB each, the interiors builders I3–I11 ~8 GB each |
| … of which top-level `agent_I/` | 112 GB | **an exact duplicate of `session_…/agent_I/` (2,478 files, identical paths and sizes)** |
| `v3_new_world/modeling/intermediates/rf1/` | **345 GB**, 1,453 entries | the tracked generations |
| `v3_new_world/modeling/render/` | 0.6 GB | renders |
| `v3_new_world/modeling/registry/` | 0.6 GB | provenance, code store, run logs — keep |
| `modeling/` (legacy, root level) | 6.7 GB | the pre-v3 model (legacy port) |
| `reference/` | 5.1 GB | reference data and images |
| `ChatGPT/` | 2.7 GB | Codex's audits, pilots, the GIS pilot venv |
| `Review/` | 1.9 GB | the author's maps and the review plates — keep |
| `_archive-legacy/`, `backups/`, `working/`, `Claude outputs/` | 0.3 GB together | — |
| Claude scratchpads in `%TEMP%\claude\…` | 0.27 GB | already archived into the session archive |
| other drives | D: 3.3 TB free · F: 10.4 TB free | **the obvious destination for the cold archive** |

## 2. The retention classes (rf1)

| class | GB | entries | meaning |
|---|---:|---:|---|
| **KEEP** (stay on C:) | 89 | 489 | the twelve F80/F81 candidates and every generation their PROVENANCE chains name (223 generations), the b1 stitch set and the inputs its `stitch_input_manifest.json` names, including the `*_20261001_b1_cc_*` clip-coast generations for AU/KG/LP (201), the current climate and detail freezes' closures (39; L4–L8 production), the partitions v17, the R3/R5 source extraction set (`*_rf1_hills/masks/passes.npz`, `cont_elev_*`), authored inputs (fjord districts, island inventories/areas, bindings, gazetteers, the marine registry, authored drainage, manual passes, lone classes), heights v14/v15 (R40 approved), the ETOPO windows and DEM anchors, the new basin inventories |
| **RECORD** (keep; may move to F: with hashes) | 11 | 40 | the ET medium pilots m1 / m2 (F123/F124): their arrays are records the handoffs cite, not candidates |
| **MOVE** (to the cold archive on F:, nothing deleted) | 202 | 743 | superseded generations not in any current closure: `heights_r7_*` v2–v11 (49 GB, the Sept-18 extraction heights), `l8_routing` v1–v15 and pass-2 a/b/c (37 GB; only `v16_p2d` is current), superseded `drainage_integrity` / `routing_qa` / `mountain_lem` / `heights_v17` / `glacial` / `seam_grade` sets of the 26–29 Sept chains and the `20261001_c1` collapse runs of the c2 sheets (≈ 85 GB), `heights_v12` v1–v4 (11 GB), `heights_v16`, `shore_feather` candidates not chosen, `carve_windows`, superseded `l5/l6/l7` runs, `_ckpt_*` solver checkpoints |
| **ASK** (the author decides) | 42.5 | 182 | `rf1/b1` **40.7 GB**: the 2026-09-17 legacy build (pre-R3, "Claude v6 terrain is not approved"), of which 21 GB is its own `_pre-rerun/` copies — candidate for deletion after a hash manifest; three `routing_qa_20261001_b1_cc_*` (1.7 GB; the QA of the stitch inputs — keep with them); ~180 tiny files (logs, crops, diagnostics; no space to gain) |

Net effect if the author approves the MOVE class and the RECORD arrays: **about 213 GB leaves C: from rf1, with nothing lost**.

## 3. The archive (`intermediates/archive_s12_20260925/`, 452 GB)

The archive is already a cold store; it only sits on the wrong disk. Recommended treatment:

| entry | GB | class | reason |
|---|---:|---|---|
| top-level `agent_I/` | 112 | **DUP → delete one copy** after a sha256 spot-check (≥ 50 files) proves it equal to `session_…/agent_I/` | identical file list and sizes (verified by `find … -printf '%p %s'` diff: no differences) |
| `session_…/agent_I/` (seam grade v1–v3 work, 120 GB) | 120 | MOVE to F: | the seam producers are installed in `scripts/`; the folder holds full-sheet test arrays |
| `session_…/agent_N/` (stitch b1 work) | 41 | MOVE to F: | lib v2 and the tracked b1 are in `scripts/` and `rf1/` |
| `session_…/agent_M, agent_L, agent_F, agent_K, agent_J, agent_G2, agent_C, agent_D` | ~58 | MOVE to F: | every producer they built is installed and tracked; their window arrays are evidence only |
| `session_…/builder_I3 … I11, runner_I10, builder_C2, worker_MI` | ~70 | MOVE to F: | the interiors ladder; v11 is installed; the plates are copied to `Review/` |
| `session_…/builder_P9/P10/P11, builder_V39, builder_B, builder_C1/C23, builder_FR5` | ~16 | MOVE to F: | installed producers; keep |
| `session_…/nullcheck_604069` | 2.4 | **DUP → delete** (its catalogue entry says "duplicate set" of `nc_31849`) after a hash check | — |
| `session_…/_work_medium` (m1/m2 Stage D tiles, bands ON, superseded) | see catalogue | MOVE to F: | superseded by the band withdrawal; keep for the record |
| `session_…/_work_medium_m3` (75 MB) | 0.08 | keep with the records | the stopped run's partial tiles |
| `session_…/_work_rollout_*`, `_work_refit_*` (the F80 candidates' final Stage D tiles, 0.05–0.15 GB each) and the same-named top-level folders | ~3 | **KEEP ON C:** (or copy to F: and keep on C:) | these are the resumable tiles the medium update re-uses for every tile the scaffold does not touch (R106 policy; driver v35 tile plan). Small, essential. |
| `session_…/_work_chain_p3/p4/p5/q4/q5/q6` (the 26 Sept chains' tiles) | ~0.8 | MOVE to F: | superseded chains |
| `session_…/agent_F2/F3/F4` (the fjord extension design, 12 GB) | 12 | **install `agent_F4/l3_fjord_extension_v1.py` (4512ca9b…) and `plates_fjord_extension_v1.py` into `scripts/` first**, then MOVE | the producer is needed in W7 |
| `session_…/builder_R3` (renderer v3) | small | **install `cearoi_diag_render_v3.py` into `scripts/` first**, then MOVE | needed in W1 |
| `session_…/worker_ALTB` | small | **track `alturasia_low_basin_mask.npz` as `rf1/alturasia_low_basin_20261003_v1` first** (the chain expects it), then MOVE | R124-2 |
| `session_…/worker_B` (comb atlas, metrics module `cearoi_comb_metrics_v1.py`), `worker_FDX`, `worker_B1/B2` (bathymetry front) | ~5 | MOVE to F: after copying the three `.py` modules into `scripts/_s12_patchers/scratch_archive/` | small code worth keeping on C: |
| `final_71167` (4.3 GB), `seam_apron0` (2.2 GB), `spike_sweep`, `et_int3`, `r07_tests`, `lobe_*`, `uf*_lp_test`, `trial_lp_a100`, `null_lp`, `pet*_I`, `star_tests`, `lc_tests` | ~10 | MOVE to F: | early S12 window tests, all recorded in the audit |
| `CATALOGUE.json`, `MANIFEST.json`, `PROVENANCE.json`, `SESSION_CATALOGUE.json`, the `_*.log` files | small | KEEP a copy on C: beside a `ARCHIVE_LOCATION.md` pointer | the index must stay findable |

Moving the whole archive folder to `F:\Cearoi_archive\archive_s12_20260925\` (robocopy with `/MIR /COPYALL /DCOPY:DAT`, then a
hash manifest on both sides, then delete the C: copy) frees **~452 GB** at once and loses nothing. The two duplicate sets
(agent_I top-level, nullcheck_604069) are the only deletions proposed, ~115 GB, each after a hash check.

## 4. Code, documents, audits, models: all KEEP

| what | where | note |
|---|---|---|
| producers and chains | `v3_new_world/modeling/scripts/` (658 files, 37 MB) | every version stays; the installed set is the audit's code inventory; the archive's code store (`registry/code_store`) duplicates it content-addressed |
| provenance, registry, run logs | `registry/` (0.6 GB) | keep whole |
| root rulings, handoffs, audits, manifest, ADQ, gazetteers | project root (`*.md`, `*.csv`, `.ods`) | keep whole (R14-5) |
| the author's maps and reference images | `Review/Cearoi reference images/`, `Review/3rd party Reference images/` | keep whole |
| review plates | `Review/overlays and ai output/` (1.9 GB) | keep; the S12_sheet_build_v3–v7 sets are records of superseded builds and may move if space is still short |
| Codex packages | `ChatGPT/` (2.7 GB) | keep; the GIS pilot venv (rasterio/pyproj) is in use |
| canon, layers, derivations, prompts, guidelines, wiki notes | root folders | keep (small) |
| legacy model | `modeling/` (6.7 GB), `_archive-legacy/` | ASK: the legacy port is referenced by memory and the S10 record; move to F: rather than delete |
| `reference/` (5.1 GB) | — | keep; check for duplicates of the review images before moving |

## 5. The recommended order of operations (after the author's yes)

1. Install the three archive-only artefacts into `scripts/` / `rf1/` (fjord extension, renderer v3, the ALTB mask tracked),
   each with a tracked copy step (sha recorded) — 10 minutes.
2. Hash-verify and delete the duplicate `archive_s12_20260925/agent_I/` (112 GB) and `nullcheck_604069` (2.4 GB).
3. `robocopy` the archive to F: with a manifest; verify; delete the C: copy (452 GB → F:). Leave `ARCHIVE_LOCATION.md`
   and the catalogues on C:.
4. Move the rf1 MOVE class (202 GB) and the RECORD arrays (11 GB) to `F:\Cearoi_archive\rf1_cold\` with a manifest; leave a
   stub `MOVED_TO_F.json` in each folder's place (the registry refresh then marks them `cold`).
5. The author decides `rf1/b1` (40.7 GB) and the legacy `modeling/` (6.7 GB).
6. Refresh the generation registry (`c1_generation_registry_v4.py`) so every moved generation carries its new location.

Projected C: free space afterwards: 177 GB → **~840 GB** (archive 452 + rf1 213 + duplicates 115; the duplicate agent_I is
inside the archive total, so the net is about 665 GB freed; plus 41 GB if b1 goes).

Runner: `cearoi-runner-haiku` for the copy/verify/delete steps from an exact runbook (each step's manifest checked by the
integrator before the next), per the R118 lowest-model rule; the deletes only after the integrator confirms the hash
manifests match.

## 5a. Status: EXECUTED 2026-10-03 19:46 (the author: "move now")

**Done, zero failures** (`registry/COLD_MOVE_SUMMARY_20261003.json`; runner `scripts/c1_s13_cold_move_run_v2.py`; ledger
with per-file sha256 `registry/COLD_MOVE_LEDGER_20261003.json`):
- The author moved the whole `archive_s12_20260925` to `F:\Cearoi_archive\` by hand (~16:34, Explorer; hard links expanded).
- The runner then moved **744 rf1 entries, 242.9 GB** (the MOVE class + `b1`) to `F:\Cearoi_archive\rf1_cold\`, each
  hash-verified before its source was deleted; restored the keep-set to C: (catalogues, day logs, `_work_rollout_*`,
  `_work_refit_*`, `_work_medium_m3`; 127 entries, 3.6 GB); and deleted the duplicate top-level `agent_I` ON F: after a
  complete 2,478-file paired hash inventory (`registry/AGENT_I_DUP_VERIFY_20261003_v1.json`).
- **C: free 177 → 886 GB; F: free 9,694 GB.** `ARCHIVE_LOCATION.md` at the old archive path points to F:.
- Deferred on C:: the m1/m2 RECORD generations (11 GB, until W1's stage ladder is measured); still ASK: the legacy root
  `modeling/` (6.7 GB) and `reference/` dedupe. The registry refresh marking moved generations `cold` runs with the next
  session's registry update.
- One incident: the first runner died of a transient system-wide memory spike (two driver preprocessing peaks + hashing);
  the crash-safe ledger resumed it losslessly.
- **Correction (2026-10-04):** the triage closure missed CODE references — chain v3/v4's interiors and integrity stages and
  the W7 rivers phase read `l8_routing_20260924_v16_p2d_<slug>` on EVERY sheet, but only ET's was in a provenance closure,
  so ten sheets' p2d generations (+ Farhold's) were cold-moved. **Restored to rf1 2026-10-04** (11 generations, 5.5 GB,
  hash-verified copies; the F: copies kept; ledger entries `RESTORED …`). Rule for the next triage pass: the current
  chain's static input paths are KEEP regardless of provenance closure. Earlier installs: fjord extension, renderer v3 (hashes match the audit),
  the ALTB mask tracked.

### Pre-execution state (for the record)

The author approved §5; work was briefly paused for the S13 plan revision. The three archive-only artefacts were installed
in `scripts/` (fjord extension 4512ca9b, renderer v3 8bdd4a09), the ALTB mask tracked (`rf1/alturasia_low_basin_20261003_v1`),
`F:\Cearoi_archive\` created, and the move tool written (v1 `scripts/c1_s13_cold_move_v1.py`, superseded by the v2 runner).

Verification findings that change the §3 table:
- **The archive uses NTFS hard links extensively.** `fsutil hardlink list` on a session `agent_I` array shows ~33 links
  spanning the session `agent_I` runs, `seam_apron0` and `rf1/mountain_lem_20260927_v1_sironia`. Apparent sizes therefore
  overstate physical use. Hard-link-aware accounting (inode-unique): physical project total **848 GB**; archive top-level
  202.7 GB and session 280.4 GB exclusive (364 GB apparent); rf1 MOVE 200.3 GB exclusive; moving the whole archive frees
  **483 GB**, the rf1 MOVE+RECORD classes **212 GB**, both **697 GB**. Robocopy expands hard links into full copies, so F:
  receives the apparent sizes (≈ 0.9 TB); F: has 9.7 TB free.
- **The top-level `agent_I` is a true expanded duplicate** of the session copy: identical file list and sizes (2,478 files),
  72 sampled files including the 12 largest hash-identical, and it is NOT hard-linked to the session copy (its physical size is
  the full ~112 GB). Per the review's P10, deletion still requires a **complete paired hash inventory** (all 2,478 files, both
  sides), which the move tool produces as a by-product; only then delete.
- **`nullcheck_604069` is NOT an exact duplicate** of `nc_31849`: 46 of 54 files hash-identical, 8 report JSONs differ. It is
  reclassified MOVE (to F: with everything else), not DUP.
- **No location stubs inside rf1.** A stub folder would be treated as an existing output by every chain's folder-exists
  skip (chain v3 line 70–84 and all earlier chains). Moved generations are therefore **removed entirely** and recorded in a
  central ledger (`registry/COLD_MOVE_LEDGER_<date>.json`, written by the move tool) plus `F:\Cearoi_archive\rf1_cold\`; the
  registry refresh marks them `cold` with their F: path. Proof 4 of the S13 plan tests this resolution before the operation.
- The disk operation is a **prerequisite of W6** (the rollout needs ≥ 150 GB free on C:), not of W0.5–W5.

## 6. Known limits of this triage

- Classification is by provenance closure (PROVENANCE.json chains, the b1 `stitch_input_manifest.json`, the two freeze
  files) and naming rules. Older generations without PROVENANCE (before R73-1) are leaves of the closure; a generation that
  only an old document cites, not a provenance file, lands in MOVE, which is why MOVE means "to F:", never "delete". Treat
  every ASK entry as KEEP until the author rules.
- The archive's inner sizes are from the session catalogue (apparent sizes) and from `du`; they differ by compression.
- No file was hashed for this triage except the file-list comparison of the two `agent_I` copies; the deletions in §3
  require the sha256 check first.
