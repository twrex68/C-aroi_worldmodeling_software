# Alternative source collection, 11 November 2026

Author instruction: "since this could take a while lets find alternate sources and continue the work". This resumes source discovery and acquisition for the approved 23 district banks while the LiPAD request proceeds separately. The author has registered for DEMNAS. The LiPAD letter was prepared locally and remains unsigned and unsubmitted by Codex.

The 11 November approvals for Haiti's Massif de la Selle footprint and calibrated DSM confidence remain effective. Other footprint moves, composition, fitting and stereo production are not released. The eight accepted A1 masks remain unchanged.

## Bounded continuation

Starting checkpoint: 529 recorded owners, 3,343.65 owned seconds and 2,771,115,441 new output bytes remain. Terrain attempts remain 7/14; layouts remain 98/101. No layouts are planned for access discovery. All numerical acquisition uses the existing owned-process launcher with the 64 GiB free-disk floor and explicit time, memory, CPU and output caps. Charges will include failed requests and be reconciled at close.

First priorities are the approved Haiti substitution and alternative fine data for the tropical banks. Philippine alternatives must cover the existing Luzon and Bukidnon windows. A provider's advertised resolution or downloadable status does not establish coverage, scientific qualification or permission for derived use.

REUSE CHECK: inspected `district_catalogue_batch_20261110.py`, `probe_native_https_20261110.py`, `district_cog_samples_20261110_r6.py`, the district snapshot producer and the previous close producer. Reuse the parameterized metadata batch and r6 raster reader without changing their scientific operations. Preserve the previous immutable snapshots and closed accounting scripts. Any new close will guard the current ledger and charge only new owners and payloads.

## Initial findings

- Haiti: OpenTopography advertises a 1.5 m DTM, 2014-2016 survey, EPSG:32618 and EGM96 heights. Its public S3 listing is accessible without credentials. The dataset page says its use licence is not provided, so dataset-specific licence qualification remains open. The source labels it airborne lidar; the original survey documentation must also be checked before treating that lineage as established.
- Philippines: NAMRIA advertises IfSAR DTM/DSM/ORI, but this is a request route, not yet a verified direct numeric download. The 2025 free-products charter and the separate customized-products fee schedule need to be distinguished. No request has been sent.
- New Caledonia: the official BDALTI-NC catalogue describes 10 m terrain derived from photogrammetric topographic data and publishes Licence Ouverte v2.0. Its effective support, vegetation limitations and numeric access at the approved Grande Terre window remain to be checked.

