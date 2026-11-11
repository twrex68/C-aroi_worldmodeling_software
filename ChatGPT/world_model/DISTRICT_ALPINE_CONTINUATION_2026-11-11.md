# DEMNAS recovery and alpine source continuation, 11 November 2026

Author: "continue" after the district gap follow-up checkpoint. Continue acquisition and searches within the approved 23 banks and existing source footprints. No composition, fitting, new admission or confirm plate is implied.

## Preflight

The authoritative close has 884.26 owned seconds and 1,378,223,054 output bytes remaining; 568 owners are closed. Free disk is 540,739,268,608 bytes. This round reserves at most 650 owned seconds and 300,000,000 new payload bytes, including verification, below the standing allowance. Jobs are sequential at one CPU and 2 GiB, with the existing 64 GiB free-disk floor. Required tests retain their already proven four-CPU/eight-process envelope. Three layouts remain; none is planned. The expected author-controlled DEMNAS output folder is absent at this check; no completion, failure, execution cost or downloaded byte total is inferred.

REUSE CHECK: examined the catalogue batch, raw-GIS importer v10, COG reader r8, Spain WCS reader, native witness checks, snapshot r6 and final readback r4. Reuse the catalogue batch and owner unchanged. Adapt only service configuration where possible; any necessary WCS change must preserve the existing bounded download, metadata, physical-unit and readback checks. The prior WCS witness and Tahiti read demonstrate the owner and durable importer; provider-specific metadata is checked before numeric scaling. No duplicate production pipeline is introduced.

First target: official Tirol elevation service for the already approved Otztal, Zillertal and Kitzbuhel alpine frames. Official discovery: https://www.data.gv.at/datasets/0454f5f3-1d8c-464e-847d-541901eb021a and the Land Tirol linked service https://gis.tirol.gv.at/arcgis/services/Service_Public/terrain/MapServer/WCSServer. The catalogue advertises airborne-laser-derived DGM. Coverage, actual source spacing, datum, units, acquisition epoch and licence must be checked separately. A catalogue is not a retained sample.

## Live status

Metadata check prepared. Source evidence, failures and actual resource usage will be reconciled before stopping.

Author correction: "unbsure, computer crashed, it was putting outputs here C:\Users\Zakalwe\Documents\ArcGIS\Projects\MyProject1\MyProject1.gdb". Post-crash checks found ArcGIS running again and both project runtimes import successfully when the solver base executable is accessible outside the sandbox. The initial sandbox solver check reported access denied, not a missing Clarabel installation.

The geodatabase has 96 files and 495,383,589 bytes at inspection, including zero-byte locks. ArcPy lists one raster, DEMNAS_Output_clip, and Papua_DEMNAS_12 with the exact 12 registered grid names. GDAL independently opens the raster as Float32, EPSG:4326, 13,356 by 10,023 cells, approximately 0.27 arcsecond posting. Its native null value is 3.3999999521443642e38, not zero. The first 64-square diagnostic has 4,096 valid heights from 277.772 to 451.512. Full target coverage is not yet verified.

Revised reuse check: district_nc_samples_20261111_r2.py already solves FileGDB masks, preserved native crops and average reprojection. Its next version will accept this approved source as configuration and retain the same mask-first method. The native crop may contain up to 75 million cells (under 300 MB Float32, plus mask); output remains the approved 2,600-square, 25 m context. The 2 GiB memory ceiling and 300 MB new project payload reservation remain. Conservatively reconcile the approximately 495 MB external geodatabase separately against the standing 1.378 GB remaining allowance; its pre-existing fraction and author-run execution time are unknown. No author-set limit changes. Native crop retention protects the relevant source even if the user's geodatabase later changes.

The Tirol capability and REST metadata requests both timed out, with no numeric data acquired. Original failure receipts are retained. No unchanged request retry is planned.

## Verified recovery

The approved Mamberamo frame now retains 4,532,117 of 6,760,000 cells at actual 25 m, 67.043 percent of the requested 65 km square. Numeric coverage is 2,832.573125 km2, not admitted area. Heights range from 17.451 to 858.566. Saved grid SHA-256: `016f7d4c0b5001a8fc3135f2fa18d0ce063d16fb2367399c156cef621d4139e3`.

The local native crop preserves 61,355,405 cells, including 41,093,671 valid cells and the original null mask, at the observed geographic spacing. Its SHA-256 is `3fdea2f2e673309ad302df6824ae1ce7f38de96462883ed4e85a9af6ad11965c`. All non-lock geodatabase files were hashed before and after extraction and were unchanged. The user's geodatabase was read only. Embedded geoprocessing history and account credentials were not read or published. The preserved crop and output occupy approximately 155 MB, below the 300 MB reservation; peak job memory was 1,190,014,976 bytes.

ArcPy independently matched all valid elevations and null masks in five 64-square native windows, including corners and centre. It also read every selected tile footprint. Eight tiles have data: seven have full numeric coverage and `DEMNAS_3313-12_v1.0` has 101 null cells among 11,108,889 sampled cells. Four northern tile footprints have zero valid cells:

