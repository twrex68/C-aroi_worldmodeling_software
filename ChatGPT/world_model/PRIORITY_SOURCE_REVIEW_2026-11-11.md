# A1 expansion and priority source review, 11 November 2026

Author approval, verbatim: "yes, proceed with the three remaining review layouts for the A1 expansion and priority source checks". Follow-up evidence, verbatim: "no errors reported for those four", referring to the empty northern DEMNAS tile footprints. No-error status does not resolve their numeric absence or establish the crash as its cause.

## Scope and preflight

Allocate the remaining three layouts: (1) expanded Uruguay terrain/imagery screening and preserved-anchor context, (2) proposed Uruguay exclusions and net additional capacity, (3) paired Papua/Haiti priority source checks. The last two are the sole raw examples in huge-T and large-T. The review is not source admission, composition, fitting, footprint movement, stereo production or a waiver of calibration. All eight accepted A1 masks and heights remain immutable. Uruguay expansion is the same source, never a ninth example.

The live ledger has 575 closed owners, 776.94 owned seconds and 724,090,756 output bytes remaining; layouts 98/101, attempts 7/14. Free disk is 566,789,967,872 bytes. Reserve at most 650 owned seconds and 300,000,000 new bytes for context, source checks, three layouts, independent verification and required tests. Use sequential jobs, up to two CPUs and 4 GiB for image/source work, the established four-CPU test envelope and 64 GiB free-disk floor. No unbounded provider round or bulk elevation acquisition is planned. Failed requests count. No fourth/revised layout fits the allowance; preflight dimensions and text before saving each layout.

REUSE CHECK: qualification_bank_20261110.py already registers hash-checked imagery and renders with cearoi_render_v2; qualification_masks_20261110.py supplies physical-coordinate masks, contextual plates and cell-area accounting; verify_qualification_masks_20261110.py independently checks saved masks, water exclusions, area and preserved inputs. Reuse those functions and renderer, adapt the next bounded scratch review for partial UTM GeoTIFFs and the same-source anchor overlap. Native source heights remain unchanged. The raw importer v10 supplies verified HTTPS and durable response evidence. Invoke it directly under the owner, avoiding the extra catalogue-worker subprocess that previously encountered Windows quota errors. This is a launch-path change within existing process limits, not a diagnosis of every prior error.

Qualification must distinguish missing data, imagery coverage, product lineage, terrain class, water/built exclusions, footprint support and actual admissible area. Source metadata and coarse/historical imagery do not certify absolute accuracy or every current small engineered feature. No numerical DSM weighting is applied without calibration evidence.

## Result and review artifacts

The authorized three layouts are complete. No new source or area is admitted. The accepted A1 bank remains **6,920.196875 km2**, a **853.803125 km2** deficit against 7,774 km2 before selection losses; USGS supplies **92.72 percent**. Raw material remains present in 23/23 banks, with 173 new rows plus eight accepted A1 sources. Huge-T has one raw example, large-T one and medium-T six. These are not 7-15 qualified-example banks.

All paths below are under `evidence/LP_R04_20261025/`:

| Layout | Artifact | Purpose and disposition |
| --- | --- | --- |
| 1 | `district_priority_screen_20261111/out/screening_1.png` | Uruguay terrain/image diagnostic; caption overlap retained and charged, not the preferred review artifact |
| 2 | `district_priority_plates_20261111/out/uruguay_proposal_2.png` | Clean Uruguay morphology/exclusion proposal, additional candidate area and unchanged anchor |
| 3 | `district_priority_plates_20261111/out/priority_checks_3.png` | Papua/Haiti coverage and qualification findings |

The two final plates were visually checked at full resolution: no clipped text, one question each, coordinate locator, north direction, scale and matching terrain/imagery windows. Each map displays its full 65 km source frame; gray terrain is missing, not flat zero terrain. Hashes and dimensions are bound in `district_priority_plates_20261111/out/PLATES.json`. The diagnostic's hash is in `district_priority_screen_20261111/out/READBACK.json`. All three count against the allowance, now 101/101 layouts. No fourth render or quiet overwrite occurred.

### Uruguay: provisional same-source addition

The partial retained grid contains 1,389.821250 km2 of numeric terrain. The proposed mask leaves **578.805625 km2 additional candidate area**. It is the same Uruguay IDE source, so the bank still contains eight examples. The largest connected candidate component is 410.130625 km2. This is a fragmented capacity ceiling, not a claim that all of it can be selected or joined successfully.

| Sequential exclusion | Area removed, km2 |
| --- | ---: |
| Missing data and 1,500 m source-edge collar | 458.648750 |
| Accepted anchor and 75 m overlap guard | 39.421250 |
| Mapped water/wetlands and 100 m guard | 16.582500 |
| Built cover and 250 m guard | 60.326250 |
| Eastern image-gap band | 123.488750 |
| Dark/missing image and 100 m guard | 77.523125 |
| Remaining non-grass/crop classification | 35.025000 |
| Candidate addition | 578.805625 |

