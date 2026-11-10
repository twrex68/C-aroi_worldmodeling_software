# LP-E024 France and England source round, 10 November 2026

This serves the foreign-reference acquisition step for LP unit 1. France remains an unresolved service-access gap. England now has a verified native sample and seven retained delivery tiles, but 25 tiles are missing. Neither area is qualified, and neither produced 25 m bank grids. The approved centres, authored geography, terrain attempts and comparison-layout counts are unchanged. LP-E024 exclusion masks remain HELD on "Not yet".

## IGN France: access diagnosis stopped

The approved Caux/Picardy centre remains 49.7 N, 0.8 E. [IGN's RGE ALTI product record](https://cartes.gouv.fr/aide/fr/partenaires/ign/observations-regulieres-territoire/relief/rge-alti/) describes a DTM at 1 m and 5 m, made from heterogeneous LiDAR and photogrammetric sources. The [official catalogue](https://www.data.gouv.fr/datasets/rge-alti-r) identifies Open Licence Etalab 2.0. Product maintenance ended in 2024 pending the newer LiDAR HD products. Restricted-area NoData and local source lineage still require footprint-specific qualification; no coverage claim is made here.

The landing and metadata requests succeeded. The department D076 resource request failed with the exact message `HTTP Error 403: Forbidden`. A bounded protocol diagnostic then used the documented `Accept: application/json` header on the resource URL and the public capabilities URL. Both returned HTTP 403 with the complete body:

```json
{
  "message":"Forbidden"
}
```

The [published download-service documentation](https://cartes.gouv.fr/aide/fr/guides-utilisateur/utiliser-les-services-de-la-geoplateforme/telechargement/) describes public resource/capabilities endpoints, with Atom by default and JSON content negotiation. The responses do not establish whether this is an endpoint, service or access-policy problem. No authentication bypass was attempted. The diagnostic owner's `WORKER_EXITED` means the error was captured, not that elevation was acquired. No third protocol variation was attempted.

Smallest next discriminating test: obtain a current official resource link from the provider's catalogue UI or updated documentation, compare it with the recorded endpoint, and make one bounded request with status, headers and body retained. Pass requires a valid public catalogue response containing usable payload identities for the fixed footprint. Another 403 remains an access gap; do not cycle through guessed hosts or authentication variants.

## England EA: source identity and geometry

The approved Devon centre remains 50.8 N, 3.8 W. The [EA 2022 composite DTM metadata](https://www.data.gov.uk/dataset/01b3ee39-da3f-47b6-83da-dc98e73a461f/lidar-composite-dtm-2022-1m) identifies 1 m bare-earth elevation in metres relative to Ordnance Datum Newlyn, British National Grid, and Open Government Licence reuse. It describes surveys from June 2000 through April 2022 and provider use of OSTN15/OSGM15. Its source-accuracy claims are metadata, not independently verified local accuracy. Credit Environment Agency under the retained licence record.

WCS DescribeCoverage identifies a float elevation ImagePyramid in EPSG:27700, E/N axes, native 1 m offsets and coverage ID `13787b9a-26a4-4775-8523-806d13af58fc__Lidar_Composite_Elevation_DTM_1m`. Its range unit label is `W.m-2.Sr-1`, conflicting with the dataset's metre units. The discrepancy is retained as a qualification blocker; it was not silently rewritten.

The existing 404-point boundary method transforms the fixed 54 km AEQD support and rounds its envelope outward to 8 m: `[245600, 73944, 300896, 129248]` in EPSG:27700. The envelope measures 55.296 by 55.304 km. The survey-index WFS returns all 189 matched features without pagination truncation, with 0.5 m and 1 m source-resolution labels and survey years 2012 and 2016 through 2022. This establishes available survey metadata, not gap-free raster coverage or the union of usable terrain.

The actual local transformation selected by pyproj is `Inverse of OSGB36 to WGS 84 (6) + British National Grid (with axis order normalized for visualization)`, with declared accuracy 2.0 m. It is not the provider's OSTN15 grid transformation. No grid package was installed. The earlier geometry record's unknown accuracy is supplemented by the actual-operation readback, not overwritten.

## Acquisition and saved-output verification

The existing raw-GIS downloader `c1_etopo_windows_v6.py --raw-gis-catalog` was reused with HTTPS, its 30 s request timeout and bounded campaigns. This is its raw-GIS mode, not an ETOPO acquisition. Native and delivered sample requests cover the same 512 m square, `[272992, 101336, 273504, 101848]`. The native sample is 512 by 512 at 1 m; the delivered sample is 64 by 64 at 8 m. Both are one-band float32, EPSG:27700, Area registration, with no invalid cells in the inspected sample.

An independent 8 by 8 block average of the native sample agrees with the 8 m delivery to RMS 0.0000068543 m and maximum absolute difference 0.0000305176 m over 4,096 cells. This checks the small sample only. It does not establish the server pyramid's filtering or terrain fidelity throughout Devon.

| Attempt | Observed outcome |
|---|---|
| Four large strips at 8 m | First request: `TimeoutError: The read operation timed out`. No elevation payload retained. |
| One retry, same footprint split into 32 rectangles | Seven tiles completed; eighth request: `HTTP Error 429: Too Many Requests`. Download stopped with 25 missing members. |
| Offline partial readback | Archive and every member hash verified; seven tiles have expected bounds, shape, 8 m spacing, EPSG:27700, float32 values and no invalid cells. |

No further acquisition request was made after the retry failed. The seven retained tiles are the first seven western columns of the southern row, each 864 by 1,728 cells. Their padded TIFF sizes are 8,389,091 bytes each; the archive is 58,724,345 bytes. Tile `dtm_0_5` includes values down to -44.149 m. They are recorded, not classified as valid morphology or removed without imagery and source review.

Partial archive SHA-256: `2e3bc8ee84bd327dcbfa785c8377cbd29a1f03a3fa6bb59af5084cb6465b49c9`.
Native/delivery sample archive SHA-256: `2eb175e4c585ba511cd35a929ba39ae7f565188647f33c0e82300eb9dbd80e57`.

The downloader records HTTP error type and message but not response headers, so no `Retry-After` value was preserved. A request-rate limit is a hypothesis consistent with HTTP 429; its exact policy is unknown. Smallest next discriminating test: establish the service's documented retry policy, or capture headers on one bounded request for a missing tile after a justified cooldown. A valid expected TIFF permits a paced resume; another 429 requires stopping with its response evidence. Do not invent an exact safe request rate. Reuse the existing downloader's `--recover-raw-archive` and `--recover-sha256` facility for the seven verified members, with a fresh campaign and the same catalogue, rather than downloading them again.

## Evidence and admission conditions

All paths below are relative to `ChatGPT/world_model/evidence/LP_R04_20261025/`:

- `ign_metadata_20261110`, `ign_catalogue_20261110`, `ign_protocol_20261110`: metadata, failure and exact protocol responses.
- `ea_metadata_20261110`, `ea_services_20261110`, `ea_catalogue_20261110`: official metadata, service descriptions, full footprint index and fixed geometry.
- `ea_probe_20261110`, `ea_acquisition_20261110`, `ea_acquisition_20261110_r2`: native sample, failed first attempt and partial retry, with their original archives retained locally.
- `ea_partial_readback_20261110/out/READBACK.json`: member identity, raster checks, native comparison, actual coordinate operation and missing members.
- `provider_metadata_public_20261110/INDEX.json`: byte-identical text metadata copies for review and local test-report identity. Copied response bodies are intentionally identical; original bodies remain untouched.
- `provider_session_close_20261110/RETENTION.json`: scoped payload accounting and before-close snapshots. Owner receipts are one level above the cycle directory.

Ten owned attempts, including three failed workers, are charged at close. All children exited. No source sampler, production kernel, frozen manifest identity or accepted array was modified. Scratch recipes preserve the executed requests; they are dated acquisition evidence, not new production stages. Full-bank completion still requires all fixed-footprint data, datum/unit resolution, 25 m saved-grid readback, scientific imagery and variety checks, and the held exclusion review. The code suite cannot admit a reference bank or authorize terrain production.