- `DEMNAS_3213-61_v1.0`
- `DEMNAS_3213-62_v1.0`
- `DEMNAS_3313-41_v1.0`
- `DEMNAS_3313-42_v1.0`

These four cover latitude -2.50 to -2.25 and longitude 137.50 to 138.50. No inference is made that the crash caused the gaps or that a repeated download will fill them. Original tile availability and downloader messages remain to be checked. The recovery reader's `complete_request_set` means its one local input was read completely; it does not certify the original 12 downloads. Both target coverage and this distinction are explicit here and in the independent witness.

BIG's [official product description](https://www.big.go.id/en/content/product/demnas) describes a mixed IFSAR, TerraSAR-X and ALOS PALSAR product supplemented with stereo points. Its [public ImageServer metadata](https://geoservices.big.go.id/raster/rest/services/DEMNAS/DEM_Indonesia/ImageServer?f=pjson), observed through the web tool, states metre heights and EGM2008. This supports the product-level height interpretation, not an independently tested vertical datum or bare-earth claim. The separate local metadata-retention attempt failed before transfer with Windows quota error 1816; its failure receipt is preserved. No false successful HTTP receipt is claimed, and no unchanged retry followed.

## Current coverage and next questions

There are now 173 approved new rows with some numeric windows or fragments, plus the eight accepted A1 sources: some raw material in all 23 approved banks. The fresh snapshot and independent verifier pass all 174 selected records, including the non-distinct Uruguay expansion. Huge-T is 1, large-T is 1 and medium-T is 6. These three banks remain short of seven even before source qualification. Partial fragments elsewhere, Madagascar's mandatory named-example gap and geographic variety are not waived. A1 remains 6,920.196875 km2 and 853.803125 km2 short, with 92.72 percent USGS concentration. No new source is admitted.

The author's earlier request to stop with consolidated questions now has raw material in every approved bank, but not complete 7-15 qualified-example banks. Questions for continuation:

1. Does ArcGIS History report failures for the four empty northern tiles, or were their original downloads themselves empty? Inspect only messages, without sharing the token. This decides whether the next step is a four-tile recovery or a provider-coverage diagnosis. The exact selection SQL is retained as `evidence/LP_R04_20261025/district_gap_followup_20261111/demnas_missing_4.sql`; retain the original raster and use a distinct output for any recovery.
2. Should the next qualification review use the three remaining layouts for the A1 expansion and the most consequential source-quality gaps, or should the all-bank review allowance be enlarged? The updated conservative bound is 116 layouts: 22 bank screening contacts, 92 paired-source plates within banks, and two for the A1 expansion. With three remaining, the full bound would need 113 additional layouts, raising the cumulative ceiling from 101 to 214. Reject inadequate fragments first. The recommended immediate scope remains the existing three layouts. This is a review-allocation question, not a request to reconfirm approved rosters or the DSM calibration decision.

LiPAD access, missing tropical examples, source reuse terms, vegetation calibration and individual qualification remain recorded work, not inferred approvals. No composition, fitting, footprint move, new plate or stereo production ran. All failed requests and native evidence remain preserved; large data and the author's geodatabase stay out of Git.

Validation: 290 local tests passed with zero skips. The independent saved-grid verifier passed 174 records, and the separate ArcPy witness passed exact value/mask comparison. No production kernel changed. The close accounts new project files separately from the conservative 495,383,589-byte first inventory of the external geodatabase; the latter includes an unknown pre-existing fraction. Author-controlled download execution time remains unmeasured. The close generator's first guard rejected an ordering-dependent text replacement before creating the close script or touching aggregate state; its corrected generator and generated script passed syntax inspection.

## Resource close

**11 November - DEMNAS recovery checkpoint.** 173 approved new rows now retain numeric windows or fragments across 22 new banks, plus the eight confirmed A1 sources: material in 23/23 banks. Huge-T has 1, large-T has 1, medium-T has 6; these are raw counts, not qualified banks. No new source is admitted. A1 remains 6,920.196875 km2, short by 853.803125 km2, with USGS at 92.72 percent. All Codex-owned jobs are closed; recovered DEMNAS storage is conservatively charged, while author-run execution time remains unknown; 776.94 owned seconds remain. Attempts 7/14; layouts 98/101, three remain. Independent saved-grid verification: 174 passed. Full local suite: 290 tests, zero skips. Source evidence, limitations, registered DEMNAS download plan and continuation questions: ChatGPT/world_model/DISTRICT_ALPINE_CONTINUATION_2026-11-11.md. Haiti and calibrated DSM confidence approvals remain effective; calibration, qualification and confirm plates remain required. No composition, fitting, other footprint moves or stereo production is released.

Wall-clock spent: 527.03 seconds from first acquisition owner start to this checkpoint.
Compute and disk consumed: 107.322779 owned seconds; 654,132,298 newly inventoried bytes including the conservative external geodatabase charge and this checkpoint.
Files added: 152 path-deduplicated payload files, individually inventoried; file count is audit information only.
Product value: recovered partial Mamberamo data, independently verified empty tiles and raw material in all approved banks, toward varied district generators; no terrain admitted.
