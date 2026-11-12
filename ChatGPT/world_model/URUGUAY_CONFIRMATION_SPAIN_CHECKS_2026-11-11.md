# Uruguay confirmation and Spanish source checks

The author replied **"go ahead and proceed"** to the immediately preceding request, **"Please confirm both plates or specify changes"**. This confirms the exact two final Uruguay plates and their 334.600000 km2 addition, and continues bounded checks of the approved Spanish sources. It does not increase the resource allowance. Starting resources: 625.80 owned seconds, 323,159,006 output bytes, zero layouts (109/109), attempts 7/14.

The confirmed source bank now contains **7,254.796875 km2**, leaving **519.203125 km2** against the 7,774 km2 unit under single use, before selection losses. There are still eight distinct examples. The 50 m global land target and later selective refinement remain unchanged.

## Exact confirmation and custody

The [approval receipt](evidence/LP_R04_20261025/uruguay_confirmation_20261111/out/APPROVAL.json) binds the author's reply to these exact retained artifacts:

- Context plate: `uruguay_final_plates_r2_20261111/out/confirm_uruguay_context.png`, SHA-256 `edd0a7bfaf9b7f4082e1d6b8ea58493f24630446c78a8aec6b1b1b3c84be2e3e`.
- Detail plate: `uruguay_final_plates_20261111/out/confirm_uruguay_details.png`, SHA-256 `4cedf6ef9d69542223d411d5cbafbc015b211e8944f1d44239da9bfd34f42d5a`.
- Addition mask: `uruguay_final_mask_r2_20261111/out/proposal_masks.npz`, key `proposed_addition`, SHA-256 `b0deae0d5c11520b5e86ec4fc8224dd40df34dd68090d80bf4bb677e7004e7ba`.
- Original eight masks remain bound by the 10 November approval, SHA-256 `c31d135a057271598697c08d8856634f5cb3ecec27667425ff6f8a79cd1fa96d`.

Paths above are under `evidence/LP_R04_20261025/`. The addition has 535,360 cells at 25 m, is an exact subset of the reviewed candidate and has no overlap with the preserved anchor. The original eight masks and the Uruguay addition use separate registered grid frames. The new receipt composes their provenance and areas, without combining arrays by index or rewriting the original masks. The pinned production manifest is historical and is not silently rebound. Deliberate production binding remains a later gate.

The [prior qualification record](URUGUAY_FINAL_QUALIFICATION_2026-11-11.md) remains unchanged as the pre-confirmation evidence. Its pending language is superseded by this approval, not erased. Its screening limitations, 666 components, 28.755625 km2 in components smaller than 1 km2, no-copy requirements and further selection losses still apply. No source height changed.

| Source | Admitted km2 |
|---|---:|
| nebraska_loess | 1,486.683125 |
| kansas_west | 1,704.961875 |
| georgia_plain | 1,240.646875 |
| iowa_till | 1,983.905000 |
| nz_southland_downs | 180.000000 |
| uruguay_lomadas | 478.600000 |
| campina_cordoba | 144.000000 |
| campina_guadalete | 36.000000 |
| **Total** | **7,254.796875** |

| Provider | Admitted km2 | Share |
|---|---:|---:|
| USGS 3DEP | 6,416.196875 | 88.44075% |
| Environment Southland / LINZ lineage | 180.000000 | 2.48112% |
| Uruguay IDE national MDT | 478.600000 | 6.59701% |
| Spain IGN/CNIG | 180.000000 | 2.48112% |

USGS still supplies four of five large grids. The Uruguay addition improves area and provider balance, not geographic example count. Africa remains an explicit A1 gap. Material in 23/23 district banks does not establish qualified completion of those banks or their individual 7-15-example requirements.

## Spanish registration, lineage and capacity

Reuse: the prior Spanish viability probe, retained 31 October raw archives, registered accepted masks, official metadata links and existing bounded HTTPS/owned-process helpers. No new provider, moved centre, software installation, comparison rendering or terrain operation was used.

Both WCS2 MDT25 requests now use corners aligned to the advertised pixel centres, correcting the earlier 12.5 m phase. The returned grids have 25 m spacing, EPSG:25830, zero phase residual and AREA registration. Small MDT05 witnesses are aligned independently to their own advertised origin. These are returned service grids, not proof of bit-exact native source files.

| Comparison | Cordoba | Guadalete |
|---|---:|---:|
| MDT25 minus averaged MDT05, compared cells | 5,929 | 5,929 |
| Median difference, m | 0.2400 | 0.0400 |
| 95th-percentile absolute difference, m | 1.8400 | 1.2000 |
| New MDT05 minus registered retained delivery, compared cells | 153,664 | 153,664 |
| Median difference, m | 0.00029 | 0.00000 |
| 95th-percentile absolute difference, m | 0.75960 | 0.68210 |

These are cross-product consistency checks, not independent ground-truth accuracy measurements. The second comparison evaluates the old delivery bilinearly on the new grid; adjacent original members may supply repeated witnesses. All 64 raw archive members per source were hash-verified. Old float32 deliveries remain intact. The new WCS TIFF responses are int16, so sub-metre stored values are not retained by this delivery. The service's radiance-unit label (`W.m-2.Sr-1`) is inconsistent with its elevation product and remains explicitly recorded.

