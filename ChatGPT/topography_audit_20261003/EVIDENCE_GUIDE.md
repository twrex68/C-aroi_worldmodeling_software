# Evidence guide and reproduction

All newly created audit material is in this folder. Production terrain and code were read in place. The scripts create reports and diagnostic images only; they do not import or execute the production terrain producers. Large NPY/NPZ data have not been copied into the package.

## Evidence map

| Artifact | Contents and interpretation |
|---|---|
| [project_file_inventory.csv](evidence/project_file_inventory.csv) | 34,271-path inventory with size and modification time; excludes this audit, the GIS pilot and runtime/cache directories listed in its summary |
| [inventory_summary.json](evidence/inventory_summary.json) | Timestamp, counts, exclusions, runtime and one long-path stat limitation |
| [source_snapshot_index.json](evidence/source_snapshot_index.json) | SHA-256 hashes of 41 initially selected source/governing files, copied under `sources/` |
| [late_status_snapshot.json](evidence/late_status_snapshot.json) | Later six-file snapshot, three changed governing documents detected, m3 final-surface presence check; 14:29 MDT |
| [F124_late_update.md](evidence/F124_late_update.md) | Exact late root-audit entry: bands withdrawn, controlled test results, chain v3 and m3 launch; recorded evidence, not a rerun |
| [baseline_candidates.json](evidence/baseline_candidates.json) | Exact twelve baseline paths, shape/dtype and stride-32 sampled summaries; these are not full-array quantiles |
| [recorded_stage_arguments.json](evidence/recorded_stage_arguments.json) | Frozen stage arguments copied from the production manifest; exposes the Karas Guran one-super-river request |
| [candidate_and_pilot_reports.json](evidence/candidate_and_pilot_reports.json) | 112 production JSON reports extracted with original relative paths; preserves what the producers actually reported |
| [all_sheet_report_summary.json](evidence/all_sheet_report_summary.json) | Baseline integrity summaries, ancestor Stage-D gates, Stage-F super-river records |
| [et_exact_class_statistics.json](evidence/et_exact_class_statistics.json) | Independent exact per-class cell counts, unweighted means, minima/maxima for twelve saved ET stages |
| [et_exact_stage_deltas.json](evidence/et_exact_stage_deltas.json) | Independent exact row-chunked before/after differences on the fixed ET partition land mask; nonland comparison included |
| [et_integrity_comparison.json](evidence/et_integrity_comparison.json) | Independent >150 m cut counts/maxima; reported unresolved/deep-gorge lists, explicitly not independent basin solves |
| [erodibility_arithmetic_probe.json](evidence/erodibility_arithmetic_probe.json) | Seeded one-million-sample mathematical multiplier demonstration and a domain-normalization counterexample; not a terrain simulation |
| [measured_input_hashes.json](evidence/measured_input_hashes.json) | SHA-256 of the five principal measured baseline/pilot elevation inputs |
| [etopo_manifest.json](evidence/etopo_manifest.json) | Production reference data source, actual 30-arcsecond grid and named windows |
| [etopo_array_inventory.json](evidence/etopo_array_inventory.json) | Sixteen cached DEM file hashes, array keys, shapes and dtypes |
| [figure_metadata.json](evidence/figure_metadata.json) | Each figure panel's identity, center and valid coverage fraction |
| [package_validation.json](evidence/package_validation.json) | Delivery-time checks of report links, JSON, snapshots, image files and numerical statements |
| [external_sources.json](evidence/external_sources.json) | Direct external links used in the reports, titles, and where cited; not a downloaded copy of the websites |
| [acceptance_contract_proposed.json](evidence/acceptance_contract_proposed.json) | Structured starter contract. New tolerances intentionally remain unset until calibrated; it is not an executable validator or author approval. |
| [finding_register.csv](evidence/finding_register.csv) | Prioritized findings linked to work packages, tests and current status |

## Source locations for follow-up

Within `sources/v3_new_world/modeling/scripts/`, the most useful snapshots are:

