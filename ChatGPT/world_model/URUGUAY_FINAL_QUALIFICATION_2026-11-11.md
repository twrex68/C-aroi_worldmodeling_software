# Uruguay exclusion qualification and remaining A1 support

The author approved the immediately preceding request: another 1,200 owned execution seconds, 500,000,000 output bytes and two review layouts, to finish Uruguay's exclusion masks and confirmation plates and then check approved source options for the remaining A1 deficit. Verbatim reply: "Request approved procees". This is resource and qualification authority, not source admission, a new footprint or a terrain fit.

Starting allowance after the increment: 1,203.06 owned seconds, 568,240,020 output bytes, three layouts (106 used, ceiling 109), terrain attempts 7/14. Record all owners and failures. Use bounded sequential source jobs, at most four CPUs/4 GiB, the standing 64 GiB free-disk floor, and retained restart inputs. No new software installation. Keep at least one layout for the concrete confirmation proposal; do not spend plates on repeated evidence already retained.

Reuse the existing 25 m source, native lineage/seam receipts, exact 578.805625 km2 candidate and 144 km2 accepted anchor. Preserve their hashes and all eight accepted A1 masks. Reuse the existing registered-image and exclusion-mask adapters and house renderer. The 50 m global target does not enlarge the accepted masks, relax eligibility, or turn overview imagery into local proof.

The existing paired aerial plate shows planted tree blocks inside parts of the candidate. Check comprehensive candidate imagery and available official feature mapping before defining vegetation, works, water and registration exclusions. A colour threshold or WorldCover class alone is a screening flag, not qualification. Keep uncertain support excluded or explicitly held. Independently verify saved mask registration, exact subset/anchor custody, reason-wise area and all displayed plate hashes. Describe scientific limitations separately from array verification.

Current admission remains 6,920.196875 km2, with an 853.803125 km2 shortfall against 7,774 km2 before selection losses; USGS supplies 92.72 percent. Even the entire held Uruguay candidate would leave 274.997500 km2 short. After its exclusions, quantify the actual remaining deficit and investigate only existing approved source/footprint options. Poland, Japan, NSW, IGN France and England remain out. Do not promote the separate 771.286250 km2 capacity diagnostic into the candidate.

Work order: register approval; inventory candidate components and retained imagery; obtain bounded missing screening evidence; cut and independently verify the proposal; prepare only the needed R117 confirmation plates; then report source/provider area and the next measured support gap. No whole-unit composition/fitting or numerical DSM confidence weights.

## Confirmation proposal

The exact original 578.805625 km2 candidate is reduced to **334.600000 km2** of proposed additional support. This remains the same Uruguay example. It is not a ninth distinct source and is not admitted before the author confirms the two final plates. Its 666 connected components include 51 of at least 1 km2; the largest is 34.051250 km2. Smaller fragments account for 28.755625 km2. All figures are gross mask area before further patch-selection losses. No height was filtered, filled or replaced.

The final mask is `evidence/LP_R04_20261025/uruguay_final_mask_r2_20261111/out/proposal_masks.npz`, SHA-256 `b0deae0d5c11520b5e86ec4fc8224dd40df34dd68090d80bf4bb677e7004e7ba`. The proposed addition has zero overlap with the separately preserved 144 km2 accepted anchor. The original candidate and all eight accepted masks remain hash-exact. The separate 771.286250 km2 capacity diagnostic is not used.

Final review layouts:

- [Full context and exclusions](evidence/LP_R04_20261025/uruguay_final_plates_r2_20261111/out/confirm_uruguay_context.png), SHA-256 `edd0a7bfaf9b7f4082e1d6b8ea58493f24630446c78a8aec6b1b1b3c84be2e3e`.
- [Paired terrain and aerial details](evidence/LP_R04_20261025/uruguay_final_plates_20261111/out/confirm_uruguay_details.png), SHA-256 `4cedf6ef9d69542223d411d5cbafbc015b211e8944f1d44239da9bfd34f42d5a`.

