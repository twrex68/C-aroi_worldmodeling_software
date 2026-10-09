# Sources and implementation entry points

Paths below are relative to the project root unless linked otherwise. The package preparation records their hashes and captures text/code under `sources/` so later concurrent development does not erase the handoff's evidence. Workers must refresh live versions before execution; a captured source is evidence, not an instruction to use a superseded producer.

## Authority

| Source | Use |
|---|---|
| [Physical model master prompt](../../../prompts/CEAROI_MASTER_PROMPT_physical.md) | Authority order, integrator/worker responsibilities, pre-flight, preservation and derivation requirements. |
| [Current manifest](../../../CEAROI_CURRENT_STATE_MANIFEST.md) | Resolve actual selected inputs; distinguish current state rows from historical rows. |
| [Current S12 handoff](../../../CEAROI_S12_HANDOFF_2026-09-26b.md) | Run lineage, archive/restart mechanics and standing controls. |
| [R107](../../../AUTHOR_RULINGS_2026-10-01_R107.md) | Farhold layouts, ages, group frame, reef process and cliff limit. |
| [R108](../../../AUTHOR_RULINGS_2026-10-01_R108.md) | Authorized cliff collapse, three island corrections and area convention. Supersedes the historical audit's unresolved cliff-action status. |
| [Decision queue](../../../AUTHOR_DECISION_QUEUE.md) | Confirm which geometry, plateau and pass questions remain open when work begins. |
| [R95–R99](../../../AUTHOR_RULINGS_2026-09-25_R95_R97.md) | R97 qualifying super-river requirements and the earlier island/fjord/cliff variety directions. |
| [Topography build audit](../../../CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md) | F67 historical candidates; F70–F72 later area, island and collapse state; D29, D32, D34 and subsequent findings. |
| [Terrain architecture](../../../CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md) | Stage dependencies, distinct physical/render fields and assembly. |
| [Marine annex](../../CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md) | Marine bed/water/material separation, passage contracts and local process scope. |

## Producer map

The directory prefix for this table is `v3_new_world/modeling/scripts/`.

| Producer or source | Investigation or update |
|---|---|
| `c1_s12_rollout_v5.sh` | R108 collapse chain and reuse inputs; do not reinstate old F snapping when making a new chain. |
| `l3_mountain_lem_v33.py`, `l3_mountain_lem_v34.py` | Saved raw/fitted D, tile signatures and reuse; inverse resampling; geometry adapter path. Historical mixed versions are intentional. |
| `l3_uplift_field_v21.py` | Class/support/region fields, where an artificial boundary may originate. Class reinterpretation still needs the corresponding author ruling. |
| `l3_seam_grade_v4.py` | Source of join grading; distinguish existing treatment from a new correction. |
| `l3_glacial_v3.py` | Fjord/old-glaciated trough processing before the new tributary bed treatment. |
| `l3_plains_stage_v7.py` and its v6 lineage | Old L8 mouth candidates, 30-pixel mouth snapping, generic/super deltas, final records and late-stage gates. Replace the route-selection dependence, not merely the record label. |
| `l3_drainage_integrity_v4.py` | Physical fill/breach effects, sanctioned basins, D29 sensitivity, post-change checks. |
| `cearoi_erosion_v4.py`, `cearoi_erosion_v6.py` | Eight-neighbour receiver mechanics and the coupled growth/transport kernel; any alternate receiver must remain consistent with its consumers. |
| `cearoi_s12_sheet_geom_v2.py` | Affine/Polnaria/Farhold geometry, physical distance and area. Use the version actually serving the finished baseline. |
| `l3_sea_cliff_collapse_v1.py`, `c1_sea_cliff_check_v2.py` | Authorized R108 treatment and final check. Preserve water-level semantics; revisit newly exposed fjord banks. |
| `plates_fjord_review_v1.py` | Independent final panel resizing near historical lines 214–218 defeats equal displayed km/pixel. |
| `plates_review_v2.py` and its v1 lineage | Physical/reference fitting and inconsistent land colour ceiling. |
| `plates_sheet_build_v4.py` and its v3 lineage | Preview/native rendering, physical gradient geometry and common diagnostic style. |

The actual new stitch, marine, routing and Stage H producers must be bound from the completed baseline at execution time. Their future names and generation IDs are intentionally not invented here.

## Audit evidence to reuse

- [Integrated audit](../AUDIT_REPORT_v1.md) and [source review](../notes/pipeline_audit_v1.md): findings, exact historical locations and compute traps.
- [Historical candidate and timing table](../evidence/pipeline_compact_v1.json): checkpoints, affected tile sizes and measured times; not a new-run estimate.
- [Physical trial record](../notes/terrain_pilot_final.md): seven completed but unaccepted continuation trials; incomplete/unexecuted work is explicitly identified.
- [Common-node comparisons](../experiments/terrain_pilot_common_v1/results.json): prevents extra shading samples from masquerading as physical improvement.
- [Delta grade review](../notes/03_delta_grade_review_v1.md): why zero uphill steps and endpoint contact alone are insufficient.
- [Visual inventory](../evidence/visual_source_inventory_v1.json) and [review crop index](../evidence/visual_review_crop_index_v1.json): reference paths, checksums and original crop locations.
- `Review/3rd party Reference images/topography and bathymetry`: source visual references; cached ETOPO physical windows are identified in the audit's experiment metadata. Do not treat all poster palettes/exaggerations as literal physical targets.

## Handoff changes relative to the historical audit

The author selected the medium option, added new fjord inundation and all-branch grading rules, made removal of artificial patterns an explicit objective, required terrain-derived mouths, and placed execution after stitch/bathymetry. R108 independently advanced the cliff/island baseline. These changes are captured here rather than rewriting the historical report or its artifact manifest.

The first working draft proposed a short smoothstep fjord ramp before the author's three clarifications. It is retained under `drafts/` for provenance only. **It is superseded and must not be implemented.** The current rule is −100 m at the complex mouth, all branches inheriting fork depths, and 5 m depth reduction per 8–15 km until a valley ends or naturally emerges.