The official [PNOA product listing](https://pnoa.ign.es/web/portal/pnoa-lidar/productos-a-descarga) distinguishes MDT05 and both MDT25 coverages, describes orthometric heights and ETRS89/UTM for the peninsula. The [IGN service listing](https://www.ign.es/web/es/ign/portal/ide-area-nodo-ide-ign) identifies the WCS and the coverage API. The saved WCS capabilities state airborne PNOA-LiDAR lineage and CC BY 4.0 scne.es. The [coverage API catalogue](https://api-coverages.idee.es/collections?f=json) describes its peninsula 5/25 m products as derived from first-coverage LiDAR. Its linked MDT05 ISO record explicitly identifies first-coverage ground-class LiDAR, lists the same WCS and records attribution `MDT05-cob1 2008-2015 CC-BY 4.0 scne.es`. It also warns that interpolated/edited water surfaces are less reliable. These establish product/service lineage; exact local acquisition dates and a file-level vertical-datum binding remain unresolved. The earlier EGM2008-REDNAP specification-based interpretation is retained, not promoted to a new local accuracy certificate.

The first API selector omitted the advertised `_PB` suffix and selected no metadata records. A successor reused the saved catalogue and selected both exact identifiers. Two linked CNIG product-page transfers failed with curl error 56; their failures are retained. The official ISO MDT05 record and WCS-specific metadata link succeeded. The WCS-specific record contains no useful release or vertical-lineage statement. No identical failed request was repeated.

The two existing 18 km source windows each hold 324 km2. After their 144/36 km2 accepted anchors, their combined maximum additional raw support is 468 km2. Even accepting every remaining cell would leave 51.203125 km2 short, before exclusions. This measured gap justified bounded 30 km acquisition around the same approved centres, following the roster's provider-cooperation retries.

| Retained wider grid | Raw numeric km2 | Rasterized accepted overlap km2 | Maximum additional raw km2 |
|---|---:|---:|---:|
| campina_cordoba, 37.55 N, 4.85 W | 900.000000 | 143.977500 | 756.022500 |
| campina_guadalete, 36.80 N, 6.00 W | 900.000000 | 36.032500 | 863.967500 |
| **Total** | **1,800.000000** | **180.010000** | **1,619.990000** |

These are capacity ceilings, not admitted or selected areas. The small overlap differences arise from nearest-cell rasterization between the original local projection and UTM; the exact accepted masks are preserved. Both 1,200 by 1,200 raw grids read back fully. Independently computed nested windows match all 65,536 saved MDT25 probe cells exactly for each source. The saved raw raster hashes and request bounds are in the capacity receipt.

Cordoba has no zero or negative cells. Guadalete has 558 zeros (0.348750 km2) and 48 negative cells (0.030000 km2), within coastal/floodplain context that has not been classified by imagery or water mapping in this round. Zero-cell centre bounds are longitude -6.172817 to -6.100669, latitude 36.859550 to 36.930676. Neither numeric validity nor plausible coastal position establishes eligibility. All Spanish expansion remains held for registered imagery, water/vegetation/works exclusions, local product qualification, district morphology/no-copy checks and author confirmation.

## Verification and next bounded step

Independent receipts verify the new Uruguay approval, original-mask custody, integer-cell area arithmetic, both plate hashes, all 2,880,000 wider Spanish cells, zero counts, native phase and exact nested values. These checks do not replace scientific source qualification.

The first full local test run stopped with Windows access violation `3221225477` after 20.201 seconds, coincident with the timed faulthandler dump in `ntpath.realpath`. It had no completed suite report. Memory peaked below 300 MB, well below the 4 GiB cap. The cause remains unproven; the failure and trace are retained. A changed diagnostic run uses the standard v5 entry directly, without the timed stack-dump/Tee wrapper. Its final result is recorded in the close below.

The next concrete request is **three review layouts**: one registered two-source screening contact, then one exclusion confirmation layout for each source, using the retained 30 km windows. Existing CPU/time/output limits remain; no increase is requested here. Obtain bounded imagery/features and resolve local lineage as far as available before drawing proposals. Unresolved water, vegetation, works, missing imagery or ambiguous source support stays excluded/held. Report actual qualifying additions, components and provider totals before source admission. If these areas still leave a measured area/variety shortfall, report it before another provider round.

The zero-layout limit in AGENTS.md and the active resource ledger requires author allowance before these new layouts. Current approval covers only the two already presented Uruguay plates. No composition, fitting, numerical DSM weights, other footprint moves or stereo production is released. The shortest path to the 50 m Lishan/Palantine plate remains sufficient qualified and confirmed source support, deliberate production binding and bounded real-unit execution with author review.

Evidence directories under `evidence/LP_R04_20261025/`: `uruguay_confirmation_20261111`, `spain_registration_20261111`, `spain_retained_witness_20261111`, `spain_metadata_capacity_20261111`, `spain_metadata_reconcile_20261111`, `spain_confirmation_verify_20261111`, and both `uruguay_confirm_tests*` runs. Their owners, partial failures and reports are retained and charged at close.

Operational lesson: check advertised identifiers before filtering catalogue records; empty metadata selection must remain visible. Treat a service response's pixel phase, value precision, metadata lineage and absolute accuracy as separate checks. Preserve a native test-process crash rather than claiming a passing suite from partial output. Finish the complete record before its retention inventory is frozen.

Final local result: standard v5 completed all 309 tests with zero skips in 53.327 seconds; Clarabel imported and user-site disabled. All eight owners are closed. No new layouts or terrain attempts.

Wall-clock spent: 555.98 seconds from first owner to scientific close; later Git/CI excluded.
Compute and disk consumed: 119.695505 owned seconds; 12,478,811 retained bytes. Remaining: 506.10 seconds and 310,680,195 bytes.
Files added/accounted: 98 paths or versions; zero layouts added, zero remain. File counts are audit information.
Product value: confirmed Uruguay support, a 519.203125 km2 measured deficit, registered Spanish capacity and a bounded review request toward the 50 m Lishan/Palantine plate.
