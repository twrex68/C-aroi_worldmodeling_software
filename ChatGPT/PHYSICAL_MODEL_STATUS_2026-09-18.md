# Physical model — current work and review gate

Latest completed work: [fresh extraction status](FRESH_EXTRACTION_STATUS_2026-09-18.md).

> SUPERSEDED by [the author's latest correction](AUTHOR_RULINGS_2026-09-18_R2.md).
> Claude v6 reliefs are UNAPPROVED. All references below to accepted/approved
> terrain describe a revoked historical status. Fresh extraction is required.
> Kethara island correspondence is resolved by the author: include the islands.
> Ela Tarëm must be re-extracted in the hill-art source frame, including mountains.

Updated 2026-09-18. The author approved the native-data audit and bounded registration refits.

## Completed and saved

- Checked all ten base/hill source sheets against native extraction overlays visually at overview resolution.
- Verified SHA-256 and size sidecars for all 40 mask/hill/pass/elevation files. Native boolean counts and terrain statistics reproduce the accepted v6 records.
- Saved all ten bounded refits, before/after maps and every candidate trial. No refit has been adopted.
- Generated ten full native-pixel topographic PNGs with previews, source hashes and embedded metadata. These render existing accepted v6 arrays; no new extraction or terrain-height build is claimed.
- Ten synthetic geometry/refit regression tests passed, including recovery of a planted rotation.

## Maps and numeric data

All links below point to existing files. Numeric arrays remain at their approved locations; the catalogue preserves their hashes rather than duplicating large datasets.

| Sheet | Native data rows x columns | Preview | Full PNG | Elevation metres | Extraction |
|---|---|---|---|---|---|
| alturasia | 8192 x 8088 | [Preview](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/alturasia_topography_preview.jpg>) | [Native map](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/alturasia_native_topography_v6.png>) | [NPY](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/cont_elev_alturasia_rf1.npy>) | [Review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/alturasia_extraction_review.jpg>) |
| arisca_ulthwain | 4722 x 8192 | [Preview](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/arisca_ulthwain_topography_preview.jpg>) | [Native map](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/arisca_ulthwain_native_topography_v6.png>) | [NPY](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/cont_elev_arisca_ulthwain_rf1.npy>) | [Review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/arisca_ulthwain_extraction_review.jpg>) |
| ela_tarem | 8192 x 5248 | [Preview](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/ela_tarem_topography_preview.jpg>) | [Native map](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/ela_tarem_native_topography_v6.png>) | [NPY](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/cont_elev_ela_tarem_rf1.npy>) | [Review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/ela_tarem_extraction_review.jpg>) |
| kal_torith | 6790 x 8192 | [Preview](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/kal_torith_topography_preview.jpg>) | [Native map](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/kal_torith_native_topography_v6.png>) | [NPY](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/cont_elev_kal_torith_rf1.npy>) | [Review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/kal_torith_extraction_review.jpg>) |
| kal_ushar | 5462 x 8192 | [Preview](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/kal_ushar_topography_preview.jpg>) | [Native map](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/kal_ushar_native_topography_v6.png>) | [NPY](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/cont_elev_kal_ushar_rf1.npy>) | [Review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/kal_ushar_extraction_review.jpg>) |
| karas_guran | 8192 x 6768 | [Preview](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/karas_guran_topography_preview.jpg>) | [Native map](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/karas_guran_native_topography_v6.png>) | [NPY](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/cont_elev_karas_guran_rf1.npy>) | [Review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/karas_guran_extraction_review.jpg>) |
| kethara | 8192 x 8156 | [Preview](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/kethara_topography_preview.jpg>) | [Native map](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/kethara_native_topography_v6.png>) | [NPY](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/cont_elev_kethara_rf1.npy>) | [Review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/kethara_extraction_review.jpg>) |
| lp | 7572 x 8192 | [Preview](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/lp_topography_preview.jpg>) | [Native map](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/lp_native_topography_v6.png>) | [NPY](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/cont_elev_lp_rf1.npy>) | [Review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/lp_extraction_review.jpg>) |
| maris | 8192 x 8192 | [Preview](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/maris_topography_preview.jpg>) | [Native map](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/maris_native_topography_v6.png>) | [NPY](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/cont_elev_maris_rf1.npy>) | [Review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/maris_extraction_review.jpg>) |
| sironia | 8192 x 8192 | [Preview](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/sironia_topography_preview.jpg>) | [Native map](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_topography_20260918_01/sironia_native_topography_v6.png>) | [NPY](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/cont_elev_sironia_rf1.npy>) | [Review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/sironia_extraction_review.jpg>) |

The PNGs are in source-sheet orientation, not geographically north-up. The NPY files are float32 metres; use the separate land/lake masks, never elevation sign, to distinguish sea, freshwater and dry below-sea-level terrain.

## Review required before the global stitch

[All registration comparisons](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/review_20260918_01/REVIEW.md>)

1. **Kethara island correspondence — question pending.** Twenty-three excluded world components overlap the detail sheet's proposed placement; none is assigned to another continent in the saved component file. Confirm corresponding islands before revising the target. The labelled image and machine-readable list are in review_20260918_01.
2. **LP and Kethara search bounds.** The initial best fits hit the +6% scale bound (Kethara also a translation bound). They are not converged optima. Other eight candidates are inside the bounds; visual approval remains required.
3. **LP taper implementation defect.** The v6 finalizer reapplies a hard 2,950 m cap north of 55 N despite the approved smooth polar taper. A clamp-only counterfactual from preserved raw terrain changes 177,955 nonnegative nonlake cells: 175,205 raised and 2,750 lowered, up to +4,851 m locally; +8.20 m averaged over compared cells. No correction has been applied. It needs a visibly reviewed re-finalization, not a patch to already-clipped output.
4. **Residual coastline authority.** After registration, the author's 'refit first' choice still leaves remaining drawing disagreements to resolve before either outline replaces the other.
5. **Registration-dependent physics.** The old native build assumed latitude varied only with source row and used a single nominal km/pixel. Rotation/scale changes need a dependency check before globally georeferencing terrain; saved fields cannot silently be treated as newly rederived under a new registration.

## Preserved debt and limitations

- Directional droplet gouges, radial valley plans, proxy erosion regimes and provisional lake levels remain inherited from S4. Native resolution alone does not resolve these.
- Current source hashes establish this intake snapshot; original extraction source hashes were never stored, so historical source identity cannot be proven retrospectively.
- Actual flat input sheets are in the project's root Review directory. The earlier intake note incorrectly attributed them to Pictures/Cëaroi/Claude output/Review; that older folder contains other source art.
- One Karas Guran refit attempt failed with a Python unpacking exception inside component labeling. Its partial trials/transforms are preserved in refit_karas_guran_20260918_01. An unchanged-code retry in _02 completed. Cause is unestablished; no failure was hidden by an overwrite.

## Next authorized direction

Resolve the pending island correspondence, complete and show registration proposals, and obtain visual sign-off. Then produce a tiled native-detail global stitch, spherical bathymetry, a 481x1024 physics grid, validation and a habitability read-out. Those Phase C products are **not yet complete**. The specific method skills named in the Claude prompt are not installed here; use their documented project procedures and do not claim those skills were invoked.

No new climate or habitability claims follow from rendering old terrain. The LP cap correction could change mountain barriers and local livability; that must be reported when a corrected field is proposed.
