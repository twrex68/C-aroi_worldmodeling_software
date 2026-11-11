# LP-E024 native-source comparison, 10 November 2026

This continues PR #16 on the author's "continue". It serves the approved foreign-source acquisition and qualification step for the retained 25 m LP chain. The fixed candidate footprints, source-admission gates and held exclusion review are unchanged.

## Poland: a sampled zero is a delivery artifact

The nearest horizontal zero/nonzero edge in the retained 8 m WCS deliveries lies 139.35 m from the approved centre. At EPSG:2180 easting 533532 m, northing 570764 m, the large delivery reports zero. The original LiDAR sheet reports **127.93 m** at that exact grid node. Its complete surrounding 8 m diagnostic window contains valid positive heights. The earlier small WCS request also reports positive terrain there.

| Same EPSG:2180 location (easting, northing) | Large WCS, 8 m | Small WCS, 8 m | Small WCS, 1 m | Original LiDAR node |
|---|---:|---:|---:|---:|
| 533532, 570764 | 0.00 m | 127.814682 m | 127.93 m | 127.93 m |
| 533540, 570764 | 128.089996 m | 128.019821 m | 128.16 m | 128.06 m |

The common 256 by 256 m portion of the two 8 m WCS requests is aligned to the same CRS, cell spacing and grid boundaries. It contains 1,024 cells: **1,009 are zero in the large request and none in the small request**. All 1,024 values differ; RMS difference is 125.490755 m. The smallest small-request value at a large-request zero is 123.775543 m.

This establishes acquisition-dependent WCS disagreement and disproves treating the sampled zero as actual zero-height terrain. It does not identify the server's internal cause or prove that every zero throughout the full footprint has the same origin. Request extent, source selection and acquisition time were not isolated in a controlled paired service experiment. More bulk transfer through this unqualified WCS path would not resolve its fidelity.

Keep the previously saved 25 m Polish view/support grids as failed qualification evidence. Do not use them as source terrain or silently mask/fill their zero regions. The next source route to investigate is direct native files, with a bounded format and cost proof before full-footprint acquisition.

## Original-file identity and sampling

The original sheet is `N-34-99-D-d-4-4`, GUGiK asset 306571, 2012 airborne laser scanning, nominal 1 m, PL-1992 horizontal coordinates (EPSG:2180), PL-KRON86-NH vertical datum. The source index lists 0.15 m mean height error and 0.50 m horizontal error; these are provider metadata, not newly measured accuracy. Official [NMT documentation](https://www.geoportal.gov.pl/pl/dane/numeryczny-model-terenu-nmt/) describes the terrain products and access routes.

The downloaded ASCII file has SHA-256 `39d170305b7bd2fe0eeb56f1006cb28c7e795998c91f6902ee40c4f0b37d9722`, 34,383,404 bytes, 2,111 columns and 2,331 rows. Its header declares `xllcenter 531434.00`, `yllcenter 570611.00`, `cellsize 1.00`, and `nodata_value -9999`. GDAL identifies Point registration. The file lacks an embedded CRS; the horizontal and vertical reference come from the official source index. Both sampled nodes and their surrounding diagnostic windows have full valid support in this western sheet.

The rectangular-support diagnostic treats each original node as representing its surrounding 1 m cell solely to compare area averaging. The resulting means are 127.925077975 m and 128.129296184 m. A separate scalar 9 by 9 weighted sum and GDAL's average resampling reproduce both within 1e-10 m. This validates the arithmetic; it does not adopt a production resampling interpretation for point samples. The earlier WCS filtering and lineage discrepancies remain open.

An adjacent eastern sheet, `N-34-100-C-c-3-3` (asset 306578), was requested but not retained. The bounded transfer stopped with **`TimeoutError: Cooperative response budget reached`**. The first sheet and failure archive remain intact. No retry was needed to establish the two-point result. The comparison report explicitly lists one original file, `native_download_complete: false`, and the missing eastern member; its general two-sheet limitation is not a claim that both files were compared.

The old full source-index result contains 644 LiDAR ASCII-grid entries at 1 m across 2011-2014. Multiplying them by this one file's measured size gives about 22.14 GB, before outputs or overlaps. This is a screening estimate, not a complete coverage plan or a verified download total. It exceeds the remaining output allowance. A next bounded test can compare the provider's compressed XYZ delivery for the same native sheet against the retained ASCII nodes, then cost a deduplicated coverage plan. No new resource limit or bulk acquisition is approved by this note.

## Japan: exact native check located; account access pending

All 31 cells missing from both retained GSI layers are recorded individually in `native_target_locations_20261110_r2/out/JAPAN_TARGET.json`, with original row/column indices and WGS84 centres. Their combined pixel-footprint bounding box is longitude **142.4937915802 to 142.5033187866 E**, latitude **43.2945434518 to 43.3011650006 N**. This is a query locator, not a changed source footprint or an exclusion mask.

The [official GSI download service](https://service.gsi.go.jp/kiban/) requires user registration/login for native DEM downloads. No account was created and no authenticated files were retrieved. The author was offered the choice of an existing signed-in session or leaving Japan pending; absent that access, retain the exact locator for a later native-file check. Missing-cell land/water meaning, release identity, datum and the 3.880618 m inter-layer RMS difference remain unresolved.

## Failures, evidence and boundaries

The first location diagnostic assumed that the source-index result used the bbox query's EPSG:4326. It stopped before publishing outputs because the actual GML declares EPSG:2180 with northing/easting axis order. The original failed script and owner receipt are preserved. Its stderr was not captured; a later check reproduces the failing assertion explicitly. The r2 patch changes only the metadata coordinate check and uses the saved EPSG:2180 coordinates, with ordinary stderr logging. No source arrays changed.

The first fresh metadata query tightly enclosed the two points. It correctly returned the western sheet and excluded the eastern sheet's actual polygon, despite both bounding envelopes containing the points. An ad hoc check asserting both URLs failed with `AssertionError`. The two-file transfer had already been launched from the retained full index before that assertion result was acted on. A widened metadata-only query subsequently confirmed both current identities before interpretation. This sequencing mistake is recorded, not presented as a successful pre-transfer two-file verification.

Evidence is under `ChatGPT/world_model/evidence/LP_R04_20261025/`: `native_target_locations_20261110` and `_r2`, `pl_native_index_20261110` and `_r2`, `pl_native_files_20261110`, `pl_native_comparison_20261110`, and `native_independent_check_20261110`. Public GML snapshots, hashes, recipes, configs and owner receipts are retained. The native ASCII payload stays local inside the verified failure archive. All owners, including both failed workers, are charged at session close.

No source admission, exclusion masks, comparison layouts or terrain attempts were produced. Authored geography and production producer pins remain unchanged. The source checks advance the bank by identifying an unusable delivery path and preserving an independently verified native alternative.
