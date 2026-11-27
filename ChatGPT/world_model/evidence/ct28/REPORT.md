# Seven 50 m coastal strips returned to production

Seven strips now meet all four registered D-113 ranges and add **381.0998 km²** of accepted D-115 coastal plain, with **152,460 dry terrain elevations** and **847 fixed marine elevations**. The original geographic seeds and native land, water and protected-terrain footprints remain exact. All 4,200 perimeter values match the original seaward grades. Every stored receiver strictly descends, and an independent steepest-descent trace from every dry sample reaches the marine water surface at exactly 0 m. [Independent results for all seven](check_r2/out/READY.json)

The original strips exceeded the 2.366 m ceiling for 1 km relief. The correction keeps heights through the highest fixed perimeter sample and reduces height differences above that value by six percent. It preserves the height ordering and the existing low-ground channel network. Maximum lowering was 0.171 m. The measured corrected 1 km relief ranges from 2.243 to 2.296 m. The four registered ranges and measurement procedure are unchanged. Before these builds, the same adjustment passed both a real 121 × 121 comparison and a 121 × 181 withheld site. The previously accepted short comparison remains outside this release. [Two-size checks](probe_r1/out/PROBE.json) · [Coastal height correction](../../lp_coast_relief.py)

| Block | Corrected strips | 1 km relief |
|---|---:|---:|
| 38/76 | 1 | 2.243 m |
| 39/76 | 2 | 2.257 and 2.273 m |
| 44/57 | 1 | 2.273 m |
| 54/43 | 1 | 2.251 m |
| 65/37 | 1 | 2.278 m |
| 75/29 | 1 | 2.296 m |

The second build removes dependence on earlier diagnostic rasters when restoring a completed journal. Each corrected terrain payload is byte-identical across both builds. A fresh process recovered all seven from their corrected journals with access to the old diagnostic terrain disabled. The D-117 release carries the paired land and marine GeoTIFF bands, resumable height and receiver payloads and its geographic index. Each published GeoTIFF was reopened on the production volume and compared with its retained payload. [F-store receipt](export_r1/out/PUBLISHED.json) · [Verified restart manifests](build_r2/out/BUILD.json)

Together with co28, all **221** inventoried east-facing coastal plain strips in **35 blocks** pass. Their combined dry area is **11,977.4895 km²** with **4,791,600 distinct dry elevations**. This subtotal counts the co28 roster exactly once and excludes the earlier adjoining fh27 panels. [Original placement census](../co28/plan_r1/out/TILES.json)
