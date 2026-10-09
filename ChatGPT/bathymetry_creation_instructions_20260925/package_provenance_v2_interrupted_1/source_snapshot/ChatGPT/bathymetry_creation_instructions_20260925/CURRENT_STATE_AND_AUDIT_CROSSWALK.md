# Bathymetry state and audit crosswalk

Checked 1 October 2026 for the next Claude bathymetry step. This is a documentation review of live project files and the ChatGPT audit, not a numerical re-audit of the oceans or confirmation that running refits have finished. Paths are relative to the project root unless linked. `rf1/` below means `v3_new_world/modeling/intermediates/rf1/`.

## Candidate resolution

The current [S12 handoff](../../CEAROI_S12_HANDOFF_2026-09-26b.md), §10.3, names the following **intended final candidates after the current refits**. Bind a row only after its complete output, provenance and checks exist and the integrator selects it. The live folder inspection found c1 integrity generations for ET, LP, AU and Alturasia; this is presence evidence only. It did not establish completion of all rows below.

| Sheets | Intended integrity generation | Reason and execution check |
|---|---|---|
| Ela Tarëm, LP, Arisca-Ulthwain, Alturasia | `drainage_integrity_20261001_c2_<slug>` | R110 spike grading plus R108 collapse; supersedes c1 only when completed and selected. |
| Kal Ushar, Maris | `drainage_integrity_20261001_c1_<slug>` | R108 collapse; verify completion and downstream checks. |
| Karas Guran, Kethara, Kal Torith | `drainage_integrity_20261001_r2_<slug>` | R108 three-island rebuild and collapse, with applicable R110 treatment in chain v6. |
| Sironia | `drainage_integrity_20260929_r1_sironia` | No R108/R110 replacement identified in the reviewed handoff. Check for newer authority. |
| Polnaria | `drainage_integrity_20260929_v1_polnaria` | Preserve geometry adapter and R6/R8 20% polar treatment at assembly; no unapproved circle/margin reinterpretation. |
| Farhold Stage H | Resolve completed R109 surfaces at execution | `world_island_frames_20261001_v1` contains frame metadata; it is not proof of finished heights, routing or marine relief. One group frame; W-ISL-03/04 one body. |
| New base stitch | Resolve at execution | Only `world_stitch_20260921_v1` was found; `c1_world_stitch_v1.py` uses old land and a 481 × 1024 world. Do not execute its defaults as the new S12 stitch. |
| Structural marine parent | `bathymetry_20260922_v7/bathymetry_v7.npz` | Selected by the live manifest, R56-1 visual acceptance; use its report, passage contracts and `gates_v4.json` with the acceptance history. Detailed bathymetry remains to be created. |
| Experimental marine bed | `bathymetry_20260922_v8_exp_ridge` | Not the selected parent. Never promote by filename/version. |

Continent final elevation paths normally end in `<slug>_elev_integrity.npy`; verify actual filenames, transforms and producer lineage. Read newest rulings and live status rather than this table alone. The manifest contains historical top-box and `next` text alongside later appended updates; do not treat those old entries as a fresh instruction to redo completed terrain.

## Rulings carried into marine creation

| Source | Consequence |
|---|---|
| [R107](../../AUTHOR_RULINGS_2026-10-01_R107.md) | Adopted Farhold layouts, one group frame, island body identities and age order; reefs on Eversummer, Solis, Kyvan, Fain and Farhold; sea-cliff limit. The original reef-proposal question is superseded by R109. |
| [R108](../../AUTHOR_RULINGS_2026-10-01_R108.md) | Cliff collapse authorized, three island classes rebuilt, Eversummer spelling, canon land convention includes inland lakes. 155.29 M sq mi / 28.96% is the adopted measurement baseline, not a quota to restore by changing unrelated coasts. |
| [R109](../../AUTHOR_RULINGS_2026-10-01_R109.md) | Titha's V is a bay with a narrow inlet; reef rule A and types adopted, with Solis barrier segments; completed island coasts gain a few inward bays. Use completed coast outputs rather than redrawing them during bathymetry. |
| [R110](../../AUTHOR_RULINGS_2026-10-01_R110.md) | Spike grade before collapse in chain v6; retain the post-treatment land. Its reported aggregate needle count and sheet subtotals do not reconcile; use per-feature output/check records, not a copied count, for completion. |
| [R106](../../AUTHOR_RULINGS_2026-09-29_R106.md), including live R106-4 direction in AGENTS/handoff | Preserve the specified graded breaks in long water-facing cliffs. The 1,100 m cliff height is above water level, not measured from submarine bed; it is not an ocean-depth cap. |

