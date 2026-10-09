# Archive recommendations

**Proposal only. Nothing has been moved or deleted.** “Archive” means retain a restorable, indexed historical bundle. “Redundant for current operation” does not mean scientifically useless, reproducible from today's code, or authorized for deletion.

## Recommended policy

Use three storage levels: **working** for accepted outputs, active inputs and reusable source; **nearby history** for decisions, audits, tests and comparison experiments; **cold history** for bulky retired generations with their original paths, producer evidence and defects preserved. Apply these as catalogue labels first. That provides a cleaner working view without breaking any path.

Keep original filenames and generation IDs. R71 explicitly retains experimental names after adoption. Never decide status from the newest suffix, a date, `_exp_`, `_pre-rerun`, `_to_delete`, or absence from the current climate freeze.

## Largest candidates, in priority order

These sizes are measured logical bytes expressed in GiB, rounded. They are **candidate holdings**, not guaranteed disk savings, verified duplicates or compressed archive estimates. The first three rows are disjoint and total about **90.98 GiB**. They need a full reference/restore check before relocation.

| Priority | Exact family | Measured size | Recommendation and reason | Conditions before relocation |
|---|---|---:|---|---|
| A1 | [v3_new_world/modeling/intermediates/rf1/heights_r7_20260918/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/heights_r7_20260918>) and its `_v2` through `_v11` siblings | 317 files / **45.38 GiB** | Cold-history candidate. R7 native height trials are superseded by the repaired v13 bases and approved v14/v15 result. Preserve the failed progression and its visual evidence | Bundle each generation with reports, producer history, relevant R7–R25 rulings and derivations. Resolve all replay/diagnostic references first; equal array sizes do not imply identical data |
| A2 | [v3_new_world/modeling/intermediates/rf1/b1/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/b1>) | 679 files / **37.91 GiB** | Cold-history candidate for the earlier terrain build. Its `_pre-rerun/` alone is 20.32 GiB, already included in this total | Preserve as a coherent old build, including source/provenance and before/after images. Old `l3_continent_rf1`, erosion and render scripts still name it. Confirm no unrecorded authored input is stranded there |
| A3 | [rf1/heights_v12_20260919_v1/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/heights_v12_20260919_v1>), `_v2/`, `_v3/` | 135 files / **7.69 GiB** | Cold-history candidate for earlier calibrated native heights | **Exclude `_v4/`**: it remains a named polar-handoff source. Keep calibrated examples and comparison plates searchable |
| A4 | [modeling/cearoi_model/data/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/data>) | 84 files / **3.46 GiB** | Preserve as the old-map climate data bundle, with reports, source and VERSION_LOG | Active model must no longer reach into it. Retain nearby method docs; never promote old results to new-map defaults |
| A5 | [modeling/cearoi_model/_to_delete/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/_to_delete>) | 236 files / **3.21 GiB** | Treat as **historical holding**, despite the name. Inventory and archive with its provenance | The folder name is not author permission to delete. Do not strip unique retired source versions or defect evidence |
| A6 | [reference/data-archive/v12/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/reference/data-archive/v12>) | 188 files / **5.05 GiB** | Already an archive; suitable for cold storage once a restore interface exists | Legacy L8/L9 prototypes still read it. Keep their methods and known defects accessible; its `_pre-rerun/` 2.51 GiB is included, not additional |
| A7 | Non-adopted S10 climate experiments, earlier brackets and defective generations | See generation catalogue; S10 manifest separately records 1,235 MiB experiments, 1,816.9 MiB earlier/brackets, 229.6 MiB superseded | Initially keep nearby: these are recent, explain accepted choices and may be needed for unresolved upwelling/ACC work | Do not mass-archive by the manifest's status field. Protect historical lag/thermal dependencies and every adopted `exp_sth` bundle first |

The [generation catalogue](analysis_v2/generations.csv) supplies individual directory sizes and supersession markers. The [file catalogue](analysis_v2/project_files.csv) supplies exact members. The [archive selection sheet](archive_candidates.csv) expands A1–A6 into specific directory candidates; it is a review list, not an executable move plan.

## Things that look old but must remain readily available

| Keep | Why |
|---|---|
| All 15 climate-freeze entries and their generation bundles | Actual R71 production inputs/output registration. In particular, `bathymetry_20260921_v2/report.json` is the frozen passage contract |
| `l4_thermal_core_20260922_v3_sth/` | Adopted thermal core, even though v15 does not include it as a named entry |
| `l4_air2d_20260922_v3_r69_w4/` and R69 coupling ancestry | Winds v6's recorded lag source; “earlier baseline” does not mean irrelevant to reproduction |
| LP v15 + ET corrected v14 + the other nine v14 sheets | Approved native detail. A coarse world stitch cannot replace it |
| Selected v13 bases, their auxiliary arrays and protection masks | Inputs to the approved terrain; also essential to future drainage and invariants |
| `heights_v12_20260919_v4/`, Polnaria v4 fit2, v5 masks and world handoff v3 | Selected polar ancestry spans several version numbers |
| Districts v7–v10 and partitions v3/v4 | Sparse correction chains. The largest version number does not contain every sheet |
| Contracts, drainage graphs, authored route JSON, rift geometry, source transforms | Narrow water connections and author exceptions cannot be reconstructed from coarse elevation alone |
| Hill-art and inner-foothill Codex extraction bundles | These are approved upstream sources, not merely old audits |
| Older modules in the selected import closure | For example, erosion v4 still depends on earlier code. Avoid deleting or relocating a “superseded” module that current code imports |
| Original and marked source images; native Illustrator maps | Unique authorship and geographic evidence |

## Documents: remove ambiguity, not history

