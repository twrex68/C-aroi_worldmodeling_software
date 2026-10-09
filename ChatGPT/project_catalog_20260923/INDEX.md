# Cëaroi project index and stewardship review

Prepared 22 September 2026 MDT / 23 September UTC. **Read-only assessment and proposals, not a new current-build pointer.** R71-2 and the integrator's current-state manifest continue to govern. No existing project files were moved, removed, rewritten, or reclassified by authority; all new work is in this directory.

The best first change is a reliable catalogue with explicit status. Physical reorganization should follow dependency cleanup. Old directories contain both retired results and inputs still used by the accepted world.

## This delivery

| Open | Purpose |
|---|---|
| [Archive proposal](ARCHIVE_PROPOSAL.md) | What to keep readily available, what to archive, measured sizes, exclusions, and a reversible migration process |
| [Model consolidation proposal](MODEL_CONSOLIDATION_PROPOSAL.md) | Evidence from current source, target architecture, configuration and data contracts, migration order and acceptance gates |
| [Prompt and instruction guide](PROMPT_GUIDE.md) | Governing prompts, successful instruction patterns and their evidence, stale instruction sets |
| [Every project file](analysis_v2/project_files.csv) | 6,959 paths with bytes, UTC modification time, navigation category and conservative retention status |
| [Generation catalogue](analysis_v2/generations.csv) | 162 immediate `rf1` directory groups, sizes, recorded status and supersession notes |
| [Document catalogue](evidence_v2/documents.csv) | Newest-modified-first document paths, titles and heading outlines; modification time is not authority |
| [Folder sizes](evidence_v2/folders.csv) | Recursive sizes; parent and child rows overlap and must not be added together |
| [Code inventory](evidence_v2/scripts.json) | Static AST inventory: imports, docstrings, line counts, selected path literals |
| [Selected code dependencies](analysis_v2/selected_code_closure.json) | 48 files reached from selected current terrain/climate producers and terrain-freeze scripts; intentionally not advertised as a complete dependency graph |
| [Local import edges](analysis_v2/local_imports.csv) | Static local imports; sibling resolution or explicitly marked name candidates |
| [Preservation checks](evidence_v2/preservation_checks.json) | Existing S10 and production freeze hashes checked without changing their manifests |
| [Current array headers](analysis_v2/current_array_headers.json) | NPZ member names, shapes, dtype descriptors and expected schemas; all nine checked shape sets match |
| [Exact text/code duplicates](analysis_v2/exact_text_code_duplicates.json) | 101 SHA-256-identical groups; a duplicate is not automatically dispensable evidence |
| [Backup contents](analysis_v2/backup_members.json) | ZIP member inventory without extraction; does not certify a complete backup |
| [Historical code recovery evidence](historical_code_locations.json) | Exact old metric/noise source hashes are available in the S8 backup; no files were extracted or restored |
| [External image library](analysis_v2/external_image_library.csv) | Separate metadata index for the linked Pictures/Cëaroi tree |

Paths below are relative to the project root, [C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding>). [rf1/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1>) means [v3_new_world/modeling/intermediates/rf1/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1>); [scripts/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts>) means [v3_new_world/modeling/scripts/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts>). These abbreviations describe actual locations, not proposed moves.

## Scope and confidence

The underlying project contains **132,407,442,063 logical bytes, about 123.31 GiB**, excluding this delivery and the runtime-package directory [ChatGPT/.python-packages](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/.python-packages>). That directory produced access-denied responses during discovery and is explicitly excluded; it is not project data. The linked Pictures tree adds **549 files / about 4.75 GiB**, counted separately. Directory allocation, compression, hard-link sharing and potential compressed archive sizes were not measured.

I read the requested starting documents, the governing physical prompt and workspace instructions, current and historical handoffs, S10 decisions/lessons, the major audit and reference indexes, and relevant producer/loader code. I inventoried every accessible project file, extracted document headings and Python ASTs, and inspected current array schemas and preservation records. This is **not** a line-by-line scientific audit of all 555 scripts, an image-by-image aesthetic review, or a new model run. No physics was recomputed and no dependencies were installed.

