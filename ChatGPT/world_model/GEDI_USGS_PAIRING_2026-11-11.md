# GEDI and retained USGS terrain pairing, 11 November 2026

Author: "Continue work." and "Keep working towards the goal outlined in the readme." Continue the bounded calibration checks toward the actual 50 m Lishan/Palantine plate. Starting allowance: 54.48 owned seconds, 184,515,074 output bytes, zero layouts, attempts 7/14. Pending Spanish mask confirmations and the separate 240-second full-suite request remain distinct decisions.

REUSE CHECK: extend `gedi_residual_20261111.py` as r2, using the existing GEDI observation tables, accepted source masks, qualification registration metadata and the native WorldCover crop procedure from `gedi_pairing_crops_20261111_r2.py`. The original residual script hard-codes DEMNAS and a forest-only diagnostic; r2 accepts both configured USGS sources, reports broad and conservative tiers separately and refuses to label a cross-datum difference as calibrated error. No production producer, confidence weight or terrain is changed.

Reserve at most 30 seconds for pairing and bounded WorldCover context, then at most 12 seconds for independent readback. Each owner uses two CPUs, 2 GiB memory, at most 30 MB outputs and the existing 64 GiB free-disk floor. Preserve raw source arrays, native WorldCover crops and exact observation identity. HTTP reads use short timeouts and no retries. The two requested 0.2-degree boxes need approximately six million uint8 WorldCover cells each including collars, fitting the byte envelope. Native land-cover detail is ancillary qualification context, not an additional elevation-provider round.