The reef helper `v3_new_world/modeling/scripts/cearoi_reef_rule_v1.py` still says “proposed” in its header. R109 adopts rule A; a stale code comment does not reopen that choice. Its paths name pass-2 SST `l4_ocean_ebm_couple_20260922_v3_p2c/coupled_v1.npz` and land mask `l4_air2d_20260924_v5_p2c_loop/air2d_v1.npz`; freeze and verify these or their explicitly adopted replacements. Verify latitude/longitude sampling, periodic nearest-ocean handling and missing coastal support instead of blindly copying the helper.

## Audit findings and assigned stage

| Evidence | Required action now | Later medium update and final integration |
|---|---|---|
| [Audit report](../s12v2%20audit/AUDIT_REPORT_v1.md) and [marine scope](../s12v2%20audit/notes/04_marine_scope_v1.md) | Inspect actual selected marine numbers and new coast joins. Flat-blue water cannot assess seabed detail. Historical v7 mean/deepest/shelf figures were reported, not remeasured by the land audit. | Recheck changed marine windows after land/fjord edits. |
| Audit equal-scale/palette findings | Equal geographic footprint and final km/pixel; shared bathymetric colour limits and illumination; neutral grayscale and sections. Add native versus common-resolution comparisons. | Apply the same discipline to combined land and marine acceptance. |
| [Delta grade review](../s12v2%20audit/notes/03_delta_grade_review_v1.md) | Do not adopt the failed trial as a marine sediment source. No uphill steps plus water contact does not prove an active delta branch; trials had 46.2–86.7% flat segments. Require real source flow and a graded bed or justified hydraulics. | Terrain-derived final paths, flow splits and mouth records replace old seeding/snapping; reroute after changes. |
| Audit KG count and missing endpoint/path evidence | Flag current mouths/discharge as provisional where final records are absent. Keep deposits reconstructible and record dependency gaps. No fictional flow/sediment certification. | Assert ET ≥1, KG ≥2 independent qualifying systems, LP ≥1; changing a requested count alone is insufficient. |
| [Author's medium-update direction](../s12v2%20audit/medium_handoff_v1/AUTHOR_REQUEST.txt) and [current handoff](../s12v2%20audit/medium_handoff_v1/HANDOFF_PLAN.md) | Supply coast/channel identity, bed and connector contracts. Do not perform the future 40% land-valley selection during this marine build. | All-branch −100 m mouth and 5 m per 8–15 km rule; comb/orientation/transition repair; river-derived deltas; scoped marine updates. |
| Audit gate attribution | Test marine edits against the actual post-ruling parent, preserve raw failures and spatially attribute differences. Nine Stage D gates are not whole-pipeline acceptance. | Report inherited sanctioned basins, unresolved author decisions and new failures separately. |

Do not import the audit's rejected physical continuation or delta trials. Its recommendation to start minimally is superseded within scope by the author's medium choice; its evidence and limitations still stand. ADQ-136/137/138, pass questions, D29 and other unrelated unresolved items are not invitations to redesign land in this marine step. Isolate actual marine conflicts; continue independent eligible provinces.

## Reference coverage and preservation

The September reference package covered 47 topography/bathymetry images plus nine hydrology images. The October audit reviewed **66 topography/bathymetry images** and supplies [path/dimension/hash records](../s12v2%20audit/evidence/visual_source_inventory_v1.json) and a [crop index](../s12v2%20audit/evidence/visual_review_crop_index_v1.json). Keep the old T IDs stable as historical labels; identify additions by their actual path and hash. Refresh the inventory at execution. Neither this update nor the land audit constitutes new quantitative calibration of all marine reference windows.

Use the original [14-recipe atlas](REFERENCE_AND_FEATURE_ATLAS.md) and primary data links for measured marine pilots. Distinguish documented imagery, sampled physical reference grids, unplaced recipe prototypes and validated Cëaroi candidates. Do not imply that provider links mean data were downloaded or calibrated.

The preceding five edited entry-point files are retained under `_pre-update_20261001_v1/`; the September `package_provenance_v1` remains historical. `package_provenance_v2` records this update, source snapshots, link and contract checks, and the observed directory state. Shared root rulings, canon, physical arrays and release pointers are not modified by this package.