The first inventory encountered one Windows long-path image error; the second pass resolved it and reports zero traversal/AST errors. Generated catalogue files are excluded from the project totals. The inventory is a snapshot, not a live watcher.

## 1. Start here: authority, current state and objectives

| Resource | Use and status |
|---|---|
| [AUTHOR_RULINGS_2026-09-22_R71.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-22_R71.md>) | Latest adoption: lag + highs, upwelling experimental, approximately 4.5% desert accepted; actual adopted BW is 4.7% |
| [CEAROI_CURRENT_STATE_MANIFEST.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_CURRENT_STATE_MANIFEST.md>) | Sole official current-build pointer; select the explicit **CURRENT CLIMATE BASELINE (R71-2)** row, not older retained “current” rows |
| [CEAROI_S10_COMPLETE_RECORD_2026-09-22.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S10_COMPLETE_RECORD_2026-09-22.md>) | Best production guide and session synthesis; §2 model chain, §3 versions, §7 mistakes, §8 lessons, §10 remaining work |
| [CEAROI_S10_SESSION_RECORD_2026-09-22.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S10_SESSION_RECORD_2026-09-22.md>) | Verbatim decisions and appended chronology; earlier R69 baseline sections are historical within this live document |
| [AGENTS.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AGENTS.md>), [ChatGPT/AGENTS.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/AGENTS.md>) | Integrator/Codex ownership boundary and operating instructions |
| [AUTHOR_DECISION_QUEUE.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_DECISION_QUEUE.md>) | Author questions and resolutions; cross-check latest ruling because historical question text remains |
| [CEAROI_EXCEPTION_LEDGER.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_EXCEPTION_LEDGER.md>) | Authored exceptions that algorithms must preserve |
| [CEAROI_PROJECT_AND_GOALS.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_PROJECT_AND_GOALS.md>) | Retain the world/novel/game priorities, diegetic principle and audience standard; physical facts and progress are pre-redraw, and its “L9 biomes” conflicts with current “L9 storms; biomes L10+” |
| [modeling/cearoi_model/SCOPE_AND_STOPPING.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/SCOPE_AND_STOPPING.md>) | Useful explanation of modelling purpose and stopping discipline; its old metrics, convergence claims and baseline are historical, not transferable guarantees |
| [CEAROI_S10_PLAN_2026-09-22.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S10_PLAN_2026-09-22.md>) | Remaining work sequence: step 10 L8, then L9; step 11 delivery; step 12 marine detail, Titha and gazetteer |
| [CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md>) | Approved terrain/marine process and visual standard; implementation progress belongs in the current record |

The current accepted climate is **R71-2, freeze v15**: star 2.2194 L☉, greenhouse 1.065, reported mean 14.40 °C; A/B/C/D/E = 8.8/26.5/21.9/39.9/3.0% of dry land. These are adopted model outputs. They have **not** been promoted into climate canon; R52-5/R71 keep that as a later one-pass update. The model intentionally targets its greenhouse-derived mean; do not describe that mean as an unconstrained prediction.

## 2. Author canon and authored geographic inputs