- `l3_uplift_field_v23.py`: field construction and family warp/blend/support taper.
- `l3_mountain_lem_v39.py`, `v40.py`, `v41.py`: erodibility fields, texture fit/guard, normalization and growth/cache behavior.
- `l3_seam_grade_v6.py`, `l3_glacial_v5.py`, `l3_plains_stage_v9.py`: downstream shape changes, glacial network/cross-sections and river/plains construction.
- `l3_mountain_interiors_v11.py`: floors, passes, lakes, basin outlets and local completion flags.
- `l3_drainage_integrity_v5.py`: conditioning, per-pass cut limits, partial-overlap sanctioning and truncated reports.
- `c1_terrain_routing_qa_v4.py`: conditioned routing and runoff/time conventions.
- `c1_dem_anchors_v1.py`, `plates_fjord_review_v1.py`: reference metrics and displayed-scale concern.
- `c1_s12_medium_chain_v2.py`: measured m2 workflow; `sources/late_status/v3_new_world/modeling/scripts/c1_s12_medium_chain_v3.py`: actual late replacement. Both retain the cache/return-code concerns.

The root audit snapshot contains the historical defect/fix sequence; F123 supplies the m1/m2 rejection, and the late copy adds F124. The latest R117–R125 documents define current authority. Earlier author documents remain in the project; no new ruling has been fabricated by this audit. Root documents were not edited.

## Reproduce the bounded measurements

Use the same available Python 3.12 runtime with NumPy and Pillow. No installation is required in this environment:

```powershell
& 'C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' 'ChatGPT/topography_audit_20261003/code/measure_saved_terrain.py'
& 'C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' 'ChatGPT/topography_audit_20261003/code/render_diagnostics.py'
```

Run from the project root. These commands rewrite **audit-derived** evidence/figures in this same folder, so preserve a delivered package before reproducing into it. The measurement script took about 21 seconds in the recorded run; that is an observation of this audit, not a production erosion runtime estimate. The renderer took a few seconds. Both depend on the declared existing large arrays; the package is intentionally not a portable copy of the whole terrain dataset.

`inventory_and_metadata.py` re-creates the inventory and initial snapshots. `capture_late_status.py` captures the then-current late sources. Do not rerun those to reproduce an old snapshot; their purpose is timestamped acquisition, and rerunning would replace the acquisition record. The package's hashes identify the delivered versions.

## Measurement caveats

Class means are unweighted means of all cells carrying that class in the frozen partition; they are not equal-area regional means. Full land deltas use the frozen `land_final` mask. This is sufficient to demonstrate the like-mask height loss and changed cells, but future physical budgets should use actual cell areas. Integrity volumes and component identities in this package are the producer's reported values; only cut counts/maxima were independently checked. Final residual-basin classification requires the proposed independent flood/graph/lake work.

The diagnostic figures use a consistent physical output grid and sample the cached data; they are not new DEM measurements and not proof of subcell landforms. Their Earth windows sometimes cover less than the whole display footprint. Those missing areas are visibly grey rather than stretched or fabricated. See the [figure method](figures/README.md).

## Changes since the earlier audit

| Earlier issue / proposal | Present evidence | Consequence |
|---|---|---|
| Grid/family imprint; improve structure and native-scale review | C23 warp/blend exists; F124 still sees district combs without bands | Preserve successful field repairs; next test the valley/uplift organization |
| Compare alternate routing / refined pilots | Earlier local routing improvements did not settle shape; larger full-sheet failures remain | Avoid another routing-only claim of resolution |
| Texture preservation and local erodibility variation | Guarded fit remains; bands now withdrawn after F124 shape/height regression | Keep fit under final constraints; do not repeat rejected bands |
| Outlet valleys and raised interiors | v11 and multiple passes implemented; final m2 still has major unresolved basins and deeper corrections | Add final whole-inventory proof and joint design, not endless passes |
| Equal-footprint reference review | Old independent fit-to-width renderer remains in chain v3 | Replace the acceptance plate path, not only create a better ad hoc plate |
| Preservation, scoped agents and checkpoints | Extensive archives and newer checkpoints exist; folder-exists skipping remains | Keep the preservation system, strengthen completion and dependency validation |

The useful change in direction is therefore narrower than a restart: retain the good repairs and the authored constraints, complete the missing final proof, and add controllable structural artistry where procedural tuning has repeatedly failed.