**Keep at the working entrance:** the official current-state manifest, R71, complete S10 record, current author queues, exception ledger, source list and the four master prompts. Preserve the entire ruling chain at stable paths: early rulings still govern lake sealing, map authority, range membership and other live decisions.

**Put historical handoffs behind a session index:** S4–S9 handoffs/plans, start-of-S10 handoff, [SESSION_HANDOFF.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/SESSION_HANDOFF.md>), `modeling/HANDOFF*`, old v3 climate summaries. A new integrator-maintained current landing page can stop directing readers through all these on every visit, while linking the relevant provenance. Update [AGENTS.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AGENTS.md>) only through the integrator.

**Retain audits as bundles:** findings, source snapshots, counterexamples, scripts, outputs and author dispositions belong together. Mark findings “resolved by Rxx/generation/test,” “partially resolved,” or “open”; do not rewrite the original finding to erase what was true at the time. S9's original queue is not today's open queue.

**Keep useful goals but propose a corrected live summary:** [CEAROI_PROJECT_AND_GOALS.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_PROJECT_AND_GOALS.md>) is valuable intent and stale physical state in one file. Archive a snapshot, then let the integrator separate stable purpose from current results. Apply the same treatment to [CEAROI_FOLDER_STRUCTURE.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_FOLDER_STRUCTURE.md>) and outdated numeric blocks in guidelines. Do not treat an old document's persuasive prose as current scientific validation.

**Patchers and reconstructed code:** keep [scripts/_s10_patchers/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/_s10_patchers>) and `_superseded/` as historical source evidence. The reconstructed overflow-v1 file must remain labelled reconstructed; it is not an authentic byte-identical original.

## Proven duplicates and low-value clutter

The bounded duplicate check covered Markdown, text, Python, PowerShell and shell files below 2 MB, comparing same-size files by SHA-256. It found **101 exact groups, only 1,222,221 repeated bytes (about 1.17 MiB)**. It did not hash all large arrays or images for deduplication.

Examples in [the duplicate evidence](analysis_v2/exact_text_code_duplicates.json):

- Root [CEAROI_PROJECT_AND_GOALS.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_PROJECT_AND_GOALS.md>) equals its [Claude outputs/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Claude outputs>) copy and one audit snapshot.
- [v3_new_world/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md>) equals the [Claude outputs/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Claude outputs>) copy and a snapshot.
- [Claude outputs/HANDOFF_2026-09-15.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Claude outputs/HANDOFF_2026-09-15.md>) equals the legacy-model handoff.
- The two 2026-09-11 archived physical prompts are identical.
- [reference/external/MANIFEST_v12_data.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/reference/external/MANIFEST_v12_data.md>) equals the v12 data-archive manifest.

Use one canonical navigation link for each live document and tag the others as historical copies. **Keep immutable audit snapshots intact even when identical today**; independence from later source edits is their purpose. Tidying these documents improves navigation, not storage.

The inventory includes runtime caches. They are not a major storage opportunity compared with terrain. The inaccessible `.python-packages` directory was not inspected and has no deletion recommendation; it may be an incompatible older runtime, but that is a separate environment cleanup task. No blanket `__pycache__`, checkpoint or `_pre-rerun` deletion is proposed.

## Proposed archive organization

Create a logical archive register before changing physical layout:

```text
archive-register/
  sessions/S04-S10/          # handoff, decisions, mistakes, links to immutable evidence
  terrain/pre-R25/           # b1 and R7 trial bundles
  terrain/calibration-v12/   # v1-v3; v4 remains an active ancestry dependency
  climate/old-map-v12-v26/   # source + data + reports + version/defect history
  experiments/S10/           # one lever per bundle, with adoption/rejection reason
  documents/duplicates/      # aliases and hashes; snapshot roles retained
```

This is a proposed taxonomy, not a folder tree created by this review. The physical store may remain at existing paths until code uses resolvable artifact IDs. Moving files to another folder on the same disk does not free space. Cold storage frees local space only after a verified external copy and authorized removal of the local original.

## Safe execution sequence for a later archival task

The source-history check found both exact terrain-freeze library versions in `backups/S8_2026-09-21/S8_docs_scripts_snapshot.zip`: members `scripts/cearoi_metric_v1.py` and `scripts/cearoi_noise_v1.py`. Their bytes match the old freeze hashes. See [recovery evidence](historical_code_locations.json). Preserve this backup; use those sources only in an isolated historical environment, not as replacements for the current libraries.

1. Resolve current-vs-historical labels and the terrain code-hash mismatch. Pin a working release and its full transitive dependencies, including historical lag seed and direct file reads.
2. Select explicit generations from the candidate sheet. Compute a **complete** member/hash manifest for each selected bundle; this review has not hashed all 123 GiB.
3. Package original relative paths, bytes, hashes, producer source closure, relevant environment record, reports, logs, figures, authority, status/replacement and known limitations. Include any externally referenced source-image identity, without silently copying the whole image library.
4. Copy to the chosen archival location. Read it back, compare every hash and perform a sample restore in a separate scratch location. The small existing S6–S8 documentation ZIPs are useful snapshots, **not full backups of the computed terrain**.
5. Check consumers through a path resolver or restore-on-demand interface. Preserve original IDs and explicitly record relocation. Do not rewrite old frozen manifests to make them appear originally produced at the new location.
6. Present the verified bundle, precise source paths, destination and restore result for the author's final decision on removing or relocating working copies. Current authorization is for recommendations, not those removals.

First practical win: use the index to hide historical branches from routine navigation. First major storage win to investigate: the R7 height trials, followed by b1. Keep decisions and failure evidence close even when their bulk arrays move to cold storage.