Sources: [Haiti DTM](https://portal.opentopography.org/datasetMetadata?otCollectionID=OT.082021.32618.1), [NAMRIA products](https://namria.gov.ph/kiosk/namria02.htm), [BDALTI-NC](https://data.gouv.nc/explore/dataset/modele-numerique-de-terrain-bdalti-nc/information/).

## Retained Haiti and England windows

All outputs below are actual retained 25 m numeric grids in the unchanged approved UTM context frames. Cell counts measure numeric coverage of rectangles, including possible water; they are not admitted land areas. Native payload identities, effective support and saved-grid hashes are in the corresponding READBACK records. No source has been admitted.

| Approved source | Bank | Valid / requested cells | Height range, metres |
|---|---|---:|---:|
| Haiti, Massif de la Selle | large-T | 6,760,000 / 6,760,000 | 0 to 2,674.03 |
| England, Lake District | huge-M | 4,284,793 / 4,326,400 | -3.84 to 975.77 |
| England, Salisbury chalk | huge-M | 4,326,400 / 4,326,400 | 10.51 to 294.22 |
| England, North York Moors | huge-M | 3,321,612 / 4,326,400 | -4.28 to 453.10 |
| Norfolk till plateau | A2 | 4,326,400 / 4,326,400 | -0.17 to 100.77 |
| Somerset Levels | A4 | 2,376,139 / 2,433,600 | -6.00 to 323.33 |

Haiti uses four official OpenTopography tiles intersecting the author-approved Massif de la Selle frame. The UInt16 native data are unscaled integer metres at 1.5 m horizontal posting, with no overviews. Reader r7 adds guarded unsigned numeric support; it preserves r6's raster operations. The 65 km context rectangle is 4,225 km2, not an admitted dry-area increment. The source page labels the data airborne lidar, but survey lineage and accuracy still need qualification. The retained survey PDF explicitly says the actual vertical datum was unknown and EGM96 was assumed, overriding any reading of the catalogue as a verified datum. The per-dataset licence is marked not provided. Native NoData is 65535, while the published mosaic VRT also declares zero as NoData; the saved zero-height areas therefore need explicit water/void diagnosis. No guessed mask or datum conversion was applied. Evidence: `evidence/LP_R04_20261025/district_haiti_samples_20261111/out/`, with native witness and tile-selection plan in `district_alternatives_probe_20261111/out/`.

England uses the [2026 UKCEH EIDC England/Wales mosaic](https://catalogue.ceh.ac.uk/documents/34443359-64c0-4909-9f27-bb5d47f1153f), DOI 10.5285/34443359-64c0-4909-9f27-bb5d47f1153f. It republishes Environment Agency lidar for the England windows under the Open Government Licence. UKCEH is a distribution route, not a new independent survey provider. Only bounded remote subsets were read; the 262.8 GB national file was not downloaded. Native posting is 1 m; the recorded overview support is approximately 16 m. The native Int32 heights are millimetres with no encoded scale/offset. The publisher's retained extraction notebook explicitly converts 1000 native units to one metre. Reader r8 performs that unit conversion only for the exact documented asset, after excluding NoData, without changing the existing resampling or adding physical datum/canopy adjustments. The first batch retained four windows before its time guard; the final Somerset request used the same reader in a fresh bounded owner. Source epochs, vertical datum, overview construction, coastline exclusions and mosaic seams remain qualification work. These different approved district windows do not reopen the held A1 Devon candidate.

## Registered access and rejected substitutes

The official SIBATNAS public grid supplied the DEMNAS tile inventory, but numeric download still requires the author's registered Ina-Geoportal session. No credentials or tokens were read or submitted. The prepared files are in `evidence/LP_R04_20261025/district_alternatives_probe_r2_20261111/out/`:

- `DEMNAS_DOWNLOAD_PLAN.json`: nine unchanged approved windows and tile names grouped by window.
- `DEMNAS_APPROVED_CONTEXTS.geojson`: their 65 km context polygons, densified before conversion to longitude/latitude.
- `DEMNAS_FILENAMES.txt`: 132 distinct requested filenames. Tile selection uses conservative bounding-box intersections and may include edge extras.

For a first registered download, use the 12 filenames in the `papua_mamberamo_hills` entry at [SIBATNAS](https://sibatnas.big.go.id/main/). Check authenticated file sizes before a bulk batch; this preparation does not approve unbounded download or establish the source licence. A first file's actual size, format and metadata will support a measured continuation plan for the full set. The other windows remain explicit huge-T or large-T gaps.

NAMRIA's IfSAR DTM/DSM is a possible Philippine request alternative, but no direct fine numeric download covering the approved Luzon/Bukidnon windows was established. Its free-products procedure and customized-product charges are separate. No request, email or form was sent. An indexed PHIVOLCS IfSAR MapServer is a map service, not demonstrated raw elevation access; its local metadata request was left unattempted by the batch time guard and is not recorded as a failed numeric test.

The Madagascar GEOSUD archive page timed out locally. The related [THEIA product description](https://www.theia-land.fr/blog/product/lidar-2/) identifies ICESat/GLAS observations with roughly 70 m footprints spaced about 170 m along track. Those observations do not establish a continuous fine terrain surface for any approved Madagascar window. Its advertised 38 GB archive was not downloaded. Public Madagascar 90 m products and Fiji 30 m ASTER products do not satisfy the fine-source requirement. No 30 m exception, interpolated pseudo-detail or footprint relocation was introduced.

## Software and transport checks

An independent check compares saved central heights against the previously retained native witnesses: Haiti 1326.970 m lies within its native 1283-1349 m range; Lake District 673.175 m lies within the published-unit-converted 653.003-683.684 m range. This detects the unsigned/1000-fold unit errors; it is not a vertical-accuracy or terrain-qualification claim. Report: `district_unit_witness_20261111/out/REPORT.json`.

The first full suite completed 290 tests with zero skips but failed the controller/child-start fixture under the added two-CPU outer Job Object. That wrapper allows six processes, while the fixture creates a nested controller, worker and child through Windows venv launchers. Repeating the unchanged suite under the already-approved four-CPU envelope, with eight process slots, passed all 290 tests with zero skips. The result is consistent with the outer process cap causing the first failure; the original failure remains retained and no assertion was weakened. Reports: `district_contract_tests_20261111/out/REPORT.json` and `district_contract_tests_r2_20261111/out/REPORT.json`.

## New Caledonia result and qualification caveats

The official 284,500,348-byte archive is retained with SHA-256 `568fb0deca43f18e6a78fac500484cb9faafa63812478cc298a57c3fc725f642`. Every verified HTTPS range has an exact Content-Range and stable ETag; the complete ZIP passed all member CRC checks. No publisher digest was available. The first 8 MiB range exceeded its 30-second request limit; measured throughput justified 4 MiB ranges, which completed in 1208.69 owned seconds. Both attempts and all payloads are retained.

The archive contains the original geodatabase and 1,074 ASCII tiles. The geodatabase supplies EPSG:3163, RGNC91-93 / Lambert New Caledonia, and 10 m Int16 elevations. Its native per-dataset null mask is explicit. The first reader refused to proceed when the installed driver did not materialize the requested numeric NoData value. A discriminating local probe confirmed that the mask was present instead. Reader r2 reuses the extracted files after byte-hash comparison with the ZIP members, explicitly applies that native mask to a bounded native crop, and averages to the unchanged 25 m target frame. The native crop, mask, exact member hashes, source CRS and source transform are preserved. No projection was guessed for the unreferenced ASCII alternative and no height correction was applied.

Grande Terre now retains **3,528,557 / 4,326,400 cells**, heights 0-1497.28 m, in its approved 52 km context. Grid SHA-256: `e2756ff040b8e7162c15cef5b88fb1cbccaf58d7111a06144107bf7873b2daa3`. This adds one raw medium-T example. Its provider is the Government of New Caledonia, and its actual source class is a photogrammetric topographic DTM, not the roster's unverified lidar expectation. Ten-metre posting does not itself establish ten-metre effective terrain detail. Whole-metre height quantization, vegetation errors, vertical datum, shoreline and eligible-area masks remain open.

**Licence records disagree.** The current official catalogue labels Licence Ouverte v2.0, and the separately linked newer readme says open licence. The readme inside the downloaded archive instead says CC BY-NC-SA 4.0 and refers to the bundled 2017 conditions. Both records are retained. Resolve the applicable terms before qualification or downstream redistribution; do not silently replace the archive's notice with the catalogue label. This does not change the author's stated personal, non-commercial use.

## Coverage at this checkpoint

The fresh snapshot `district_snapshot_r5_20261111/out/SNAPSHOT.json` selects **171 approved new rows** with some numeric data, seven more than the previous 164. Including A1, there is numeric material in **22 of 23 banks**. The independent verifier reopened all **172 selected records**, including the separate, non-distinct Uruguay expansion, and passed their hashes, spacing and cell counts. Coverage fractions and every still-missing row are in the accompanying `STATUS.md`. No new source is qualified or admitted.

| Changed bank | Previous raw count | Current raw count |
|---|---:|---:|
| A2 lowland plains | 7 | 8 |
| A4 wet coastal plains | 9 | 10 |
| Huge temperate islands | 7 | 10 |
| Large tropical islands | 0 | 1 |
| Medium tropical islands | 5 | 6 |

Huge-T remains **0/9 approved rows**: all six Indonesian windows and all three Madagascar windows are missing. Large-T has only Haiti; the Indonesian, Philippine and other missing windows remain open. Medium-T remains below seven even at the raw-count level, with Melville, Groote Eylandt, Viti Levu and Jamaica missing. England's mandatory named-example gap is now filled at the raw-data level; Madagascar remains missing. Existing tiny/partial fragments and geographic-variety gaps elsewhere are not waived.

A1 is unchanged: eight confirmed masks, 6,920.196875 km2, a 853.803125 km2 shortfall against 7,774 km2 before selection losses, and 92.72 percent from USGS. The new England distribution route and Grande Terre source do not reduce this A1 concentration. No composition, fitting, stereo production, new mask admission or calibrated DSM weighting was run.

## Consolidated questions for the next continuation

1. Can the first registered DEMNAS batch be downloaded through the author's account and made available locally? Start with the `papua_mamberamo_hills` entry in the prepared plan, after checking file sizes. This is the practical next route to the still-empty huge-T bank. The author already registered; account creation and the Haiti footprint do not need reconfirmation.
2. Should the next qualification review use the three remaining layouts for the A1 expansion and the most consequential source-quality gaps, or should the all-bank review allowance be enlarged? The updated conservative upper bound is 114 layouts: 21 bank screening contacts, 91 paired-source confirm plates within banks, and two for the A1 expansion. With three remaining, the full upper bound would need 111 additional layouts, taking the cumulative ceiling from 101 to 212. This is a proposal only; reject inadequate fragments before scheduling plates. A first review confined to the current three remains the recommended immediate scope.

Other blockers are recorded rather than presented as settled choices: LiPAD remains pending; Haiti's licence and assumed datum need clarification; New Caledonia's licence notices need reconciliation; Madagascar lacks a verified fine surface at the approved footprints. Preparing a licensed real SPOT-5 pair and a measured pilot proposal remains a possible next task, but installation approval does not authorize production stereo. Existing calibrated-confidence approval stands; implementation and calibration evidence are still outstanding.

All raw data, failed attempts and original arrays are preserved locally. Reusable producers, plans, receipts and reviewable reports are the publication set; national data archives, raw web bundles and the personal request letter are excluded from Git publication.

## Resource close

**11 November - alternate-source collection checkpoint.** 171 approved new rows now retain numeric windows or fragments across 21 new banks, plus the eight confirmed A1 sources: material in 22/23 banks. Huge-T has 0, large-T has 1, medium-T has 6; these are raw counts, not qualified banks. No new source is admitted. A1 remains 6,920.196875 km2, short by 853.803125 km2, with USGS at 92.72 percent. All collection jobs are closed; 1277.86 owned seconds remain. Attempts 7/14; layouts 98/101, three remain. Independent saved-grid verification: 172 passed. Full local suite: 290 tests, zero skips. Source evidence, limitations, registered DEMNAS download plan and continuation questions: ChatGPT/world_model/DISTRICT_ALTERNATIVE_SOURCES_2026-11-11.md. Haiti and calibrated DSM confidence approvals remain effective; calibration, qualification and confirm plates remain required. No composition, fitting, other footprint moves or stereo production is released.

Wall-clock spent: 2031.87 seconds from first acquisition owner start to this checkpoint.
Compute and disk consumed: 2065.793701 owned seconds; 1,291,637,635 newly retained bytes including this checkpoint.
Files added: 691 path-deduplicated payload files, individually inventoried; file count is audit information only.
Product value: seven additional approved source windows, including Haiti, Grande Terre and England, toward varied district generators; no terrain admitted.