| Resource | Role |
|---|---|
| [canon_final/00_INDEX_AND_REVIEW.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/canon_final/00_INDEX_AND_REVIEW.md>) and `01`–`06` narrative/refresher pairs | Reader-facing canon; check each head note and the latest rulings before using numbers. `03` remains provisionally invalid for old map-derived climate |
| [CEAROI_CANON_VALIDITY_AUDIT_2026-09-22.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_CANON_VALIDITY_AUDIT_2026-09-22.md>) | Provenance-based validity classification and later corrections; some opening text predates changes made during S10 |
| [AUTHOR_RULINGS_2026-09-18_R5.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-18_R5.md>) through [AUTHOR_RULINGS_2026-09-22_R71.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-22_R71.md>) | Cumulative authority, not disposable superseded notes. Later rulings replace particular decisions, not the whole preceding chain |
| [ChatGPT/AUTHOR_RULINGS_2026-09-18_R2.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/AUTHOR_RULINGS_2026-09-18_R2.md>), `R3.md`, `R4.md` | Earlier rulings are under ChatGPT, not root; R3 hill-art authority and R4 inner foothills still matter |
| [AUTHOR_GAZETTEER_TABLES.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_GAZETTEER_TABLES.md>), [AUTHOR_ISLAND_GAZETTEER.csv](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_ISLAND_GAZETTEER.csv>), [AUTHOR_ISLAND_GAZETTEER_v2.csv](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_ISLAND_GAZETTEER_v2.csv>) | Authored naming tables and original submissions; retain alongside ingested data |
| [rf1/island_gazetteer_authored_v3.json](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/island_gazetteer_authored_v3.json>), `island_ledger_20260920_v1.json` | Ingested names and stable island geometry/IDs |
| [rf1/l2_marine_registry_v2.json](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/l2_marine_registry_v2.json>) | Authored marine tectonic register; old L2 counts in legacy arrays are not current |
| [rf1/authored_drainage_v2.json](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/authored_drainage_v2.json>), `lp_rift_canyon_20260920_v1.npz`, `.json` | Corrected ET-61 route and authored Riftlands geometry; essential L8 constraints |
| [rf1/world_stitch_20260921_v1/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/world_stitch_20260921_v1>) | World ownership, elevations and water connectivity ledger; topology survives coarse rasterization |

R71's production ocean directory still says `exp_sth`. Preserve that name and its adoption history. Likewise an apparently obsolete bathymetry directory contains the **current frozen passage-contract report**.

## 3. References and method library

| Resource | Role / caution |
|---|---|
| [CEAROI_SOURCE_LIST.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_SOURCE_LIST.md>) | First stop for physical sources and previously checked scientific claims |
| [reference/CEAROI_PLANETARY_REFERENCE.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/reference/CEAROI_PLANETARY_REFERENCE.md>), [v3_new_world/CEAROI_V3_CONSTANTS.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/CEAROI_V3_CONSTANTS.md>) | Current planet/configuration references; newest rulings override retained historical paragraphs |
| [reference/CEAROI_WORLD_REFERENCE.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/reference/CEAROI_WORLD_REFERENCE.md>) | World and material-property reference; distinguish authored properties from invalidated map-derived quantities |
| [reference/CEAROI_ACTINOSOME_PHOTOBIOLOGY.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/reference/CEAROI_ACTINOSOME_PHOTOBIOLOGY.md>) | Special biology/photobiology reference |
| [reference/CEAROI_CONTEXT_FILE.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/reference/CEAROI_CONTEXT_FILE.md>), `CEAROI_WORLD_OUTLINE.md`, `CEAROI_DUAL_TRACK_SEPARATION.md` | Setting context and track boundaries; older physical summaries need reconciliation |
| [references/worldbuildingpasta-reference.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/references/worldbuildingpasta-reference.md>) | Physics/geology/worldbuilding source digest |
| [references/rollforfantasy-worldbuilding-reference.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/references/rollforfantasy-worldbuilding-reference.md>) | Map craft and drawing conventions |
| [reference/external/artifexian-worldbuilding-reference.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/reference/external/artifexian-worldbuilding-reference.md>), `madelinejames-worldbuilding-guide.md` | Existing source extracts; reuse them before fetching material again |
| [reference/external/worldanvil-cearoi-wiki.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/reference/external/worldanvil-cearoi-wiki.md>) | Author-world source, not an automatic override of later local rulings |
| [guidelines/00_INDEX.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/guidelines/00_INDEX.md>), `L0`–`L9` files, `L10plus_handoff.md`, `REFERENCES.md`, `SKILL_REVIEW.md` | Method library; numeric blocks and old memory pointers need a reconciliation pass before general-purpose reuse |
| [ChatGPT/CEAROI_WORLDANVIL_SOURCE_RECONCILIATION_2026-09-19.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/CEAROI_WORLDANVIL_SOURCE_RECONCILIATION_2026-09-19.md>) | Reconciliation evidence between external world description and local work |
| [ChatGPT/CEAROI_FEATURE_AND_DISTRICT_REFERENCE_CATALOGUE_2026-09-20.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/CEAROI_FEATURE_AND_DISTRICT_REFERENCE_CATALOGUE_2026-09-20.md>) | Feature types, district templates, regional combinations and review cases: the best existing reusable landform catalogue |
| [ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md>) | Adopted marine annex and stages A–G; future marine work still needs it |

