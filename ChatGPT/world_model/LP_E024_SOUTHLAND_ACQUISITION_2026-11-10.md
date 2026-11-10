# LP-E024 Southland acquisition and readback, 10 November 2026

The approved `nz_southland_downs` centre, 46.1 S 168.6 E, now has a retained 50 x 50 km elevation view at 25 m and a separate 53 x 53 km support grid containing its 1.5 km collar. Both saved float32 arrays reload exactly. This is acquisition and numerical evidence only. Source eligibility, scientific imagery, geological and morphological qualification, variety/no-copy checks and author confirmation remain pending. The exclusion-mask round remains HELD on "Not yet". No terrain attempt or comparison layout was used.

## Source and delivery

- Provider: [Environment Southland LiDAR ImageServer](https://maps.es.govt.nz/image/rest/services/LiDAR/Southland_2021_2023_NZVD2016_DEM/ImageServer). The retained service and item metadata describe bare-earth LiDAR, NZTM2000, NZVD2016 and CC BY 4.0. Attribute Environment Southland and Aerial Surveys Ltd, with LINZ distribution.
- Lineage reference: [LINZ Southland LiDAR 1 m DEM](https://data.linz.govt.nz/layer/113172-southland-lidar-1m-dem-2020-2024/). The current LINZ catalogue covers 2020-2024; the council service identifies 2020-2023 and its own update date. Their exact versions are not asserted identical. The council's fresh metadata and raster IDs identify this acquisition.
- Catalogue query: a geometry envelope without `objectIds`, returning 9,520 primary tiles, twenty intersecting 3 m overview rasters and coarser alternatives. Exports lock only those twenty 3 m IDs. No 27 m or coarser overview is selected.
- Sampling chain: native 1 m LiDAR DEM tiles, provider-generated 3 m overviews, bilinear delivery at 8 m, then the existing GDAL average sampler at 25 m. Provider overview filtering and full-footprint accuracy remain unqualified. The separate 480 x 720 m centre tile is a 1 m export locked to primary raster 14019, `DEM_CF11_2020_1000_2417`, captured 19 March 2022.
- Fixed support: 404 boundary points from the 54 km local AEQD square were transformed to NZTM and rounded outward to an 8 m grid. Bounds: `[1231440, 4856928, 1288408, 4913904]` m. Projection convergence makes this native-axis envelope larger than 54 km; the approved centre and qualification view did not move.
- Two single-band float32 TIFF strips, each 7,121 x 3,561 cells, plus the native sample total 202,576,889 downloaded elevation bytes. Original archives remain local with SHA-256 receipts. Every delivered cell is finite.

## Readback evidence

The unchanged `c1_dem_anchors_v9.source_grid` sampler was used. Its per-member limit is 20 million cells, so the two strips were split locally into four integer row windows without resampling. Each new TIFF was decoded and compared exactly with its original source window. The four pieces were mosaicked before averaging, preserving sampling support across their internal edges. The sampler's existing memory, source-size and support guards remain intact.

The provider WKT is not accepted by strict EPSG lookup or CRS equality. Explicit checks verify the NZTM projection parameters, NZGD2000 datum, metre units and Easting/Northing axes. Its inverse flattening differs from the EPSG definition by 3.979e-12. Twenty-five transform checkpoints per raster produce exactly the same coordinates as canonical EPSG:2193 with `always_xy=True`. The original WKT and raster bytes are retained and used for sampling; they were not relabelled to satisfy the check.

| Measurement | Result |
|---|---:|
| Retained view | 2,000 x 2,000 cells at 25 m |
| Retained view plus collar | 2,120 x 2,120 cells at 25 m |
| Actual cardinal spacing | 24.999928 to 25.000000 m |
| View elevation range | 2.318 to 747.390 m NZVD2016 |
| View p5 / median / p95 | 27.809 / 110.709 / 421.813 m |
| RMS first-difference slope | 0.176987 |
| Native-tile comparison | 4,648 common 8 m cells |
| Delivery minus native-average RMS / p95 absolute / maximum absolute | 0.050712 / 0.097811 / 0.488595 m |

The native-tile comparison uses different filters and one small location. It does not establish whole-footprint accuracy or morphological fidelity. The broad relief and steep terrain within this footprint require the pending district and imagery review; finite coverage does not qualify the entire square as rolling plains.

## Receipts and retained failures

Evidence lives under `ChatGPT/world_model/evidence/LP_R04_20261025/`:

- `linz_metadata_20261110_r2/` and `linz_catalogue_20261110/`: fresh provider metadata, footprint, queries and hash-verified archives.
- `linz_acquisition_20261110/out/`: locked source selection, export metadata, original elevation archive and `READBACK.json`.
- `linz_grid_readback_20261110_r4/out/`: `RASTER_CHECKS.json`, `REPACK.json`, lossless delivery tiles, both saved grids and final `READBACK.json`.
- The earlier metadata attempt failed because the direct downloader's output parent did not exist. The owner validates paths but does not create the worker's output directory. The corrected direct destination succeeded.
- Readback r1 failed strict EPSG lookup; r2's proposed axis-order explanation was insufficient and failed strict CRS equality; r3 passed explicit semantic and numerical CRS checks, then stopped at the sampler's 20-million-cell member guard. All failures and their code versions are retained and charged. R4 completed with the unchanged sampler.

Eight owner receipts total 101.342245 seconds, with no live children after closure. Peak recorded job memory was 1,199,570,944 bytes. Resource closure, test results and the next provider are recorded in the current handoff. Original payloads, the derived lossless repack and both 25 m grids are retained locally; Git carries the source recipes, metadata and receipts.

Next provider: the approved NSW rolling-slopes candidate through ELVIS, with coverage checked before any footprint-specific acquisition. The Southland source remains in the qualification queue.

**10 November review follow-up:** a fit check against the qualified A1 references found only 13 of 100 five-kilometre blocks in this view inside the A1 envelope (73 rougher); evidence and options, including re-centring on the Southland Plains, are in `LP_E024_SOUTHLAND_FIT_CHECK_2026-11-10.md`.
