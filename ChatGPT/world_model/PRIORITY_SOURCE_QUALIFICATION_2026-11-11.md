# Priority source qualification, 11 November 2026

The author answered **"proceed"** to all three questions following PR #24: retain the exact Uruguay candidate footprint for final qualification, keep Papua/Haiti as priorities, and add 1,200 owned seconds, six layouts and 500,000,000 output bytes. This is not admission of the 578.805625 km2 Uruguay proposal or approval of composition, fitting, new footprint moves, external messages or stereo production.

## Preflight and reuse

Starting authoritative allowance after the approved increment: 1,623.31 owned seconds, six layouts (101 used, cumulative ceiling 107), 1,096,663,428 output bytes. Attempts remain 7/14. Source/image work is sequential, at most two CPUs and 4 GiB; required tests use the established four-CPU/4 GiB envelope. Free-disk floor remains 64 GiB. Source checks and image retrieval have measured seconds-to-tens-of-seconds costs; reserve bounded requests, checkpoint incomplete work and charge failures. No installation or system change is planned.

REUSE CHECK: searched source/qualification methods and existing handoffs. `district_cog_samples_20261111_r8.py` retains native COG metadata, source-index mosaics and finer-than-25 m support; `qualification_bank_20261111_r2.py` and `qualification_masks_20261111.py` already provide registered context, house rendering and explicit exclusions; `c1_etopo_windows_v10.py` provides bounded verified HTTPS responses. Extend these paths through scratch configs and next-version helpers. Do not rerun whole collection campaigns or replace accepted artifacts.

Ordered work: (1) bind the approval to the two plate hashes and proposed mask; (2) replace gapped historical imagery with registered, dated scientific imagery where available; (3) compare Uruguay native elevations and overview support, inspect source boundaries and quantify potential capacity within the existing approved frame; (4) compare DEMNAS's four empty footprints with bounded source-service evidence, without inferring a successful download from no errors; (5) clarify Haiti collection/licence/datum and zero-NoData evidence; (6) prepare vegetation/calibration evidence at explicit support and mark any missing independent reference. Complete bounded useful checks before preparing only the needed new plates. No source admission until qualification and author mask confirmation.

The 11 November approval of confidence tiers remains effective. Indicative uncertainty values must not be represented as measured calibration. Dated WorldCover class alone cannot distinguish canopy density/height or establish a tropical forest residual. Coarse reference products cannot become fine terrain seeds.

## Approval and preserved state

Approval registered before launching numerical work. Original accepted A1 masks, source grids, and the retained Uruguay proposal remain immutable. Current admitted A1 area is 6,920.196875 km2; its deficit is 853.803125 km2. The potential deficit after the unqualified proposal is 274.997500 km2.

## Results and three final review plates

The source round improved the evidence but did not complete scientific qualification or admit new area. Material remains in all 23 approved banks: 173 new rows with numeric windows/fragments, plus eight confirmed A1 sources. Huge-T has one raw example, large-T one, medium-T six. These are not complete 7-15 qualified-example banks. No new distinct example was created by adding tiles to Uruguay.

Final local plates, hash-bound in `district_qualification_plates_r2_20261111/out/PLATES.json`:

1. [Uruguay context and exact retained candidate](evidence/LP_R04_20261025/district_qualification_plates_20261111/out/uruguay_context.png).
2. [Uruguay paired fine-imagery checks](evidence/LP_R04_20261025/district_qualification_plates_r2_20261111/out/uruguay_details.png).
3. [Papua and Haiti coverage diagnosis](evidence/LP_R04_20261025/district_qualification_plates_r2_20261111/out/priority_coverage.png).

Five layouts were produced and charged: three initial plates, then two replacements. The first detail plate mistakenly reduced fine imagery to 25 m before display and used thick crop-edge outlines. Its replacement retains imagery at 3.75 m display spacing with thin candidate outlines. The other replacement corrects Papua's label from DTM to source elevations. Original PNGs and hashes remain preserved; the final set contains three plates. They are evidence reviews, not confirmable admission plates.

### Uruguay: native support and a bounded seam witness