Do not merge [reference/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/reference>) and [references/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/references>) by moving files yet. They currently separate internal/world reference from source digests imperfectly, and paths are cited widely. A catalogue can expose both as one reference shelf immediately.

## 4. Data: approved terrain and indispensable upstream support

| Data group | Actual locations and purpose |
|---|---|
| Final native heights | [rf1/heights_v15_20260921_v1/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/heights_v15_20260921_v1>) for LP; `heights_v14_20260921_v2/` for ET; `heights_v14_20260920_v1/` for the other nine. Retain reports, auxiliary masks and review plates with the arrays |
| Pre-detail source heights | [rf1/heights_v13_20260920_v3/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/heights_v13_20260920_v3>), `heights_v13_20260920_v4/` (Polnaria), `heights_v13_20260921_v5/` (ET). These older generations are inputs, not redundant final copies |
| Polar ancestry | [rf1/polnaria_20260918_v4/fit2/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/polnaria_20260918_v4/fit2>), `polnaria_20260918_v5/`, `polnaria_world_20260919_v3/`; `heights_v12_20260919_v4/` is still named by the polar-handoff producer |
| Registration/world mask | [rf1/c1/refit_drymatched_20260918/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918>), [rf1/c1/_world_land_red8.npy](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy>); keep authored island and registration evidence in the same branch |
| Extraction/corrections | [ChatGPT/physical_model/outputs/hill_art_v3_20260918_01/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/hill_art_v3_20260918_01>), `inner_foothills_v4_20260918_01/`; production height source names the resolved foothill generation |
| Range membership | [rf1/ranges_20260918_v3/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3>); authored whole stamps and range grouping |
| Partitions | [rf1/partition_20260920_v3/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/partition_20260920_v3>) plus Polnaria `partition_20260920_v4/` |
| Districts | [rf1/districts_20260920_v7/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/districts_20260920_v7>) through `v10/`: sparse per-sheet inheritance; keep the chain |
| Contracts | [rf1/boundary_contracts_20260920_v4.json](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/boundary_contracts_20260920_v4.json>), `detail_stage_freeze_20260921_v7.json` |
| Structure/drainage | [rf1/opstruct_20260920_v1/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/opstruct_20260920_v1>), `drainage_graph_20260920_v1/`, `drainage_graph_20260921_v2/`, `glacial_overlay_20260920_v1/` |
| Tested recipes/proofs | [rf1/detail_cases_20260920_v1/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/detail_cases_20260920_v1>), `detail_round2_20260920_v1/`, `marine_proofs_20260921_v1/` |
| Rechecks | `rf1/final_rechecks_20260921_v1/`; preserve with the accepted native heights and stitch |

## 5. Data and code: accepted climate chain

All generation directories below are under [rf1/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1>); all producers are under [scripts/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts>). The [full NPZ header inventory](analysis_v2/current_array_headers.json) records actual fields, dtype descriptors and shapes instead of guessing from filenames.

