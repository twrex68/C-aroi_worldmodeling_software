# Generation registry 20261001 v8

Created 2026-10-01T15:28:47 by `c1_generation_registry_v5.py` (R73-1). Full data: `GENERATION_REGISTRY_20261001_v8.json`; every file's hash: `FILE_INVENTORY_20261001_v8.json`; every code version: `CODE_INDEX_20261001_v8.json` + `code_store/`.

**32,124 files, 503.30 GiB; 1377 generations.** Current freezes: `climate_stage_freeze_20260922_v16.json`, `detail_stage_freeze_20260921_v7.json`.

| provenance grade | generations |
|---|---:|
| A | 756 |
| B | 171 |
| C | 342 |
| D | 102 |
| - | 6 |

A = producer + authority + inputs DECLARED in the generation's own metadata; B = producer and authority known (some inferred); C = only a candidate producer or authority; D = nothing; - = solver checkpoint.

| status | generations |
|---|---:|
| working / historical | 1224 |
| experiment | 41 |
| PRODUCTION | 37 |
| PRODUCTION LINEAGE | 30 |
| replay evidence | 14 |
| archived | 12 |
| frozen input of historical freeze(s) | 8 |
| checkpoint | 6 |
| superseded | 5 |

| class | files | GiB |
|---|---:|---:|
| backup | 9 | 0.00 |
| canon | 24 | 0.00 |
| code | 952 | 0.02 |
| codex-side (read-only here) | 5,836 | 2.30 |
| docs | 14 | 0.00 |
| docs:layers | 11 | 0.00 |
| docs:prompts | 9 | 0.00 |
| docs:root | 160 | 0.00 |
| legacy:archive | 110 | 0.23 |
| legacy:modeling | 660 | 6.69 |
| produced:archive-plan | 5 | 0.00 |
| produced:claude-outputs | 86 | 0.05 |
| produced:climate | 27 | 0.00 |
| produced:data | 22,497 | 486.72 |
| produced:derivation | 40 | 0.00 |
| produced:layer | 61 | 0.04 |
| produced:log | 150 | 0.00 |
| produced:other | 15 | 0.00 |
| produced:release | 23 | 0.00 |
| produced:render | 70 | 0.56 |
| produced:working | 2 | 0.02 |
| source:author-art-and-review | 1,162 | 1.61 |
| source:maps | 1 | 0.00 |
| source:reference | 200 | 5.05 |

## Generations