The retained USGS 3DEP heights are NAVD88; GEDI lowest-mode heights minus the supplied geoid are EGM2008 tide-free. [USGS vertical-datum guidance](https://www.usgs.gov/faqs/what-projection-horizontal-datum-vertical-datum-and-resolution-a-usgs-digital-elevation-model) and [NGS GEOID18 technical details](https://geodesy.noaa.gov/GEOID/GEOID18/geoid18_tech_details.shtml) establish that GEOID18 needs the matching NAD83(2011) realization and epoch; simply subtracting it from WGS84 heights is invalid. Probe available local non-ballpark transformations without downloading or applying them. Source horizontal realization, epoch, tide convention and appropriate transformation support still require qualification.

Preserve the existing holdout rule and exclude unknown bias flags. Apply the accepted source mask and complete 3-by-3 source/land-cover support. Report WorldCover 2021 v200 class membership, mixed-class neighborhoods, validation orbits and shared 5 km spatial blocks. A broad quality screen is not the high-sensitivity forest screen. Raw NAVD88-minus-EGM2008 differences are diagnostic only. No offset is fitted or used.

Ancillary land cover: [ESA WorldCover data access](https://esa-worldcover.org/en/data-access), CC BY 4.0. Attribution: ESA WorldCover project 2021, containing modified Copernicus Sentinel data processed by the ESA WorldCover consortium. Product class labels are not independently verified local vegetation or scientific terrain classes.

Preflight addition within the same allowance: reserve up to eight seconds for the existing production-manifest audit with local-asset verification, saved as a separate owner. This is a static gate audit, not a replacement for the required full suite or a terrain launch. The combined launch caps are 50 seconds, below the starting 54.48-second allowance.

## Verified paired support

| Batch | Quality-screened input | Inside complete accepted source support | Land-screened pairs | Development shots/orbits | Holdout shots/orbits |
|---|---:|---:|---:|---:|---:|
| Georgia | 3,563 | 3,053 | 2,991 | 1,828 / 4 | 1,163 / 1 |
| Nebraska | 5,826 | 4,848 | 4,782 | 3,403 / 5 | 1,379 / 2 |

WorldCover labels among these pairs are Georgia: 2,399 tree cover, 412 grassland, 179 cropland and one bare/sparse observation; Nebraska: 500 tree cover, 1,049 grassland, 3,232 cropland and one bare/sparse observation. Requiring a uniform 3-by-3 land-cover neighborhood leaves 2,236/277/164 tree/grass/crop observations in Georgia and 322/826/3,002 in Nebraska. Nebraska retains five development and two holdout orbits in each of those three classes. Georgia retains only one holdout orbit in each class. The labels identify potential calibration strata, not exact vegetation density or verified terrain morphology.

The earlier conservative forest screen retains 321 Georgia pairs and only four Nebraska pairs, each split across one development and one holdout orbit. This is not sufficient forest-model calibration. Broad-screen Nebraska cropland/grassland is useful complementary evidence, with a separate screening policy still needed before physical calibration. Seven Georgia and four Nebraska 5 km blocks contain both development and holdout observations; the orbit split is therefore not a fully independent spatial-block test. The physical laser footprint and geolocation uncertainty are not modeled by 3-by-3 pixel exclusion alone.

The raw median difference, NAVD88 USGS minus EGM2008 GEDI-derived height, is +0.1550 m in Georgia and +0.4158 m in Nebraska. Raw p95 absolute differences are 1.5769 m and 1.4867 m. These are cross-datum diagnostics, not accuracy estimates, accepted offsets or correction values. Cell versus bilinear sampling differs by 0.6645 m and 0.8269 m at the 95th percentile. These support effects must remain visible.

Local PROJ found no available non-ballpark transformation for the candidate NAD83/NAVD88 to WGS84/EGM2008 operation in either area. The report lists missing grids across candidate operations, not a requirement to acquire every listed alternative. No grid was installed or conversion applied. Choose the source realization/epoch and tide conventions before obtaining a bounded applicable transformation; do not silently adopt a zero vertical shift or direct WGS84-to-GEOID18 subtraction.

The independent verifier rechecked source, mask, observation and land-cover hashes; all 47,955 observation positions; complete source/cover neighborhoods; quality exclusions; and fixed orbit roles. Direct bilinear arithmetic agrees with the producer to approximately 1.1e-12 m. Accepted source heights and masks are unchanged. Reports and native land-cover crops are retained under `evidence/LP_R04_20261025/gedi_usgs_pairing_20261111/out/`; independent evidence is under `gedi_usgs_verify_20261111/out/`.

## Shortest route to the README test plate

The existing production audit verifies all 108 file identities in the pinned v3 manifest. It reports the global 50 m goal and 50 m-or-finer representative-source rule correctly, while preserving the historical 25 m proof binding. Production is still explicitly unready and unauthorized. The full real-unit hydrology/climate/refinement cycle and scientific district evidence remain unverified; identity matches are not scientific acceptance. Audit evidence: `gedi_production_gate_audit_20261111/out/REPORT.json`.

The immediate source-bank gate is still the 7,774 km2 unit under single use. Current admitted support is 7,254.796875 km2, leaving 519.203125 km2 before selection losses. The already prepared Spanish plates propose 304.438125 km2; author confirmation would leave 214.765000 km2. The two exact masks and the separate 240-second test allowance were presented to the author during this continuation and remain pending. New comparison layouts are not required for those existing plates.

Once those decisions are resolved, complete the required local suite and publish the checked work, then close the measured usable-area gap with bounded source qualification and selection margin. The subsequent integration step is explicit v128/50 m whole-unit profile binding and course/receiving constraints, preserving the accepted controls. Full fitting requires its measured compute/storage plan; an individual whole-frame float32 layer is already 47,456,724 bytes. The global marine spacing and native-shore registration remain their separate gates.

GEDI calibration is useful evidence, but it does not add donor area, create a new distinct Earth example, or supersede already accepted bare-earth DTM support. Do not turn additional broad GEDI collection into a prerequisite for the first test plate. Keep the unresolved conversion and validation issues attached to future confidence weights while addressing the source-area and integration gates.

Wall-clock spent: 221.06 seconds from first owner to evidence close; preparation and later Git work excluded.
Compute and disk consumed: 15.508953 owned seconds; 7,305,995 new bytes. Remaining: 38.97 seconds and 177,209,079 output bytes.
Files added/accounted: 44 paths or versions; zero layouts, zero terrain attempts, no original GEDI or terrain copies.
Product value: independently verified crop/grass/forest calibration support and an explicit source-area/test/integration route to the 50 m test plate, without applying unqualified height corrections.