| Stage | Accepted data | Producer / guide |
|---|---|---|
| Geography | `world_stitch_20260921_v1/world_stitch_v1.npz` | `c1_world_stitch_v1.py` |
| Fractional dry/lake/ocean | `physics_mask_20260922_v1/physics_mask_v1.npz` | `c1_physics_mask_v1.py` |
| Bathymetry | `bathymetry_20260922_v7/bathymetry_v7.npz` | `c1_bathymetry_stageb_v7.py`, `c1_bathymetry_gates_v4.py` |
| Passage contracts | `bathymetry_20260921_v2/report.json` | Direct member of climate freeze v15; keep despite age |
| Polar handoff | `polnaria_world_20260919_v3/report.json` | `c1_polnaria_to_world_v3.py` |
| Winds | `l5_winds_20260922_v6/l5_winds_v6.npz` | `c1_l5_winds_v6.py`; lag + highs |
| Ocean circulation | `l4_ocean_20260922_v7_exp_sth/psi_annual.npz` | `c1_l4_ocean_repointed_v7.py`, flat mode |
| Thermocline/thermal core | `l4_thermal_core_20260922_v3_sth/thermal_core_v1.npz` | `c1_l4_thermal_core_v3.py`; adopted by R71 although not a named v15 freeze entry |
| Coupled climate | `l4_ocean_ebm_couple_20260922_v3_r69_sth/coupled_v1.npz` | `c1_l4_ocean_ebm_couple_v3.py` + `c1_l4_overflow_v2.py` + `c1_greenhouse_tunes_v1.py`; no upwelling |
| Seasonal air | `l4_air2d_20260922_v4_r69_sth/air2d_v1.npz` | `c1_l4_air2d_v4.py` |
| Precipitation | `l6_precip_20260922_v8_sth/l6_precip_v1.npz` | `c1_l6_precip_v8.py`; storm fraction 0.5 |
| Köppen | `l7_koppen_20260922_v3_sth/l7_koppen_v1.npz` | `c1_l7_koppen_v3.py`; correct duration/rate basis |
| Input lock | `climate_stage_freeze_20260922_v15.json` | `cearoi_climate_loader_v1.py`, `c1_climate_stage_freeze_v5.py` |
| Historical lag seed | `l4_air2d_20260922_v3_r69_w4/` and its R69 coupling ancestry | Winds-v6 report says its lag was derived from this earlier air generation; preserve for replay |

**Keep whole generation bundles:** arrays + report + run log + freeze references + diagnostics. A producer name is provenance, but not a frozen source-code closure. The consolidation proposal explains the missing checks.

## 6. Scripts, models and reusable libraries

| Group | What to keep and how to reuse it |
|---|---|
| Current modelling source | [v3_new_world/modeling/scripts/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts>); select by accepted producer and dependency graph, not largest version suffix |
| Terrain production | `l3_heights_v13_v1.py`, `l3_lp_repilot_v1.py`, `l3_detail_sheets_v1.py`, `l3_sil_craters_v1.py`, `c1_final_rechecks_v1.py`, stitch and mask producers |
| Geometry | `cearoi_metric_v1.py`, `cearoi_native_geom_v1.py`; shared metrics, frames, areas, transforms |
| Determinism/texture | `cearoi_seeds_v1.py`, `cearoi_noise_v1.py` |
| Terrain process | `cearoi_erosion_v4.py`, `cearoi_operators_v1.py`, `cearoi_f5_metrics_v1.py`, `cearoi_channels_v1.py`; preserve older modules that they still import |
| Data contracts | `cearoi_districts_loader_v1.py`, `cearoi_climate_loader_v1.py`, `cearoi_passages_v1.py` |
| Rendering/diagnostics | `cearoi_render_v1.py`, `c1_koppen_plate_v1.py`, `c1_air2d_plate_v1.py`, `c1_overflow_plate_v1.py`, `c1_ocean_north_read_v1.py` |
| Tests | Existing `test_cearoi_*`, `test_climate_loader_v1.py`, `test_island_rule_v1.py`, `test_passages_v1.py` in the current scripts folder; retain alongside the code versions they exercise |
| Legacy solved climate | [modeling/cearoi_model/scripts/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/scripts>), `data/`, `reports/`, `derivations/`, `VERSION_LOG.md`; method/defect archive, pre-redraw results |
| Legacy L8/L9 | **[modeling/scripts/13_l8_hydrology.py](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/scripts/13_l8_hydrology.py>), `18_l8_hydrology_c.py`, `14_l9_storms.py`**. These are outside `cearoi_model/scripts/`; prototypes with old geography and known runoff issues |
| v3 early climate/rendering | [v3_new_world/modeling/climate/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/climate>), `render/`; historical ports/renderers, not the current R71 climate solvers |
| Codex audits/helpers | [ChatGPT/physical_model/scripts/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/scripts>), `tests/`, `derivations/`, `outputs/`; audit evidence and extraction sources must remain discoverable |
| Patch history | [scripts/_s10_patchers/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/_s10_patchers>), `_superseded/c1_l4_overflow_v1_RECONSTRUCTED.py`; provenance, not a production API |