Both use north-up registered context, coordinates, physical scale, fixed 315/45 illumination and x2 terrain exaggeration. Gray is missing data in the extension raster, not zero elevation; the prior anchor remains separately preserved. Every proposed source cell contributes to its overview display bin. Tiny neighboring fragments may share a bin, so area and component counts come from the saved mask, not image pixels. The two 3 km details are located on the overview. Aerial sampling was requested at about 5 m, which is not a claim about native photography resolution. Keep the final `ATTRIBUTION.md` with the images.

## Source qualification and exclusions

The retained national photogrammetric DTM has native 2.5 m lineage and EGM2008 height lineage; the working source remains at 25 m. Prior checks found no overviews in all 60 contributors and a 220-cell native overlap witness with 0.026721 m p95 difference. That witness checks one overlap only. It is not a local absolute-height accuracy certificate. The author-approved 50 m global target does not change these sources or their confidence.

This round retained 25 registered 8 km aerial tiles from the official 2017-2018 mosaic, covering the mapped-cut candidate. All 25 were visually inspected. They show rolling pasture/cropland with dendritic drainage, planted stands and shelterbelts, farm works, roads, ponds and some pale scars. One imagery transfer timed out at 20 seconds. Its failure is preserved; a single changed retry with a 30-second limit succeeded. Existing successful tiles were reused.