The 1,500 m context collar follows the prior context precedent. Other guards are explicit conservative review choices, not universal scientific thresholds. Dark-image rejection uses all RGB channels below 55, or non-opaque coverage; the whole eastern band from +27 km is withheld as well. This deliberately loses some shaded/otherwise usable terrain. Opaque alpha alone was insufficient: the Landsat image contains conspicuous scanline gaps. Grass/crop classification is a dated screening aid, not proof of unmodified terrain or absence of small works. The border collar uses false padding outside the raster, so dataset edges are also excluded.

The accepted 144 km2 Uruguay anchor remains in its original grid and mask. Its nearest-neighbour overlay is used only to avoid double use and draw context; it does not redefine its accepted area. An independent maximum-resampling back-projection of the proposed addition found **zero overlap cells** in the accepted anchor grid. The original eight height hashes and accepted mask hash are unchanged.

| Provider | Currently admitted, km2 | Potential after this addition, km2 |
| --- | ---: | ---: |
| USGS 3DEP | 6,416.196875 | 6,416.196875 |
| Environment Southland / LINZ lineage | 180.000000 | 180.000000 |
| Uruguay IDE national MDT | 144.000000 | 722.805625 |
| Spain IGN/CNIG | 180.000000 | 180.000000 |
| Total | 6,920.196875 | 7,499.002500 |

Even if the candidate passes qualification and is confirmed, **274.997500 km2 remains missing** before later selection losses. USGS would supply **85.560671 percent**, still concentrated. Four of the five original large grids were USGS; expanding Uruguay does not add a provider, continent or source example. Africa/Asia A1 variety gaps remain. The candidate is geographically disjoint from the other seven source areas; this does not perform the later generated-terrain recognizable-copy test.