There is no requirement to combine every historical algorithm into one callable model. Consolidate the supported implementation and retain the other versions as traceable evidence and optional, clearly identified experiments.

## 7. Notes, audits, logs and handoffs

| Group | Key locations / use |
|---|---|
| Latest session | S10 complete record, session record, R52–R71, plan; newest appended decisions take precedence over earlier session summaries |
| Start-of-S10 debt | [CEAROI_S10_HANDOFF_2026-09-22.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S10_HANDOFF_2026-09-22.md>); valuable historical queue, but its hold and many repairs have been resolved since |
| S9 audit | [ChatGPT/CEAROI_S9_L3_L9_READINESS_AUDIT_2026-09-22.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/CEAROI_S9_L3_L9_READINESS_AUDIT_2026-09-22.md>) + [ChatGPT/physical_model/outputs/s9_audit_20260922_01/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/s9_audit_20260922_01>); use a finding-to-ruling crosswalk, not the original open list alone |
| Terrain audits | [ChatGPT/CEAROI_S5_AUDIT_2026-09-19.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/CEAROI_S5_AUDIT_2026-09-19.md>), `CEAROI_S7_READINESS_AUDIT_2026-09-20.md`, `CEAROI_DISTRICT_TRANSITION_READINESS_AUDIT_2026-09-20.md` and corresponding output bundles |
| Design/review | [ChatGPT/CEAROI_TERRAIN_DETAIL_COMPARISON_2026-09-20.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/CEAROI_TERRAIN_DETAIL_COMPARISON_2026-09-20.md>), `CEAROI_REFERENCE_FIRST_DETAIL_PROPOSAL_2026-09-20.md`, `CEAROI_MAP_INTENT_GUIDE_2026-09-19.md` |
| Reconciliations | [CEAROI_STAGE_A_RECONCILIATION_2026-09-21.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_STAGE_A_RECONCILIATION_2026-09-21.md>), [CEAROI_PLANET_BLOCK_RECONCILIATION_2026-09-22.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_PLANET_BLOCK_RECONCILIATION_2026-09-22.md>), [CEAROI_ORBIT_CALENDAR_FINDINGS_2026-09-22.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_ORBIT_CALENDAR_FINDINGS_2026-09-22.md>) |
| Science/prior work | [CEAROI_SCIENCE_ASSUMPTIONS_AUDIT_2026-09-22.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_SCIENCE_ASSUMPTIONS_AUDIT_2026-09-22.md>), [CEAROI_PRIOR_WORK_SURVEY_2026-09-22.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_PRIOR_WORK_SURVEY_2026-09-22.md>); read later rulings before adopting their original proposals |
| Current derivations | [v3_new_world/modeling/derivations/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/derivations>): 19 channels/roughness; 20–22 erosion repairs; 23 structure; 24 cases; 25 v14; 26 stitch; 27 marine proofs; 28–39 S10 configuration through highs |
| Earlier derivations | [modeling/derivations/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/derivations>), [modeling/cearoi_model/derivations/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/derivations>), [ChatGPT/physical_model/derivations/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/derivations>); preserve layer/version context |
| Logs/preservation | [v3_new_world/modeling/logs/s10_run_logs/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/logs/s10_run_logs>), per-generation `run.log`, `S10_PRESERVATION_MANIFEST_2026-09-22.json` |
| Earlier session history | Root S4–S9 handoffs/plans/state records; `modeling/HANDOFF*`, [modeling/cearoi_model/HANDOFF_2026-09-15.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/HANDOFF_2026-09-15.md>), [SESSION_HANDOFF.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/SESSION_HANDOFF.md>) |