Official mapped features add 1,061 reconciled LCCS 2015 land-cover polygons, 4,399 hydrography/civil-work features, 288 rural-road features, 2,295 IDE road features and eight urban polygons. The land-cover service initially omitted one polygon despite reporting 1,061 IDs. Object 51854 was retrieved separately, completing the unique-ID set. Vector services and dated imagery are screening evidence, not guarantees of current completeness. The [official IDE Uruguay listing](https://www.gub.uy/infraestructura-datos-espaciales/geoservicios-ide-uruguay) describes its geoservices as open data. LCCS 2015 is an interpreted land-cover map, not pixel-scale certification; see the [official product description](https://www.gub.uy/ministerio-vivienda-ordenamiento-territorial/comunicacion/publicaciones/nuestro-territorio-edicion-no5/nuestro-territorio-edicion-no5/disponible).

| Sequential exclusion from original candidate | Removed km2 |
|---|---:|
| Non-grass/crop or unmapped 2015 cover, with 150 m other-cover buffer | 52.870000 |
| Ponds, canals and mapped civil works, 100 m | 23.010000 |
| Mapped roads, 100 m | 22.478750 |
| Urban areas, 250 m | 0.531250 |
| Coherent dark-image concerns, 75 m | 135.769375 |
| Bright-image concerns, 75 m | 1.705000 |
| Explicit visual concern boxes, 100 m | 7.654375 |
| Unobserved imagery boundary, 100 m | 0.186875 |
| **Total excluded** | **244.205625** |
| **Proposed addition remaining** | **334.600000** |

Dark-image concerns require max(R,G,B) below 55 in a connected group of at least 40 requested image pixels, nominally 1,000 m2 at 5 m sampling. Bright concerns use max(R,G,B) at least 200. Flags are calculated before reduction to the 25 m grid, using maximum coverage rather than averaging away small concerns. These are conservative ambiguity exclusions, not a calibrated vegetation classifier, canopy height estimate or DSM weight. They can remove natural dark/bright ground. No claim is made that every remaining tree or minor work is absent.

The first unfiltered dark-pixel method was rejected: it left only 132.465 km2 in 1,934 components because isolated shadows and dark texture expanded into large cuts. Its script, masks and result are retained. The coherent-patch successor is explicitly a different screening method. No area-driven threshold sweep was performed.

Explicit visual boxes cover pale scars in r320_c1280 and r640_c1280, plantation/clearance context in r960_c1600 and r1280_c2240, the works complex in r1280_c1280, two pale obscuration concerns in r1280_c1600, and airport/broad river-floor context in r1600_c1280. Exact normalized image boxes are recorded in the producer and mask receipt. A pale scar is not asserted to be a quarry. Bounds deliberately include uncertainty and surrounding context.

Cultivation and minor works remain, as with the existing accepted bank. Later generation must extract natural organization, avoid recognizable copying, preserve the district's drainage/relief structure and pass before/after Earth comparisons. This round does not claim that a valid source mask proves successful terrain composition or adaptation. It does not supply calibrated numerical confidence weights.

## Area, provider concentration and variety

| Source | Currently admitted km2 | Proposed additional km2 |
|---|---:|---:|
| nebraska_loess | 1,486.683125 | 0 |
| kansas_west | 1,704.961875 | 0 |
| georgia_plain | 1,240.646875 | 0 |
| iowa_till | 1,983.905000 | 0 |
| nz_southland_downs | 180.000000 | 0 |
| uruguay_lomadas | 144.000000 | 334.600000 |
| campina_cordoba | 144.000000 | 0 |
| campina_guadalete | 36.000000 | 0 |
| **Total** | **6,920.196875** | **334.600000** |

| Provider | Currently admitted km2 | If Uruguay confirmed, km2 |
|---|---:|---:|
| USGS 3DEP | 6,416.196875 | 6,416.196875 |
| Environment Southland / LINZ lineage | 180.000000 | 180.000000 |
| Uruguay IDE national MDT | 144.000000 | 478.600000 |
| Spain IGN/CNIG | 180.000000 | 180.000000 |

Against the 7,774 km2 unit under single use, the current shortfall is **853.803125 km2**. Confirmation would bring the total to **7,254.796875 km2**, leaving **519.203125 km2** before further selection losses. USGS contributes **92.71697 percent now**, or **88.44075 percent if confirmed**; four of five large grids are USGS. The bank remains eight distinct geographic examples across the existing regions. Uruguay expansion improves area/provider balance, not independent example count or continental variety. Africa remains an explicit gap. No other bank or category is promoted by this record.

## Approved-source next step

The measured shortfall justifies checking the two existing Spanish centres. Both official MDT25 probes succeeded: each retained a 256 by 256 grid at 25 m in EPSG:25830, with 65,536 finite numeric cells (40.96 km2 per probe). These overlap existing source neighborhoods and must not be counted as 81.92 km2 of additional admitted area. Córdoba spans 137 to 287 m; Guadalete spans 25 to 375 m in these delivered windows. This demonstrates service access and numeric readback only.

The [official PNOA catalogue](https://pnoa.ign.es/web/portal/pnoa-lidar/productos-a-descarga) lists MDT25 products with 25 m spacing, peninsula ETRS89/UTM coordinates and orthometric heights. The [IGN service directory](https://www.ign.es/web/es/ign/portal/ide-area-nodo-ide-ign) lists the WCS. The saved live capability explicitly advertises `Elevacion25830_25`. Its range-unit metadata incorrectly says radiance (`W.m-2.Sr-1`), and the probe contains integer-valued heights. Product-specific release/datum/accuracy and the WCS/native-grid registration still need verification before qualification. The delivered pixel centres are 12.5 m off the advertised native-grid origin phase because of the requested bounds; do not label these probes native-cell-exact.

Next use the approved fixed centres, native-aligned bounded requests and overlap witnesses against retained MDT05/MDT25 data, then imagery and exclusion review. Preserve the existing Spanish anchor masks. Broader coverage and qualified added area are not demonstrated here. Southland's excluded folded/scarped hills and broad alluvial context cannot be promoted from coverage alone. Poland, Japan, NSW, IGN France and England remain out. No new provider round or footprint move occurred.

## Verification, failures and decision gate

Separate verification used integer disk dilation instead of the producer's Euclidean-distance buffer calculation, rebuilt every sequential exclusion and area, and projected **6,359,854 flagged raw-image pixel centres** with direct pyproj arithmetic rather than the producer's raster warp. Every flagged centre maps into the saved exclusion support; every proposed cell has retained source and image coverage. The final addition is an exact subset of the original candidate and does not overlap the accepted anchor. All eight accepted masks and source-area sums remain unchanged. This verifies implementation and custody, not the scientific accuracy of the thresholds or absolute DTM heights.

The full required local suite completed in one bounded run: **309 tests, zero skips**, with an actual Clarabel import and user-site disabled. No numerical terrain kernel, pinned production chain, source mask approval or calibration weight changed in this round.

Preserved failures include the initial 25 MB land-cover response limit, public WFS aliases returning capability XML, the all-district road request's 403, the retired urban-layer name, the reconciled missing land-cover feature, one aerial timeout, and the rejected unfiltered brightness screen. The first plate owner saved both PNGs but failed when an exclusive-create JSON helper tried to rewrite its manifest. Both layouts were charged. A successor retained the existing detail PNG, repaired the manifest publication path and produced one replacement overview clarifying gray missing-data context. **Three layouts were charged in total; two final plates are presented.**

Author decision still required: confirm or revise the exact 334.600000 km2 addition and its exclusions in both final plates. The new allowance approved qualification work, not admission. No composition, sampling, fitting, applied confidence weights or stereo production follows from this record. The 50 m Lishan/Palantine terrain plate remains pending sufficient qualified support and the remaining production gates.


## Resource close

**11 November - Uruguay final exclusion proposal awaits confirmation.** The approved qualification round produced a 334.600000 km2 proposed addition, reduced from the exact 578.805625 km2 held candidate. All 25 aerial tiles were inspected; mapped features, conservative ambiguity cuts and independent mask/raw-image registration checks pass. All eight accepted masks and source heights are unchanged. A1 admission stays 6,920.196875 km2, deficit 853.803125 km2; if the two final plates are confirmed, total area becomes 7,254.796875 km2, deficit 519.203125 km2, USGS 88.44 percent (currently 92.72 percent). This adds no distinct example. Spanish MDT25 viability probes succeed at both approved centres; native-grid phase, range-unit metadata, datum/release and broader qualification remain open. All 15 owners are closed, including the first plate manifest failure; 625.80 owned seconds remain. Three layouts charged including one replacement: 109/109, zero remain; attempts 7/14. Full local suite: 309 tests, zero skips. Final plates, exclusions, remaining bytes and next steps: ChatGPT/world_model/URUGUAY_FINAL_QUALIFICATION_2026-11-11.md. No new admission, composition, fitting, footprint move, applied DSM weights or stereo production.

Wall-clock spent: 1801.66 seconds from the first owner to close; later Git/CI excluded.
Compute and retained output: 577.256472 owned seconds, 242,420,971 newly charged bytes. All 15 owners are closed; failures and the rejected screening method are charged.
Remaining: 625.80 owned seconds, 325,819,049 output bytes, zero review layouts (109/109), terrain attempts 7/14. No further review rendering is released by this close.
Retention since audit: 46,978,360,075.0 bytes, below the 50 GB checkpoint. 331 paths are inventoried; file count is audit information only.
The remaining time/storage can support bounded approved-source checks. Further source-confirmation layouts need author allowance. Canonical GitHub integration and exact-head CI follow this scientific close and do not admit terrain.


The closing documentation reconciliation preserves the prior scientific-close files and adds the source-screening lesson to the matching track plan. It uses no terrain execution or review layout. The following four lines are the final session record; exact supplementary byte accounting is retained in uruguay_final_documentation_close_20261111/RETENTION_R2.json.

Wall-clock spent: 2044.95 seconds through documentation close; final CI/merge wait excluded.
Compute and disk consumed: 577.256472 owned seconds; 245,081,014 retained bytes including documentation reconciliation; 625.80 seconds and 323,159,006 bytes remain.
Files added/accounted: 331 original inventory paths plus 11 supplementary paths/versions; three layouts charged, zero remain.
Product value: two exact Uruguay confirmation plates, a 334.600000 km2 proposed addition, the measured remaining A1 gap, and verified access to approved Spanish source options toward the 50 m Lishan/Palantine plate.
