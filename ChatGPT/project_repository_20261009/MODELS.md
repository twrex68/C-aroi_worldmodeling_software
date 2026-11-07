# Scientific models and current terrain pipeline

> **Historical state, 9 October 2026.** The runner and producer versions below were current on that date and are kept as a record. For the chain as it stands now, read the [LP production integration plan](<../world_model/LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md>) and the [production manifest](<../world_model/profiles/lp_production_manifest_v1.json>). In the manifest, `candidate_path` names a candidate producer; a candidate is not adopted by being listed. The [runner-binding extractor](<../world_model/tools/runner_bindings_v1.py>) compares those candidates with the producer files that appear in the runner's source. Its matches are static observations, not proof that a producer runs or is integrated. (Banner added 7 November 2026.)

The project uses numerical and procedural models, not a trained machine-learning model with one weights file. Reproducing an output requires its code closure, input generations, physical constants, seeds, parameters, environment and accepted authority. Git records the source and selected controls; the existing R73 provenance records describe generations.

This is a navigation/status guide as of 9 October 2026, not a new author ruling or a new production freeze. The [full source catalogue](<catalog/code_inventory.csv>) supplies hashes and CLI flags, and the [generation pointers](<catalog/generation_provenance_paths.csv>) locate saved provenance.

| Layer or family | Purpose and implementation | Governing/status record |
|---|---|---|
| Planetary/orbital constants | Radius, gravity, calendar, energy and relief constraints from reference/derivations; explicit planetary-year basis | Project goals, canon reference, physical master prompt and constants; no rescaling by Earth defaults |
| L1/L2 geography and structure | Sheet registration, land/water masks, mountain and hill extraction, range atlases, tectonic/marine anchors | R5 onward; authored map precedence; geography bindings remain valuable |
| L3 terrain and LEM | Uplift field, terrain families, evolution kernels, envelope fitting, seams, glacial/plains carving and drainage conditioning | S12 candidates are historical baselines; S13 rebuild remains unaccepted |
| World islands/stitch | Farhold geometry, special island profiles and world-grid assembly | F81 and base stitch exist; final stitch depends on rebuilt terrain |
| Fjord/marine bed | Authored compositions, receiving-water depths, separate bed/open-water output, shelf/trench/reef operators | R117/R120/R136 onward; final authored-control-to-bed handoff needs proof |
| L4 ocean | Inherited Stommel/Godfrey circulation, bathymetric/form-drag extensions, SST/heat transport and coupling | Prior-work survey and S10 completion record; inspect freeze before reuse |
| Thermal/temperature | EBM, land seasonal response, 2-D transport, ocean coupling and snow-albedo experiments | S10 approved baseline and explicitly separate experiments |
| L5 winds | Circulation/wind and seasonal-lag models; source family `c1_l5_winds_*` | Versioned historical experiments exist; use the chosen freeze, not greatest suffix |
| L6 precipitation | Moisture transport, precipitation and monsoon-related operators | Prescribed combined update follows accepted terrain/bathymetry |
| L7 Köppen | Climate classification from its matched temperature/precipitation inputs | Historical classifications stand as historical results |
| L8 hydrology | Water balance, lake balance, drainage graphs, accumulation/discharge and continent routing | All indexed S13 basins have design dispositions; rebuilt physical outlets remain |
| L9/final physical delivery | Storm/seasonal susceptibility and comfort diagnostics, GIS layers, map styles and globe/overlays | Finish line remains downstream of accepted physical layers; biomes and biological/cultural authorship belong to L10+ |

The actual climate loader `cearoi_climate_loader_v1.py` points to `climate_stage_freeze_20260922_v16.json`; experiments can explicitly choose another freeze. Preserve that distinction. The September 15 goals document's old L8 status is historical. Use the [S10 completion record](<../../CEAROI_S10_COMPLETE_RECORD_2026-09-23.md>) and later rulings for subsequent work.

The intended terrain sequence is field → LEM → seam → glacial → plains → interiors/constraints → final conditioning/QA, with fjord opening, marine work and assembly ordered by the effective plan. Exact stage order and representation must be reconciled before a production run; this repository setup does not implement that integration.

| Component under `v3_new_world/modeling/scripts/` | Inspected or recorded state | What that state does not prove |
|---|---|---|
| `l3_uplift_field_v25.py` | Installed D47 base/summit correction | A rebuilt sheet passing H13 |
| `l3_mountain_lem_v43.py` | Installed corresponding driver correction | Final terrain acceptance |
| `l3_seam_grade_v7.py` | Installed seam correction | Global continuity on every rebuilt sheet |
| `l3_glacial_v10.py` | Installed multi-feature control keys and fast KT batch preview | Final submerged beds, new-domain preservation and downstream routing |
| `l3_plains_stage_v9.py` | Medium-update producer; extra destriping/band flags recorded as unused | Authority to turn those flags on |
| `l3_mountain_interiors_v11.py` | Installed medium-update interiors | Compatibility with all new controls in a final rebuild |
| `l3_fjord_extension_v1.py` | Separate fjord-bed output; older general mouth-depth contract | Carry of the new per-feature depths and junction controls |
| `c1_s12_medium_chain_v3.py` | Existing runner still names C23, D41, seam6, glacial5 | Integration of C25/D43/seam7/glacial10 |
| `s13_complete_v1.py` | Completion helper exists | Every runner requiring its records |
| `c1_terrain_routing_qa_v4.py`, `c1_s13_moat_check_v1.py` | QA tools available | Final numerical or visual acceptance merely from installation |
| `cearoi_provenance_v1.py`, `c1_tracked_run_v2.py` | R73 source/input/output provenance infrastructure | A semantically correct result just because provenance is present |

Known blockers are described in the [execution assessment](<../project_execution_assessment_20261009/ASSESSMENT.md>): bed/water handoff, domain restore, locality/junction validation and production-chain integration. Preserve withdrawn erodibility bands as historical code, with withdrawal explicit. Do not use the baseline Git tag as a model release.

Implementation has advanced in the [portable foundation](<../world_model/README.md>): typed contracts, byte-verified references, strict completion and checkpoint/Windows supervision have bounded evidence. A read-only audit binds 184 immediate/implicit terrain/mask/historical-hydrology references, including exact cold relocations. Legacy numerical operators and the medium runner remain unmigrated. The [current handoff](<../world_model/HANDOFF_RUN_CONTROL.md>) records remaining closure, runtime diagnosis and actual model/app/reboot proof.

States used going forward: **historical**, **installed**, **staged control**, **previewed**, **integrated**, **numerically verified**, **visually accepted**, **superseded/withdrawn**. These are separate claims. Every model promotion should name its Git commit, R73 generation IDs, actual acceptance files and author sign-off where required.