All 60 original elevation contributors used native 2.5 m support, Point registration, and no overview. This resolves the earlier overview uncertainty. Adjacent-source jumps have medians of 0.464-0.484 m and 95th percentiles of 1.404-1.507 m; within-source medians are 0.381-0.403 m. Adjacent-cell differences include real slope and cannot establish absolute accuracy.

The co-located K21A1/K21A2 witness retained original native files and crops, then independently resampled their shared footprint to the same 25 m grid. Across 220 common cells: median signed difference 0 m, median absolute difference 0.00003052 m, 95th percentile 0.02672081 m, maximum 0.20973969 m, RMS 0.02387593 m. This supports one sampled seam. It does not certify all seams, detect a shared systematic error, or calibrate vegetation confidence. Evidence: `district_qualification_native_20261111/out/REPORT.json` and `district_qualification_witness_r2_20261111/out/REPORT.json`.

The national photogrammetric MDT has documented EGM2008 product lineage and manual stereoscopic treatment of surface objects. Programme accuracy figures are not local measurements. [Official product metadata](https://visualizador.ide.uy/geonetwork/srv/api/records/7bbfd2cb-c6c9-7848-869c-94d27052a5a6), [official service directory](https://www.gub.uy/infraestructura-datos-espaciales/geoservicios-ide-uruguay).

National aerial imagery for 2017-2018 replaces the old scanline-gapped overview as current screening evidence. It is still dated imagery: the 65 km overview has about 65 m image support; two registered 3 km insets retain about 3.75 m display support. The insets show drainage, fields, roads, small ponds and planted tree blocks. Some works remain within the retained candidate. These require explicit screening and exclusion decisions before admission; a grass/crop land-cover label does not certify absence of works. The source's bare-earth interpretation is not disproved merely by seeing trees in imagery, but neither does the label prove successful removal everywhere.

### Measured capacity, with no mask substitution

The bounded 18-tile supplement retained four tiles, failed on four and left ten unattempted at its time limit. It contains 126.245000 km2 of numeric values including overlap. Combining only previously missing cells adds **104.981250 km2**, raising raw Uruguay coverage from 1,389.821250 to **1,494.802500 km2**. All previously valid elevations remain bit-exact. This is an Earth-source mosaic, not Cëaroi terrain composition.

The author-retained candidate remains exactly **578.805625 km2**, mask SHA-256 `69c86542cae032ceb2a73ab720a5cd17b6f1817f5b53d33dc35e9b18a5b3bb8a`. A separate diagnostic applies the existing missing-data/frame, anchor, water/wetland and built guards and grass/crop filter to the combined source, using new imagery instead of the old scanline exclusion. It returns **771.286250 km2**: 262.741250 km2 outside the retained candidate, while omitting 70.260625 km2 of that candidate under the brightness guard. Dark imagery can be healthy vegetation or shadow; this guard is a screening flag, not a calibrated cloud/vegetation classifier. The diagnostic is neither a revised proposed mask nor an admission.

| Provider | Admitted km2 | With retained candidate, if qualified/confirmed | With diagnostic capacity, if later qualified/confirmed |
|---|---:|---:|---:|
| USGS 3DEP | 6,416.196875 | 6,416.196875 | 6,416.196875 |
| LINZ | 180.000000 | 180.000000 | 180.000000 |
| Uruguay IDE | 144.000000 | 722.805625 | 915.286250 |
| Spain IGN/CNIG | 180.000000 | 180.000000 | 180.000000 |
| Total | **6,920.196875** | **7,499.002500** | **7,691.483125** |
| Shortfall against 7,774 km2 | **853.803125** | **274.997500** | **82.516875** |
| USGS share | **92.72%** | **85.56%** | **83.42%** |

These are single-use source-area calculations before selection losses. Four of the five original large grids remain USGS. Additional Uruguay coverage does not fix provider or continental variety. The eight admitted source areas remain: Nebraska 1,486.683125; Kansas 1,704.961875; Georgia 1,240.646875; Iowa 1,983.905000; Southland 180; Uruguay 144; Cordoba 144; Guadalete 36 km2. Papua and Haiti each add zero admitted area. Poland, Japan, NSW, IGN France and England remain excluded as previously recorded. No further provider round was opened.

### Papua: recovered imagery, unresolved empty tiles

The 2021 Sentinel-2 composite now supplies registered context without the prior Landsat striping. The saved DEMNAS grid still has 2,832.573125 km2 of numeric coverage, 67.043151% of its frame. All four northern footprints remain empty. Of the missing cells, 98.541934% are WorldCover forest, and the new imagery shows land and drainage. Absence of downloader errors does not establish coverage.

The exact-name catalogue query, two northern identify points and a southern control all timed out at 30 seconds. This cannot distinguish missing upstream data from service/access failure. Those requests were not repeatedly retried unchanged. DEMNAS is a mixed radar/stereo product; independent vegetation calibration, source-use terms and retained source checks remain open. [BIG metadata](https://geoservices.big.go.id/raster/rest/services/DEMNAS/DEM_Indonesia/ImageServer?f=pjson).

### Haiti: exterior coverage accounts for most zeros

OpenTopography's exact dataset-boundary GeoJSON was retained with SHA-256 `e43d4b24c0c9bdd71b6722b125a8560c998e926571f21fad6c3e31dbf122195a`. Cell-centre rasterization shows **213.355625 km2** of the 258.032500 km2 non-water zeros outside that catalogue footprint, and **44.676875 km2** inside. The straight-edged northeast patch is largely consistent with the advertised survey coverage boundary. This does not prove it follows the national border; no national-boundary layer was tested. The footprint is approximate, not an exact survey edge or shoreline, so inside-boundary zeros are still unresolved candidates rather than certified interior defects.

The current catalogue still says **Use License: Not Provided**. Its EGM96 entry is qualified by the survey report, which says the actual datum was unknown and EGM96 was assumed. The current HaitiData public app says the platform is being improved and will return online; the obsolete GeoNode API's 404 does not establish a licence or permission refusal. The World Bank's separate HaitiData listing covers 1998-2010 and cannot automatically licence this 2014-2016 survey. No provider message was sent. [Exact dataset catalogue](https://portal.opentopography.org/datasetMetadata?otCollectionID=OT.082021.32618.1), [survey report](https://object.cloud.sdsc.edu/v1/AUTH_opentopography/www/metadata/Haiti_16_metadata.pdf), [HaitiData](https://haitidata.org/).

## Calibration route and remaining questions

Approved vegetation-confidence policy remains effective. No numerical weights were applied. WorldCover forest alone cannot establish canopy density, canopy height or a ground-elevation residual. GEDI L2A is a possible independent check: NASA now lists **GEDI02_A version 003**, with roughly 25 m laser footprints and ground/canopy metrics. Do not substitute its 1 km gridded summary for footprint-level calibration or use it as a fine terrain seed. [NASA v003 catalogue](https://data.nasa.gov/dataset/gedi-l2a-elevation-and-height-metrics-data-global-footprint-level-v003).

The next calibration preparation should subset the existing approved Papua frame (137.707374 to 138.292697 E, 2.894350 to 2.305710 S), pin the available collection/version and quality documentation, retain shot/beam/date and ground/canopy/quality fields, reconcile ellipsoidal and EGM2008 heights, and separate calibration tracks from spatial holdout tracks. Slope/geolocation and footprint support must be accounted for. Report sample coverage and residuals by land cover before fitting uncertainty weights. A zero or unrepresentative accepted-shot set remains a gap. No full multi-GB granule download, package installation or credentials were used in this round. NASA documents Earthdata login and spatial/layer subsetting; its older tutorial is v002, so current v003 service support must be checked when accessing the subset. [NASA access guide](https://github.com/nasa/GEDI-Data-Resources/blob/main/guides/gedi-earthdata-search.md).

Two access questions remain for the author:

1. Do you have a NASA Earthdata account, and can you sign in to Earthdata Search for a bounded GEDI subset? Credentials should stay in the provider login, not in chat. This enables calibration evidence; it does not waive qualification or require approval of numerical weights again.
2. Has the signed LiPAD DTM/orthophoto request been submitted, or is it still waiting for signature/submission? Codex's prepared personal-project letter remains local and was not sent by this round.

Unresolved factual work stays with Codex, not with the author to guess: finish Uruguay small-work/vegetation screening before proposing changed exclusions; diagnose DEMNAS source coverage through the registered route; resolve Haiti licence, datum and interior zeros; and obtain representative independent DSM calibration observations. The remaining allowance can support a bounded next check, not an unmeasured full-bank qualification rollout. No repeated approval of the existing priorities, Haiti footprint or confidence policy is requested. No composition, fitting, other footprint moves or stereo production is released.

## Verification, failures and attribution

The independent saved-artifact verifier passed all three source records, checked exact preservation of the eight accepted source grids and mask, verified that new heights occur only in previously missing source cells, checked both retained and diagnostic masks against the original anchor using maximum back-projection, and verified the three final PNG hashes and dimensions. This is custody/engineering verification, not scientific admission.

Failures and partials are retained: sandbox network failures; service timeouts and obsolete endpoints; the discarded empty imagery-plan assertion; omitted empty WMS STYLES parameters; valid downloads stopped by the old 30-second limit; incomplete native witness attempts; and a boundary-reader assumption that the GeoJSON was a FeatureCollection rather than a Feature. The first focused-test owner launch lacked its parent directory and failed before an owner started. All resulting work is charged at measured duration where available; the 8.8-second enclosing tool call for that launch is conservatively charged as an upper bound. No failure is recorded as a successful source read.

Reusable transport v11 adds an explicit integer request-time bound of 1-120 seconds while preserving the 30-second default, verified TLS, HTTPS-only redirects, byte bounds and failure evidence. The existing independent owner continues to limit the whole job. Focused checks cover the default, explicit bounds and rejection before external effects; v10 and existing pinned production bindings are preserved.

Attribution for the WorldCover-derived masks and 2021 Sentinel-2 context: **© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium**, CC BY 4.0, [dataset DOI](https://doi.org/10.5281/zenodo.7254221), [product access and composite documentation](https://esa-worldcover.org/en/data-access). Modifications: crop/reprojection, display resampling and diagnostic overlays. Uruguay aerial imagery and MDT: IDE Uruguay national programme, 2017-2018 imagery. Elevations: BIG DEMNAS and HaitiData/World Bank via OpenTopography. Keep attribution and these limitations with exported plates.

## Verified close

**11 November - priority qualification evidence checkpoint.** The author's "proceed" released the bounded source round, not admission. Uruguay adds 104.981250 km2 of raw numeric support; all 60 original contributors use native 2.5 m with no overviews, and one 220-cell native overlap witness has 0.026721 m p95 difference. The exact 578.805625 km2 candidate remains held; a separate 771.286250 km2 capacity diagnostic would still leave 82.516875 km2 short before qualification/selection losses. A1 admission stays 6,920.196875 km2, short by 853.803125 km2, USGS 92.72 percent. Haiti has 213.355625 km2 of non-water zeros outside the catalogue footprint and 44.676875 km2 inside; licence and datum remain unresolved. Papua's four empty tiles remain unresolved. Raw material remains in 23/23 banks, not qualified-bank completion. All 18 owners are closed; 596.59 owned seconds remain. Five layouts charged including two replacements: 106/107, one remains; attempts 7/14. Independent custody checks passed; 292 local tests, zero skips. Record, final plates and access questions: ChatGPT/world_model/PRIORITY_SOURCE_QUALIFICATION_2026-11-11.md. No new source admission, calibrated weights, composition, fitting, footprint moves or stereo production.

Wall-clock spent: 1814.97 seconds from first owner to close; later Git/CI excluded.
Compute and disk consumed: 1017.541048 measured owned seconds plus 9.1806832 failed-launch seconds (8.8 conservatively bounded); 192,971,745 new retained bytes.
Files added: 280 path-deduplicated inventoried files; five layouts including two replacements, zero terrain attempts.
Product value: clearer source coverage, native-support and seam evidence, measured capacity, and reviewable qualification gaps; no unqualified terrain admitted.
