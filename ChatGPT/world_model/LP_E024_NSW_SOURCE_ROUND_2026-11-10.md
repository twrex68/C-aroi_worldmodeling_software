# LP-E024 NSW source round, 10 November 2026

The fixed approved `nsw_rolling_slopes` centre (34.3 S, 148.3 E) remains a coverage gap. The acquired CSIRO Harden-Young 10 m DEM contains NoData inside the required 50 km view and its collar. The readback stopped correctly before creating any 25 m grids. No cells were filled, no footprint moved, and no eligibility or terrain approval is inferred. The exclusion-mask round remains HELD on "Not yet".

## Source and lineage

[CSIRO collection 62859](https://data.csiro.au/dap/ws/v2/collections/62859) is current version 2, data version 1, DOI [10.25919/1hfc-xq79](https://doi.org/10.25919/1hfc-xq79). Its file ID 58920741 identifies `HardenYoung_DEM_10m.tif`, 296,035,486 bytes. Attribute Gallant, John (2021), Harden-Young 10 m DEM, v2, CSIRO Data Collection, with NSW Spatial Services and Geoscience Australia source credits. The retained provider licence is CC BY 4.0.

The provider's technical document identifies GDA94 / MGA zone 55 (EPSG:28355), AHD elevations and source downloads through ELVIS in September 2018. Native 1 m LiDAR from Boorowa, Cootamundra, Yass and Young was averaged to 5 m, merged with a small Young 5 m photogrammetric area, then averaged to 10 m. Small differences at source joins were left unadjusted. Native source tiles were not acquired individually; scientific imagery, land cover and source-specific accuracy remain unqualified. Published native accuracy figures do not establish uniform accuracy for this merged 10 m product.

The technical DOCs from old collection 51983 and current collection 62859 are byte-identical, each 734,720 bytes. The original DEM has one float32 band, 10 m spacing and Area registration. Its raster rectangle covers the requested support, but the actual study-area mask does not.

Original local archive SHA-256: `a1c55c2842bf4059495b9bbbf5e21c56260a60aed0984f3c8f0fdf875d909d1c`.
Original DEM member SHA-256: `5b0c41f2ec64a6b7f6109a294f193907baaf01260728bafaebe216a9596c45d9`.

## Coverage evidence and failed attempts

The existing bounded raw-GIS downloader was reused. The lossless-subset recipe stopped at its finite-coverage assertion before the unchanged source sampler ran. The separate coverage diagnostic counts native 10 m cell centres inside each actual local AEQD square, rather than mistaking the transformed rectangular envelope for the view.

| View or support | Invalid native cell centres inside actual square |
|---|---:|
| 54 km acquisition support | 772,583 |
| 53 km view plus collar | 672,435 |
| 50 km view | 401,957 |

These are native cell counts, not counts in a final 25 m array. The gaps affect the southwest edge of the fixed view. Evidence: `evidence/LP_R04_20261025/elvis_coverage_20261110/out/COVERAGE.json`. The failed readback, empty repack archive and full original source are retained.

Other retained failures: the ELVIS JavaScript href returned landing HTML; the NSW SIX service failed verified TLS because of a self-signed certificate in the chain; the CSIRO landing page returned HTTP 403 after its metadata API succeeded; and one sandbox launch failed before the owner started. TLS verification was never disabled. Successful metadata members of a failed campaign were used only after checking their archive and member hashes, with the partial campaign kept visibly failed.

Eight source owners and one environment-install owner are accounted together in the session close; three owned attempts failed. The pre-owner failure adds 0.3067216 seconds. All owned children closed. No comparison layout or terrain attempt was spent.

Raw API records and redirects remain local, including time-limited public download queries. Git carries sanitized derivatives with original hash references, stable acquisition URLs, recipes and owner receipts. Qualification requires complete fine-resolution coverage of this same view from a suitable source, or a separately approved footprint change. The next standing provider round is IGN France; this NSW gap remains explicit.