| id | kind | status | grade | producer | authority | files | MiB |
|---|---|---|---|---|---|---:|---:|
| `_ckpt_l4_air2d_20260922_v4_rp1` | rf1-dir | checkpoint (solver scratch) | - | — | — | 16 | 105.1 |
| `_ckpt_l4_air2d_20260922_v4_rp1_FAULTED_run2` | rf1-dir | checkpoint (solver scratch) | - | — | — | 10 | 65.7 |
| `_ckpt_l4_air2d_20260924_v5_p2c` | rf1-dir | checkpoint (solver scratch) | - | — | — | 16 | 105.1 |
| `_ckpt_l4_air2d_20260924_v5_p2c_loop` | rf1-dir | checkpoint (solver scratch) | - | — | — | 16 | 105.1 |
| `_ckpt_l4_air2d_20260924_v5_p2c_null` | rf1-dir | checkpoint (solver scratch) | - | — | — | 16 | 105.1 |
| `_ckpt_l6_recycling_diag_20260924_v1_p2b` | rf1-dir | checkpoint (solver scratch) | - | — | — | 16 | 105.1 |
| `_pre-rerun` | rf1-dir | superseded (kept) | C | ? b2_finalize_v6.sh, 12_l7_koppen.py | — | 7 | 5.5 |
| `_superseded_v7_tests` | rf1-dir | superseded (kept) | C | c1_l4_ocean_repointed_v7.py | — | 3 | 5.0 |
| `author_circles_20260925_v1_kal_ushar` | rf1-dir | working / historical | A | c1_author_circles_extract_v1.py | R90-5 | 4 | 0.6 |
| `b1` | rf1-dir | archived: verified copy on F:\Cearoi_cold_archive\S10_R72 (R | C | ? l3_world_island_layout_v3.py, 14_l3_mountain_lem_v33.py | — | 679 | 38819.1 |
| `bathymetry_20260921_v1` | rf1-dir | working / historical | A | c1_bathymetry_stageb_v1.py | R30 annex stage B; R43-2/R43-3 (targets), R45-1 (trench siting), R42-1 | 2 | 1.6 |
| `bathymetry_20260921_v2` | rf1-dir | PRODUCTION (in the current freeze: climate_stage_freeze_2026 | A | c1_bathymetry_stageb_v2.py | R30 annex stage B; R43-2/R43-3 (targets), R45-1 (trench siting), R42-1 | 3 | 1.6 |
| `bathymetry_20260921_v3` | rf1-dir | working / historical | A | c1_bathymetry_stageb_v3.py | R30 annex stage B; R43-2/R43-3 (targets), R45-1 (trench siting), R42-1 | 2 | 1.5 |
| `bathymetry_20260921_v4` | rf1-dir | working / historical | A | c1_bathymetry_stageb_v4.py | R30 annex stage B; R43-2/R43-3 (targets), R45-1 (trench siting), R42-1 | 3 | 1.6 |
| `bathymetry_20260921_v5` | rf1-dir | working / historical | A | c1_bathymetry_stageb_v5.py | R30 annex stage B; R43-2/R43-3 (targets), R45-1 (trench siting), R42-1 | 4 | 1.7 |
| `bathymetry_20260922_v6` | rf1-dir | working / historical | A | c1_bathymetry_stageb_v6.py | R30 annex stage B; R43-2/R43-3 (targets), R45-1 (trench siting), R42-1 | 3 | 2.0 |
| `bathymetry_20260922_v7` | rf1-dir | PRODUCTION (in the current freeze: climate_stage_freeze_2026 | A | c1_bathymetry_stageb_v7.py | R30 annex stage B; R43-2/R43-3 (targets), R45-1 (trench siting), R42-1 | 4 | 2.0 |
| `bathymetry_20260922_v8_exp_ridge` | rf1-dir | experiment | A | c1_bathymetry_ridge_exp_v1.py | R66-6: D08 ridge experiment (author: finish the physics) | 2 | 3.6 |
| `c1` | rf1-dir | PRODUCTION LINEAGE (upstream of island_ledger_20260920_v1) | C | ? 16_l3_uplift_field_v21.py, l3_uplift_field_v20.py | AUTHOR_RULINGS_2026-09-18_R5.md R5-4 | 112 | 15.3 |
| `calibration_20260919_v1` | rf1-dir | working / historical | C | calibration_figure_v1.py | — | 2 | 0.3 |
| `carve_windows_20260924_v1_FAILED_a1` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `carve_windows_20260924_v1a` | rf1-dir | working / historical | B | l3_carve_windows_v1.py | R82-1..4, R83, ADQ-55 | 9 | 70.1 |
| `carve_windows_20260924_v1a_FAILED_a1` | rf1-dir | working / historical | D | — | — | 3 | 32.0 |
| `carve_windows_20260924_v1b` | rf1-dir | working / historical | B | l3_carve_windows_v1.py | R82-1..4, R83, ADQ-55 | 31 | 347.5 |
| `carve_windows_20260924_v2a` | rf1-dir | working / historical | B | l3_carve_windows_v2.py | R82-1..4, R83, ADQ-55 | 37 | 417.1 |
| `carve_windows_20260924_v3a` | rf1-dir | working / historical | B | l3_carve_windows_v3.py | R82-1..4, R83, ADQ-55 | 37 | 414.8 |
| `carve_windows_20260924_v4a` | rf1-dir | working / historical | B | l3_carve_windows_v4.py | R82-1..4, R83, ADQ-55 | 37 | 415.3 |
| `carve_windows_20260924_v4p3` | rf1-dir | working / historical | B | l3_carve_windows_v4.py | R82-1..4, R83, ADQ-55 | 25 | 276.6 |
| `carve_windows_20260924_v5r` | rf1-dir | working / historical | B | l3_carve_windows_v5.py | R82-1..4, R83, ADQ-55 | 9 | 69.1 |
| `channels_lp_preview_20260919_v1` | rf1-dir | working / historical | C | channels_lp_preview_v1.py | — | 2 | 0.1 |
| `channels_lp_preview_20260919_v2` | rf1-dir | working / historical | C | channels_lp_preview_v1.py | — | 2 | 0.1 |
| `channels_lp_preview_20260919_v3` | rf1-dir | working / historical | C | channels_lp_preview_v1.py | — | 2 | 0.1 |
| `channels_lp_preview_20260919_v4` | rf1-dir | working / historical | C | channels_lp_preview_v1.py | — | 2 | 0.1 |
| `channels_lp_preview_20260919_v5` | rf1-dir | working / historical | C | channels_lp_preview_v1.py | — | 2 | 0.1 |
| `channels_lp_preview_20260919_v6` | rf1-dir | working / historical | C | channels_lp_preview_v1.py | — | 2 | 0.1 |
| `dem_anchors_20260924_v1` | rf1-dir | working / historical | A | c1_dem_anchors_v1.py | R85-1 (ADQ-81 a); architecture §A | 3 | 2.2 |
| `detail_cases_20260920_v1` | rf1-dir | working / historical | B | l3_detail_cases_v1.py | rev-2 steps 4-5 (R29-2 full A/B/C on six cases); R32-2 joins-in-crop;  | 38 | 273.3 |
| `detail_round2_20260920_v1` | rf1-dir | working / historical | B | l3_detail_round2_v1.py | R36 (A carries; per-case corrections) | 18 | 88.1 |
| `diag` | rf1-dir | working / historical | C | ? c1_l5_winds_v9.py, c1_l5_winds_v10.py | — | 49 | 15.6 |
| `district_targets_20260924_v1` | rf1-dir | working / historical | B | l3_district_targets_v1.py | R82-2 | 14 | 0.7 |
| `district_targets_20260924_v1_FAILED_a1` | rf1-dir | working / historical | D | — | — | 0 | 0.0 |
| `district_targets_20260924_v2` | rf1-dir | working / historical | B | l3_district_targets_v2.py | R82-2 | 14 | 0.7 |
| `districts_20260920_v1` | rf1-dir | PRODUCTION LINEAGE (upstream of districts_20260920_v9) | B | l3_districts_v1.py | R29-1; catalogue CEAROI_FEATURE_AND_DISTRICT_REFERENCE_CATALOGUE_2026- | 33 | 1.0 |
| `districts_20260920_v10` | rf1-dir | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_districts_v10_v1.py | R32 (DT audit adopted): mapping repairs DT-02/06/07/08/09 on the v6 au | 21 | 1.1 |
| `districts_20260920_v2` | rf1-dir | PRODUCTION LINEAGE (upstream of districts_20260920_v9) | B | l3_districts_v2.py | R31 (corrections rd 1 + variety/subdivision/transitional directives);  | 33 | 1.3 |
| `districts_20260920_v3` | rf1-dir | PRODUCTION LINEAGE (upstream of districts_20260920_v9) | B | l3_districts_v2.py | R31 (corrections rd 1 + variety/subdivision/transitional directives);  | 33 | 1.3 |
| `districts_20260920_v4` | rf1-dir | PRODUCTION LINEAGE (upstream of districts_20260920_v9) | B | l3_districts_v2.py | R31 rounds 1-3 (corrections, variety/subdivision/transitionals, basin- | 33 | 1.3 |
| `districts_20260920_v5` | rf1-dir | PRODUCTION LINEAGE (upstream of districts_20260920_v9) | B | l3_districts_v2.py | R31 rounds 1-3 (corrections, variety/subdivision/transitionals, basin- | 33 | 1.3 |
| `districts_20260920_v6` | rf1-dir | PRODUCTION LINEAGE (upstream of districts_20260920_v9) | B | l3_districts_v2.py | R31 rounds 1-3 (corrections, variety/subdivision/transitionals, basin- | 33 | 1.3 |
| `districts_20260920_v7` | rf1-dir | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_districts_v7_components_v1.py | R32 (DT audit adopted): mapping repairs DT-02/06/07/08/09 on the v6 au | 56 | 3.4 |
| `districts_20260920_v8` | rf1-dir | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_districts_v8_v1.py | R32 (DT audit adopted): mapping repairs DT-02/06/07/08/09 on the v6 au | 4 | 0.1 |
| `districts_20260920_v9` | rf1-dir | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_districts_v9_v1.py | R32 (DT audit adopted): mapping repairs DT-02/06/07/08/09 on the v6 au | 3 | 0.2 |
| `districts_20261001_v11` | rf1-dir | working / historical | B | l3_world_island_districts_v1.py | Stage H (R107-4/6/9): districts from the authored zones | 3 | 0.0 |
| `drainage_graph_20260920_v1` | rf1-dir | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_drainage_graph_v1.py | Phase 4 (R32-2/R34-2): extracted from the frozen v13 reaches + partiti | 22 | 0.3 |
| `drainage_graph_20260921_v2` | rf1-dir | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_drainage_graph_v1.py | Phase 4 (R32-2/R34-2): extracted from the frozen v13 reaches + partiti | 2 | 0.0 |
| `drainage_graph_20260923_v3` | rf1-dir | working / historical | B | c1_l8_lp_graph_v1.py | R74-4, R77-1 | 2 | 0.0 |
| `drainage_integrity_20260926_v1_ela_tarem` | rf1-dir | working / historical | A | l3_drainage_integrity_v2.py | the fidelity specification point 8; R80-2; R12 | 8 | 806.5 |
| `drainage_integrity_20260926_v2_ela_tarem` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8 | 8 | 806.5 |
| `drainage_integrity_20260926_v3_ela_tarem` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8 | 8 | 806.5 |
| `drainage_integrity_20260926_v4_ela_tarem` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8 | 8 | 806.5 |
| `drainage_integrity_20260926_v5_ela_tarem` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8 | 8 | 806.5 |
| `drainage_integrity_20260926_v5_lp` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8 | 8 | 1242.9 |
| `drainage_integrity_20260926_v6_ela_tarem` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8 | 8 | 806.5 |
| `drainage_integrity_20260926_v6_lp` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8 | 8 | 1242.9 |
| `drainage_integrity_20260926_v7_ela_tarem` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8 | 8 | 806.5 |
| `drainage_integrity_20260926_v7_lp` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8 | 8 | 1242.9 |
| `drainage_integrity_20260927_v1_arisca_ulthwain` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 775.0 |
| `drainage_integrity_20260927_v1_kal_torith` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1114.4 |
| `drainage_integrity_20260927_v1_kethara` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1338.5 |
| `drainage_integrity_20260927_v1_lp` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8 | 8 | 1242.9 |
| `drainage_integrity_20260927_v1_sironia` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1344.6 |
| `drainage_integrity_20260927_v2_ela_tarem` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 806.5 |
| `drainage_integrity_20260927_v2_kethara` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1338.5 |
| `drainage_integrity_20260927_v2_lp` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1242.9 |
| `drainage_integrity_20260929_r1_arisca_ulthwain` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 775.0 |
| `drainage_integrity_20260929_r1_ela_tarem` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 806.5 |
| `drainage_integrity_20260929_r1_kal_torith` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1114.5 |
| `drainage_integrity_20260929_r1_kethara` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1338.5 |
| `drainage_integrity_20260929_r1_lp` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1242.9 |
| `drainage_integrity_20260929_r1_sironia` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1344.6 |
| `drainage_integrity_20260929_v1_alturasia` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1327.4 |
| `drainage_integrity_20260929_v1_kal_ushar` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 896.4 |
| `drainage_integrity_20260929_v1_karas_guran` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1110.8 |
| `drainage_integrity_20260929_v1_maris` | rf1-dir | working / historical | A | l3_drainage_integrity_v3.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1344.8 |
| `drainage_integrity_20260929_v1_polnaria` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1344.2 |
| `drainage_integrity_20261001_c1_alturasia` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1327.4 |
| `drainage_integrity_20261001_c1_arisca_ulthwain` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 775.0 |
| `drainage_integrity_20261001_c1_ela_tarem` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 806.5 |
| `drainage_integrity_20261001_c1_kal_ushar` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 896.4 |
| `drainage_integrity_20261001_c1_lp` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1242.9 |
| `drainage_integrity_20261001_c1_maris` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1344.8 |
| `drainage_integrity_20261001_c2_alturasia` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1327.4 |
| `drainage_integrity_20261001_c2_arisca_ulthwain` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 775.0 |
| `drainage_integrity_20261001_c2_ela_tarem` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 806.5 |
| `drainage_integrity_20261001_c2_kal_torith` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1114.5 |
| `drainage_integrity_20261001_c2_lp` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1242.9 |
| `drainage_integrity_20261001_r2_karas_guran` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1110.8 |
| `drainage_integrity_20261001_r2_kethara` | rf1-dir | working / historical | A | l3_drainage_integrity_v4.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) / R | 8 | 1338.5 |
| `drainage_integrity_20261001_v2_farhold_group` | rf1-dir | working / historical | A | l3_drainage_integrity_v5.py | the fidelity specification point 8; R80-2; R12; R15-8; ADQ-109 (a) | 8 | 152.3 |
| `erosion_lp_pilot_20260920_v1` | rf1-dir | working / historical | A | l3_erosion_pilot_lp_v1.py | R24 moderate + R27 GO; engine derivation 20; calibration erosion_calib | 8 | 241.2 |
| `erosion_v5_null_lp_20260924_v1` | rf1-dir | working / historical | B | c1_erosion_v5_null_lp_v1.py | R85-3 (architecture §B) | 2 | 0.0 |
| `etopo2022_windows_20260924_v1` | rf1-dir | working / historical | B | c1_etopo_windows_v1.py | R85-1 (ADQ-81 a) | 18 | 13.3 |
| `fjord_regions_20260926_v1_lp` | rf1-dir | working / historical | B | c1_fjord_regions_v1.py | R94, R95 (fjord coasts) | 4 | 12.5 |
| `fjord_regions_20260926_v2_lp` | rf1-dir | working / historical | A | c1_fjord_regions_v3.py | R103-1 (ADQ-124 a: LP-3 is fjordland high country); R94; R100-2 (the C | 4 | 13.0 |
| `fjord_regions_20260927_v1_arisca_ulthwain` | rf1-dir | working / historical | B | c1_fjord_regions_v3.py | R94, R95 (every fjord-indicated coast), R89-2/R90-3 (Kethara's zone),  | 4 | 0.7 |
| `fjord_regions_20260927_v1_kal_torith` | rf1-dir | working / historical | B | c1_fjord_regions_v3.py | R94, R95 (every fjord-indicated coast), R89-2/R90-3 (Kethara's zone),  | 4 | 5.0 |
| `fjord_regions_20260927_v1_kethara` | rf1-dir | working / historical | A | c1_fjord_regions_v3.py | R94, R95 (every fjord-indicated coast), R89-2/R90-3 (Kethara's zone),  | 4 | 8.7 |
| `fjord_zone_20260925_v1_kethara` | rf1-dir | working / historical | B | c1_fjord_zone_v1.py | R89-2, R90-3 | 4 | 0.5 |
| `glacial_20260925_v1_lp` | rf1-dir | working / historical | A | l3_glacial_v1.py | ADQ-83 (a) (R85); ADQ-98 GO; the author 2026-09-25 'build full sheet,  | 6 | 296.3 |
| `glacial_20260925_v2_ela_tarem` | rf1-dir | working / historical | A | l3_glacial_v1.py | ADQ-83 (a) (R85); ADQ-98 GO; the author 2026-09-25 'build full sheet,  | 6 | 192.7 |
| `glacial_20260925_v2_lp` | rf1-dir | working / historical | A | l3_glacial_v1.py | ADQ-83 (a) (R85); ADQ-98 GO; the author 2026-09-25 'build full sheet,  | 6 | 296.3 |
| `glacial_20260925_v3_ela_tarem` | rf1-dir | working / historical | A | l3_glacial_v1.py | ADQ-83 (a) (R85); ADQ-98 GO; the author 2026-09-25 'build full sheet,  | 6 | 192.7 |
| `glacial_20260926_v1_ela_tarem` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2 (trough lakes infilled); R94 | 6 | 192.5 |
| `glacial_20260926_v2_ela_tarem` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2 | 6 | 192.4 |
| `glacial_20260926_v3_ela_tarem` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2 | 6 | 192.4 |
| `glacial_20260926_v4_ela_tarem` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2 | 6 | 192.4 |
| `glacial_20260926_v4_lp` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2 (trough lakes infilled); R94 | 6 | 296.9 |
| `glacial_20260926_v5_ela_tarem` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2 | 6 | 192.4 |
| `glacial_20260926_v5_lp` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2 (trough lakes infilled); R94 | 6 | 296.9 |
| `glacial_20260926_v6_ela_tarem` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2 | 6 | 192.5 |
| `glacial_20260926_v6_lp` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2 (trough lakes infilled); R94 | 6 | 296.9 |
| `glacial_20260926_v7_ela_tarem` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2 | 6 | 192.5 |
| `glacial_20260926_v7_lp` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2 (trough lakes infilled); R94 | 6 | 296.9 |
| `glacial_20260927_v1_arisca_ulthwain` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 184.7 |
| `glacial_20260927_v1_kal_torith` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 265.8 |
| `glacial_20260927_v1_kethara` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 319.3 |
| `glacial_20260927_v1_lp` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2 (trough lakes infilled); R94 | 6 | 296.9 |
| `glacial_20260927_v1_sironia` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 320.7 |
| `glacial_20260927_v2_ela_tarem` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 192.5 |
| `glacial_20260927_v2_kethara` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 319.3 |
| `glacial_20260927_v2_lp` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 296.9 |
| `glacial_20260929_r1_arisca_ulthwain` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 184.7 |
| `glacial_20260929_r1_ela_tarem` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 192.5 |
| `glacial_20260929_r1_kal_torith` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 266.5 |
| `glacial_20260929_r1_kethara` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 319.4 |
| `glacial_20260929_r1_lp` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 296.9 |
| `glacial_20260929_r1_sironia` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 320.8 |
| `glacial_20260929_v1_alturasia` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 316.4 |
| `glacial_20260929_v1_kal_ushar` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 213.7 |
| `glacial_20260929_v1_karas_guran` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 264.9 |
| `glacial_20260929_v1_maris` | rf1-dir | working / historical | A | l3_glacial_v2.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 321.1 |
| `glacial_20260929_v1_polnaria` | rf1-dir | working / historical | A | l3_glacial_v3.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 320.6 |
| `glacial_20261001_r2_karas_guran` | rf1-dir | working / historical | A | l3_glacial_v3.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 264.9 |
| `glacial_20261001_r2_kethara` | rf1-dir | working / historical | A | l3_glacial_v3.py | ADQ-83 (a) (R85); R93-2; R94 | 6 | 319.4 |
| `glacial_20261001_v2_farhold_group` | rf1-dir | working / historical | A | l3_glacial_v5.py | ADQ-83 (a) (R85); R93-2; R107-12 (Titha's summit: the snowline rule);  | 6 | 36.4 |
| `glacial_overlay_20260920_v1` | rf1-dir | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_glacial_overlay_v1.py | R33-1 (ADQ-17 option c accepted); v7 corrected record-level selection  | 13 | 0.0 |
| `greenhouse_tunes_20260922_v1` | rf1-dir | working / historical | B | c1_greenhouse_tunes_v1.py | author 2026-09-22: 'run those and 1.1 so we settle at the right temper | 1 | 0.0 |
| `heights_r7_20260918` | rf1-dir | archived: verified copy on F:\Cearoi_cold_archive\S10_R72 (R | B | l3_heights_r7_v1.py | AUTHOR_RULINGS_2026-09-18_R7.md; derivation 11 relations; R6-1 for Pol | 3 | 518.6 |
| `heights_r7_20260918_v10` | rf1-dir | archived: verified copy on F:\Cearoi_cold_archive\S10_R72 (R | B | l3_heights_r7_v1.py | AUTHOR_RULINGS_2026-09-18_R7.md; derivation 11 relations; R6-1 for Pol | 36 | 5094.3 |
| `heights_r7_20260918_v11` | rf1-dir | archived: verified copy on F:\Cearoi_cold_archive\S10_R72 (R | B | l3_heights_r7_v1.py | AUTHOR_RULINGS_2026-09-18_R7.md; derivation 11 relations; R6-1 for Pol | 36 | 5094.3 |
| `heights_r7_20260918_v2` | rf1-dir | archived: verified copy on F:\Cearoi_cold_archive\S10_R72 (R | B | l3_heights_r7_v1.py | AUTHOR_RULINGS_2026-09-18_R7.md; derivation 11 relations; R6-1 for Pol | 33 | 5091.4 |
| `heights_r7_20260918_v3` | rf1-dir | archived: verified copy on F:\Cearoi_cold_archive\S10_R72 (R | B | l3_heights_r7_v1.py | AUTHOR_RULINGS_2026-09-18_R7.md; derivation 11 relations; R6-1 for Pol | 18 | 3131.2 |
| `heights_r7_20260918_v4` | rf1-dir | archived: verified copy on F:\Cearoi_cold_archive\S10_R72 (R | B | l3_heights_r7_v1.py | AUTHOR_RULINGS_2026-09-18_R7.md; derivation 11 relations; R6-1 for Pol | 12 | 2069.4 |
| `heights_r7_20260918_v5` | rf1-dir | archived: verified copy on F:\Cearoi_cold_archive\S10_R72 (R | B | l3_heights_r7_v1.py | AUTHOR_RULINGS_2026-09-18_R7.md; derivation 11 relations; R6-1 for Pol | 35 | 5093.1 |
| `heights_r7_20260918_v6` | rf1-dir | archived: verified copy on F:\Cearoi_cold_archive\S10_R72 (R | B | l3_heights_r7_v1.py | AUTHOR_RULINGS_2026-09-18_R7.md; derivation 11 relations; R6-1 for Pol | 35 | 5093.1 |
| `heights_r7_20260918_v7` | rf1-dir | archived: verified copy on F:\Cearoi_cold_archive\S10_R72 (R | B | l3_heights_r7_v1.py | AUTHOR_RULINGS_2026-09-18_R7.md; derivation 11 relations; R6-1 for Pol | 36 | 5093.7 |
| `heights_r7_20260918_v8` | rf1-dir | archived: verified copy on F:\Cearoi_cold_archive\S10_R72 (R | B | l3_heights_r7_v1.py | AUTHOR_RULINGS_2026-09-18_R7.md; derivation 11 relations; R6-1 for Pol | 36 | 5092.9 |
| `heights_r7_20260918_v9` | rf1-dir | archived: verified copy on F:\Cearoi_cold_archive\S10_R72 (R | B | l3_heights_r7_v1.py | AUTHOR_RULINGS_2026-09-18_R7.md; derivation 11 relations; R6-1 for Pol | 37 | 5094.6 |
| `heights_v12_20260919_v1` | rf1-dir | working / historical | B | l3_heights_v12_v1.py | R20 (approved calibration rev 2); R18/R19; partition_20260919_v1; metr | 45 | 2625.7 |
| `heights_v12_20260919_v2` | rf1-dir | working / historical | B | l3_heights_v12_v1.py | R20 (approved calibration rev 2); R18/R19; partition_20260919_v1; metr | 45 | 2625.7 |
| `heights_v12_20260919_v3` | rf1-dir | working / historical | B | l3_heights_v12_v1.py | R20 (approved calibration rev 2); R18/R19; partition_20260919_v1; metr | 45 | 2622.9 |
| `heights_v12_20260919_v4` | rf1-dir | PRODUCTION LINEAGE (upstream of polnaria_world_20260919_v3) | B | l3_heights_v12_v1.py | R20 (approved calibration rev 2); R18/R19; partition_20260919_v2; metr | 45 | 2621.9 |
| `heights_v13_20260919_v1` | rf1-dir | working / historical | B | l3_heights_v13_v1.py | R25-1 (S7 audit adopted) on R20 calibration; R25-4 channels (+author a | 3 | 283.0 |
| `heights_v13_20260919_v2` | rf1-dir | working / historical | B | l3_heights_v13_v1.py | R25-1 (S7 audit adopted) on R20 calibration; R25-4 channels (+author a | 7 | 285.3 |
| `heights_v13_20260920_v3` | rf1-dir | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | B | l3_heights_v13_v1.py | R25-1 (S7 audit adopted) on R20 calibration; R25-4 channels (+author a | 44 | 2762.6 |
| `heights_v13_20260920_v4` | rf1-dir | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | B | l3_heights_v13_v1.py | R25-1 (S7 audit adopted) on R20 calibration; R25-4 channels (+author a | 3 | 274.3 |
| `heights_v13_20260921_v5` | rf1-dir | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | B | l3_heights_v13_v1.py | R25-1 (S7 audit adopted) on R20 calibration; R25-4 channels (+author a | 3 | 166.6 |
| `heights_v13_standin_20261001_v2_farhold_group` | rf1-dir | working / historical | B | l3_world_island_standins_v1.py | Stage H: the world islands' record is the plan surface | 5 | 65.9 |
| `heights_v14_20260920_v1` | rf1-dir | PRODUCTION LINEAGE (upstream of world_stitch_20260921_v1) | B | l3_detail_sheets_v1.py | R38-1 rollout of the carried recipe (R36/R37); districts via the DT-01 | 41 | 2436.2 |
| `heights_v14_20260921_v2` | rf1-dir | PRODUCTION LINEAGE (upstream of world_stitch_20260921_v1) | B | l3_detail_sheets_v1.py | R38-1 rollout of the carried recipe (R36/R37); districts via the DT-01 | 3 | 156.0 |
| `heights_v15_20260921_v1` | rf1-dir | PRODUCTION LINEAGE (upstream of world_stitch_20260921_v1) | B | l3_sil_craters_v1.py | R40-2 on R8-3 (craters AFTER erosion); derivation 11 canon depths/widt | 3 | 238.0 |
| `heights_v16_20260923_v1` | rf1-dir | working / historical | B | l3_rift_organic_v1.py | R78-1 | 4 | 237.1 |
| `heights_v16_20260923_v10` | rf1-dir | working / historical | A | l3_rift_authored_v4.py | R78-2 (author: use the yellow outline) | 6 | 238.2 |
| `heights_v16_20260923_v11` | rf1-dir | working / historical | A | l3_rift_authored_v5.py | R78-2 (author: use the yellow outline) | 6 | 238.2 |
| `heights_v16_20260923_v12` | rf1-dir | working / historical | A | l3_rift_authored_v6.py | R78-2 (author: use the yellow outline) | 6 | 238.2 |
| `heights_v16_20260923_v2` | rf1-dir | working / historical | B | l3_rift_organic_v2.py | R78-1 | 4 | 237.3 |
| `heights_v16_20260923_v3` | rf1-dir | working / historical | B | l3_rift_organic_v3.py | R78-1 | 4 | 237.2 |
| `heights_v16_20260923_v4` | rf1-dir | working / historical | B | l3_rift_organic_v4.py | R78-1 | 4 | 237.3 |
| `heights_v16_20260923_v5` | rf1-dir | working / historical | B | l3_rift_organic_v5.py | R78-1 (+ author: rougher, NW; rim deforms away from mountains) | 4 | 237.5 |
| `heights_v16_20260923_v6` | rf1-dir | working / historical | B | l3_rift_organic_v6.py | R78-1 (+ author: rougher, NW; rim deforms away from mountains) | 5 | 238.2 |
| `heights_v16_20260923_v7` | rf1-dir | working / historical | A | l3_rift_authored_v1.py | R78-2 (author: use the yellow outline) | 6 | 238.2 |
| `heights_v16_20260923_v8` | rf1-dir | working / historical | A | l3_rift_authored_v2.py | R78-2 (author: use the yellow outline) | 6 | 238.2 |
| `heights_v16_20260923_v9` | rf1-dir | working / historical | A | l3_rift_authored_v3.py | R78-2 (author: use the yellow outline) | 6 | 238.2 |
| `heights_v17_20260925_v1_lp` | rf1-dir | working / historical | A | l3_plains_stage_v1.py | ADQ-55 B3, ADQ-70..73 (R85); R82-3/4; ADQ-98 GO; the author 2026-09-25 | 5 | 473.8 |
| `heights_v17_20260925_v2_ela_tarem` | rf1-dir | working / historical | A | l3_plains_stage_v1.py | ADQ-55 B3, ADQ-70..73 (R85); R82-3/4; ADQ-98 GO; the author 2026-09-25 | 5 | 307.5 |
| `heights_v17_20260925_v2_lp` | rf1-dir | working / historical | A | l3_plains_stage_v1.py | ADQ-55 B3, ADQ-70..73 (R85); R82-3/4; ADQ-98 GO; the author 2026-09-25 | 5 | 473.8 |
| `heights_v17_20260925_v3_ela_tarem` | rf1-dir | working / historical | A | l3_plains_stage_v1.py | ADQ-55 B3, ADQ-70..73 (R85); R82-3/4; ADQ-98 GO; the author 2026-09-25 | 5 | 307.5 |
| `heights_v17_20260926_v1_ela_tarem` | rf1-dir | working / historical | A | l3_plains_stage_v4.py | ADQ-55 B3, ADQ-70..73 (R85); R96, R97, R98 | 5 | 307.5 |
| `heights_v17_20260926_v2_ela_tarem` | rf1-dir | working / historical | A | l3_plains_stage_v5.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 307.5 |
| `heights_v17_20260926_v3_ela_tarem` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 307.5 |
| `heights_v17_20260926_v4_ela_tarem` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 307.5 |
| `heights_v17_20260926_v5_ela_tarem` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 307.5 |
| `heights_v17_20260926_v5_lp` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 473.9 |
| `heights_v17_20260926_v6_ela_tarem` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 307.5 |
| `heights_v17_20260926_v6_lp` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 473.9 |
| `heights_v17_20260926_v7_ela_tarem` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 307.5 |
| `heights_v17_20260926_v7_lp` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 474.0 |
| `heights_v17_20260927_v1_arisca_ulthwain` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 295.5 |
| `heights_v17_20260927_v1_kal_torith` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 425.0 |
| `heights_v17_20260927_v1_kethara` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 510.2 |
| `heights_v17_20260927_v1_lp` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 474.0 |
| `heights_v17_20260927_v1_sironia` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 512.7 |
| `heights_v17_20260927_v2_ela_tarem` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 307.5 |
| `heights_v17_20260927_v2_kethara` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 510.2 |
| `heights_v17_20260927_v2_lp` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 474.0 |
| `heights_v17_20260929_r1_arisca_ulthwain` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 295.5 |
| `heights_v17_20260929_r1_ela_tarem` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 307.5 |
| `heights_v17_20260929_r1_kal_torith` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 425.0 |
| `heights_v17_20260929_r1_kethara` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 510.2 |
| `heights_v17_20260929_r1_lp` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 474.0 |
| `heights_v17_20260929_r1_sironia` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 512.7 |
| `heights_v17_20260929_v1_alturasia` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 506.1 |
| `heights_v17_20260929_v1_kal_ushar` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 341.8 |
| `heights_v17_20260929_v1_karas_guran` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 423.5 |
| `heights_v17_20260929_v1_maris` | rf1-dir | working / historical | A | l3_plains_stage_v6.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 513.0 |
| `heights_v17_20260929_v1_polnaria` | rf1-dir | working / historical | A | l3_plains_stage_v7.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 512.2 |
| `heights_v17_20261001_r2_karas_guran` | rf1-dir | working / historical | A | l3_plains_stage_v7.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 423.5 |
| `heights_v17_20261001_r2_kethara` | rf1-dir | working / historical | A | l3_plains_stage_v7.py | R96, R97, R98; the fidelity specification points 5, 11 | 5 | 510.2 |
| `heights_v17_20261001_v2_farhold_group` | rf1-dir | working / historical | A | l3_plains_stage_v8.py | R98; the fidelity specification points 5, 11; R96 / R107-7 (cliffs car | 5 | 58.3 |
| `hill_cap_check_20260926_v5_ela_tarem` | rf1-dir | working / historical | A | hill_cap_check_v2.py | audit D27 / F40; ADQ-116 | 3 | 0.2 |
| `hill_cap_check_20260926_v6_lp` | rf1-dir | working / historical | A | hill_cap_check_v2.py | audit D27 / F40; ADQ-116 | 3 | 0.2 |
| `hill_cap_check_v3_20260926_v5_ela_tarem` | rf1-dir | working / historical | B | hill_cap_check_v3.py | audit D27 / F40; ADQ-116 | 3 | 0.2 |
| `hill_cap_check_v3_20260926_v6_ela_tarem` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40 | 3 | 0.2 |
| `hill_cap_check_v3_20260926_v6_lp` | rf1-dir | working / historical | B | hill_cap_check_v3.py | audit D27 / F40; ADQ-116 | 3 | 0.2 |
| `hill_cap_check_v3_20260926_v7_ela_tarem` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40 | 3 | 0.2 |
| `hill_cap_check_v3_20260926_v7_lp` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40 | 3 | 0.1 |
| `hill_cap_check_v3_20260927_v1_arisca_ulthwain` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v3_20260927_v1_kal_torith` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.1 |
| `hill_cap_check_v3_20260927_v1_kethara` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v3_20260927_v1_lp` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40 | 3 | 0.1 |
| `hill_cap_check_v3_20260927_v1_sironia` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.0 |
| `hill_cap_check_v3_20260927_v2_ela_tarem` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v3_20260927_v2_kethara` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v3_20260927_v2_lp` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.1 |
| `hill_cap_check_v3_20260929_r1_arisca_ulthwain` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v3_20260929_r1_ela_tarem` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v3_20260929_r1_kal_torith` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.1 |
| `hill_cap_check_v3_20260929_r1_kethara` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v3_20260929_r1_lp` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.1 |
| `hill_cap_check_v3_20260929_r1_sironia` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.0 |
| `hill_cap_check_v3_20260929_v1_alturasia` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.1 |
| `hill_cap_check_v3_20260929_v1_kal_ushar` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.0 |
| `hill_cap_check_v3_20260929_v1_karas_guran` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v3_20260929_v1_maris` | rf1-dir | working / historical | A | hill_cap_check_v3.py | audit D27 / F40, D28 / F44 | 3 | 0.0 |
| `hill_cap_check_v4_20260929_v1_polnaria` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.1 |
| `hill_cap_check_v4_20261001_c1_alturasia` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.1 |
| `hill_cap_check_v4_20261001_c1_arisca_ulthwain` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v4_20261001_c1_ela_tarem` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v4_20261001_c1_kal_ushar` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.0 |
| `hill_cap_check_v4_20261001_c1_lp` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.1 |
| `hill_cap_check_v4_20261001_c1_maris` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.0 |
| `hill_cap_check_v4_20261001_c2_alturasia` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.1 |
| `hill_cap_check_v4_20261001_c2_arisca_ulthwain` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v4_20261001_c2_ela_tarem` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v4_20261001_c2_kal_torith` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.1 |
| `hill_cap_check_v4_20261001_c2_lp` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.1 |
| `hill_cap_check_v4_20261001_r2_karas_guran` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v4_20261001_r2_kethara` | rf1-dir | working / historical | A | hill_cap_check_v4.py | audit D27 / F40, D28 / F44 | 3 | 0.2 |
| `hill_cap_check_v5_20261001_v2_farhold_group` | rf1-dir | working / historical | A | hill_cap_check_v5.py | audit D27 / F40, D28 / F44 | 2 | 0.0 |
| `hypsometry_20260922_v1` | rf1-dir | working / historical | B | c1_hypsometry_v1.py | R52-4 (ADQ-38 proposal 2) | 1 | 0.0 |
| `island_areas_20261001_v2` | rf1-dir | working / historical | B | c1_island_areas_v2.py | the author 2026-10-01 ('remeasure islands to get accurate area with th | 4 | 0.6 |
| `island_gazetteer_20260920_v1` | rf1-dir | working / historical | C | ? c1_lp_island_zoom_plates_v1.py, l3_island_gazetteer_v1.py | — | 16 | 4.6 |
| `island_idplates_20260921_v1` | rf1-dir | working / historical | B | c1_island_idplates_v1.py | author request 2026-09-21 (gazetteer round 2 delivery); R41 left names | 29 | 26.7 |
| `island_idplates_20260921_v2` | rf1-dir | working / historical | B | c1_island_idplates_v2.py | author request 2026-09-21 (gazetteer round 2 delivery); R41 left names | 29 | 26.8 |
| `island_inventory_20260926_v1` | rf1-dir | working / historical | B | c1_island_inventory_v1.py | R100-3 (ADQ-111 answered: the island plateau contract; the 150,000 km2 | 14 | 9.5 |
| `island_inventory_20260926_v2` | rf1-dir | working / historical | A | c1_island_inventory_v2.py | R101-2, R101-3 (ADQ-115 answered: conventions confirmed; the mid mount | 14 | 9.5 |
| `island_inventory_20261001_v3` | rf1-dir | working / historical | A | c1_island_inventory_fix_v1.py | R108-4 (ADQ-154 b); audit F70 / D35 | 3 | 0.8 |
| `l4_air2d_20260922_v1` | rf1-dir | superseded (kept) | A | c1_l4_air2d_v1.py | R66-6 physics item 3 (ebm_2d_v20 port) | 3 | 91.8 |
| `l4_air2d_20260922_v2` | rf1-dir | working / historical | A | c1_l4_air2d_v2.py | R66-6 physics item 3 (ebm_2d_v20 port) | 2 | 50.8 |
| `l4_air2d_20260922_v3_r69` | rf1-dir | PRODUCTION LINEAGE (upstream of l4_air2d_20260922_v3_r69_w4) | A | c1_l4_air2d_v3.py | R66-6 physics item 3 (ebm_2d_v20 port) | 2 | 51.1 |
| `l4_air2d_20260922_v3_r69_w4` | rf1-dir | PRODUCTION (in the current freeze: climate_stage_freeze_2026 | A | c1_l4_air2d_v3.py | R66-6 physics item 3 (ebm_2d_v20 port) | 2 | 50.9 |
| `l4_air2d_20260922_v3_r69_w4_upw` | rf1-dir | experiment | A | c1_l4_air2d_v3.py | R66-6 physics item 3 (ebm_2d_v20 port) | 2 | 51.1 |
| `l4_air2d_20260922_v4_r69_sth` | rf1-dir | PRODUCTION (in the current freeze: climate_stage_freeze_2026 | A | c1_l4_air2d_v4.py | R66-6 physics item 3 (ebm_2d_v20 port) | 2 | 51.1 |
| `l4_air2d_20260922_v4_r69_sth_upw` | rf1-dir | experiment | A | c1_l4_air2d_v4.py | R66-6 physics item 3 (ebm_2d_v20 port) | 2 | 51.2 |
| `l4_air2d_20260922_v4_rp1` | rf1-dir | replay evidence (R72-4, byte-identical to adopted) | A | c1_l4_air2d_v4.py | R72-4 (M1 replay) | 2 | 51.1 |
| `l4_air2d_20260924_v5_p2c` | rf1-dir | experiment | A | c1_l4_air2d_v5.py | R81 lever C | 3 | 51.1 |
| `l4_air2d_20260924_v5_p2c_loop` | rf1-dir | experiment | A | c1_l4_air2d_v5.py | R81 lever C | 3 | 51.1 |
| `l4_air2d_20260924_v5_p2c_null` | rf1-dir | PRODUCTION LINEAGE (upstream of l7_koppen_20260922_v3_sth) | A | c1_l4_air2d_v5.py | R81 lever C | 3 | 51.1 |
| `l4_currents_20260921_v1` | rf1-dir | working / historical | A | c1_l4_currents_v1.py | Stommel barotropic (ocean-gyre-and-circumpolar-model); L5 wind stress; | 4 | 0.4 |
| `l4_ocean_20260922_v5_base` | rf1-dir | working / historical | B | c1_l4_ocean_repointed_v5.py | 2026-09-22_R63 | 2 | 5.2 |
| `l4_ocean_20260922_v6_base` | rf1-dir | PRODUCTION LINEAGE (upstream of l4_ocean_ebm_couple_20260922 | A | c1_l4_ocean_repointed_v6.py | R63-5 (author confirmed v6 as baseline) | 3 | 4.8 |
| `l4_ocean_20260922_v6_rb05` | rf1-dir | working / historical | C | c1_l4_ocean_repointed_v6.py | — | 3 | 4.8 |
| `l4_ocean_20260922_v6_rb20` | rf1-dir | working / historical | C | c1_l4_ocean_repointed_v6.py | — | 3 | 4.8 |
| `l4_ocean_20260922_v7_diag_fh1500_islandflat` | rf1-dir | working / historical | C | c1_l4_ocean_repointed_v7.py | — | 2 | 4.6 |
| `l4_ocean_20260922_v7_diag_flat_islandH` | rf1-dir | working / historical | C | c1_l4_ocean_repointed_v7.py | — | 2 | 4.6 |
| `l4_ocean_20260922_v7_exp_fh_full_noridge` | rf1-dir | experiment | C | c1_l4_ocean_repointed_v7.py | — | 2 | 4.4 |
| `l4_ocean_20260922_v7_exp_fh_full_ridge` | rf1-dir | experiment | C | c1_l4_ocean_repointed_v7.py | — | 2 | 4.4 |
| `l4_ocean_20260922_v7_exp_fh_hc1500_noridge` | rf1-dir | experiment | C | c1_l4_ocean_repointed_v7.py | — | 2 | 4.5 |
| `l4_ocean_20260922_v7_exp_fh_hc1500_ridge` | rf1-dir | experiment | C | c1_l4_ocean_repointed_v7.py | — | 2 | 4.5 |
| `l4_ocean_20260922_v7_exp_fh_hc3000_noridge` | rf1-dir | experiment | C | c1_l4_ocean_repointed_v7.py | — | 2 | 4.4 |
| `l4_ocean_20260922_v7_exp_fh_hc3000_ridge` | rf1-dir | experiment | C | c1_l4_ocean_repointed_v7.py | — | 2 | 4.4 |
| `l4_ocean_20260922_v7_exp_flat_ridge` | rf1-dir | experiment | C | c1_l4_ocean_repointed_v7.py | — | 2 | 4.8 |
| `l4_ocean_20260922_v7_exp_sth` | rf1-dir | PRODUCTION (in the current freeze: climate_stage_freeze_2026 | A | c1_l4_ocean_repointed_v7.py | R71-2a (on winds v6); v6_base = R63-5 | 2 | 4.8 |
| `l4_ocean_20260922_v7_fh_uniform_test2` | rf1-dir | working / historical | C | c1_l4_ocean_repointed_v7.py | — | 2 | 4.8 |
| `l4_ocean_20260922_v7_flat_regress` | rf1-dir | PRODUCTION LINEAGE (upstream of l4_ocean_ebm_couple_20260922 | C | c1_l4_ocean_repointed_v7.py | — | 2 | 4.8 |
| `l4_ocean_20260922_v7_p2c_ocean` | rf1-dir | experiment | A | c1_l4_ocean_repointed_v7.py | R81 lever C | 3 | 4.8 |
| `l4_ocean_20260922_v7_rp1_ocean` | rf1-dir | replay evidence (R72-4, byte-identical to adopted) | A | c1_l4_ocean_repointed_v7.py | R72-4 (M1 replay) | 2 | 4.8 |
| `l4_ocean_ebm_couple_20260922_v1_bsea03` | rf1-dir | working / historical | A | c1_l4_ocean_ebm_couple_v1.py | ADQ-40 'Physics, then your levers' -- lever 1 of physics (R66) | 2 | 3.9 |
| `l4_ocean_ebm_couple_20260922_v1_bsea15` | rf1-dir | working / historical | A | c1_l4_ocean_ebm_couple_v1.py | ADQ-40 'Physics, then your levers' -- lever 1 of physics (R66) | 2 | 3.9 |
| `l4_ocean_ebm_couple_20260922_v1_bsea15_d070` | rf1-dir | working / historical | A | c1_l4_ocean_ebm_couple_v1.py | ADQ-40 'Physics, then your levers' -- lever 1 of physics (R66) | 2 | 3.7 |
| `l4_ocean_ebm_couple_20260922_v1_bsea15_d075` | rf1-dir | working / historical | A | c1_l4_ocean_ebm_couple_v1.py | ADQ-40 'Physics, then your levers' -- lever 1 of physics (R66) | 2 | 3.8 |
| `l4_ocean_ebm_couple_20260922_v1_bsea15_d075_lever_m2` | rf1-dir | working / historical | A | c1_l4_ocean_ebm_couple_v1.py | ADQ-40 'Physics, then your levers' -- lever 1 of physics (R66) | 2 | 3.8 |
| `l4_ocean_ebm_couple_20260922_v1_bsea15_d075_lever_m3` | rf1-dir | working / historical | A | c1_l4_ocean_ebm_couple_v1.py | ADQ-40 'Physics, then your levers' -- lever 1 of physics (R66) | 2 | 3.8 |
| `l4_ocean_ebm_couple_20260922_v2_r69_star1002_gh1065` | rf1-dir | PRODUCTION LINEAGE (upstream of l4_thermal_core_20260922_v3_ | A | c1_l4_ocean_ebm_couple_v2.py | ADQ-40 'Physics, then your levers' -- lever 1 of physics (R66) | 2 | 4.0 |
| `l4_ocean_ebm_couple_20260922_v3_p2c` | rf1-dir | experiment | A | c1_l4_ocean_ebm_couple_v3.py | R81 lever C | 3 | 4.0 |
| `l4_ocean_ebm_couple_20260922_v3_r69_sth` | rf1-dir | PRODUCTION (in the current freeze: climate_stage_freeze_2026 | A | c1_l4_ocean_ebm_couple_v3.py | ADQ-40 'Physics, then your levers' -- lever 1 of physics (R66) | 2 | 4.0 |
| `l4_ocean_ebm_couple_20260922_v3_r69_sth_upw` | rf1-dir | experiment | A | c1_l4_ocean_ebm_couple_v3.py | ADQ-40 'Physics, then your levers' -- lever 1 of physics (R66) | 2 | 4.0 |
| `l4_ocean_ebm_couple_20260922_v3_r69_upw` | rf1-dir | experiment | A | c1_l4_ocean_ebm_couple_v3.py | ADQ-40 'Physics, then your levers' -- lever 1 of physics (R66) | 2 | 4.0 |
| `l4_ocean_ebm_couple_20260922_v3_rp1` | rf1-dir | replay evidence (R72-4, byte-identical to adopted) | A | c1_l4_ocean_ebm_couple_v3.py | R72-4 (M1 replay) | 2 | 4.0 |
| `l4_overflow_20260922_v1_bsea03` | rf1-dir | superseded (kept) | B | c1_l4_overflow_v1_RECONSTRUCTED.py | step 7b; author 'three sectors as the three seas' (R64) | 3 | 4.4 |
| `l4_overflow_20260922_v2_bsea03` | rf1-dir | working / historical | A | c1_l4_overflow_v2.py | step 7b; author 'three sectors as the three seas' (R64) | 2 | 4.4 |
| `l4_overflow_20260922_v2_bsea15` | rf1-dir | working / historical | A | c1_l4_overflow_v2.py | step 7b; author 'three sectors as the three seas' (R64) | 2 | 4.4 |
| `l4_snow_albedo_scope_20260924_v1_p2b` | rf1-dir | working / historical | B | c1_l4_snow_albedo_scope_v1.py | R81 lever C | 2 | 0.0 |
| `l4_thermal_core_20260922_v1` | rf1-dir | working / historical | A | c1_l4_thermal_core_v1.py | step 7 (R63-6 path: core first, overflow later) | 2 | 11.1 |
| `l4_thermal_core_20260922_v2` | rf1-dir | working / historical | A | c1_l4_thermal_core_v2.py | step 7 (R63-6 path: core first, overflow later) | 3 | 10.8 |
| `l4_thermal_core_20260922_v3_p2c` | rf1-dir | experiment | A | c1_l4_thermal_core_v3.py | R81 lever C | 3 | 11.0 |
| `l4_thermal_core_20260922_v3_rp1` | rf1-dir | replay evidence (R72-4, byte-identical to adopted) | A | c1_l4_thermal_core_v3.py | R72-4 (M1 replay) | 2 | 11.0 |
| `l4_thermal_core_20260922_v3_sth` | rf1-dir | PRODUCTION (in the current freeze: climate_stage_freeze_2026 | A | c1_l4_thermal_core_v3.py | step 7 (R63-6 path: core first, overflow later) | 2 | 11.0 |
| `l5_lag_check_20260924_v1_p2c` | rf1-dir | working / historical | B | c1_l5_lag_check_v1.py | R81 lever C | 2 | 0.0 |
| `l5_winds_20260921_v1` | rf1-dir | working / historical | A | c1_l5_winds_v1.py | Held-Hou scaling (hadley-cell-and-wind-model); canon_final/01 constant | 2 | 0.1 |
| `l5_winds_20260922_v2` | rf1-dir | working / historical | A | c1_l5_winds_v2.py | Held-Hou scaling (hadley-cell-and-wind-model); canon_final/01 constant | 2 | 0.1 |
| `l5_winds_20260922_v3` | rf1-dir | PRODUCTION LINEAGE (upstream of l4_ocean_ebm_couple_20260922 | A | c1_l5_winds_v3.py | F09/D02 (audit); author 2026-09-22 promoted ALL of F09; R51-2 16-phase | 2 | 42.2 |
| `l5_winds_20260922_v4` | rf1-dir | PRODUCTION LINEAGE (upstream of l4_air2d_20260922_v3_r69_w4) | A | c1_l5_winds_v4.py | F09/D02 (audit); author 2026-09-22 promoted ALL of F09; R51-2 16-phase | 2 | 42.2 |
| `l5_winds_20260922_v5` | rf1-dir | superseded (kept) | A | c1_l5_winds_v5.py | F09/D02 (audit); author 2026-09-22 promoted ALL of F09; R51-2 16-phase | 3 | 128.4 |
| `l5_winds_20260922_v6` | rf1-dir | PRODUCTION (in the current freeze: climate_stage_freeze_2026 | A | c1_l5_winds_v6.py | F09/D02 (audit); author 2026-09-22 promoted ALL of F09; R51-2 16-phase | 2 | 129.7 |
| `l5_winds_20260922_v7_p2c` | rf1-dir | experiment | A | c1_l5_winds_v7.py | R81 lever C | 3 | 129.7 |
| `l5_winds_20260922_v7_rp1` | rf1-dir | replay evidence (R72-4, byte-identical to adopted) | A | c1_l5_winds_v7.py | R72-4 (M1 replay) | 2 | 129.7 |
| `l5_winds_20260924_v10_null7_p2c` | rf1-dir | working / historical | A | c1_l5_winds_v10.py | R82-5 | 3 | 129.7 |
| `l5_winds_20260924_v10_null8_p3a` | rf1-dir | working / historical | A | c1_l5_winds_v10.py | R82-5 | 3 | 248.8 |
| `l5_winds_20260924_v10_p3c` | rf1-dir | working / historical | A | c1_l5_winds_v10.py | R82-5 | 3 | 251.0 |
| `l5_winds_20260924_v8_null_p2c` | rf1-dir | working / historical | A | c1_l5_winds_v8.py | R82-5 | 3 | 129.7 |
| `l5_winds_20260924_v8_p3a` | rf1-dir | working / historical | A | c1_l5_winds_v8.py | R82-5 | 3 | 195.4 |
| `l5_winds_20260924_v9_null7_p2c` | rf1-dir | working / historical | A | c1_l5_winds_v9.py | R82-5 | 3 | 129.7 |
| `l5_winds_20260924_v9_null8_p3a` | rf1-dir | working / historical | A | c1_l5_winds_v9.py | R82-5 | 3 | 195.4 |
| `l5_winds_20260924_v9_p3b` | rf1-dir | working / historical | A | c1_l5_winds_v9.py | R82-5 | 3 | 197.5 |
| `l5_winds_20260924_v9_p3b_surf` | rf1-dir | working / historical | A | c1_l5_winds_v9.py | R82-5 | 3 | 197.5 |
| `l6_precip_20260922_v1` | rf1-dir | working / historical | A | c1_l6_precip_v1.py | S10 step 9; author 'begin' | 3 | 89.6 |
| `l6_precip_20260922_v2` | rf1-dir | working / historical | A | c1_l6_precip_v2.py | S10 step 9; author 'begin' | 3 | 90.2 |
| `l6_precip_20260922_v3_sf0333` | rf1-dir | working / historical | A | c1_l6_precip_v3.py | S10 step 9; author 'begin' | 3 | 90.2 |
| `l6_precip_20260922_v3_sf05` | rf1-dir | working / historical | A | c1_l6_precip_v3.py | S10 step 9; author 'begin' | 3 | 90.2 |
| `l6_precip_20260922_v4_conv_fit` | rf1-dir | working / historical | A | c1_l6_convection_v1.py | R70-5 lever 2 (interior summer convection) | 3 | 96.2 |
| `l6_precip_20260922_v4_conv_half` | rf1-dir | working / historical | A | c1_l6_convection_v1.py | R70-5 lever 2 (interior summer convection) | 2 | 96.0 |
| `l6_precip_20260922_v4_conv_x1p5` | rf1-dir | working / historical | A | c1_l6_convection_v1.py | R70-5 lever 2 (interior summer convection) | 2 | 96.3 |
| `l6_precip_20260922_v5_lagscreen` | rf1-dir | working / historical | C | c1_l6_lag_screen_v1.py | — | 2 | 90.2 |
| `l6_precip_20260922_v6_sf05` | rf1-dir | working / historical | A | c1_l6_precip_v6.py | S10 step 9; author 'begin' | 3 | 91.2 |
| `l6_precip_20260922_v7_sf05_upw` | rf1-dir | working / historical | A | c1_l6_precip_v7.py | S10 step 9; author 'begin' | 3 | 91.2 |
| `l6_precip_20260922_v8_rp1` | rf1-dir | replay evidence (R72-4, byte-identical to adopted) | A | c1_l6_precip_v8.py | R72-4 (M1 replay) | 3 | 90.4 |
| `l6_precip_20260922_v8_sf05_lag` | rf1-dir | working / historical | A | c1_l6_precip_v8.py | S10 step 9; author 'begin' | 3 | 91.2 |
| `l6_precip_20260922_v8_sf05_lag_upw` | rf1-dir | working / historical | A | c1_l6_precip_v8.py | S10 step 9; author 'begin' | 3 | 91.2 |
| `l6_precip_20260922_v8_sth` | rf1-dir | PRODUCTION (in the current freeze: climate_stage_freeze_2026 | A | c1_l6_precip_v8.py | S10 step 9; author 'begin' | 3 | 90.4 |
| `l6_precip_20260922_v8_sth_upw` | rf1-dir | working / historical | A | c1_l6_precip_v8.py | S10 step 9; author 'begin' | 3 | 90.5 |
| `l6_precip_20260924_v10_p2b` | rf1-dir | experiment | A | c1_l6_precip_v10.py | R81 lever B | 4 | 92.4 |
| `l6_precip_20260924_v10_p2b_FAILED_a1` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l6_precip_20260924_v10_p2c` | rf1-dir | experiment | A | c1_l6_precip_v10.py | R81 lever C | 4 | 92.4 |
| `l6_precip_20260924_v9_p2a` | rf1-dir | experiment | A | c1_l6_precip_v9.py | R81 lever A | 4 | 92.2 |
| `l6_precip_20260924_v9_p2a_FAILED_a1` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l6_precip_20260924_v9_p2a_FAILED_a10` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l6_precip_20260924_v9_p2a_FAILED_a11` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l6_precip_20260924_v9_p2a_FAILED_a12` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l6_precip_20260924_v9_p2a_FAILED_a13` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l6_precip_20260924_v9_p2a_FAILED_a2` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l6_precip_20260924_v9_p2a_FAILED_a3` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l6_precip_20260924_v9_p2a_FAILED_a4` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l6_precip_20260924_v9_p2a_FAILED_a5` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l6_precip_20260924_v9_p2a_FAILED_a6` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l6_precip_20260924_v9_p2a_FAILED_a7` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l6_precip_20260924_v9_p2a_FAILED_a8` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l6_recycling_diag_20260924_v1_p2b` | rf1-dir | working / historical | A | c1_l6_recycling_diag_v1.py | R81 lever B | 4 | 51.9 |
| `l7_koppen_20260922_v1` | rf1-dir | working / historical | C | c1_l7_koppen_v1.py | — | 3 | 106.5 |
| `l7_koppen_20260922_v2_l6v2` | rf1-dir | working / historical | C | c1_l7_koppen_v2.py | — | 3 | 107.2 |
| `l7_koppen_20260922_v2_l6v3_sf0333` | rf1-dir | working / historical | C | c1_l7_koppen_v2.py | — | 3 | 107.2 |
| `l7_koppen_20260922_v2_l6v3_sf05` | rf1-dir | working / historical | C | c1_l7_koppen_v2.py | — | 3 | 107.2 |
| `l7_koppen_20260922_v2_l6v4_fit` | rf1-dir | working / historical | C | c1_l7_koppen_v2.py | — | 3 | 107.2 |
| `l7_koppen_20260922_v2_l6v4_half` | rf1-dir | working / historical | C | c1_l7_koppen_v2.py | — | 3 | 107.2 |
| `l7_koppen_20260922_v2_l6v4_x1p5` | rf1-dir | working / historical | C | c1_l7_koppen_v2.py | — | 3 | 107.3 |
| `l7_koppen_20260922_v2_l6v5_lagscreen` | rf1-dir | working / historical | C | c1_l7_koppen_v2.py | — | 3 | 107.2 |
| `l7_koppen_20260922_v2_l6v6_sf05` | rf1-dir | working / historical | C | c1_l7_koppen_v2.py | — | 3 | 107.9 |
| `l7_koppen_20260922_v3_l6v7_upw` | rf1-dir | working / historical | C | c1_l7_koppen_v3.py | — | 3 | 108.0 |
| `l7_koppen_20260922_v3_l6v8_lag` | rf1-dir | working / historical | C | c1_l7_koppen_v3.py | — | 3 | 107.9 |
| `l7_koppen_20260922_v3_l6v8_lag_upw` | rf1-dir | working / historical | C | c1_l7_koppen_v3.py | — | 3 | 108.0 |
| `l7_koppen_20260922_v3_p2a` | rf1-dir | working / historical | B | c1_l7_koppen_v3.py | R81 lever A | 4 | 108.0 |
| `l7_koppen_20260922_v3_p2b` | rf1-dir | working / historical | B | c1_l7_koppen_v3.py | R81 lever B | 4 | 108.3 |
| `l7_koppen_20260922_v3_p2c` | rf1-dir | experiment | A | c1_l7_koppen_v3.py | R81 lever C | 4 | 108.3 |
| `l7_koppen_20260922_v3_rp1` | rf1-dir | replay evidence (R72-4, byte-identical to adopted) | A | c1_l7_koppen_v3.py | R72-4 (M1 replay) | 3 | 106.8 |
| `l7_koppen_20260922_v3_sth` | rf1-dir | PRODUCTION (in the current freeze: climate_stage_freeze_2026 | A | c1_l7_koppen_v3.py | R71-2a, R71-2c (desert 4.7% accepted) | 3 | 106.8 |
| `l7_koppen_20260922_v3_sth_upw` | rf1-dir | working / historical | C | c1_l7_koppen_v3.py | — | 3 | 107.0 |
| `l7_koppen_20260922_v3_trk1` | rf1-dir | PRODUCTION LINEAGE (upstream of l4_ocean_ebm_couple_20260922 | B | c1_l7_koppen_v3.py | R73-1 | 4 | 106.8 |
| `l8_carrand_locator_20260923_v1` | rf1-dir | working / historical | B | c1_l8_carrand_locator_v1.py | ADQ-48 (author will mark the falls) | 2 | 1.4 |
| `l8_lake_field_20260923_v1` | rf1-dir | PRODUCTION LINEAGE (upstream of l6_precip_20260924_v10_p2b) | B | c1_l8_lake_field_v1.py | R81 lever A | 3 | 0.2 |
| `l8_pass1_summary_20260923_v1` | rf1-dir | working / historical | B | c1_l8_stage_summary_v1.py | R76-1 watch, R76-2 (pass 1 complete) | 3 | 0.0 |
| `l8_pass2_leverA_compare_20260923_v1` | rf1-dir | working / historical | B | c1_pass2_compare_v1.py | R81 lever A | 3 | 0.0 |
| `l8_pass2_leverB_compare_20260923_v1` | rf1-dir | working / historical | B | c1_pass2_compare_v1.py | R81 lever B | 3 | 0.0 |
| `l8_pass2_leverC_compare_20260923_v1` | rf1-dir | working / historical | B | c1_pass2_compare_v1.py | R81 lever C | 3 | 0.0 |
| `l8_pass2_leverD_compare_20260924_v1` | rf1-dir | working / historical | B | c1_pass2_compare_v2.py | R81 lever D | 3 | 0.0 |
| `l8_rift_falls_candidates_20260923_v1` | rf1-dir | working / historical | B | c1_l8_rift_falls_candidates_v1.py | R80 | 3 | 0.5 |
| `l8_routing_20260923_v10_r2_lp_FAILED_a1` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l8_routing_20260923_v10_r2_lp_FAILED_a2` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l8_routing_20260923_v10_r2_lp_FAILED_a3` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l8_routing_20260923_v10_r2_lp_FAILED_a4` | rf1-dir | working / historical | D | — | — | 1 | 0.0 |
| `l8_routing_20260923_v11_r2_lp` | rf1-dir | working / historical | B | c1_l8_route_sheet_v11.py | R76-2 stage 2; R77-1; R78-2; R15-6 | 5 | 705.1 |
| `l8_routing_20260923_v11_r3_polnaria` | rf1-dir | working / historical | B | c1_l8_route_sheet_v11.py | R76-2 stage 3 | 5 | 145.3 |
| `l8_routing_20260923_v12_r4_lp` | rf1-dir | working / historical | B | c1_l8_route_sheet_v12.py | R76-2 stage 2; R77-1; R78-2; R80 | 5 | 706.6 |
| `l8_routing_20260923_v13_r5_lp` | rf1-dir | working / historical | B | c1_l8_route_sheet_v13.py | R76-2 stage 2; R77-1; R78-2; R80; R80-3 | 5 | 706.6 |
| `l8_routing_20260923_v14_r6_lp` | rf1-dir | working / historical | B | c1_l8_route_sheet_v14.py | R76-2 stage 2; R77-1; R78-2; R80; R80-3 | 5 | 706.6 |
| `l8_routing_20260923_v15_p2a_alturasia` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever A | 4 | 580.8 |
| `l8_routing_20260923_v15_p2a_alturasia_FAILED_a1` | rf1-dir | working / historical | C | ? record_e56.py | — | 1 | 0.0 |
| `l8_routing_20260923_v15_p2a_arisca_ulthwain` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever A | 4 | 356.7 |
| `l8_routing_20260923_v15_p2a_arisca_ulthwain_FAILED_a1` | rf1-dir | working / historical | C | ? record_e56.py | — | 1 | 0.0 |
| `l8_routing_20260923_v15_p2a_ela_tarem` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever A | 4 | 395.8 |
| `l8_routing_20260923_v15_p2a_kal_torith` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever A | 4 | 605.9 |
| `l8_routing_20260923_v15_p2a_kal_ushar` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever A | 4 | 321.0 |
| `l8_routing_20260923_v15_p2a_kal_ushar_NOPROV_a1` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R74-1 (native routing), R74-2 (kernel), R74-3 (closed basins by balanc | 3 | 321.0 |
| `l8_routing_20260923_v15_p2a_karas_guran` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever A | 4 | 487.4 |
| `l8_routing_20260923_v15_p2a_kethara` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever A | 4 | 412.6 |
| `l8_routing_20260923_v15_p2a_kethara_FAILED_a1` | rf1-dir | working / historical | C | ? record_e56.py | — | 1 | 0.0 |
| `l8_routing_20260923_v15_p2a_lp` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever A | 4 | 710.6 |
| `l8_routing_20260923_v15_p2a_maris` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever A | 4 | 715.2 |
| `l8_routing_20260923_v15_p2a_polnaria` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever A | 4 | 151.8 |
| `l8_routing_20260923_v15_p2a_sironia` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever A | 4 | 701.2 |
| `l8_routing_20260923_v15_p2b_alturasia` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever B | 4 | 601.0 |
| `l8_routing_20260923_v15_p2b_arisca_ulthwain` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever B | 4 | 366.9 |
| `l8_routing_20260923_v15_p2b_ela_tarem` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever B | 4 | 440.1 |
| `l8_routing_20260923_v15_p2b_kal_torith` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever B | 4 | 613.2 |
| `l8_routing_20260923_v15_p2b_kal_ushar` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever B | 4 | 324.3 |
| `l8_routing_20260923_v15_p2b_karas_guran` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever B | 4 | 498.2 |
| `l8_routing_20260923_v15_p2b_kethara` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever B | 4 | 427.9 |
| `l8_routing_20260923_v15_p2b_lp` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever B | 4 | 730.2 |
| `l8_routing_20260923_v15_p2b_maris` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever B | 4 | 728.8 |
| `l8_routing_20260923_v15_p2b_maris_NOPROV_a1` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R74-1 (native routing), R74-2 (kernel), R74-3 (closed basins by balanc | 3 | 728.8 |
| `l8_routing_20260923_v15_p2b_polnaria` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever B | 4 | 158.5 |
| `l8_routing_20260923_v15_p2b_sironia` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever B | 4 | 709.8 |
| `l8_routing_20260923_v15_p2c_alturasia` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever C | 4 | 607.0 |
| `l8_routing_20260923_v15_p2c_alturasia_FAILED_a1` | rf1-dir | working / historical | C | ? c1_pass2_compare_v2.py | — | 1 | 0.0 |
| `l8_routing_20260923_v15_p2c_arisca_ulthwain` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever C | 4 | 370.5 |
| `l8_routing_20260923_v15_p2c_ela_tarem` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever C | 4 | 442.0 |
| `l8_routing_20260923_v15_p2c_kal_torith` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever C | 4 | 618.6 |
| `l8_routing_20260923_v15_p2c_kal_ushar` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever C | 4 | 327.6 |
| `l8_routing_20260923_v15_p2c_karas_guran` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever C | 4 | 504.1 |
| `l8_routing_20260923_v15_p2c_kethara` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever C | 4 | 432.2 |
| `l8_routing_20260923_v15_p2c_lp` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever C | 4 | 735.5 |
| `l8_routing_20260923_v15_p2c_maris` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever C | 4 | 734.1 |
| `l8_routing_20260923_v15_p2c_polnaria` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever C | 4 | 162.7 |
| `l8_routing_20260923_v15_p2c_sironia` | rf1-dir | working / historical | A | c1_l8_route_sheet_v15.py | R81 lever C | 4 | 716.5 |
| `l8_routing_20260923_v15_r7_lp` | rf1-dir | working / historical | B | c1_l8_route_sheet_v15.py | R76-2 stage 2; R77-1; R78-2; R80; R80-3 | 5 | 706.6 |
| `l8_routing_20260923_v1_p1` | rf1-dir | working / historical | B | c1_l8_route_sheet_v1.py | R74-1..4 | 4 | 417.6 |
| `l8_routing_20260923_v2_p2` | rf1-dir | working / historical | B | c1_l8_route_sheet_v2.py | R74-1..4 | 4 | 422.0 |
| `l8_routing_20260923_v3_p3` | rf1-dir | working / historical | B | c1_l8_route_sheet_v3.py | R74-1..4 | 4 | 421.7 |
| `l8_routing_20260923_v4_p4` | rf1-dir | working / historical | B | c1_l8_route_sheet_v4.py | R74-1..4 | 4 | 421.5 |
| `l8_routing_20260923_v5_p5` | rf1-dir | working / historical | B | c1_l8_route_sheet_v5.py | R74-1..4 | 5 | 404.0 |
| `l8_routing_20260923_v6_p6` | rf1-dir | working / historical | B | c1_l8_route_sheet_v6.py | R75-1, R75-3 | 5 | 394.2 |
| `l8_routing_20260923_v7_p7` | rf1-dir | working / historical | B | c1_l8_route_sheet_v7.py | R75-5 (author on p6 plate: breach mountain valleys) | 5 | 394.1 |
| `l8_routing_20260923_v8_p8` | rf1-dir | working / historical | B | c1_l8_route_sheet_v8.py | R75-5 (author on p6 plate: breach mountain valleys) | 5 | 394.2 |
| `l8_routing_20260923_v8_r1_alturasia` | rf1-dir | working / historical | B | c1_l8_route_sheet_v8.py | R76-2 (stage 1) | 5 | 578.5 |
| `l8_routing_20260923_v8_r1_arisca_ulthwain` | rf1-dir | working / historical | B | c1_l8_route_sheet_v8.py | R76-2 (stage 1) | 5 | 355.6 |
| `l8_routing_20260923_v8_r1_arisca_ulthwain_FAILED_a1` | rf1-dir | working / historical | A | c1_l8_route_sheet_v8.py | R74-1 (native routing), R74-2 (kernel), R74-3 (closed basins by balanc | 3 | 354.6 |
| `l8_routing_20260923_v8_r1_kal_torith` | rf1-dir | working / historical | B | c1_l8_route_sheet_v8.py | R76-2 (stage 1) | 5 | 604.2 |
| `l8_routing_20260923_v8_r1_kal_torith_FAILED_a1` | rf1-dir | working / historical | C | ? c1_l8_lake_field_v1.py, c1_l8_lake_field_v1.py | — | 1 | 0.0 |
| `l8_routing_20260923_v8_r1_kal_ushar` | rf1-dir | working / historical | B | c1_l8_route_sheet_v8.py | R76-2 (stage 1) | 5 | 319.4 |
| `l8_routing_20260923_v8_r1_karas_guran` | rf1-dir | working / historical | B | c1_l8_route_sheet_v8.py | R76-2 (stage 1) | 5 | 486.7 |
| `l8_routing_20260923_v8_r1_kethara` | rf1-dir | working / historical | B | c1_l8_route_sheet_v8.py | R76-2 (stage 1) | 5 | 411.5 |
| `l8_routing_20260923_v8_r1_maris` | rf1-dir | working / historical | B | c1_l8_route_sheet_v8.py | R76-2 (stage 1) | 5 | 711.8 |
| `l8_routing_20260923_v8_r1_sironia` | rf1-dir | working / historical | B | c1_l8_route_sheet_v8.py | R76-2 (stage 1) | 5 | 701.8 |
| `l8_routing_20260924_v16_p2d_alturasia` | rf1-dir | working / historical | A | c1_l8_route_sheet_v16.py | R81 lever D | 4 | 607.0 |
| `l8_routing_20260924_v16_p2d_arisca_ulthwain` | rf1-dir | working / historical | A | c1_l8_route_sheet_v16.py | R81 lever D | 4 | 370.5 |
| `l8_routing_20260924_v16_p2d_ela_tarem` | rf1-dir | working / historical | A | c1_l8_route_sheet_v16.py | R81 lever D | 4 | 442.0 |
| `l8_routing_20260924_v16_p2d_farhold_group` | rf1-dir | working / historical | A | c1_world_island_l8_v1.py | Stage H: the L8-equivalent hydrology (the forcing and kernels of c1_l8 | 3 | 50.4 |
| `l8_routing_20260924_v16_p2d_kal_torith` | rf1-dir | working / historical | A | c1_l8_route_sheet_v16.py | R81 lever D | 4 | 618.6 |
| `l8_routing_20260924_v16_p2d_kal_ushar` | rf1-dir | working / historical | A | c1_l8_route_sheet_v16.py | R81 lever D | 4 | 327.6 |
| `l8_routing_20260924_v16_p2d_karas_guran` | rf1-dir | working / historical | A | c1_l8_route_sheet_v16.py | R81 lever D | 4 | 504.1 |
| `l8_routing_20260924_v16_p2d_kethara` | rf1-dir | working / historical | A | c1_l8_route_sheet_v16.py | R81 lever D | 4 | 432.2 |
| `l8_routing_20260924_v16_p2d_lp` | rf1-dir | working / historical | A | c1_l8_route_sheet_v16.py | R81 lever D | 4 | 735.5 |
| `l8_routing_20260924_v16_p2d_maris` | rf1-dir | working / historical | A | c1_l8_route_sheet_v16.py | R81 lever D | 4 | 734.1 |
| `l8_routing_20260924_v16_p2d_null_kal_torith` | rf1-dir | working / historical | A | c1_l8_route_sheet_v16.py | R81 lever D | 4 | 618.6 |
| `l8_routing_20260924_v16_p2d_polnaria` | rf1-dir | working / historical | A | c1_l8_route_sheet_v16.py | R81 lever D | 4 | 162.7 |
| `l8_routing_20260924_v16_p2d_polnaria_FAILED_a1` | rf1-dir | working / historical | C | ? record_leverD.py, edit_stageEF_window_v1.py | — | 1 | 0.0 |
| `l8_routing_20260924_v16_p2d_sironia` | rf1-dir | working / historical | A | c1_l8_route_sheet_v16.py | R81 lever D | 4 | 716.5 |
| `l8_stage1_summary_20260923_v1` | rf1-dir | working / historical | B | c1_l8_stage_summary_v1.py | R76-1 watch, R76-2 stage 1 | 3 | 0.0 |
| `l8_water_balance_20260923_v1_a1` | rf1-dir | working / historical | B | c1_l8_water_balance_v1.py | R74-2 | 4 | 68.4 |
| `l8_water_balance_20260923_v2_a2` | rf1-dir | working / historical | B | c1_l8_water_balance_v2.py | R74-2 | 4 | 68.4 |
| `l8_water_balance_20260923_v2_p2a` | rf1-dir | PRODUCTION LINEAGE (upstream of l6_precip_20260924_v10_p2b) | A | c1_l8_water_balance_v2.py | R81 lever A | 4 | 70.2 |
| `l8_water_balance_20260923_v2_p2b` | rf1-dir | working / historical | A | c1_l8_water_balance_v2.py | R81 lever B | 4 | 71.0 |
| `l8_water_balance_20260923_v2_p2c` | rf1-dir | working / historical | A | c1_l8_water_balance_v2.py | R81 lever C | 4 | 71.0 |
| `l8_water_balance_20260923_v3_a3` | rf1-dir | working / historical | C | — | 2026-09-23_R75 | 1 | 0.0 |
| `l8_world_islands_20260923_v1` | rf1-dir | working / historical | B | c1_l8_world_islands_v1.py | R74-1, R5-4, R76-2 stage 3 | 3 | 0.0 |
| `lake_lobe_20260924_lp_f04` | rf1-dir | working / historical | A | l3_lake_lobe_v1.py | R86-2 (ADQ-85) | 6 | 239.0 |
| `lake_lobe_20260924_lp_f08` | rf1-dir | working / historical | A | l3_lake_lobe_v1.py | R86-2 (ADQ-85) | 6 | 239.1 |
| `lake_lobe_20260924_lp_f12` | rf1-dir | working / historical | A | l3_lake_lobe_v1.py | R86-2 (ADQ-85) | 6 | 239.2 |
| `land_area_canon_20261001_v1` | rf1-dir | working / historical | B | c1_land_area_canon_v1.py | R108-2 (ADQ-152 a: the native measure adopted as the canon land figure | 2 | 0.0 |
| `lem_confirm_20260925_et_alpine_D0p3` | rf1-dir | working / historical | A | l3_mountain_lem_v5.py | R90-2 (ADQ-96 calibration confirmation) | 4 | 4.7 |
| `lem_confirm_20260925_lp_alpine_D0p3` | rf1-dir | working / historical | A | l3_mountain_lem_v5.py | R90-2 (ADQ-96 calibration confirmation) | 4 | 4.7 |
| `lem_confirm_20260925_lp_himalayan_D0p3` | rf1-dir | working / historical | A | l3_mountain_lem_v5.py | R90-2 (ADQ-96 calibration confirmation) | 4 | 4.7 |
| `lem_sweep2_20260925_et_alpine_D0p3` | rf1-dir | working / historical | A | l3_mountain_lem_v4.py | R90-2 (ADQ-96) | 4 | 4.7 |
| `lem_sweep2_20260925_et_alpine_D0p6` | rf1-dir | working / historical | A | l3_mountain_lem_v4.py | R90-2 (ADQ-96) | 4 | 4.7 |
| `lem_sweep2_20260925_et_alpine_D1p0` | rf1-dir | working / historical | A | l3_mountain_lem_v4.py | R90-2 (ADQ-96) | 4 | 4.6 |
| `lem_sweep2_20260925_lp_alpine_D0p3` | rf1-dir | working / historical | A | l3_mountain_lem_v4.py | R90-2 (ADQ-96: Stage D follow-up sweep) | 4 | 4.7 |
| `lem_sweep2_20260925_lp_alpine_D0p6` | rf1-dir | working / historical | A | l3_mountain_lem_v4.py | R90-2 (ADQ-96: Stage D follow-up sweep) | 4 | 4.7 |
| `lem_sweep2_20260925_lp_alpine_D1p0` | rf1-dir | working / historical | A | l3_mountain_lem_v4.py | R90-2 (ADQ-96: Stage D follow-up sweep) | 4 | 4.6 |
| `lem_sweep2_20260925_lp_himalayan_D0p3` | rf1-dir | working / historical | A | l3_mountain_lem_v4.py | R90-2 (ADQ-96: Stage D follow-up sweep) | 4 | 4.8 |
| `lem_sweep2_20260925_lp_himalayan_D0p6` | rf1-dir | working / historical | A | l3_mountain_lem_v4.py | R90-2 (ADQ-96: Stage D follow-up sweep) | 4 | 4.8 |
| `lem_sweep2_20260925_lp_himalayan_D1p0` | rf1-dir | working / historical | A | l3_mountain_lem_v4.py | R90-2 (ADQ-96: Stage D follow-up sweep) | 4 | 4.7 |
| `lem_sweep_20260924_et_alpine_D2em1_A0` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.6 |
| `lem_sweep_20260924_et_alpine_D2em1_A10` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.7 |
| `lem_sweep_20260924_et_alpine_D2em1_A40` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.7 |
| `lem_sweep_20260924_et_alpine_D2ep0_A0` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.5 |
| `lem_sweep_20260924_et_alpine_D2ep0_A10` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.5 |
| `lem_sweep_20260924_et_alpine_D2ep0_A40` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.5 |
| `lem_sweep_20260924_lp_alpine_D2em1_A0` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.6 |
| `lem_sweep_20260924_lp_alpine_D2em1_A10` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.8 |
| `lem_sweep_20260924_lp_alpine_D2em1_A40` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.7 |
| `lem_sweep_20260924_lp_alpine_D2ep0_A0` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.5 |
| `lem_sweep_20260924_lp_alpine_D2ep0_A10` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.6 |
| `lem_sweep_20260924_lp_alpine_D2ep0_A40` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.6 |
| `lem_sweep_20260924_lp_fjord_D2em1_A0` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.3 |
| `lem_sweep_20260924_lp_fjord_D2em1_A10` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.4 |
| `lem_sweep_20260924_lp_fjord_D2em1_A40` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.4 |
| `lem_sweep_20260924_lp_fjord_D2ep0_A0` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.3 |
| `lem_sweep_20260924_lp_fjord_D2ep0_A10` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.3 |
| `lem_sweep_20260924_lp_fjord_D2ep0_A40` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.3 |
| `lem_sweep_20260924_lp_himalayan_D2em1_A0` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R87-2 (ADQ-87: the Stage D sweep) | 4 | 4.6 |
| `lem_sweep_20260924_lp_himalayan_D2em1_A10` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R87-2 (ADQ-87: the Stage D sweep) | 4 | 4.9 |
| `lem_sweep_20260924_lp_himalayan_D2em1_A40` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R87-2 (ADQ-87: the Stage D sweep) | 4 | 4.8 |
| `lem_sweep_20260924_lp_himalayan_D2em2_A0` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R87-2 (ADQ-87: the Stage D sweep) | 4 | 4.7 |
| `lem_sweep_20260924_lp_himalayan_D2em2_A10` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R87-2 (ADQ-87: the Stage D sweep) | 4 | 5.0 |
| `lem_sweep_20260924_lp_himalayan_D2em2_A40` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R87-2 (ADQ-87: the Stage D sweep) | 4 | 4.9 |
| `lem_sweep_20260924_lp_himalayan_D2em3_A0` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R87-2 (ADQ-87: the Stage D sweep) | 4 | 4.7 |
| `lem_sweep_20260924_lp_himalayan_D2em3_A10` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R87-2 (ADQ-87: the Stage D sweep) | 4 | 4.9 |
| `lem_sweep_20260924_lp_himalayan_D2em3_A40` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R87-2 (ADQ-87: the Stage D sweep) | 4 | 4.8 |
| `lem_sweep_20260924_lp_himalayan_D2ep0_A0` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.6 |
| `lem_sweep_20260924_lp_himalayan_D2ep0_A10` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.6 |
| `lem_sweep_20260924_lp_himalayan_D2ep0_A40` | rf1-dir | working / historical | A | l3_mountain_lem_v2.py | R88 (ADQ-89: corrected Stage D sweep) | 4 | 4.6 |
| `lone_clusters_20260925_v2` | rf1-dir | working / historical | B | c1_lone_cluster_candidates_v2.py | R90-3 | 6 | 1.1 |
| `marine_proofs_20260921_v1` | rf1-dir | working / historical | B | c1_marine_proof_p3_v1.py | R29 P3 (authorized synthetic marine proof) under the R30 annex contrac | 12 | 9.7 |
| `mountain_lem_20260925_v1_lp` | rf1-dir | working / historical | A | l3_mountain_lem_v6.py | ADQ-98 GO; the author 2026-09-25 'build full sheet, include plains upl | 5 | 296.3 |
| `mountain_lem_20260925_v2_ela_tarem` | rf1-dir | working / historical | A | l3_mountain_lem_v7.py | ADQ-98 GO; the author 2026-09-25 'build full sheet, include plains upl | 5 | 192.2 |
| `mountain_lem_20260925_v2_lp` | rf1-dir | working / historical | A | l3_mountain_lem_v7.py | ADQ-98 GO; the author 2026-09-25 'build full sheet, include plains upl | 5 | 296.3 |
| `mountain_lem_20260925_v3_ela_tarem` | rf1-dir | working / historical | A | l3_mountain_lem_v8.py | ADQ-98 GO; the author 2026-09-25 'build full sheet, include plains upl | 5 | 192.2 |
| `mountain_lem_20260926_v1_ela_tarem` | rf1-dir | working / historical | A | l3_mountain_lem_v12.py | R93-R99; the fidelity specification (2026-09-25); R93-4 (fine isotropi | 7 | 499.4 |
| `mountain_lem_20260926_v2_ela_tarem` | rf1-dir | working / historical | A | l3_mountain_lem_v12.py | R93-4; the fidelity specification point 4 (no carpet of parallel scrat | 7 | 499.4 |
| `mountain_lem_20260926_v3_ela_tarem` | rf1-dir | working / historical | A | l3_mountain_lem_v13.py | R93-R99; the fidelity specification points 4, 10, 11; the S12 critical | 7 | 499.4 |
| `mountain_lem_20260926_v4_ela_tarem` | rf1-dir | working / historical | A | l3_mountain_lem_v13.py | R93-R99; the fidelity specification points 4, 10, 11; the S12 critical | 7 | 499.4 |
| `mountain_lem_20260926_v4_lp` | rf1-dir | working / historical | A | l3_mountain_lem_v13.py | R93-R99; the fidelity specification points 4, 10, 11; the S12 critical | 7 | 769.7 |
| `mountain_lem_20260926_v5_ela_tarem` | rf1-dir | working / historical | A | l3_mountain_lem_v18.py | R100-7 item 2 (D27 first); ADQ-116 (the author's go, 2026-09-26); audi | 7 | 499.4 |
| `mountain_lem_20260926_v5_lp` | rf1-dir | working / historical | A | l3_mountain_lem_v14.py | R93-R99; the fidelity specification points 4, 10, 11; the S12 critical | 7 | 769.7 |
| `mountain_lem_20260926_v6_ela_tarem` | rf1-dir | working / historical | A | l3_mountain_lem_v20.py | R100-2/R102-1 (regions), R102-4..7 (passes, lones), F40 (D27); R100-7  | 9 | 499.5 |
| `mountain_lem_20260926_v6_lp` | rf1-dir | working / historical | A | l3_mountain_lem_v18.py | R100-7 item 2 (D27 first); ADQ-116 (the author's go, 2026-09-26); audi | 7 | 769.7 |
| `mountain_lem_20260926_v7_ela_tarem` | rf1-dir | working / historical | A | l3_mountain_lem_v23.py | R100-2/R102-1 (regions), R102-4..7 (passes, lones), F40 (D27), D28/F44 | 9 | 499.6 |
| `mountain_lem_20260926_v7_lp` | rf1-dir | working / historical | A | l3_mountain_lem_v23.py | R100-2/R102-1 (regions), R102-4..7 (passes, lones), R103-1..2 (the LP  | 9 | 770.1 |
| `mountain_lem_20260927_v1_arisca_ulthwain` | rf1-dir | working / historical | A | l3_mountain_lem_v30.py | R100-2/R102-1, R102-4..7, R103, R104-1..3 (specks, peak, per-kind diss | 10 | 480.3 |
| `mountain_lem_20260927_v1_kal_torith` | rf1-dir | working / historical | A | l3_mountain_lem_v30.py | R100-2/R102-1, R102-4..7, R103, R104-1..3 (specks, peak, per-kind diss | 10 | 690.5 |
| `mountain_lem_20260927_v1_kethara` | rf1-dir | working / historical | A | l3_mountain_lem_v27.py | R100-2/R102-1, R102-4..7, R103, R104-1..3 (specks, peak, per-kind diss | 10 | 829.3 |
| `mountain_lem_20260927_v1_lp` | rf1-dir | working / historical | A | l3_mountain_lem_v24.py | R100-2/R102-1 (regions), R102-4..7 (passes, lones), R103-1..2 (the LP  | 10 | 770.4 |
| `mountain_lem_20260927_v1_sironia` | rf1-dir | working / historical | A | l3_mountain_lem_v31.py | R100-2/R102-1, R102-4..7, R103, R104-1..3 (specks, peak, per-kind diss | 10 | 833.0 |
| `mountain_lem_20260927_v2_ela_tarem` | rf1-dir | working / historical | A | l3_mountain_lem_v27.py | R100-2/R102-1, R102-4..7, R103, R104-1..3 (specks, peak, per-kind diss | 10 | 499.7 |
| `mountain_lem_20260927_v2_kethara` | rf1-dir | working / historical | A | l3_mountain_lem_v30.py | R100-2/R102-1, R102-4..7, R103, R104-1..3 (specks, peak, per-kind diss | 10 | 829.3 |
| `mountain_lem_20260927_v2_lp` | rf1-dir | working / historical | A | l3_mountain_lem_v27.py | R100-2/R102-1, R102-4..7, R103, R104-1..3 (specks, peak, per-kind diss | 10 | 770.4 |
| `mountain_lem_20260929_r1_arisca_ulthwain` | rf1-dir | working / historical | A | l3_mountain_lem_v32.py | R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45,  | 10 | 480.3 |
| `mountain_lem_20260929_r1_ela_tarem` | rf1-dir | working / historical | A | l3_mountain_lem_v32.py | R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45,  | 10 | 499.7 |
| `mountain_lem_20260929_r1_kal_torith` | rf1-dir | working / historical | A | l3_mountain_lem_v33.py | R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45,  | 10 | 690.6 |
| `mountain_lem_20260929_r1_kethara` | rf1-dir | working / historical | A | l3_mountain_lem_v33.py | R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45,  | 10 | 829.3 |
| `mountain_lem_20260929_r1_lp` | rf1-dir | working / historical | A | l3_mountain_lem_v32.py | R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45,  | 10 | 770.5 |
| `mountain_lem_20260929_r1_sironia` | rf1-dir | working / historical | A | l3_mountain_lem_v33.py | R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45,  | 10 | 833.1 |
| `mountain_lem_20260929_v1_alturasia` | rf1-dir | working / historical | A | l3_mountain_lem_v32.py | R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45,  | 10 | 822.5 |
| `mountain_lem_20260929_v1_kal_ushar` | rf1-dir | working / historical | A | l3_mountain_lem_v32.py | R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45,  | 10 | 555.4 |
| `mountain_lem_20260929_v1_karas_guran` | rf1-dir | working / historical | A | l3_mountain_lem_v32.py | R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45,  | 10 | 688.2 |
| `mountain_lem_20260929_v1_maris` | rf1-dir | working / historical | A | l3_mountain_lem_v33.py | R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45,  | 10 | 833.4 |
| `mountain_lem_20260929_v1_polnaria` | rf1-dir | working / historical | A | l3_mountain_lem_v34.py | R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45,  | 10 | 832.6 |
| `mountain_lem_20261001_r2_karas_guran` | rf1-dir | working / historical | A | l3_mountain_lem_v36.py | R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45,  | 10 | 688.3 |
| `mountain_lem_20261001_r2_kethara` | rf1-dir | working / historical | A | l3_mountain_lem_v36.py | R100-2/R102-1, R102-4..7, R103, R104-1..3, F40 (D27), F44 (D28), F45,  | 10 | 829.4 |
| `mountain_lem_20261001_v1_farhold_group` | rf1-dir | working / historical | A | l3_mountain_lem_v36.py | R107-6/9; the rollout chain v4's Stage D flags (R100-R106); R107-10 | 8 | 94.5 |
| `mountain_lem_20261001_v2_farhold_group` | rf1-dir | working / historical | A | l3_mountain_lem_v36.py | R107-6/9; the rollout chain v4/v6 Stage D flags; R107-10 | 8 | 94.5 |
| `opstruct_20260920_v1` | rf1-dir | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_opstruct_v1.py | Phase 4 OP-STRUCT (R32-2/R34-2): tensor fabric from frozen v13; eviden | 33 | 1.3 |
| `partition_20260919_v1` | rf1-dir | working / historical | A | l3_partition_v1.py | R7 (whole stamps, circles=membership, hills stay hills, separations=pa | 23 | 9.7 |
| `partition_20260919_v2` | rf1-dir | PRODUCTION LINEAGE (upstream of polnaria_world_20260919_v3) | A | l3_partition_v1.py | R7 (whole stamps, circles=membership, hills stay hills, separations=pa | 22 | 8.9 |
| `partition_20260920_v3` | rf1-dir | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_partition_v1.py | R7 (whole stamps, circles=membership, hills stay hills, separations=pa | 22 | 8.9 |
| `partition_20260920_v4` | rf1-dir | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_partition_v1.py | R7 (whole stamps, circles=membership, hills stay hills, separations=pa | 2 | 0.7 |
| `partition_20260923_v10` | rf1-dir | working / historical | B | l3_rift_organic_v6.py | R78-1 (+ author: rougher, NW; rim deforms away from mountains) | 3 | 1.2 |
| `partition_20260923_v11` | rf1-dir | working / historical | A | l3_rift_authored_v1.py | R78-2 (author: use the yellow outline) | 3 | 1.2 |
| `partition_20260923_v12` | rf1-dir | working / historical | A | l3_rift_authored_v2.py | R78-2 (author: use the yellow outline) | 3 | 1.2 |
| `partition_20260923_v13` | rf1-dir | working / historical | A | l3_rift_authored_v3.py | R78-2 (author: use the yellow outline) | 3 | 1.2 |
| `partition_20260923_v14` | rf1-dir | working / historical | A | l3_rift_authored_v4.py | R78-2 (author: use the yellow outline) | 3 | 1.2 |
| `partition_20260923_v15` | rf1-dir | working / historical | A | l3_rift_authored_v5.py | R78-2 (author: use the yellow outline) | 3 | 1.2 |
| `partition_20260923_v16` | rf1-dir | working / historical | A | l3_rift_authored_v6.py | R78-2 (author: use the yellow outline) | 3 | 1.2 |
| `partition_20260923_v5` | rf1-dir | working / historical | B | l3_rift_organic_v1.py | R78-1 | 3 | 1.2 |
| `partition_20260923_v6` | rf1-dir | working / historical | B | l3_rift_organic_v2.py | R78-1 | 3 | 1.2 |
| `partition_20260923_v7` | rf1-dir | working / historical | B | l3_rift_organic_v3.py | R78-1 | 3 | 1.2 |
| `partition_20260923_v8` | rf1-dir | working / historical | B | l3_rift_organic_v4.py | R78-1 | 3 | 1.2 |
| `partition_20260923_v9` | rf1-dir | working / historical | B | l3_rift_organic_v5.py | R78-1 (+ author: rougher, NW; rim deforms away from mountains) | 3 | 1.2 |
| `partition_20260924_v17_alturasia` | rf1-dir | working / historical | B | l3_shoreline_feather_v3.py | R86-1 (ADQ-84: 2x) | 6 | 254.9 |
| `partition_20260924_v17_arisca_ulthwain` | rf1-dir | working / historical | B | l3_shoreline_feather_v3.py | R86-1 (ADQ-84: 2x) | 6 | 150.0 |
| `partition_20260924_v17_ela_tarem` | rf1-dir | working / historical | B | l3_shoreline_feather_v3.py | R86-1 (ADQ-84: 2x) | 6 | 156.0 |
| `partition_20260924_v17_kal_torith` | rf1-dir | working / historical | B | l3_shoreline_feather_v3.py | R86-1 (ADQ-84: 2x) | 6 | 214.0 |
| `partition_20260924_v17_kal_ushar` | rf1-dir | working / historical | B | l3_shoreline_feather_v3.py | R86-1 (ADQ-84: 2x) | 6 | 172.8 |
| `partition_20260924_v17_karas_guran_FAILED_a1` | rf1-dir | working / historical | A | l3_shoreline_feather_v3.py | R84-3/R84-4 (feather lakes and coasts; drawn islands kept, none invent | 5 | 213.4 |
| `partition_20260924_v17_lp` | rf1-dir | working / historical | B | l3_shoreline_feather_v3.py | R86-1 (ADQ-84: 2x) | 6 | 239.4 |
| `partition_20260924_v17b_alturasia` | rf1-dir | working / historical | B | l3_shoreline_feather_v4.py | R86-1 (ADQ-84: 2x) | 6 | 254.9 |
| `partition_20260924_v17b_arisca_ulthwain` | rf1-dir | working / historical | B | l3_shoreline_feather_v4.py | R86-1 (ADQ-84: 2x) | 6 | 150.0 |
| `partition_20260924_v17b_ela_tarem` | rf1-dir | working / historical | B | l3_shoreline_feather_v4.py | R86-1 (ADQ-84: 2x) | 6 | 156.0 |
| `partition_20260924_v17b_kal_torith` | rf1-dir | working / historical | B | l3_shoreline_feather_v4.py | R86-1 (ADQ-84: 2x) | 6 | 214.0 |
| `partition_20260924_v17b_kal_ushar` | rf1-dir | working / historical | B | l3_shoreline_feather_v4.py | R86-1 (ADQ-84: 2x) | 6 | 172.8 |
| `partition_20260924_v17b_karas_guran` | rf1-dir | working / historical | B | l3_shoreline_feather_v4.py | R86-1 (ADQ-84: 2x) | 6 | 213.4 |
| `partition_20260924_v17b_kethara` | rf1-dir | working / historical | B | l3_shoreline_feather_v4.py | R86-1 (ADQ-84: 2x) | 6 | 257.3 |
| `partition_20260924_v17b_lp` | rf1-dir | working / historical | B | l3_shoreline_feather_v4.py | R86-1 (ADQ-84: 2x) | 6 | 239.4 |
| `partition_20260924_v17b_maris` | rf1-dir | working / historical | B | l3_shoreline_feather_v4.py | R86-1 (ADQ-84: 2x) | 6 | 258.7 |
| `partition_20260924_v17b_polnaria` | rf1-dir | working / historical | B | l3_shoreline_feather_v4.py | R86-1 (ADQ-84: 2x) | 6 | 257.2 |
| `partition_20260924_v17b_sironia` | rf1-dir | working / historical | B | l3_shoreline_feather_v4.py | R86-1 (ADQ-84: 2x) | 6 | 257.4 |
| `partition_20260924_v17c_alturasia` | rf1-dir | working / historical | A | l3_lake_lobe_v1.py | R87-1 (ADQ-86: 8%) | 6 | 254.8 |
| `partition_20260924_v17c_arisca_ulthwain` | rf1-dir | working / historical | A | l3_lake_lobe_v1.py | R87-1 (ADQ-86: 8%) | 6 | 149.0 |
| `partition_20260924_v17c_ela_tarem` | rf1-dir | working / historical | A | l3_lake_lobe_v1.py | R87-1 (ADQ-86: 8%) | 6 | 154.6 |
| `partition_20260924_v17c_kal_torith` | rf1-dir | working / historical | A | l3_lake_lobe_v1.py | R87-1 (ADQ-86: 8%) | 6 | 213.4 |
| `partition_20260924_v17c_kal_ushar_FAILED_a1` | rf1-dir | working / historical | A | l3_lake_lobe_v1.py | R86-2 (ADQ-85: lakes-only lobe pass, plates first) | 5 | 171.9 |
| `partition_20260924_v17c_karas_guran_FAILED_a1` | rf1-dir | working / historical | A | l3_lake_lobe_v1.py | R86-2 (ADQ-85: lakes-only lobe pass, plates first) | 5 | 214.0 |
| `partition_20260924_v17c_kethara_FAILED_a1` | rf1-dir | working / historical | D | — | — | 0 | 0.0 |
| `partition_20260924_v17c_lp` | rf1-dir | working / historical | A | l3_lake_lobe_v1.py | R87-1 (ADQ-86: 8%) | 6 | 239.1 |
| `partition_20260924_v17d_alturasia` | rf1-dir | working / historical | A | l3_lake_lobe_v2.py | R87-1 (ADQ-86: 8%) | 6 | 254.8 |
| `partition_20260924_v17d_arisca_ulthwain` | rf1-dir | working / historical | A | l3_lake_lobe_v2.py | R87-1 (ADQ-86: 8%) | 6 | 149.0 |
| `partition_20260924_v17d_ela_tarem` | rf1-dir | working / historical | A | l3_lake_lobe_v2.py | R87-1 (ADQ-86: 8%) | 6 | 154.6 |
| `partition_20260924_v17d_kal_torith` | rf1-dir | working / historical | A | l3_lake_lobe_v2.py | R87-1 (ADQ-86: 8%) | 6 | 213.4 |
| `partition_20260924_v17d_kal_ushar` | rf1-dir | working / historical | A | l3_lake_lobe_v2.py | R87-1 (ADQ-86: 8%) | 6 | 171.9 |
| `partition_20260924_v17d_karas_guran` | rf1-dir | working / historical | A | l3_lake_lobe_v2.py | R87-1 (ADQ-86: 8%) | 6 | 214.0 |
| `partition_20260924_v17d_kethara` | rf1-dir | working / historical | A | l3_lake_lobe_v2.py | R87-1 (ADQ-86: 8%) | 6 | 257.3 |
| `partition_20260924_v17d_lp` | rf1-dir | working / historical | A | l3_lake_lobe_v2.py | R87-1 (ADQ-86: 8%) | 6 | 239.1 |
| `partition_20260924_v17d_maris` | rf1-dir | working / historical | A | l3_lake_lobe_v2.py | R87-1 (ADQ-86: 8%) | 6 | 258.4 |
| `partition_20260925_v17e_ela_tarem` | rf1-dir | working / historical | A | l3_range_promote_v1.py | R90-3 | 5 | 154.2 |
| `partition_20260925_v17e_kal_ushar` | rf1-dir | working / historical | A | l3_range_promote_v1.py | R90-5 | 5 | 171.3 |
| `partition_20260925_v17e_polnaria` | rf1-dir | working / historical | A | l3_range_promote_v1.py | R90-3 | 5 | 256.7 |
| `partition_20261001_v1_farhold_group` | rf1-dir | working / historical | A | l3_world_island_layout_v1.py | R107-4 (the Titha plan), R107-5/6/7/8/9; R96, R106-4 (cliffs), R19, R2 | 5 | 36.6 |
| `partition_20261001_v2_farhold_group` | rf1-dir | working / historical | A | l3_world_island_layout_v3.py | R107-4, R107-5/6/7/8/9; R96, R106-4, R19, R23-1, derivation 11; R111 ( | 5 | 36.6 |
| `physics_mask_20260922_v1` | rf1-dir | PRODUCTION (in the current freeze: climate_stage_freeze_2026 | B | c1_physics_mask_v1.py | audit F10 (D03, D04) | 2 | 0.5 |
| `plates_20260919_v1` | rf1-dir | working / historical | B | plates_gazetteer_v1.py | R14-4 conventions; R15 rulings; proposals only, adopts nothing | 4 | 10.2 |
| `plates_20260919_v2` | rf1-dir | working / historical | B | plates_gazetteer_v2.py | R14-4 conventions; R15/R16 rulings; registration + proposals only | 4 | 3.0 |
| `plates_20260919_v3` | rf1-dir | working / historical | B | plates_lone_clusters_v1.py | ADQ-13; R17-1 exemplars; ask-dont-decide (master prompt §2) | 5 | 4.6 |
| `plates_before_after_20260926_v1_ela_tarem` | rf1-dir | working / historical | A | plates_before_after_v1.py | the author 2026-09-25: review with a critical eye against the referenc | 3 | 1.9 |
| `plates_before_after_20260926_v1_lp` | rf1-dir | working / historical | A | plates_before_after_v1.py | R93-R99; the fidelity specification point 13 | 3 | 1.3 |
| `plates_before_after_20260926_v2_ela_tarem` | rf1-dir | working / historical | A | plates_before_after_v1.py | R93-R99; the fidelity specification point 13 | 3 | 1.5 |
| `plates_fjord_review_20260926_v5_lp` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.4 |
| `plates_fjord_review_20260926_v6_lp` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.4 |
| `plates_fjord_review_20260926_v7_lp` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.4 |
| `plates_fjord_review_20260927_v1_arisca_ulthwain` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.2 |
| `plates_fjord_review_20260927_v1_kal_torith` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.2 |
| `plates_fjord_review_20260927_v1_kethara` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.2 |
| `plates_fjord_review_20260927_v1_lp` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.4 |
| `plates_fjord_review_20260927_v2_kethara` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.2 |
| `plates_fjord_review_20260927_v2_lp` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.4 |
| `plates_fjord_review_20260929_r1_arisca_ulthwain` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.2 |
| `plates_fjord_review_20260929_r1_kal_torith` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.2 |
| `plates_fjord_review_20260929_r1_kethara` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.2 |
| `plates_fjord_review_20260929_r1_lp` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.4 |
| `plates_fjord_review_20261001_c1_arisca_ulthwain` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.2 |
| `plates_fjord_review_20261001_c1_lp` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.4 |
| `plates_fjord_review_20261001_c2_arisca_ulthwain` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.2 |
| `plates_fjord_review_20261001_c2_kal_torith` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.2 |
| `plates_fjord_review_20261001_c2_lp` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.4 |
| `plates_fjord_review_20261001_r2_kethara` | rf1-dir | working / historical | A | plates_fjord_review_v1.py | R94, R95; the fidelity specification point 10 | 3 | 1.2 |
| `plates_review_20260926_v2_ela_tarem` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 9.3 |
| `plates_review_20260926_v3_ela_tarem` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 9.2 |
| `plates_review_20260926_v4_ela_tarem` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 9.2 |
| `plates_review_20260926_v5_ela_tarem` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 9.2 |
| `plates_review_20260926_v5_lp` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 10.6 |
| `plates_review_20260926_v6_ela_tarem` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 9.2 |
| `plates_review_20260926_v6_lp` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 10.6 |
| `plates_review_20260926_v7_ela_tarem` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 9.3 |
| `plates_review_20260926_v7_lp` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 10.7 |
| `plates_review_20260927_v1_arisca_ulthwain` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 10.6 |
| `plates_review_20260927_v1_kal_torith` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 8.1 |
| `plates_review_20260927_v1_kethara` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 9.3 |
| `plates_review_20260927_v1_lp` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 10.7 |
| `plates_review_20260927_v1_sironia` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 6.7 |
| `plates_review_20260927_v2_ela_tarem` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 9.8 |
| `plates_review_20260927_v2_kethara` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 9.7 |
| `plates_review_20260927_v2_lp` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 10.9 |
| `plates_review_20260929_r1_arisca_ulthwain` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 10.5 |
| `plates_review_20260929_r1_ela_tarem` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 9.8 |
| `plates_review_20260929_r1_kal_torith` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 8.6 |
| `plates_review_20260929_r1_kethara` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 9.5 |
| `plates_review_20260929_r1_lp` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 10.9 |
| `plates_review_20260929_r1_sironia` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 6.7 |
| `plates_review_20260929_v1_alturasia` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 8.6 |
| `plates_review_20260929_v1_kal_ushar` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 6.9 |
| `plates_review_20260929_v1_karas_guran` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 9.0 |
| `plates_review_20260929_v1_maris` | rf1-dir | working / historical | A | plates_review_v1.py | the fidelity specification point 13 | 3 | 5.2 |
| `plates_review_20260929_v1_polnaria` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 6.1 |
| `plates_review_20261001_c1_alturasia` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 8.6 |
| `plates_review_20261001_c1_arisca_ulthwain` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 10.5 |
| `plates_review_20261001_c1_ela_tarem` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 9.8 |
| `plates_review_20261001_c1_kal_ushar` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 6.9 |
| `plates_review_20261001_c1_lp` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 10.9 |
| `plates_review_20261001_c1_maris` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 5.2 |
| `plates_review_20261001_c2_alturasia` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 8.6 |
| `plates_review_20261001_c2_arisca_ulthwain` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 10.5 |
| `plates_review_20261001_c2_ela_tarem` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 9.8 |
| `plates_review_20261001_c2_kal_torith` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 8.6 |
| `plates_review_20261001_c2_lp` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 10.9 |
| `plates_review_20261001_r2_karas_guran` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 9.0 |
| `plates_review_20261001_r2_kethara` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 9.5 |
| `plates_review_20261001_v2_farhold_group` | rf1-dir | working / historical | A | plates_review_v2.py | the fidelity specification point 13 | 3 | 3.4 |
| `plates_sheets_20260919_v1` | rf1-dir | working / historical | B | plates_sheets_v1.py | R14-4; R15/R16/R17/R18; proposals only | 13 | 8.0 |
| `plates_v17_20260925_v1_lp` | rf1-dir | working / historical | A | plates_sheet_build_v1.py | ADQ-98 GO; the author 2026-09-25 'build full sheet, include plains upl | 6 | 8.1 |
| `plates_v17_20260925_v2_ela_tarem` | rf1-dir | working / historical | A | plates_sheet_build_v1.py | ADQ-98 GO; the author 2026-09-25 'build full sheet, include plains upl | 6 | 10.5 |
| `plates_v17_20260925_v2_lp` | rf1-dir | working / historical | A | plates_sheet_build_v1.py | ADQ-98 GO; the author 2026-09-25 'build full sheet, include plains upl | 6 | 8.1 |
| `plates_v17_20260925_v3_ela_tarem` | rf1-dir | working / historical | A | plates_sheet_build_v1.py | ADQ-98 GO; the author 2026-09-25 'build full sheet, include plains upl | 6 | 10.5 |
| `plates_v17_20260926_v1_ela_tarem` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R99; the fidelity specification (2026-09-25) | 6 | 10.2 |
| `plates_v17_20260926_v2_ela_tarem` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R99; the fidelity specification | 6 | 10.1 |
| `plates_v17_20260926_v3_ela_tarem` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R99; the fidelity specification | 6 | 10.1 |
| `plates_v17_20260926_v4_ela_tarem` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R99; the fidelity specification | 6 | 10.1 |
| `plates_v17_20260926_v5_ela_tarem` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R100; the fidelity specification | 6 | 10.1 |
| `plates_v17_20260926_v5_lp` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R99; the fidelity specification | 6 | 8.4 |
| `plates_v17_20260926_v6_ela_tarem` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R102; the fidelity specification | 6 | 10.4 |
| `plates_v17_20260926_v6_lp` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R100; the fidelity specification | 6 | 8.4 |
| `plates_v17_20260926_v7_ela_tarem` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R102; the fidelity specification | 6 | 10.3 |
| `plates_v17_20260926_v7_lp` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R102; the fidelity specification | 6 | 8.4 |
| `plates_v17_20260927_v1_arisca_ulthwain` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R104; the fidelity specification | 4 | 3.3 |
| `plates_v17_20260927_v1_kal_torith` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R104; the fidelity specification | 4 | 3.3 |
| `plates_v17_20260927_v1_kethara` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R104; the fidelity specification | 4 | 3.9 |
| `plates_v17_20260927_v1_lp` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R102; the fidelity specification | 6 | 8.4 |
| `plates_v17_20260927_v1_sironia` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R104; the fidelity specification | 4 | 3.0 |
| `plates_v17_20260927_v2_ela_tarem` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R104; the fidelity specification | 6 | 10.4 |
| `plates_v17_20260927_v2_kethara` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R104; the fidelity specification | 4 | 4.0 |
| `plates_v17_20260927_v2_lp` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R104; the fidelity specification | 6 | 8.4 |
| `plates_v17_20260929_r1_arisca_ulthwain` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R106; the fidelity specification | 4 | 3.3 |
| `plates_v17_20260929_r1_ela_tarem` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R106; the fidelity specification | 6 | 10.4 |
| `plates_v17_20260929_r1_kal_torith` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R106; the fidelity specification | 4 | 3.7 |
| `plates_v17_20260929_r1_kethara` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R106; the fidelity specification | 4 | 4.0 |
| `plates_v17_20260929_r1_lp` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R106; the fidelity specification | 6 | 8.4 |
| `plates_v17_20260929_r1_sironia` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R106; the fidelity specification | 4 | 3.0 |
| `plates_v17_20260929_v1_alturasia` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R106; the fidelity specification | 4 | 4.0 |
| `plates_v17_20260929_v1_kal_ushar` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R106; the fidelity specification | 4 | 3.6 |
| `plates_v17_20260929_v1_karas_guran` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R106; the fidelity specification | 4 | 3.8 |
| `plates_v17_20260929_v1_maris` | rf1-dir | working / historical | A | plates_sheet_build_v3.py | R93-R106; the fidelity specification | 4 | 3.2 |
| `plates_v17_20260929_v1_polnaria` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 4 | 1.9 |
| `plates_v17_20261001_c1_alturasia` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 4 | 4.0 |
| `plates_v17_20261001_c1_arisca_ulthwain` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 4 | 3.3 |
| `plates_v17_20261001_c1_ela_tarem` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 6 | 10.4 |
| `plates_v17_20261001_c1_kal_ushar` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 4 | 3.6 |
| `plates_v17_20261001_c1_lp` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 6 | 8.4 |
| `plates_v17_20261001_c1_maris` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 4 | 3.2 |
| `plates_v17_20261001_c2_alturasia` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 4 | 4.0 |
| `plates_v17_20261001_c2_arisca_ulthwain` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 4 | 3.3 |
| `plates_v17_20261001_c2_ela_tarem` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 6 | 10.4 |
| `plates_v17_20261001_c2_kal_torith` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 4 | 3.7 |
| `plates_v17_20261001_c2_lp` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 6 | 8.4 |
| `plates_v17_20261001_r2_karas_guran` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 4 | 3.8 |
| `plates_v17_20261001_r2_kethara` | rf1-dir | working / historical | A | plates_sheet_build_v4.py | R93-R106; the fidelity specification | 4 | 4.0 |
| `plates_v17_20261001_v2_farhold_group` | rf1-dir | working / historical | A | plates_sheet_build_v5.py | R107; the fidelity specification | 4 | 1.9 |
| `polar_bands_20260922_v1` | rf1-dir | working / historical | B | c1_polar_bands_v1.py | R51-1 (obliquity 24 deg); master prompt 3b (configuration-derived, sur | 1 | 0.0 |
| `polnaria_20260918` | rf1-dir | working / historical | C | ? l3_heights_r7_v1.py, l3_ranges_from_circles_v1.py | — | 0 | 0.0 |
| `polnaria_20260918_v2` | rf1-dir | working / historical | C | l3_polnaria_extract_v1.py | — | 7 | 1.7 |
| `polnaria_20260918_v3` | rf1-dir | working / historical | C | l3_polnaria_extract_v1.py | — | 7 | 1.9 |
| `polnaria_20260918_v4` | rf1-dir | PRODUCTION LINEAGE (upstream of polnaria_world_20260919_v3) | C | l3_polnaria_extract_v1.py | — | 20 | 900.0 |
| `polnaria_20260918_v5` | rf1-dir | working / historical | C | l3_polnaria_extract_v1.py | — | 6 | 1.4 |
| `polnaria_world_20260919_v2` | rf1-dir | working / historical | A | c1_polnaria_to_world_v2.py | R6-3 overlay, R5-4 preservation, R10-4 fitted projection; heals audit  | 2 | 0.1 |
| `polnaria_world_20260919_v3` | rf1-dir | PRODUCTION (in the current freeze: climate_stage_freeze_2026 | A | c1_polnaria_to_world_v3.py | R6-3 overlay, R5-4 preservation, R10-4 fitted projection; v3 corrects  | 2 | 0.1 |
| `range_atlas_20260924_v1` | rf1-dir | working / historical | B | c1_range_atlas_v1.py | R88-2 | 13 | 5.3 |
| `range_type_proposal_20260924_v1` | rf1-dir | working / historical | A | c1_range_type_proposal_v1.py | R88-2 | 13 | 5.3 |
| `range_types_ruled_20260925_v1` | rf1-dir | working / historical | A | c1_range_types_ruled_v1.py | R89 | 2 | 0.0 |
| `range_types_ruled_20260925_v2` | rf1-dir | working / historical | A | c1_range_types_ruled_v2.py | R89 | 2 | 0.0 |
| `range_types_ruled_20260925_v3` | rf1-dir | working / historical | A | c1_range_types_ruled_v3.py | R90-4 | 2 | 0.0 |
| `range_types_ruled_20260925_v4` | rf1-dir | working / historical | A | c1_range_types_ruled_v4.py | R90-4 | 2 | 0.0 |
| `ranges_20260918` | rf1-dir | working / historical | C | l3_ranges_from_circles_v1.py | — | 2 | 0.9 |
| `ranges_20260918_v2` | rf1-dir | working / historical | C | l3_ranges_from_circles_v1.py | — | 18 | 6.7 |
| `ranges_20260918_v3` | rf1-dir | PRODUCTION LINEAGE (upstream of partition_20260919_v2) | C | l3_ranges_from_circles_v1.py | — | 23 | 9.1 |
| `ranges_20260925_v4_ela_tarem` | rf1-dir | working / historical | A | l3_range_promote_v1.py | R90-3 | 2 | 0.6 |
| `ranges_20260925_v4_kal_ushar` | rf1-dir | working / historical | A | l3_range_promote_v1.py | R90-5 | 2 | 0.6 |
| `ranges_20260925_v4_polnaria` | rf1-dir | working / historical | A | l3_range_promote_v1.py | R90-3 | 2 | 0.9 |
| `review_sites_20260926_v2_ela_tarem` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260926_v3_ela_tarem` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260926_v4_ela_tarem` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260926_v5_ela_tarem` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260926_v5_lp` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260926_v6_ela_tarem` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260926_v6_lp` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260926_v7_ela_tarem` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260926_v7_lp` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260927_v1_arisca_ulthwain` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260927_v1_kal_torith` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260927_v1_kethara` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260927_v1_lp` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260927_v1_sironia` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260927_v2_ela_tarem` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260927_v2_kethara` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260927_v2_lp` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260929_r1_arisca_ulthwain` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260929_r1_ela_tarem` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260929_r1_kal_torith` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260929_r1_kethara` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260929_r1_lp` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260929_r1_sironia` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260929_v1_alturasia` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260929_v1_kal_ushar` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260929_v1_karas_guran` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260929_v1_maris` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20260929_v1_polnaria` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_c1_alturasia` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_c1_arisca_ulthwain` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_c1_ela_tarem` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_c1_kal_ushar` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_c1_lp` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_c1_maris` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_c2_alturasia` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_c2_arisca_ulthwain` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_c2_ela_tarem` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_c2_kal_torith` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_c2_lp` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_r2_karas_guran` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_r2_kethara` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `review_sites_20261001_v2_farhold_group` | rf1-dir | working / historical | A | c1_review_sites_v1.py | the fidelity specification point 13 | 3 | 0.0 |
| `rough_country_bindings_20260926_v1` | rf1-dir | working / historical | A | c1_rough_country_bindings_v1.py | R101-1 (ADQ-114 answered: the bindings spreadsheet); R100-2 | 3 | 0.0 |
| `rough_country_locator_20260926_v1` | rf1-dir | working / historical | B | c1_rough_country_locator_v1.py | R100-2 (ADQ-110 answered; the 28-region rough-country schedule); the d | 14 | 12.1 |
| `rough_region_bindings_20260926_v1` | rf1-dir | working / historical | A | c1_rough_region_bindings_v1.py | R101-1 (the bindings); R102-1/2 (the regional envelope, the kinds, the | 3 | 0.0 |
| `rough_region_bindings_20260926_v2` | rf1-dir | working / historical | A | c1_rough_region_bindings_v2.py | R103-2 (ADQ-125 a: the four further tilts); R101-1; R102-1/2; R100-2 ( | 3 | 0.0 |
| `routing_qa_20260926_v1_ela_tarem` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 388.7 |
| `routing_qa_20260926_v2_ela_tarem` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 388.7 |
| `routing_qa_20260926_v3_ela_tarem` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 388.6 |
| `routing_qa_20260926_v4_ela_tarem` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 388.6 |
| `routing_qa_20260926_v5_ela_tarem` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 388.6 |
| `routing_qa_20260926_v5_lp` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 607.9 |
| `routing_qa_20260926_v6_ela_tarem` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 388.6 |
| `routing_qa_20260926_v6_lp` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 607.9 |
| `routing_qa_20260926_v7_ela_tarem` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 388.5 |
| `routing_qa_20260926_v7_lp` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 607.7 |
| `routing_qa_20260927_v1_arisca_ulthwain` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 362.9 |
| `routing_qa_20260927_v1_kal_torith` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 691.6 |
| `routing_qa_20260927_v1_kethara` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 762.7 |
| `routing_qa_20260927_v1_lp` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 607.7 |
| `routing_qa_20260927_v1_sironia` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 831.2 |
| `routing_qa_20260927_v2_ela_tarem` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 388.5 |
| `routing_qa_20260927_v2_kethara` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 762.6 |
| `routing_qa_20260927_v2_lp` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 607.8 |
| `routing_qa_20260929_r1_arisca_ulthwain` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 362.9 |
| `routing_qa_20260929_r1_ela_tarem` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 388.5 |
| `routing_qa_20260929_r1_kal_torith` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 691.5 |
| `routing_qa_20260929_r1_kethara` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 762.6 |
| `routing_qa_20260929_r1_lp` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 607.8 |
| `routing_qa_20260929_r1_sironia` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 831.1 |
| `routing_qa_20260929_v1_alturasia` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 771.8 |
| `routing_qa_20260929_v1_kal_ushar` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 402.9 |
| `routing_qa_20260929_v1_karas_guran` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 655.5 |
| `routing_qa_20260929_v1_maris` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v2.py | the fidelity specification points 6, 7, 8, 13 | 7 | 842.5 |
| `routing_qa_20260929_v1_polnaria` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 682.9 |
| `routing_qa_20261001_c1_alturasia` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 771.8 |
| `routing_qa_20261001_c1_arisca_ulthwain` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 362.9 |
| `routing_qa_20261001_c1_ela_tarem` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 388.5 |
| `routing_qa_20261001_c1_kal_ushar` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 402.9 |
| `routing_qa_20261001_c1_lp` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 607.8 |
| `routing_qa_20261001_c1_maris` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 842.5 |
| `routing_qa_20261001_c2_alturasia` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 771.8 |
| `routing_qa_20261001_c2_arisca_ulthwain` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 362.9 |
| `routing_qa_20261001_c2_ela_tarem` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 388.5 |
| `routing_qa_20261001_c2_kal_torith` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 691.5 |
| `routing_qa_20261001_c2_lp` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 607.8 |
| `routing_qa_20261001_r2_karas_guran` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 655.5 |
| `routing_qa_20261001_r2_kethara` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 762.6 |
| `routing_qa_20261001_v2_farhold_group` | rf1-dir | working / historical | A | c1_terrain_routing_qa_v3.py | the fidelity specification points 6, 7, 8, 13 | 7 | 70.6 |
| `sea_cliff_check_20261001_v1` | rf1-dir | working / historical | B | c1_sea_cliff_check_v1.py | the author 2026-10-01 (ADQ-145: illiriac sea cliffs at most 1,100 m);  | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_c1_alturasia` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_c1_arisca_ulthwain` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_c1_ela_tarem` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_c1_kal_ushar` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_c1_lp` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_c1_maris` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_c2_alturasia` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_c2_arisca_ulthwain` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_c2_ela_tarem` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_c2_kal_torith` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_c2_lp` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_r2_karas_guran` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_r2_kethara` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_check_v2_20261001_v2_farhold_group` | rf1-dir | working / historical | A | c1_sea_cliff_check_v2.py | R107-7; R108-1 | 2 | 0.0 |
| `sea_cliff_collapse_20261001_c1_alturasia` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: app | 6 | 253.3 |
| `sea_cliff_collapse_20261001_c1_arisca_ulthwain` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: app | 6 | 148.0 |
| `sea_cliff_collapse_20261001_c1_ela_tarem` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: app | 6 | 154.0 |
| `sea_cliff_collapse_20261001_c1_kal_ushar` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: app | 6 | 171.0 |
| `sea_cliff_collapse_20261001_c1_lp` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: app | 6 | 237.4 |
| `sea_cliff_collapse_20261001_c1_maris` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: app | 6 | 256.6 |
| `sea_cliff_collapse_20261001_c2_alturasia` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: app | 6 | 253.3 |
| `sea_cliff_collapse_20261001_c2_arisca_ulthwain` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: app | 6 | 148.0 |
| `sea_cliff_collapse_20261001_c2_ela_tarem` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: app | 6 | 154.0 |
| `sea_cliff_collapse_20261001_c2_kal_torith` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: app | 6 | 212.7 |
| `sea_cliff_collapse_20261001_c2_lp` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: app | 6 | 237.4 |
| `sea_cliff_collapse_20261001_r2_karas_guran` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: app | 6 | 212.1 |
| `sea_cliff_collapse_20261001_r2_kethara` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: app | 6 | 255.4 |
| `sea_cliff_collapse_20261001_v2_farhold_group` | rf1-dir | working / historical | A | l3_sea_cliff_collapse_v1.py | R107-7; R108-1 | 5 | 29.2 |
| `seam_grade_20260929_r1_arisca_ulthwain` | rf1-dir | working / historical | A | l3_seam_grade_v3.py | R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (ra | 19 | 631.4 |
| `seam_grade_20260929_r1_ela_tarem` | rf1-dir | working / historical | A | l3_seam_grade_v3.py | R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (ra | 19 | 656.9 |
| `seam_grade_20260929_r1_kal_torith` | rf1-dir | working / historical | A | l3_seam_grade_v3.py | R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (ra | 19 | 906.5 |
| `seam_grade_20260929_r1_kethara` | rf1-dir | working / historical | A | l3_seam_grade_v3.py | R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (ra | 19 | 1088.6 |
| `seam_grade_20260929_r1_lp` | rf1-dir | working / historical | A | l3_seam_grade_v3.py | R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (ra | 19 | 1013.9 |
| `seam_grade_20260929_r1_sironia` | rf1-dir | working / historical | A | l3_seam_grade_v3.py | R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (ra | 18 | 1092.9 |
| `seam_grade_20260929_v1_alturasia` | rf1-dir | working / historical | A | l3_seam_grade_v3.py | R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (ra | 19 | 1079.4 |
| `seam_grade_20260929_v1_kal_ushar` | rf1-dir | working / historical | A | l3_seam_grade_v3.py | R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (ra | 19 | 729.8 |
| `seam_grade_20260929_v1_karas_guran` | rf1-dir | working / historical | A | l3_seam_grade_v3.py | R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (ra | 19 | 902.8 |
| `seam_grade_20260929_v1_maris` | rf1-dir | working / historical | A | l3_seam_grade_v3.py | R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (ra | 18 | 1094.2 |
| `seam_grade_20260929_v1_polnaria` | rf1-dir | working / historical | A | l3_seam_grade_v4.py | R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (ra | 18 | 1091.1 |
| `seam_grade_20261001_r2_karas_guran` | rf1-dir | working / historical | A | l3_seam_grade_v4.py | R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (ra | 19 | 902.8 |
| `seam_grade_20261001_r2_kethara` | rf1-dir | working / historical | A | l3_seam_grade_v4.py | R106-2 (the seam rule), R106-4 (long water-facing cliffs); ADQ-137 (ra | 19 | 1088.7 |
| `seam_grade_20261001_v2_farhold_group` | rf1-dir | working / historical | A | l3_seam_grade_v5.py | R106-2, R106-4 (once: the layout's arcs carry it); ADQ-137 | 12 | 124.0 |
| `shore_feather_20260924_lp_a050` | rf1-dir | working / historical | B | l3_shoreline_feather_v1.py | R85-3 (R84-3/R84-4) | 6 | 239.4 |
| `shore_feather_20260924_lp_a100` | rf1-dir | working / historical | B | l3_shoreline_feather_v1.py | R85-3 (R84-3/R84-4) | 6 | 239.4 |
| `shore_feather_20260924_lp_a200` | rf1-dir | working / historical | B | l3_shoreline_feather_v1.py | R85-3 (R84-3/R84-4) | 6 | 239.4 |
| `shore_feather_20260924_lp_a400` | rf1-dir | working / historical | B | l3_shoreline_feather_v1.py | R85-3 (R84-3/R84-4) | 6 | 239.4 |
| `shore_feather_20260924_lp_v2_a050` | rf1-dir | working / historical | B | l3_shoreline_feather_v2.py | R85-3 (R84-3/R84-4) | 6 | 239.4 |
| `shore_feather_20260924_lp_v2_a100` | rf1-dir | working / historical | B | l3_shoreline_feather_v2.py | R85-3 (R84-3/R84-4) | 6 | 239.4 |
| `shore_feather_20260924_lp_v2_a200` | rf1-dir | working / historical | B | l3_shoreline_feather_v2.py | R85-3 (R84-3/R84-4) | 6 | 239.4 |
| `shore_feather_20260924_lp_v2_a400` | rf1-dir | working / historical | B | l3_shoreline_feather_v2.py | R85-3 (R84-3/R84-4) | 6 | 239.4 |
| `shore_feather_20260924_lp_v3_a050` | rf1-dir | working / historical | B | l3_shoreline_feather_v3.py | R85-3 (R84-3/R84-4) | 6 | 239.4 |
| `shore_feather_20260924_lp_v3_a100` | rf1-dir | working / historical | B | l3_shoreline_feather_v3.py | R85-3 (R84-3/R84-4) | 6 | 239.4 |
| `shore_feather_20260924_lp_v3_a200` | rf1-dir | working / historical | B | l3_shoreline_feather_v3.py | R85-3 (R84-3/R84-4) | 6 | 239.4 |
| `shore_feather_20260924_lp_v3_a400` | rf1-dir | working / historical | B | l3_shoreline_feather_v3.py | R85-3 (R84-3/R84-4) | 6 | 239.4 |
| `spike_grade_20261001_c2_alturasia` | rf1-dir | working / historical | A | l3_spike_grade_v1.py | R110-1 (ADQ-159: flatten and grade to neighbours); audit D36 | 3 | 252.8 |
| `spike_grade_20261001_c2_arisca_ulthwain` | rf1-dir | working / historical | A | l3_spike_grade_v1.py | R110-1 (ADQ-159: flatten and grade to neighbours); audit D36 | 3 | 147.6 |
| `spike_grade_20261001_c2_ela_tarem` | rf1-dir | working / historical | A | l3_spike_grade_v1.py | R110-1 (ADQ-159: flatten and grade to neighbours); audit D36 | 3 | 153.6 |
| `spike_grade_20261001_c2_kal_torith` | rf1-dir | working / historical | A | l3_spike_grade_v1.py | R110-1 (ADQ-159: flatten and grade to neighbours); audit D36 | 3 | 212.2 |
| `spike_grade_20261001_c2_lp` | rf1-dir | working / historical | A | l3_spike_grade_v1.py | R110-1 (ADQ-159: flatten and grade to neighbours); audit D36 | 3 | 236.6 |
| `spike_grade_20261001_r2_karas_guran` | rf1-dir | working / historical | A | l3_spike_grade_v1.py | R110-1 (ADQ-159: flatten and grade to neighbours); audit D36 | 3 | 211.5 |
| `spike_grade_20261001_r2_kethara` | rf1-dir | working / historical | A | l3_spike_grade_v1.py | R110-1 (ADQ-159: flatten and grade to neighbours); audit D36 | 3 | 254.9 |
| `spike_grade_20261001_v2_farhold_group` | rf1-dir | working / historical | A | l3_spike_grade_v1.py | R110-1 (ADQ-159); audit D36 | 3 | 29.0 |
| `star_reef_test_20260922_v1` | rf1-dir | working / historical | C | — | R54-2; author direction 'Re-run the reef case first, then decide' | 1 | 0.0 |
| `uplift_field_20260924_v1_ela_tarem` | rf1-dir | working / historical | A | l3_uplift_field_v1.py | R85 (architecture §C); R87-3 (ADQ-88 polarity) | 4 | 62.0 |
| `uplift_field_20260924_v1_lp` | rf1-dir | working / historical | A | l3_uplift_field_v1.py | R85 (architecture §C); R87-3 (ADQ-88 polarity) | 4 | 101.4 |
| `uplift_field_20260925_v2_lp` | rf1-dir | working / historical | A | l3_uplift_field_v2.py | R90-1, R89 | 4 | 108.9 |
| `uplift_field_20260925_v3_ela_tarem` | rf1-dir | working / historical | A | l3_uplift_field_v3.py | R90-1, R90-3 | 4 | 67.1 |
| `uplift_field_20260925_v5_ela_tarem` | rf1-dir | working / historical | A | l3_uplift_field_v5.py | R90-2, R90-3 | 4 | 67.1 |
| `uplift_field_20260925_v5_lp` | rf1-dir | working / historical | A | l3_uplift_field_v5.py | R90-2 | 4 | 109.2 |
| `uplift_field_20260925_v6_ela_tarem` | rf1-dir | working / historical | A | l3_uplift_field_v6.py | R91 (ADQ-97); ADQ-98 GO; the author 2026-09-25 'build full sheet, incl | 4 | 68.7 |
| `uplift_field_20260925_v6_lp` | rf1-dir | working / historical | A | l3_uplift_field_v6.py | R91 (ADQ-97); ADQ-98 GO; the author 2026-09-25 'build full sheet, incl | 4 | 113.8 |
| `uplift_field_20260925_v7_ela_tarem` | rf1-dir | working / historical | A | l3_uplift_field_v7.py | R91 (ADQ-97); ADQ-98 GO; the author 2026-09-25 'build full sheet, incl | 4 | 69.1 |
| `uplift_field_20260925_v7_lp` | rf1-dir | working / historical | A | l3_uplift_field_v7.py | R91 (ADQ-97); ADQ-98 GO; the author 2026-09-25 'build full sheet, incl | 4 | 114.2 |
| `uplift_field_20260925_v8_ela_tarem` | rf1-dir | working / historical | A | l3_uplift_field_v8.py | R93 (ADQ-99 fix round; R93-4 maximum detail, heights and illiriac reli | 4 | 69.2 |
| `uplift_field_20260926_v1_ela_tarem` | rf1-dir | working / historical | A | l3_uplift_field_v11.py | R93-R99; the fidelity specification (2026-09-25); R94/R95/R98/R99; ADQ | 4 | 77.8 |
| `uplift_field_20260926_v1_lp` | rf1-dir | working / historical | A | l3_uplift_field_v11.py | R93-R99; the fidelity specification (2026-09-25); R94/R95/R98/R99; ADQ | 4 | 167.6 |
| `uplift_field_20260926_v3_ela_tarem` | rf1-dir | working / historical | A | l3_uplift_field_v13.py | R95, R98, R99; the fidelity specification points 4, 11; the S12 critic | 4 | 82.7 |
| `uplift_field_20260926_v3_lp` | rf1-dir | working / historical | A | l3_uplift_field_v13.py | R94, R95, R98; the fidelity specification points 10, 11; the S12 criti | 4 | 176.6 |
| `uplift_field_20260926_v4_ela_tarem` | rf1-dir | working / historical | A | l3_uplift_field_v15.py | R95, R98, R99; the fidelity specification points 4, 11; the S12 critic | 4 | 83.6 |
| `uplift_field_20260926_v4_lp` | rf1-dir | working / historical | A | l3_uplift_field_v14.py | R94, R95, R98; the fidelity specification points 10, 11; the S12 criti | 4 | 176.6 |
| `uplift_field_20260926_v5_ela_tarem` | rf1-dir | working / historical | A | l3_uplift_field_v17.py | R100-2 / R102-1 (ADQ-110 answered; the regional envelope); R101-1 (the | 4 | 99.1 |
| `uplift_field_20260926_v5_lp` | rf1-dir | working / historical | A | l3_uplift_field_v17.py | R100-2 / R102-1 (ADQ-110 answered; the regional envelope); R101-1 (the | 4 | 207.0 |
| `uplift_field_20260926_v6_lp` | rf1-dir | working / historical | A | l3_uplift_field_v17.py | R100-2 / R102-1 (regions, the regional envelope); R103-1/2 (LP-3 fjord | 4 | 207.6 |
| `uplift_field_20260927_v1_arisca_ulthwain` | rf1-dir | working / historical | A | l3_uplift_field_v20.py | R100-2/R102-1 (regions), R100-3/R101-3 (the island contract, ADQ-111 a | 4 | 97.6 |
| `uplift_field_20260927_v1_kal_torith` | rf1-dir | working / historical | A | l3_uplift_field_v20.py | R100-2/R102-1 (regions), R100-3/R101-3 (the island contract, ADQ-111 a | 4 | 180.1 |
| `uplift_field_20260927_v1_kethara` | rf1-dir | working / historical | A | l3_uplift_field_v20.py | R100-2/R102-1 (regions), R100-3/R101-3 (the island contract, ADQ-111 a | 4 | 157.2 |
| `uplift_field_20260927_v1_maris` | rf1-dir | working / historical | A | l3_uplift_field_v20.py | R100-2/R102-1 (regions), R100-3/R101-3 (the island contract, ADQ-111 a | 4 | 280.9 |
| `uplift_field_20260927_v1_sironia` | rf1-dir | working / historical | A | l3_uplift_field_v20.py | R100-2/R102-1 (regions), R100-3/R101-3 (the island contract, ADQ-111 a | 4 | 257.5 |
| `uplift_field_20260927_v2_ela_tarem` | rf1-dir | working / historical | A | l3_uplift_field_v20.py | R100-2/R102-1 (regions), R100-3/R101-3 (the island contract, ADQ-111 a | 4 | 101.6 |
| `uplift_field_20260927_v2_lp` | rf1-dir | working / historical | A | l3_uplift_field_v20.py | R100-2/R102-1 (regions), R100-3/R101-3 (the island contract, ADQ-111 a | 4 | 216.5 |
| `uplift_field_20260929_v1_alturasia` | rf1-dir | working / historical | A | l3_uplift_field_v20.py | R100-2/R102-1 (regions), R100-3/R101-3 (the island contract, ADQ-111 a | 4 | 163.4 |
| `uplift_field_20260929_v1_kal_ushar` | rf1-dir | working / historical | A | l3_uplift_field_v20.py | R100-2/R102-1 (regions), R100-3/R101-3 (the island contract, ADQ-111 a | 4 | 121.4 |
| `uplift_field_20260929_v1_karas_guran` | rf1-dir | working / historical | A | l3_uplift_field_v20.py | R100-2/R102-1 (regions), R100-3/R101-3 (the island contract, ADQ-111 a | 4 | 124.5 |
| `uplift_field_20260929_v1_polnaria` | rf1-dir | working / historical | A | l3_uplift_field_v21.py | R100-2/R102-1 (regions), R100-3/R101-3 (the island contract, ADQ-111 a | 4 | 59.7 |
| `uplift_field_20261001_r2_karas_guran` | rf1-dir | working / historical | A | l3_uplift_field_v22.py | R108-4 (ADQ-154 b); R100-3 / R101-3 / R104-7 (the island contract); au | 4 | 124.5 |
| `uplift_field_20261001_r2_kethara` | rf1-dir | working / historical | A | l3_uplift_field_v22.py | R108-4 (ADQ-154 b); R100-3 / R101-3 / R104-7 (the island contract); au | 4 | 157.2 |
| `uplift_field_20261001_v1_farhold_group` | rf1-dir | working / historical | A | l3_world_island_field_v1.py | R107-6 (forms by age), R99 / Stage C v11 (the type-4 explicit-plateau  | 4 | 35.5 |
| `uplift_field_20261001_v2_farhold_group` | rf1-dir | working / historical | A | l3_world_island_field_v3.py | R107-6, R99 / Stage C v11 (the type-4 explicit path), R15-5; R111; R10 | 4 | 35.5 |
| `v17_window_scores_20260925_v1` | rf1-dir | working / historical | A | c1_v17_window_score_v1.py | ADQ-98 / R92 (sheet sign-off evidence) | 2 | 0.0 |
| `v17_window_scores_20260925_v2` | rf1-dir | working / historical | A | c1_v17_window_score_v1.py | ADQ-98 / R92 (sheet sign-off evidence) | 2 | 0.0 |
| `warming_screen_20260922_v1` | rf1-dir | working / historical | C | c1_warming_screen_v1.py | — | 1 | 0.0 |
| `world_island_frames_20261001_v1` | rf1-dir | working / historical | B | c1_world_island_frames_v1.py | R107-10 (ADQ-148 b: one group frame); R85-1 / ADQ-77 a (1.0 km/px); R1 | 3 | 0.0 |
| `world_island_outline_20261001_v1_farhold_group` | rf1-dir | working / historical | A | l3_world_island_outline_v2.py | R107-1/2/3/11/12/13 (batch 23); R109-1 (ADQ-155: a sea bay with a narr | 4 | 1.1 |
| `world_island_outline_20261001_v2_farhold_group` | rf1-dir | working / historical | A | l3_world_island_outline_v2.py | R107-1/2/3/11/12/13; R109-1 (ADQ-155), R109-4 (ADQ-158); R86-1 (the fe | 4 | 1.1 |
| `world_stitch_20260921_v1` | rf1-dir | PRODUCTION (in the current freeze: climate_stage_freeze_2026 | A | c1_world_stitch_v1.py | R40-2 (handoff §4.6): eleven FINAL sheets + R5-4 islands + polar hando | 5 | 1.3 |
| `review` | rf2-dir | working / historical | C | ? l3_boundary_contracts_v2.py, review_hill_art_v3.py | 2026-09-18_R11, 2026-09-19_R14, 2026-09-19_R16 | 3 | 2.1 |
| `A1_STATE` | rf1-loose | working / historical | D | — | — | 1 | 0.0 |
| `_A2_montage_all` | rf1-loose | working / historical | D | — | — | 1 | 0.4 |
| `_a3_sironia_candidates` | rf1-loose | working / historical | C | ? c1_l8_rift_falls_candidates_v1.py, c1_lone_cluster_candidates_v2.py | — | 1 | 0.1 |
| `_a3_sironia_diag` | rf1-loose | working / historical | C | a3_sironia_diag.py | — | 1 | 0.0 |
| `_a3_sironia_union` | rf1-loose | working / historical | C | ? c1_rough_country_bindings_v1.py, c1_registration_review_v1.py | — | 1 | 0.0 |
| `_air2d_v5_p2c_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_air2d_v5_p2c_null_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_crop1to1_alturasia_0` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.8 |
| `_crop1to1_alturasia_1` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.7 |
| `_crop1to1_alturasia_2` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.2 |
| `_crop1to1_alturasia_3` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.4 |
| `_crop1to1_arisca_ulthwain_0` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.1 |
| `_crop1to1_arisca_ulthwain_1` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.7 |
| `_crop1to1_arisca_ulthwain_2` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.2 |
| `_crop1to1_arisca_ulthwain_3` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.4 |
| `_crop1to1_ela_tarem_0` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.8 |
| `_crop1to1_ela_tarem_1` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.3 |
| `_crop1to1_ela_tarem_2` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.8 |
| `_crop1to1_ela_tarem_3` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.6 |
| `_crop1to1_kal_torith_0` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.7 |
| `_crop1to1_kal_torith_1` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.2 |
| `_crop1to1_kal_torith_2` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.7 |
| `_crop1to1_kal_torith_3` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.5 |
| `_crop1to1_kal_ushar_0` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.9 |
| `_crop1to1_kal_ushar_1` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.4 |
| `_crop1to1_kal_ushar_2` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.8 |
| `_crop1to1_kal_ushar_3` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.5 |
| `_crop1to1_karas_guran_0` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.4 |
| `_crop1to1_karas_guran_1` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.5 |
| `_crop1to1_karas_guran_2` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.3 |
| `_crop1to1_karas_guran_3` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.3 |
| `_crop1to1_kethara_0` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.2 |
| `_crop1to1_kethara_1` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.8 |
| `_crop1to1_kethara_2` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.5 |
| `_crop1to1_kethara_3` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.5 |
| `_crop1to1_lp_0` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.4 |
| `_crop1to1_lp_1` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.7 |
| `_crop1to1_lp_2` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.3 |
| `_crop1to1_lp_3` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.3 |
| `_crop1to1_maris_0` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 2.0 |
| `_crop1to1_maris_1` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.9 |
| `_crop1to1_maris_2` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 2.0 |
| `_crop1to1_maris_3` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.2 |
| `_crop1to1_sironia_0` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.6 |
| `_crop1to1_sironia_1` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.4 |
| `_crop1to1_sironia_2` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.6 |
| `_crop1to1_sironia_3` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.5 |
| `_diag_legacyD` | rf1-loose | working / historical | D | — | — | 1 | 0.0 |
| `_extraction_rf1_alturasia` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.8 |
| `_extraction_rf1_alturasia-1` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.8 |
| `_extraction_rf1_arisca_ulthwain` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.5 |
| `_extraction_rf1_ela_tarem` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.3 |
| `_extraction_rf1_kal_torith` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.6 |
| `_extraction_rf1_kal_ushar` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.3 |
| `_extraction_rf1_karas_guran` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.6 |
| `_extraction_rf1_kethara` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.7 |
| `_extraction_rf1_lp` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.2 |
| `_extraction_rf1_lp-1` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 1.2 |
| `_extraction_rf1_maris` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.9 |
| `_extraction_rf1_sironia` | rf1-loose | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 0.6 |
| `_gate_crops_alturasia` | rf1-loose | working / historical | D | — | — | 1 | 0.4 |
| `_gate_crops_lp` | rf1-loose | working / historical | D | — | — | 1 | 0.4 |
| `_l6_v10_p2b_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever B | 2 | 0.0 |
| `_l6_v10_p2b_attempt2.log` | rf1-loose | working / historical | C | — | R81 lever B | 2 | 0.0 |
| `_leverC_L6_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L7_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L8_alturasia_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L8_alturasia_attempt2.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L8_arisca_ulthwain_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L8_ela_tarem_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L8_kal_torith_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L8_kal_ushar_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L8_karas_guran_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L8_karas_guran_attempt2.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L8_kethara_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L8_lp_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L8_maris_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L8_polnaria_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_L8_sironia_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_air2d_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_coupling_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_freeze_f0_attempt1.log` | rf1-loose | frozen input of historical freeze(s) | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_freeze_f1_attempt1.log` | rf1-loose | frozen input of historical freeze(s) | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_freeze_f2_attempt1.log` | rf1-loose | frozen input of historical freeze(s) | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_freeze_f3_attempt1.log` | rf1-loose | frozen input of historical freeze(s) | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_freeze_f4_attempt1.log` | rf1-loose | frozen input of historical freeze(s) | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_freeze_f5_attempt1.log` | rf1-loose | frozen input of historical freeze(s) | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_freeze_f6_attempt1.log` | rf1-loose | frozen input of historical freeze(s) | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_freeze_f7_attempt1.log` | rf1-loose | frozen input of historical freeze(s) | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_ocean_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_stageA_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_thermal_core_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverC_winds_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever C | 2 | 0.0 |
| `_leverD_L8_alturasia_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_L8_arisca_ulthwain_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_L8_ela_tarem_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_L8_ela_tarem_attempt2.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_L8_ela_tarem_attempt3.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_L8_kal_torith_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_L8_kal_ushar_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_L8_karas_guran_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_L8_kethara_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_L8_lp_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_L8_maris_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_L8_polnaria_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_L8_polnaria_attempt2.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_L8_sironia_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_leverD_null_kal_torith_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever D | 2 | 0.0 |
| `_passes_all_rf1_alturasia` | rf1-loose | working / historical | C | ? rf1_pass_masks.py | — | 1 | 0.7 |
| `_passes_all_rf1_lp` | rf1-loose | working / historical | C | ? rf1_pass_masks.py | — | 1 | 0.9 |
| `_passes_rf1_alturasia` | rf1-loose | working / historical | C | ? rf1_pass_map.py | — | 1 | 0.8 |
| `_passes_rf1_lp` | rf1-loose | working / historical | C | ? rf1_pass_map.py | — | 1 | 1.1 |
| `_recycling_diag_p2b_attempt1.log` | rf1-loose | working / historical | C | — | R81 lever B | 2 | 0.0 |
| `a3_registration_check` | rf1-loose | working / historical | C | a3_registration_check.py | — | 1 | 0.0 |
| `a3_registration_check_union` | rf1-loose | working / historical | D | — | — | 1 | 0.0 |
| `alturasia_manual_passes` | rf1-loose | working / historical | C | ? rf1_pass_masks.py, complete_extraction_layers_v2.py | — | 1 | 0.0 |
| `alturasia_manual_passes_stats` | rf1-loose | working / historical | C | ? rf1_pass_masks.py | — | 1 | 0.0 |
| `alturasia_rf1_hills` | rf1-loose | working / historical | C | ? hill_extract_rf1.py, extract_hill_ink_v2.py | — | 2 | 64.8 |
| `alturasia_rf1_masks` | rf1-loose | working / historical | C | ? l3_ranges_from_circles_v1.py, review_inner_foothills_v4.py | — | 2 | 1.6 |
| `alturasia_rf1_passes` | rf1-loose | working / historical | C | ? rf1_pass_masks.py, l3_b1_render.py | — | 2 | 0.1 |
| `alturasia_rf1_stats` | rf1-loose | working / historical | C | ? l3_heights_v13_v1.py, l3_heights_r7_v1.py | — | 1 | 0.0 |
| `arisca_ulthwain_rf1_hills` | rf1-loose | working / historical | C | ? hill_extract_rf1.py, extract_hill_ink_v2.py | — | 2 | 30.2 |
| `arisca_ulthwain_rf1_masks` | rf1-loose | working / historical | C | ? l3_ranges_from_circles_v1.py, review_inner_foothills_v4.py | — | 2 | 0.9 |
| `arisca_ulthwain_rf1_passes` | rf1-loose | working / historical | C | ? rf1_pass_masks.py, l3_b1_render.py | — | 2 | 0.1 |
| `arisca_ulthwain_rf1_stats` | rf1-loose | working / historical | C | ? l3_heights_v13_v1.py, l3_heights_r7_v1.py | — | 1 | 0.0 |
| `authored_drainage_v1` | rf1-loose | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | C | ? l3_heights_v13_v1.py, l3_heights_v13_v1.py | R34-2 (Phase 3): frozen detail-stage inputs. Any consumer finding a ha | 1 | 0.0 |
| `authored_drainage_v2` | rf1-loose | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | C | ? analyze_catalog_v1.py, analyze_catalog_v2.py | R34-2 (Phase 3): frozen detail-stage inputs. Any consumer finding a ha | 1 | 0.0 |
| `authored_lone_classes_v1` | rf1-loose | working / historical | C | ? l3_heights_v12_v1.py, l3_heights_v12_v1.py | 2026-09-19_R22 | 1 | 0.0 |
| `boundary_contracts_20260920_v1` | rf1-loose | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_boundary_contracts_v1.py | R32-2 step 3 / DT-01: one record per pair; no consumer may default a j | 1 | 0.4 |
| `boundary_contracts_20260920_v2` | rf1-loose | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_boundary_contracts_v2.py | R34-2 (Phase 3 ordered) on R32-1/R32-2; v1 skeleton resolved with meas | 1 | 1.5 |
| `boundary_contracts_20260920_v3` | rf1-loose | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_boundary_contracts_v3.py | R34-2 (Phase 3 ordered) on R32-1/R32-2; v1 skeleton resolved with meas | 1 | 1.6 |
| `boundary_contracts_20260920_v4` | rf1-loose | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_boundary_contracts_v4.py | R34-2 (Phase 3 ordered) on R32-1/R32-2; v1 skeleton resolved with meas | 1 | 1.6 |
| `climate_stage_freeze_20260922_exp_noridge_v1` | rf1-loose | experiment | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_exp_ridge_v1` | rf1-loose | experiment | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_exp_sth_v11` | rf1-loose | experiment | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_exp_sth_v12` | rf1-loose | experiment | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_exp_sth_v13` | rf1-loose | experiment | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_exp_sth_v14` | rf1-loose | experiment | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_exp_upw_v10` | rf1-loose | experiment | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_exp_upw_v9` | rf1-loose | experiment | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_v1` | rf1-loose | working / historical | C | ? analyze_catalog_v1.py, analyze_catalog_v2.py | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_v15` | rf1-loose | working / historical | C | ? analyze_catalog_v1.py, analyze_catalog_v2.py | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_v16` | rf1-loose | experiment | C | ? errata_e003.py | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_v2` | rf1-loose | working / historical | C | ? analyze_catalog_v1.py, analyze_catalog_v2.py | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_v3` | rf1-loose | working / historical | C | ? analyze_catalog_v1.py, analyze_catalog_v2.py | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_v4` | rf1-loose | PRODUCTION LINEAGE (upstream of l4_ocean_20260922_v6_base) | C | ? analyze_catalog_v1.py, analyze_catalog_v2.py | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_v5` | rf1-loose | PRODUCTION LINEAGE (upstream of l4_ocean_ebm_couple_20260922 | C | ? analyze_catalog_v1.py, analyze_catalog_v2.py | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_v6` | rf1-loose | working / historical | C | ? analyze_catalog_v1.py, analyze_catalog_v2.py | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_v7` | rf1-loose | PRODUCTION LINEAGE (upstream of l4_air2d_20260922_v3_r69_w4) | C | ? analyze_catalog_v1.py, analyze_catalog_v2.py | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260922_v8` | rf1-loose | working / historical | C | ? analyze_catalog_v1.py, analyze_catalog_v2.py | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260923_exp_replay_rp1_1` | rf1-loose | replay evidence (R72-4, byte-identical to adopted) | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260923_exp_replay_rp1_2` | rf1-loose | replay evidence (R72-4, byte-identical to adopted) | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260923_exp_replay_rp1_3` | rf1-loose | replay evidence (R72-4, byte-identical to adopted) | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260923_exp_replay_rp1_4` | rf1-loose | replay evidence (R72-4, byte-identical to adopted) | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260923_exp_replay_rp1_5` | rf1-loose | replay evidence (R72-4, byte-identical to adopted) | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260923_exp_replay_rp1_6` | rf1-loose | replay evidence (R72-4, byte-identical to adopted) | C | — | audit F08; pattern reused from the TERRAIN-stage freeze (R32/R34-2, DT | 1 | 0.0 |
| `climate_stage_freeze_20260924_exp_p2a_v1` | rf1-loose | experiment | A | c1_climate_stage_freeze_v6.py | R81 lever A | 2 | 0.0 |
| `climate_stage_freeze_20260924_exp_p2b_v1` | rf1-loose | experiment | A | c1_climate_stage_freeze_v6.py | R81 lever B | 2 | 0.0 |
| `climate_stage_freeze_20260924_exp_p2c_f0` | rf1-loose | experiment | A | c1_climate_stage_freeze_v6.py | R81 lever C | 2 | 0.0 |
| `climate_stage_freeze_20260924_exp_p2c_f1` | rf1-loose | experiment | A | c1_climate_stage_freeze_v6.py | R81 lever C | 2 | 0.0 |
| `climate_stage_freeze_20260924_exp_p2c_f2` | rf1-loose | experiment | A | c1_climate_stage_freeze_v6.py | R81 lever C | 2 | 0.0 |
| `climate_stage_freeze_20260924_exp_p2c_f3` | rf1-loose | experiment | A | c1_climate_stage_freeze_v6.py | R81 lever C | 2 | 0.0 |
| `climate_stage_freeze_20260924_exp_p2c_f4` | rf1-loose | experiment | A | c1_climate_stage_freeze_v6.py | R81 lever C | 2 | 0.0 |
| `climate_stage_freeze_20260924_exp_p2c_f5` | rf1-loose | experiment | A | c1_climate_stage_freeze_v6.py | R81 lever C | 2 | 0.0 |
| `climate_stage_freeze_20260924_exp_p2c_f6` | rf1-loose | experiment | A | c1_climate_stage_freeze_v6.py | R81 lever C | 2 | 0.0 |
| `climate_stage_freeze_20260924_exp_p2c_f7` | rf1-loose | experiment | A | c1_climate_stage_freeze_v6.py | R81 lever C | 2 | 0.0 |
| `cont_elev_alturasia_rf1` | rf1-loose | working / historical | C | ? b2_finalize_v6.sh, b2_rollout_v5.sh | — | 3 | 252.8 |
| `cont_elev_arisca_ulthwain_rf1` | rf1-loose | working / historical | C | ? b2_finalize_v6.sh, b2_rollout_v5.sh | — | 3 | 147.6 |
| `cont_elev_ela_tarem_rf1` | rf1-loose | working / historical | C | ? b2_finalize_v6.sh, b2_rollout_v5.sh | — | 3 | 164.0 |
| `cont_elev_kal_torith_rf1` | rf1-loose | working / historical | C | ? b2_finalize_v6.sh, b2_rollout_v5.sh | — | 3 | 212.2 |
| `cont_elev_kal_ushar_rf1` | rf1-loose | working / historical | C | ? b2_finalize_v6.sh, b2_rollout_v5.sh | — | 3 | 170.7 |
| `cont_elev_karas_guran_rf1` | rf1-loose | working / historical | C | ? b2_finalize_v6.sh, b2_rollout_v5.sh | — | 3 | 211.5 |
| `cont_elev_kethara_rf1` | rf1-loose | working / historical | C | ? b2_finalize_v6.sh, b2_rollout_v5.sh | — | 3 | 254.9 |
| `cont_elev_lp_rf1` | rf1-loose | working / historical | C | ? l3_integrity.py, summarize_review_v1.py | — | 3 | 236.6 |
| `cont_elev_maris_rf1` | rf1-loose | working / historical | C | ? b2_finalize_v6.sh, b2_rollout_v5.sh | — | 3 | 256.0 |
| `cont_elev_sironia_rf1` | rf1-loose | working / historical | C | ? b2_finalize_v6.sh, b2_rollout_v5.sh | — | 3 | 256.0 |
| `detail_stage_freeze_20260920_v1` | rf1-loose | working / historical | B | c1_detail_stage_freeze_v1.py | R34-2 (Phase 3): frozen detail-stage inputs. Any consumer finding a ha | 1 | 0.0 |
| `detail_stage_freeze_20260920_v2` | rf1-loose | working / historical | B | c1_detail_stage_freeze_v1.py | R34-2 (Phase 3): frozen detail-stage inputs. Any consumer finding a ha | 1 | 0.0 |
| `detail_stage_freeze_20260920_v3` | rf1-loose | working / historical | B | c1_detail_stage_freeze_v1.py | R34-2 (Phase 3): frozen detail-stage inputs. Any consumer finding a ha | 1 | 0.0 |
| `detail_stage_freeze_20260920_v4` | rf1-loose | working / historical | B | c1_detail_stage_freeze_v1.py | R34-2 (Phase 3): frozen detail-stage inputs. Any consumer finding a ha | 1 | 0.0 |
| `detail_stage_freeze_20260920_v5` | rf1-loose | working / historical | B | c1_detail_stage_freeze_v1.py | R34-2 (Phase 3): frozen detail-stage inputs. Any consumer finding a ha | 1 | 0.0 |
| `detail_stage_freeze_20260920_v6` | rf1-loose | working / historical | B | c1_detail_stage_freeze_v1.py | R34-2 (Phase 3): frozen detail-stage inputs. Any consumer finding a ha | 1 | 0.0 |
| `detail_stage_freeze_20260921_v7` | rf1-loose | working / historical | B | c1_detail_stage_freeze_v1.py | R34-2 (Phase 3): frozen detail-stage inputs. Any consumer finding a ha | 1 | 0.0 |
| `district_author_corrections_v1` | rf1-loose | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | C | ? l3_districts_v2.py, l3_districts_v2.py | R34-2 (Phase 3): frozen detail-stage inputs. Any consumer finding a ha | 1 | 0.0 |
| `ela_tarem_rf1_hills` | rf1-loose | working / historical | C | ? hill_extract_rf1.py, extract_hill_ink_v2.py | — | 2 | 33.2 |
| `ela_tarem_rf1_masks` | rf1-loose | working / historical | C | ? l3_ranges_from_circles_v1.py, review_inner_foothills_v4.py | — | 2 | 0.8 |
| `ela_tarem_rf1_passes` | rf1-loose | working / historical | C | ? rf1_pass_masks.py, l3_b1_render.py | — | 2 | 0.1 |
| `ela_tarem_rf1_stats` | rf1-loose | working / historical | C | ? l3_heights_v13_v1.py, l3_heights_r7_v1.py | — | 1 | 0.0 |
| `farhold_track_20260921_v1` | rf1-loose | working / historical | A | c1_farhold_track_v1.py | R41 (the author's Farhold group assignment), R42-2 (hotspot = Titha +  | 1 | 0.0 |
| `farhold_track_20260921_v2` | rf1-loose | working / historical | A | c1_farhold_track_v2.py | R41 (the author's Farhold group assignment), R42-2 (hotspot = Titha +  | 1 | 0.0 |
| `farhold_track_20260921_v3` | rf1-loose | working / historical | A | c1_farhold_track_v3.py | R41 (the author's Farhold group assignment), R42-2 (hotspot = Titha +  | 1 | 0.0 |
| `final_rechecks_20260921_v1` | rf1-loose | working / historical | B | c1_final_rechecks_v1.py | R40-2 (handoff §4.5 rechecks) on the final build: LP v15 / ET v14-corr | 1 | 0.0 |
| `island_gazetteer_author_round1_20260921` | rf1-loose | working / historical | C | ? c1_island_gazetteer_ingest_v1.py | 2026-09-21_R41 | 1 | 0.0 |
| `island_gazetteer_authored_v1` | rf1-loose | working / historical | A | c1_island_gazetteer_ingest_v1.py | R41 (author round 1, 2026-09-21): names/groups/geology are AUTHORED DA | 1 | 0.2 |
| `island_gazetteer_authored_v2` | rf1-loose | working / historical | A | c1_island_gazetteer_ingest_v1.py | R41 (author round 1, 2026-09-21): names/groups/geology are AUTHORED DA | 1 | 0.2 |
| `island_gazetteer_authored_v3` | rf1-loose | working / historical | A | c1_island_gazetteer_ingest_v1.py | R41 (author round 1, 2026-09-21): names/groups/geology are AUTHORED DA | 1 | 0.2 |
| `island_gazetteer_authored_v4` | rf1-loose | working / historical | B | c1_gazetteer_authored_v4.py | R108-3 (the author: 'Eversummer is correct') | 2 | 0.2 |
| `island_ledger_20260920_v1` | rf1-loose | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | l3_island_gazetteer_v1.py | R35-3 (ADQ-6/7 gazetteer order); closes S7-08 as data | 1 | 0.3 |
| `kal_torith_rf1_hills` | rf1-loose | working / historical | C | ? hill_extract_rf1.py, extract_hill_ink_v2.py | — | 2 | 49.0 |
| `kal_torith_rf1_masks` | rf1-loose | working / historical | C | ? l3_ranges_from_circles_v1.py, review_inner_foothills_v4.py | — | 2 | 1.2 |
| `kal_torith_rf1_passes` | rf1-loose | working / historical | C | ? rf1_pass_masks.py, l3_b1_render.py | — | 2 | 0.1 |
| `kal_torith_rf1_stats` | rf1-loose | working / historical | C | ? l3_heights_v13_v1.py, l3_heights_r7_v1.py | — | 1 | 0.0 |
| `kal_ushar_rf1_hills` | rf1-loose | working / historical | C | ? hill_extract_rf1.py, extract_hill_ink_v2.py | — | 2 | 22.3 |
| `kal_ushar_rf1_masks` | rf1-loose | working / historical | C | ? l3_ranges_from_circles_v1.py, review_inner_foothills_v4.py | — | 2 | 0.6 |
| `kal_ushar_rf1_passes` | rf1-loose | working / historical | C | ? rf1_pass_masks.py, l3_b1_render.py | — | 2 | 0.1 |
| `kal_ushar_rf1_stats` | rf1-loose | working / historical | C | ? l3_heights_v13_v1.py, l3_heights_r7_v1.py | — | 1 | 0.0 |
| `karas_guran_rf1_hills` | rf1-loose | working / historical | C | ? hill_extract_rf1.py, extract_hill_ink_v2.py | — | 2 | 41.0 |
| `karas_guran_rf1_masks` | rf1-loose | working / historical | C | ? l3_ranges_from_circles_v1.py, review_inner_foothills_v4.py | — | 2 | 1.2 |
| `karas_guran_rf1_passes` | rf1-loose | working / historical | C | ? rf1_pass_masks.py, l3_b1_render.py | — | 2 | 0.1 |
| `karas_guran_rf1_stats` | rf1-loose | working / historical | C | ? l3_heights_v13_v1.py, l3_heights_r7_v1.py | — | 1 | 0.0 |
| `kethara_rf1_hills` | rf1-loose | working / historical | C | ? hill_extract_rf1.py, extract_hill_ink_v2.py | — | 2 | 41.4 |
| `kethara_rf1_masks` | rf1-loose | working / historical | C | ? summarize_review_v1.py | — | 2 | 1.4 |
| `kethara_rf1_passes` | rf1-loose | working / historical | C | ? rf1_pass_masks.py, l3_b1_render.py | — | 2 | 0.1 |
| `kethara_rf1_stats` | rf1-loose | working / historical | C | ? l3_heights_v13_v1.py, l3_heights_r7_v1.py | — | 1 | 0.0 |
| `l2_marine_registry_v1` | rf1-loose | working / historical | C | ? c1_gazetteer_round2_ingest_v1.py | R35-4 (subduction), R41 (island groups/volcano inventories), R42-2 (ho | 1 | 0.0 |
| `l2_marine_registry_v2` | rf1-loose | PRODUCTION LINEAGE (upstream of bathymetry_20260922_v7) | C | ? c1_gazetteer_round2_ingest_v1.py, c1_bathymetry_stageb_v7.py | R35-4 (subduction), R41 (island groups/volcano inventories), R42-2 (ho | 1 | 0.0 |
| `land_attribution_20260921_v1` | rf1-loose | working / historical | A | c1_land_attribution_v1.py | S9, answering the author's B1 question on the +10.7% land gap. MEASURE | 1 | 0.0 |
| `lem_sweep_windows_20260924_v1` | rf1-loose | working / historical | B | c1_lem_sweep_windows_v1.py | R87-2 | 2 | 0.0 |
| `lem_sweep_windows_20260924_v2` | rf1-loose | working / historical | B | c1_lem_sweep_windows_v2.py | R87-2 | 2 | 0.0 |
| `lone_tier_thresholds_v1` | rf1-loose | working / historical | C | ? l3_heights_v13_v1.py, l3_heights_v12_v1.py | — | 1 | 0.0 |
| `lp_fjord_circles` | rf1-loose | working / historical | D | — | — | 1 | 0.0 |
| `lp_fjord_override` | rf1-loose | working / historical | C | ? plates_gazetteer_v1.py, plates_gazetteer_v2.py | 2026-09-18_R13 | 1 | 0.1 |
| `lp_manual_passes` | rf1-loose | working / historical | C | ? rf1_pass_masks.py, complete_extraction_layers_v2.py | — | 1 | 0.0 |
| `lp_manual_passes_stats` | rf1-loose | working / historical | C | ? rf1_pass_masks.py | — | 1 | 0.0 |
| `lp_rf1_hills` | rf1-loose | working / historical | C | ? hill_extract_rf1.py, extract_hill_ink_v2.py | — | 2 | 89.1 |
| `lp_rf1_masks` | rf1-loose | working / historical | C | ? summarize_review_v1.py, _b1_diag_roughness.py | — | 2 | 1.9 |
| `lp_rf1_passes` | rf1-loose | working / historical | C | ? rf1_pass_masks.py, l3_b1_render.py | — | 2 | 0.1 |
| `lp_rf1_stats` | rf1-loose | working / historical | C | ? l3_render_v12_v1.py, l3_render_v12_v1.py | — | 1 | 0.0 |
| `lp_rift_canyon_20260920_v1` | rf1-loose | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | A | c1_rift_canyon_v1.py | R35-1 (verbatim: 'the hard canyon boundary lies 1/3rd of the way betwe | 2 | 0.2 |
| `lp_rift_canyon_20260923_v10` | rf1-loose | working / historical | A | l3_rift_authored_v3.py | R78-2 (author: use the yellow outline) | 4 | 0.3 |
| `lp_rift_canyon_20260923_v11` | rf1-loose | working / historical | A | l3_rift_authored_v4.py | R78-2 (author: use the yellow outline) | 4 | 0.3 |
| `lp_rift_canyon_20260923_v12` | rf1-loose | working / historical | A | l3_rift_authored_v5.py | R78-2 (author: use the yellow outline) | 4 | 0.3 |
| `lp_rift_canyon_20260923_v13` | rf1-loose | working / historical | A | l3_rift_authored_v6.py | R78-2 (author: use the yellow outline) | 4 | 0.3 |
| `lp_rift_canyon_20260923_v2` | rf1-loose | working / historical | B | l3_rift_organic_v1.py | R78-1 | 4 | 0.2 |
| `lp_rift_canyon_20260923_v3` | rf1-loose | working / historical | B | l3_rift_organic_v2.py | R78-1 | 4 | 0.2 |
| `lp_rift_canyon_20260923_v4` | rf1-loose | working / historical | B | l3_rift_organic_v3.py | R78-1 | 4 | 0.2 |
| `lp_rift_canyon_20260923_v5` | rf1-loose | working / historical | B | l3_rift_organic_v4.py | R78-1 | 4 | 0.2 |
| `lp_rift_canyon_20260923_v6` | rf1-loose | working / historical | B | l3_rift_organic_v5.py | R78-1 (+ author: rougher, NW; rim deforms away from mountains) | 4 | 0.3 |
| `lp_rift_canyon_20260923_v7` | rf1-loose | working / historical | B | l3_rift_organic_v6.py | R78-1 (+ author: rougher, NW; rim deforms away from mountains) | 4 | 0.2 |
| `lp_rift_canyon_20260923_v8` | rf1-loose | working / historical | A | l3_rift_authored_v1.py | R78-2 (author: use the yellow outline) | 4 | 0.3 |
| `lp_rift_canyon_20260923_v9` | rf1-loose | working / historical | A | l3_rift_authored_v2.py | R78-2 (author: use the yellow outline) | 4 | 0.3 |
| `lp_rift_fullbasin_20260920_v1` | rf1-loose | PRODUCTION LINEAGE (upstream of lp_rift_canyon_20260920_v1) | C | ? c1_rift_fullbasin_v1.py, c1_rift_canyon_v1.py | — | 1 | 0.1 |
| `lp_rift_fullbasin_confirm_plate` | rf1-loose | working / historical | C | ? c1_rift_fullbasin_v1.py | — | 1 | 0.6 |
| `maris_rf1_hills` | rf1-loose | working / historical | C | ? hill_extract_rf1.py, extract_hill_ink_v2.py | — | 2 | 92.9 |
| `maris_rf1_masks` | rf1-loose | working / historical | C | ? l3_ranges_from_circles_v1.py, review_inner_foothills_v4.py | — | 2 | 1.9 |
| `maris_rf1_passes` | rf1-loose | working / historical | C | ? rf1_pass_masks.py, l3_b1_render.py | — | 2 | 0.1 |
| `maris_rf1_stats` | rf1-loose | working / historical | C | ? l3_heights_v13_v1.py, l3_heights_r7_v1.py | — | 1 | 0.0 |
| `orbit_calendar_20260922_v1` | rf1-loose | working / historical | A | c1_orbit_calendar_derivation_v1.py | Q1/Q4, author 2026-09-22: 620 Ed and 24 deg are current canon; derive  | 1 | 0.0 |
| `partition_overrides_v1` | rf1-loose | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | C | ? l3_partition_v1.py, c1_polnaria_graticule_clip_v1.py | R34-2 (Phase 3): frozen detail-stage inputs. Any consumer finding a ha | 1 | 0.0 |
| `polnaria_graticule_clip_20260920_v1` | rf1-loose | PRODUCTION (in the current freeze: detail_stage_freeze_20260 | B | c1_polnaria_graticule_clip_v1.py | R33-2 (ADQ-18 approved fix); ADQ-12 thinness precedent | 2 | 0.3 |
| `r44_arcs_and_areas_20260921_v1` | rf1-loose | working / historical | A | c1_r44_gazetteer_and_arcs_v1.py | R44 (author answers of 2026-09-21): Q1 (b), Q2 1 hotspot + Farhold/Fai | 1 | 0.0 |
| `sironia_rf1_hills` | rf1-loose | working / historical | C | ? hill_extract_rf1.py, extract_hill_ink_v2.py | — | 2 | 100.7 |
| `sironia_rf1_masks` | rf1-loose | PRODUCTION LINEAGE (upstream of c1) | C | ? l3_ranges_from_circles_v1.py, review_inner_foothills_v4.py | — | 2 | 1.2 |
| `sironia_rf1_passes` | rf1-loose | working / historical | C | ? rf1_pass_masks.py, l3_b1_render.py | — | 2 | 0.1 |
| `sironia_rf1_stats` | rf1-loose | working / historical | C | ? l3_heights_v13_v1.py, l3_heights_r7_v1.py | — | 1 | 0.0 |
| `stage_a_measurements_20260921_v1` | rf1-loose | working / historical | A | c1_stage_a_measurements_v1.py | S9 stage-A reconciliation evidence (R30 annex stage A). MEASUREMENT ON | 1 | 0.0 |
| `stage_a_measurements_20260921_v2` | rf1-loose | working / historical | A | c1_stage_a_measurements_v2.py | S9 stage-A reconciliation evidence (R30 annex stage A). MEASUREMENT ON | 1 | 0.0 |
| `stage_a_measurements_20260921_v3` | rf1-loose | working / historical | A | c1_stage_a_measurements_v3.py | S9 stage-A reconciliation evidence (R30 annex stage A). MEASUREMENT ON | 1 | 0.0 |
| `R71` | release | working / historical | B | c1_release_dossier_r71_v1.py | R71-2 (adoption); R72 (dossier) | 23 | 0.1 |
| `replay_rp1` | release-sub | replay evidence (R72-4, byte-identical to adopted) | C | ? append_m1_records.py | 2026-09-23_R72 | 20 | 0.1 |
| `core.py` | render | working / historical | D | — | — | 1 | 0.0 |
| `hydrology.py` | render | working / historical | D | — | — | 1 | 0.0 |
| `README.md` | render | working / historical | C | ? preserve_colorado_previews_v1.py, build_index_v1.py | — | 1 | 0.0 |
| `render.py` | render | working / historical | C | ? b2_rollout_v5.sh, render_native_topography_v1.py | — | 1 | 0.0 |
| `styles.py` | render | working / historical | D | — | — | 1 | 0.0 |
| `terrain.py` | render | working / historical | D | — | — | 1 | 0.0 |
| `validate.py` | render | working / historical | D | — | — | 1 | 0.0 |
| `E.npy` | render | working / historical | C | ? l3_mountain_lem_v37.py, l3_mountain_lem_v36.py | — | 1 | 37.7 |
| `LAKE.npy` | render | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 9.4 |
| `meta.json` | render | working / historical | C | ? b2_finalize_v6.sh, continent_extract.py | — | 1 | 0.0 |
| `PASSCORE.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `RANG.npy` | render | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 18.8 |
| `RIFT.npy` | render | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 9.4 |
| `RIV.npy` | render | working / historical | C | ? 17_l3_seam_grade_v4.py, l3_seam_grade_v3.py | — | 1 | 9.4 |
| `SOLID.npy` | render | working / historical | C | ? finalize_catalog_v1.py | — | 1 | 9.4 |
| `styleC_04214f871e_buffer.npy` | render | working / historical | D | — | — | 1 | 28.3 |
| `styleC_04214f871e_buffer.npy.json` | render | working / historical | D | — | — | 1 | 0.0 |
| `styleC_2dc32f97ed_buffer.npy` | render | working / historical | D | — | — | 1 | 28.3 |
| `styleC_2dc32f97ed_buffer.npy.json` | render | working / historical | D | — | — | 1 | 0.0 |
| `acc_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `A_h.npy` | render | working / historical | C | ? make_winds_v5.py, c1_l5_winds_v10.py | — | 1 | 9.4 |
| `carve_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `cn2_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `cn_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `d2land_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `d2sea_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `Eh.npy` | render | working / historical | C | ? c1_orbit_calendar_derivation_v1.py | — | 1 | 9.4 |
| `E_s1.npy` | render | working / historical | D | — | — | 1 | 37.7 |
| `LAND.npy` | render | working / historical | C | ? l3_detail_v3.py, continent_extract_v2.py | — | 1 | 9.4 |
| `outlet_h.npy` | render | working / historical | D | — | — | 1 | 2.4 |
| `rec_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `seg.npy` | render | working / historical | C | ? c1_marine_proof_p3_v1.py, l3_world_island_layout_v3.py | — | 1 | 1.1 |
| `state.json` | render | working / historical | C | ? package_bathymetry_instructions_v2.py, package_bathymetry_instructions_v2_attempt1.py | — | 1 | 0.0 |
| `strength.npy` | render | working / historical | C | ? l3_elevation_v13.py, l3_elevation_v13.py | — | 1 | 0.3 |
| `E.npy` | render | working / historical | C | ? l3_mountain_lem_v37.py, l3_mountain_lem_v36.py | — | 1 | 37.7 |
| `LAKE.npy` | render | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 9.4 |
| `meta.json` | render | working / historical | C | ? b2_finalize_v6.sh, continent_extract.py | — | 1 | 0.0 |
| `PASSCORE.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `RANG.npy` | render | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 18.8 |
| `RIFT.npy` | render | working / historical | C | ? continent_extract_v2.py, continent_extract_v3.py | — | 1 | 9.4 |
| `RIV.npy` | render | working / historical | C | ? 17_l3_seam_grade_v4.py, l3_seam_grade_v3.py | — | 1 | 9.4 |
| `SOLID.npy` | render | working / historical | C | ? finalize_catalog_v1.py | — | 1 | 9.4 |
| `styleC_2dc32f97ed_buffer.npy` | render | working / historical | D | — | — | 1 | 28.3 |
| `styleC_2dc32f97ed_buffer.npy.json` | render | working / historical | D | — | — | 1 | 0.0 |
| `acc_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `A_h.npy` | render | working / historical | C | ? make_winds_v5.py, c1_l5_winds_v10.py | — | 1 | 9.4 |
| `carve_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `cn2_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `cn_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `d2land_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `d2sea_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `Eh.npy` | render | working / historical | C | ? c1_orbit_calendar_derivation_v1.py | — | 1 | 9.4 |
| `E_s1.npy` | render | working / historical | D | — | — | 1 | 37.7 |
| `LAND.npy` | render | working / historical | C | ? l3_detail_v3.py, continent_extract_v2.py | — | 1 | 9.4 |
| `outlet_h.npy` | render | working / historical | D | — | — | 1 | 2.4 |
| `rec_h.npy` | render | working / historical | D | — | — | 1 | 9.4 |
| `seg.npy` | render | working / historical | C | ? c1_marine_proof_p3_v1.py, l3_world_island_layout_v3.py | — | 1 | 1.1 |
| `state.json` | render | working / historical | C | ? package_bathymetry_instructions_v2.py, package_bathymetry_instructions_v2_attempt1.py | — | 1 | 0.0 |
| `strength.npy` | render | working / historical | C | ? l3_elevation_v13.py, l3_elevation_v13.py | — | 1 | 0.3 |
| `terrain_lp_zoom_1600_first-pass.npz` | render | working / historical | C | ? make_terrain_routing_qa_v2.py, package_review_v1.py | — | 1 | 14.3 |
| `engine.py` | render | working / historical | D | — | — | 1 | 0.0 |
| `render.py` | render | working / historical | C | ? b2_rollout_v5.sh, render_native_topography_v1.py | — | 1 | 0.0 |
| `styles.py` | render | working / historical | D | — | — | 1 | 0.0 |
| `_doc_copy_check.tmp` | render | working / historical | D | — | — | 1 | 0.0 |
| `core.cpython-310.pyc` | render | working / historical | D | — | — | 1 | 0.0 |
| `engine.cpython-310.pyc` | render | working / historical | D | — | — | 1 | 0.0 |
| `hydrology.cpython-310.pyc` | render | working / historical | D | — | — | 1 | 0.0 |
| `styles.cpython-310.pyc` | render | working / historical | D | — | — | 1 | 0.0 |
| `terrain.cpython-310.pyc` | render | working / historical | D | — | — | 1 | 0.0 |
| `validate.cpython-310.pyc` | render | working / historical | D | — | — | 1 | 0.0 |
| `l45b_T2d.npy` | climate | working / historical | C | ? l7_koppen.py, l45b_temp2d.py | — | 1 | 0.2 |
| `l45b_temp.png` | climate | working / historical | C | ? l45b_temp2d.py | — | 1 | 0.1 |
| `l45b_temp2d.json` | climate | working / historical | C | ? l45b_temp2d.py | — | 1 | 0.0 |
| `l45b_Tlat.npy` | climate | working / historical | C | ? l45b_temp2d.py, l45c_temp2d.py | — | 1 | 0.0 |
| `l45c_temp.png` | climate | working / historical | C | ? l45c_temp2d.py | — | 1 | 0.1 |
| `l45c_temp2d.json` | climate | working / historical | C | ? l45c_temp2d.py | — | 1 | 0.0 |
| `l45_albedo.npy` | climate | working / historical | C | ? l45_ebm.py | — | 1 | 0.0 |
| `l45_ebm.json` | climate | working / historical | C | ? l45_ebm.py | — | 1 | 0.0 |
| `l45_ebm.png` | climate | working / historical | C | ? l45_ebm.py | — | 1 | 0.1 |
| `l45_lat.npy` | climate | working / historical | C | ? l6_precip.py, l45_ebm.py | — | 1 | 0.0 |
| `l45_T_lat.npy` | climate | working / historical | C | ? l6_precip.py, l45_ebm.py | — | 1 | 0.0 |
| `l4_psi_sv.npy` | climate | working / historical | C | ? l6_precip.py, l4_currents.py | — | 1 | 0.2 |
| `l4_summary.json` | climate | working / historical | C | ? l4_acc.py, l4_acc.py | — | 1 | 0.0 |
| `l5_belts.json` | climate | working / historical | C | ? l6_precip.py, l5_winds.py | — | 1 | 0.0 |
| `l5_curl.npy` | climate | working / historical | C | ? l5_winds.py | — | 1 | 0.2 |
| `l5_tau_field.npy` | climate | working / historical | C | ? l5_winds.py | — | 1 | 0.2 |
| `l5_u.npy` | climate | working / historical | C | ? l5_winds.py | — | 1 | 0.0 |
| `l6_precip.json` | climate | working / historical | C | ? l6_precip.py, l6_precip.py | — | 1 | 0.0 |
| `l6_precip_annual.npy` | climate | working / historical | C | ? l6_precip.py, l7_koppen.py | — | 1 | 0.2 |
| `l6_precip_map.png` | climate | working / historical | D | — | — | 1 | 0.1 |
| `l6_precip_N.npy` | climate | working / historical | C | ? l6_precip.py, l7_koppen.py | — | 1 | 0.2 |
| `l6_precip_S.npy` | climate | working / historical | C | ? l6_precip.py, l7_koppen.py | — | 1 | 0.2 |
| `l7_koppen.json` | climate | working / historical | C | ? l7_koppen.py, l7_koppen.py | — | 1 | 0.0 |
| `l7_koppen.npy` | climate | working / historical | C | ? l7_koppen.py, l7_koppen.py | — | 1 | 0.2 |
| `l7_koppen_map.png` | climate | working / historical | D | — | — | 1 | 0.1 |
| `polnaria_base.png` | climate | working / historical | D | — | — | 1 | 0.2 |
| `polnaria_relief.png` | climate | working / historical | C | ? 14_l3_mountain_lem_v33.py, 15_l3_mountain_lem_v34.py | — | 1 | 0.2 |
| `.gitkeep` | layer | working / historical | D | — | — | 1 | 0.0 |
| `CEAROI_L1_MAP_ANALYSIS.md` | layer | working / historical | D | — | — | 1 | 0.0 |
| `CEAROI_L2_lishan-palantine_extraction.md` | layer | working / historical | D | — | — | 1 | 0.0 |
| `CEAROI_L2_TECTONICS.md` | layer | working / historical | C | ? inventory_bathymetry_references_20260920_v1.py | — | 1 | 0.0 |
| `CEAROI_L3_TOPOGRAPHY.md` | layer | working / historical | C | ? inventory_bathymetry_references_20260920_v1.py | — | 1 | 0.0 |
| `all_continents_montage.png` | layer | working / historical | D | — | — | 1 | 1.1 |
| `alturasia_overlay.png` | layer | working / historical | C | ? l3_glacial_overlay_v1.py, 18_l3_glacial_v3.py | — | 1 | 1.0 |
| `arisca_ulthwain_overlay.png` | layer | working / historical | C | ? l3_glacial_overlay_v1.py, 18_l3_glacial_v3.py | — | 1 | 0.7 |
| `composite_rotated.png` | layer | working / historical | C | ? rebuild_composite_rotated.py | — | 1 | 0.1 |
| `ela_tarem_overlay.png` | layer | working / historical | C | ? l3_glacial_overlay_v1.py, 18_l3_glacial_v3.py | — | 1 | 0.7 |
| `global_composite.png` | layer | working / historical | C | ? build_composite.py | — | 1 | 0.1 |
| `global_faithful.png` | layer | working / historical | C | ? faithful_register.py | — | 1 | 0.1 |
| `kal_torith_overlay.png` | layer | working / historical | C | ? l3_glacial_overlay_v1.py, 18_l3_glacial_v3.py | — | 1 | 0.9 |
| `kal_ushar_overlay.png` | layer | working / historical | C | ? l3_glacial_overlay_v1.py, 18_l3_glacial_v3.py | — | 1 | 0.5 |
| `karas_guran_overlay.png` | layer | working / historical | C | ? l3_glacial_overlay_v1.py, 18_l3_glacial_v3.py | — | 1 | 0.9 |
| `kethara_overlay.png` | layer | working / historical | C | ? l3_glacial_overlay_v1.py, 18_l3_glacial_v3.py | — | 1 | 1.0 |
| `l1_land_latitude.png` | layer | working / historical | C | ? l1_deliverable.py | — | 1 | 0.1 |
| `l1_world_grid.png` | layer | working / historical | C | ? l1_deliverable.py | — | 1 | 0.0 |
| `l2_tectonics.png` | layer | working / historical | C | ? l2_tectonics.py | — | 1 | 0.2 |
| `l3_topo.png` | layer | working / historical | C | ? l3_topography.py | — | 1 | 0.6 |
| `l3_v2.png` | layer | working / historical | C | ? l3_topo_bathy.py | — | 1 | 1.0 |
| `l4_currents.png` | layer | working / historical | C | ? l4_currents.py | — | 1 | 0.1 |
| `l5_winds.png` | layer | working / historical | C | ? l5_winds.py | — | 1 | 0.1 |
| `lp_composite.png` | layer | working / historical | C | ? lp_composite.py | — | 1 | 1.2 |
| `lp_deliverable.png` | layer | working / historical | C | ? package_bathymetry_instructions_v2.py, package_bathymetry_instructions_v2_attempt1.py | — | 1 | 1.1 |
| `lp_reextract.png` | layer | working / historical | C | ? lp_reextract.py | — | 1 | 1.1 |
| `lp_refined.png` | layer | working / historical | C | ? lp_refine.py, lp_passes.py | — | 1 | 1.2 |
| `lp_registration.png` | layer | working / historical | C | ? lp_register.py | — | 1 | 0.0 |
| `lp_texmap.png` | layer | working / historical | C | ? lp_mountains.py | — | 1 | 0.6 |
| `maris_overlay.png` | layer | working / historical | C | ? l3_glacial_overlay_v1.py, 18_l3_glacial_v3.py | — | 1 | 1.0 |
| `registration_all.png` | layer | working / historical | C | ? register_all.py | — | 1 | 0.0 |
| `rotate_fits.png` | layer | working / historical | C | ? rotate_register.py | — | 1 | 0.0 |
| `sironia_overlay.png` | layer | working / historical | C | ? l3_glacial_overlay_v1.py, 18_l3_glacial_v3.py | — | 1 | 1.1 |
| `_composite_v3flat.png` | layer | working / historical | C | composite_v3flat.py | — | 1 | 0.1 |
| `_l3_relief.png` | layer | working / historical | D | — | — | 1 | 1.9 |
| `lp_heart_styleA_3200.jpg` | layer | working / historical | D | — | — | 1 | 1.7 |
| `lp_heart_styleA_3200.json` | layer | working / historical | D | — | — | 1 | 0.0 |
| `lp_heart_styleB_3200.jpg` | layer | working / historical | D | — | — | 1 | 3.2 |
| `lp_heart_styleB_3200.json` | layer | working / historical | D | — | — | 1 | 0.0 |
| `lp_heart_styleC_3200.jpg` | layer | working / historical | D | — | — | 1 | 2.9 |
| `lp_heart_styleC_3200.json` | layer | working / historical | D | — | — | 1 | 0.0 |
| `lp_heart_styleC_3200_v2.1.0.jpg` | layer | working / historical | D | — | — | 1 | 2.9 |
| `lp_heart_styleC_3200_v2.1.0.json` | layer | working / historical | D | — | — | 1 | 0.0 |
| `lp_zoom_styleA_1600.jpg` | layer | working / historical | D | — | — | 1 | 0.6 |
| `lp_zoom_styleA_1600.json` | layer | working / historical | D | — | — | 1 | 0.0 |
| `lp_zoom_styleB_1600.jpg` | layer | working / historical | D | — | — | 1 | 1.0 |
| `lp_zoom_styleB_1600.json` | layer | working / historical | D | — | — | 1 | 0.0 |
| `lp_zoom_styleC_1600.jpg` | layer | working / historical | D | — | — | 1 | 1.0 |
| `lp_zoom_styleC_1600.json` | layer | working / historical | D | — | — | 1 | 0.0 |
| `lp_heart_styleC_3200_v1-sample.jpg` | layer | working / historical | D | — | — | 1 | 3.2 |
| `lp_heart_styleC_3200_v1-sample.json` | layer | working / historical | D | — | — | 1 | 0.0 |
| `lp_heart_styleC_3200_v2.1.0_prev-20260917-052122.jpg` | layer | working / historical | D | — | — | 1 | 2.9 |
| `lp_heart_styleC_3200_v2.1.0_prev-20260917-052122.json` | layer | working / historical | D | — | — | 1 | 0.0 |
| `lp_heart_styleC_3200_v2.1.0_prev-20260917-052141.jpg` | layer | working / historical | D | — | — | 1 | 2.9 |
| `lp_heart_styleC_3200_v2.1.0_prev-20260917-052141.json` | layer | working / historical | D | — | — | 1 | 0.0 |
| `lp_zoom_styleA_1600_first-pass.jpg` | layer | working / historical | D | — | — | 1 | 0.5 |
| `lp_zoom_styleA_1600_first-pass.json` | layer | working / historical | D | — | — | 1 | 0.0 |
| `lp_zoom_styleB_1600_first-pass.jpg` | layer | working / historical | D | — | — | 1 | 1.0 |
| `lp_zoom_styleB_1600_first-pass.json` | layer | working / historical | D | — | — | 1 | 0.0 |
| `lp_zoom_styleC_1600_first-pass.jpg` | layer | working / historical | D | — | — | 1 | 1.0 |
| `lp_zoom_styleC_1600_first-pass.json` | layer | working / historical | D | — | — | 1 | 0.0 |