Qualification remains open on source seams, overview construction, local residual human/vegetation effects and adequate imagery of all retained terrain. The native 2.5 m photogrammetric MDT and EGM2008 lineage are documented, but the existing readback explicitly leaves overview support/seams unresolved. This plate therefore asks to retain the footprint for final qualification, not to waive these findings or admit it now. No height, mask, datum or production manifest was changed to manufacture readiness. [Uruguay official product record](https://catalogodatos.gub.uy/dataset/ide-ortoimagen-mdt-de-cobertura-nacional).

### Papua and Haiti: priority evidence, not confirmable banks

**Papua Mamberamo:** 2,832.573125 km2 has numeric data, 67.043151 percent of the frame. The four northern DEMNAS footprints remain empty despite the author's report of no errors. Of 2,227,883 missing cells, 2,195,399 (98.541934 percent) are mapped as forest in WorldCover 2021. Thus the missing band cannot reasonably be dismissed as ocean. The exact cause remains unresolved; the direct catalogue query timed out and was not repeatedly retried. DEMNAS is a mixed radar/stereo product, so vegetation calibration and source-use qualification remain open. The imagery also has cloud/shadow/gap limitations. The saved 1,739.784375 km2 diagnostic mask is a screening calculation, not a qualified-area claim or a proposed admission. [BIG service metadata](https://geoservices.big.go.id/raster/rest/services/DEMNAS/DEM_Indonesia/ImageServer?f=pjson).

**Haiti Massif de la Selle:** all 4,225 km2 has numeric values, but zeros include more than water. **258.032500 km2 of zero-height cells lies outside the conservative mapped-water mask.** The published mosaic's zero-NoData convention and the large straight-edged orange zone on the plate make these unresolved void candidates; no replacement height was invented. The saved diagnostic mask leaves 1,539.105625 km2 after conservative exclusions, not an admitted area. The survey metadata says the true vertical datum was unknown and EGM96 was assumed. The dataset catalogue still says its use licence is not provided. Survey lineage and licence must be resolved before qualification; catalogued airborne-lidar wording alone does not establish those facts. [Dataset catalogue](https://portal.opentopography.org/datasetMetadata?otCollectionID=OT.082021.32618.1), [survey metadata](https://object.cloud.sdsc.edu/v1/AUTH_opentopography/www/metadata/Haiti_16_metadata.pdf).

The already approved Haiti footprint and calibrated DSM-confidence policy remain effective. This round applies no numerical confidence weights, performs no calibration and releases no stereo production or other footprint moves.

## Evidence, attribution and verification

Registered NASA GIBS Landsat WELD imagery was retrieved for all three windows; request parameters, source archive and image hashes are retained in `priority_source_imagery_20261111/out/`. The layer/request time is recorded as 2000-12-01, not certified per-pixel acquisition dates. Imagery is historical, with nominal 30 m source support; it cannot certify current roads, small ponds, canopy height or absolute elevation accuracy.

ESA WorldCover 2021 v200 nominal 10 m native classification crops are preserved with transforms and hashes. Nearest resampling supplies descriptive classes; maximum resampling of native one-hot masks flags any mapped water, built land or wetland contributing to each 25 m cell. These are imperfect dated classes, not ground-truth shoreline, source quality calibration or a change map. ESA reports 76.7 percent global overall accuracy, which is not a per-cell probability. [Product documentation and licence](https://esa-worldcover.org/en/data-access).

Attribution for both final plates and masks: **© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.** Source: Zanaga et al. (2022), [ESA WorldCover 10 m 2021 v200](https://doi.org/10.5281/zenodo.7254221), CC BY 4.0. Modifications: cropping, reprojection, classification-derived exclusion guards and map overlays. Imagery: NASA GIBS Landsat WELD; elevation providers are identified above. Keep this attribution with exported plates.

`district_priority_verify_20261111/out/REPORT.json` independently verifies all three source hashes and valid masks, saved exclusions, exact area conservation, no selected water/built/wetland cells, accepted-anchor back-projection, the unchanged eight accepted grids and mask, and all three PNG hashes/dimensions. This is engineering verification, not scientific admission. The current production-readiness gate remains false.

Failures are retained and charged: the DEMNAS catalogue timeout; an early land-cover output-parent error; and a host-interrupted land-cover owner. The interrupted owner's actual duration/peak are unknown; its lock and saved Windows job were verified stopped, and its full 180-second wall allowance is conservatively charged. Completed native crops were hash-verified and reused rather than fetched again. The first suite launch was sandbox-denied before an owner started (0.3408603 seconds charged separately). The next suite run had two import errors because its launch omitted the producer directory from PYTHONPATH; the corrected launch restores the documented environment and preserves that failed report.

Lesson for subsequent review producers: opaque image alpha is not image usability; pad the domain when measuring edge collars; place wrapped text using its returned height before spending a layout. Preserve failed/partial results and explicit unknown timing rather than manufacturing a successful owner receipt.

## Decisions needed for the next round

1. Keep the exact Uruguay candidate footprint on plate 2 for final qualification, or identify specific changes? This is not source admission; it leaves a measured 274.997500 km2 potential shortfall before selection losses.
2. Keep the already approved Papua/Haiti windows on plate 3 as recovery/qualification priorities, or change their priority? Existing footprint and confidence-policy approvals are not being reopened. No-error DEMNAS execution has been recorded, but the missing cells still require source-versus-download diagnosis.
3. Approve a bounded next-round increment of **1,200 owned seconds, six review layouts and 500,000,000 output bytes**? The present layout allowance is exhausted. Proposed scope: resolve Uruguay seams/imagery and measured A1 deficit, diagnose the four empty DEMNAS tiles, clarify Haiti licence/datum/void evidence, and prepare calibration evidence. Source/image jobs remain sequential at at most two CPUs/4 GiB; tests retain four CPUs/4 GiB, 64 GiB free-disk floor. The measured context jobs took seconds to tens of seconds and full tests about a minute; the increment allows bounded failures and six separately counted reviews. No composition, fitting, external messages, new footprint moves or stereo production is included.

The resource request comes from the existing numerical allowance, now consumed at 101/101 layouts, and Operating Law sections 3 and 6. It is not a new approval requirement invented by a skill. Independent unresolved factual work remains documented; it must not be turned into requests that the author guess licence or calibration facts. LiPAD access and remaining tropical-bank count/variety gaps stay on the existing queue.

## Verified close

**11 November - A1 expansion and priority review checkpoint.** The author authorized the final three layouts; all are prepared and charged, layouts 101/101, zero remain. Uruguay has 578.805625 km2 of provisional additional candidate area, not admitted; if qualified and confirmed, A1 would still lack 274.997500 km2 and USGS would supply 85.56 percent. Current admission remains 6,920.196875 km2, deficit 853.803125 km2, USGS 92.72 percent. Papua's four empty tiles remain unresolved despite the author's "no errors reported"; Haiti has 258.032500 km2 of zero heights outside mapped water. Raw collection remains 173 new rows plus eight accepted A1 sources, material in 23/23 banks, not qualified-bank completion. All 11 new owners are closed; the interrupted owner is conservatively charged at 180 seconds, actual timing unknown. 423.31 owned seconds remain; attempts 7/14. Independent saved-mask/source checks passed; 290 local tests, zero skips. Review plates, exact exclusions, qualification gaps and three continuation questions: ChatGPT/world_model/PRIORITY_SOURCE_REVIEW_2026-11-11.md. Existing Haiti and calibrated DSM-confidence approvals stand. No composition, fitting, source admission, new footprint moves or stereo production is released.

Wall-clock spent: 1286.93 seconds from first context owner to close; later Git/CI is excluded.
Compute and disk consumed: 353.291995 owned seconds charged, including 180 conservative unknown-duration seconds, plus 0.3408603 failed-launch seconds; 127,427,328 new retained bytes.
Files added: 105 path-deduplicated inventoried payload files; three layouts charged, zero terrain attempts.
Product value: reviewable Uruguay capacity and exclusions plus visible Papua/Haiti gaps; accepted terrain remains intact and no unqualified area is admitted.