## 8. Image sources, outputs and folios

| Location | Meaning |
|---|---|
| [Review/Cearoi reference images/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/Cearoi reference images>) | **44 project source/reference images**, including the flat world frame and authored sheet variants; source drawings outrank derived maps |
| [Review/3rd party Reference images/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images>) | **41 visual references**, retained with the feature/bathymetric catalogues; illustrations are not measured DEMs |
| [Review/overlays and ai output/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/overlays and ai output>) | **297 published review/output files**, including accepted and historical plates; folder membership alone is not approval |
| [ChatGPT/physical_model/outputs/reference_classification_20260920_01/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/reference_classification_20260920_01>) | Reference inventories, classifications, proxies and source snapshot |
| [ChatGPT/physical_model/outputs/bathymetry_reference_review_20260920_01/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/bathymetry_reference_review_20260920_01>) | Marine-reference inventory and supporting evidence |
| [v3_new_world/modeling/render/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/render>), per-generation image files | Generated map views and historical render machinery; some share names with superseded data |
| [Claude outputs/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Claude outputs>) | Older renders and duplicate documents; not an alternative current production folder |
| [C:/Users/Zakalwe/Pictures/Cëaroi/Claude output/](<C:/Users/Zakalwe/Pictures/Cëaroi/Claude output>) | Linked older map library named by [maps/README.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/maps/README.md>); current project source-art pointers now also use [Review/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review>) |
| [C:/Users/Zakalwe/Pictures/Cëaroi/](<C:/Users/Zakalwe/Pictures/Cëaroi>) other folders | Creatures, Entities, Events, Items - Vehicles, Maps for campaign, People, Places and original Illustrator files; separate creative source material, not climate archive candidates |

No separately named **folio** file or directory was found in the project inventory or Markdown search. The existing equivalents are the feature/district catalogue, marine annex, intent guide and review plate sets. A future regional folio should link an authored brief, feature IDs, reference images, current data/freeze, latest plate, accepted decisions and open issues. It should not copy mutable model values into another purported source of truth.

The [novel/manuscript/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/novel/manuscript>), [ttrpg/campaign-notes/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ttrpg/campaign-notes>), [ttrpg/stat-conversions/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ttrpg/stat-conversions>) and [wiki-notes/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/wiki-notes>) branches are empty in this snapshot. Their master prompts exist; retain the track boundaries.

## 9. Corrections to navigation and reproducibility claims

1. **Conflicting current labels.** The manifest retains R55 greenhouse, R69 “current baseline”, winds v3 and “hold still in force” text beside R71. Recommend an integrator-owned compact current section plus explicitly historical tables. The catalogue does not change authority.
2. **Terrain freeze drift.** Of 200 terrain-freeze members, 198 match and metric/noise code hashes differ. The changes correspond to the R53 radius and S10 periodic-noise work. This does not show the stored terrain arrays changed; it does mean the live code is no longer the old snapshot. **Both exact historical files were located and hash-verified inside the S8 backup**, so an isolated historical replay can recover them without rolling back the live libraries.
3. **S10 count drift in prose.** The complete record says 437 preserved files; the actual preservation manifest contains **444**, all matching. Use the manifest count and leave the historical prose identifiable.
4. **Climate guard scope.** All 15 v15 entries match; however, important direct reads and producer-code dependencies are outside that lock. See the consolidation proposal for exact source locations.
5. **Old reference numbers.** [guidelines/00_INDEX.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/guidelines/00_INDEX.md>) still has the retired radius/gravity and 200-miles-per-square statement. The project-goals and folder-structure documents retain old state/layer boundaries. Preserve their useful intent while proposing a source-of-record-linked update.

Recommended next action: adopt this catalogue as a navigation aid, reconcile those five issues through the integrator, then build a pinned replay wrapper before any physical archival move or scientific model change.
