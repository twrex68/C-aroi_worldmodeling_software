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

## 6. Known limits of this triage

- Classification is by provenance closure (PROVENANCE.json chains, the b1 `stitch_input_manifest.json`, the two freeze
  files) and naming rules. Older generations without PROVENANCE (before R73-1) are leaves of the closure; a generation that
  only an old document cites, not a provenance file, lands in MOVE, which is why MOVE means "to F:", never "delete". Treat
  every ASK entry as KEEP until the author rules.
- The archive's inner sizes are from the session catalogue (apparent sizes) and from `du`; they differ by compression.
- No file was hashed for this triage except the file-list comparison of the two `agent_I` copies; the deletions in §3
  require the sha256 check first.
