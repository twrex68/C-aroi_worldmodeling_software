# LP-E024 Poland completed delivery and zero-value check, 10 November 2026

After PR #15 surfaced two interrupted full acquisitions, the author said "proceed". This continuation first completed the independent Japan protocol round, then ran the previously specified smallest Polish diagnostic: the exact remaining northeast rectangle, with unchanged source parameters and 30 s request timeout. The existing raw-GIS v8 recovered 35 verified members locally and made **one network request**. It succeeded. No prior request was repeated, no automatic retry ran, and no footprint or byte guard changed.

The resulting 36-member archive SHA-256 is `e4ff8cf56dc51dc198091ec0b871ae014fd3d543f17935544d1bc1525c59b69b`. All raster/member identities, 8 m spacing, EPSG:2180, declared Area registration, shapes, bounds and finite values passed saved-output readback. The unchanged `c1_dem_anchors_v9.py` sampler then built the fixed 53 km support and its centred 50 km view at actual 25 m spacing. Both saved float32 arrays reopened exactly. These are source-reference grids, not generated Cëaroi terrain or source admission.

| Saved grid | Shape | SHA-256 |
|---|---|---|
| 50 km view | 2,000 x 2,000 | `e70c2d7655eb68d2f08d6685b0021f0f08cc1fa2eef8163e3038200b46bfa801` |
| 53 km support | 2,120 x 2,120 | `f1b799b4aa8855c8b053585a3855a713c2b739820e140ecebcb4b882495e95c4` |

## A finite-value pass is not source-quality acceptance

The resulting view has a fifth percentile of zero. A separate diagnostic confirmed exact zeros in the original delivered TIFFs, whose NoData metadata is absent. It also counted the saved grids:

| Grid | Exact-zero cells | Fraction | Largest connected zero region |
|---|---:|---:|---:|
| View | 401,113 / 4,000,000 | 10.027825% | 32.23625 km2 |
| Support | 525,659 / 4,494,400 | 11.695866% | 42.703125 km2 |

The counts are descriptive. They do not establish whether these cells represent water, genuine zero height, absent source coverage or a service encoding artifact. No zero-value exclusion rule, fill or datum correction was adopted. The original readback remains preserved as evidence of delivered finite values and saved-grid integrity; it does **not** qualify these heights as terrain. The zero-region diagnostic is a further source-quality blocker.

The smallest next test is an original native GUGiK file covering a zero region and adjoining nonzero cells, checked against its source-index footprint, land/water semantics and vertical datum. Compare the native values with the delivered WCS values before deciding whether the defect is in coverage, service encoding or source interpretation. This is more informative than another full download. The earlier centre-sample filtering discrepancy (0.0669454 m RMS, 0.854248 m maximum), selected WCS lineage and conflicting range-unit metadata also remain unresolved. If exclusions are needed, they belong to the author-held mask review.

## Evidence and limits

All campaign paths are under `ChatGPT/world_model/evidence/LP_R04_20261025/`: `pl_single_missing_20261110` holds the recovery and one-request receipt; `pl_grid_readback_20261110` holds the 36-raster readback and exact saved grids; `pl_zero_diagnostic_20261110` holds the source and grid zero counts. Large original archives and arrays stay local. The prior failures and 35-tile partial archive remain unchanged. Parent evidence: `LP_E024_EA_PL_CONTINUATION_2026-11-10.md`.

No scientific source admission, exclusion masks, terrain attempts or comparison layouts were produced. Authored geography, accepted arrays, producer pins and the production hold remain unchanged.
