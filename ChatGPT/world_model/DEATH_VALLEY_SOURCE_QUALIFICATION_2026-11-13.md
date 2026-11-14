# Death Valley: retained 30 m terrain and qualification limits

The author approved **400 additional processing seconds and one review layout** for the frozen [620-second plan](evidence/dv13/NEXT_ROUND_PLAN.json). The [approval receipt](evidence/dq13/APPROVAL.json) credits this once. The round starts with 641.57 owned seconds and 3,610,235,380 output bytes, reserving 500 MB from existing storage and 300 seconds for the complete local test suite. Four CPUs, 4 GiB workers and the 64 GiB free-disk floor remain. No terrain attempt or footprint expansion is authorized.

## Result and value for Lishan/Palantine

**The approved Death Valley window now has verified native elevation and source-quality screening, but is not a qualified D11 reference.** Four retained USGS one-arc-second tiles total 212,693,983 bytes. The 50 km study contains 1,000,000 numeric 50 m cells; its 65 km context contains 1,690,000. The native geographic pixels remain retained, and the comparison grid records area averaging from approximately 30 m source spacing. Negative land elevations are valid Death Valley heights, not a water or missing-data mask.

The independently checked 30 m sidecars assign all study-cell centres to project `CA_FEMAR9Southeast_D24`. All 40 source features, 110,008 vertices and 13 full source-group masks verify. The work-unit index has 10,281 polygons and covers all study centres with WU 301013, whose project record describes 2024 collection and a QL1, bare-earth lidar original. This establishes a ground-model lineage, not a local absolute error bound. The wider project's 2024–2025 date range and older tile XML dates remain distinct. See the [provenance verification](evidence/dq13/provenance_verify_r1/out/VERIFY.json) and the retained [NOAA lineage record](https://www.fisheries.noaa.gov/inport/item/79867/full-list).

## Roles, partial exclusions and uncertainty

The retained [USGS SIM3013 archive](https://pubs.usgs.gov/sim/3013/) contains the complete 3,443-polygon Quaternary geology population. Blank units, playa/saline deposits, eolian sand, colluvium, marl and beach deposits remain separate from the mapped alluvial candidates. Its actual polygon coverage is 1,395.6675 projected km² of this study; this differs from the previous bounding-map rectangle intersection and does not expand the study.

| Screening measure | Projected km² | Standing |
|---|---:|---|
| Numeric study | 2,500.0000 | Elevation support, not admitted landscape |
| Mapped alluvial candidate units | 479.9925 | Candidate deposits, not delineated fan cores |
| Low-confidence footprint plus one-cell screen | 2.5600 | Partial source-quality hold |
| Snow footprint plus one-cell screen | 8.9975 | Partial source-quality hold |
| Temporal-change footprint plus one-cell screen | 8.5025 | Partial source-quality hold |
| Union of source-quality holds | 11.4425 | Overlaps counted once |
| Alluvial interior after mapped-contact and known quality holds | 133.3750 | Unqualified candidate support |
| Retained imagery-metadata footprint | 2,061.9625 | Metadata coverage only; no imagery pixels verified |

All 58 low-confidence, nine snow and ten temporal polygons were read and checked. The mapped-contact screen is a three-cell dilation beyond the detected boundary pixels, rather than a measured 150 m position error. It is provisional and does not turn the regional 1:100,000 map into a 50 m boundary survey. No minimum fan-core area is invented, and limited interior support does not reject every fan sector. Local apex/toe, feeder relationships, active versus relict sectors, works and vegetation still require imagery and explicit interpretation. Unknown local absolute height, seam and morphology uncertainty remain unknown; no weights or erosion calibration are assigned.

## Diagnosed processing failures

The first derived grid averaged degree tiles separately. Its clipped overlap footprints produced discrepancies up to 38.35 m. A native-mosaic check then exposed an installed Rasterio merge edge case: supplying integer `-999999` as float32 output nodata failed its safe-cast check and left zeros in the destination. Both failed/superseded results remain retained. The corrected worker uses explicit NaN nodata and snaps the mosaic to the registered native lattice before averaging once. All original overlapping pixels agree exactly; the final context differs from the superseded derived grid by at most 39.63 m. These are processing corrections, not alterations to native terrain.

An initial verifier used the reversed first tile's slightly different floating affine. The successor checks that affine against the registered lattice, then uses the exact registered transform. Reversing the native source order reproduces the complete mosaic hash and all 1,690,000 output heights exactly. The complete vector check covers 720,063 vertices and five independent scanline centre masks. All-touched quality masks are also recomputed, with their centre support checked independently. The warp implementation remains GDAL in both runs; no independent interpolation implementation is claimed. [Verification](evidence/dq13/verify_r2/out/VERIFY.json).

## Imagery and the unspent layout

The USGS service returned 80 catalogue IDs. Sixty complete retained records identify 25–26 June 2022, 0.6 m NAIP imagery. The remaining metadata batch returned HTTP 502; two smaller diagnostic batches timed out. The USDA endpoint failed TLS, and both the study export and a native-projection overview/detail diagnostic timed out. All responses, partial bodies and failures remain retained. Missing acquisitions are **not occlusion or scientific exclusions**.

No actual image pixels passed validation, so works screening and a meaningful source review are incomplete. **The one approved review layout remains unclaimed.** There is no substitute render or additional layout request. No example, bank, terrain attempt, mask admission or production gate is promoted. Manifest v6 and the full 50 m Lishan/Palantine hold remain unchanged; shared Great Basin geography and USGS concentration remain bank-level considerations.

The next useful step is bounded recovery of dated imagery, followed by local fan-sector/works screening and uncertainty binding inside this same window. Existing elevation is sufficient for that step; another elevation acquisition or roster decision is not indicated.

## Retention checkpoint

This round crosses the 50 GB prospective retention-audit cadence. The [completed audit](evidence/dq13/retention_r2/out/AUDIT.json) refreshes scoped inventory sizes and checks bounded duplicate opportunities. It retains active dependencies and useful failure evidence. The first audit worker exceeded its 12 MB output reservation while writing a complete 17.9 MB inventory; its successor validates and reuses that inventory. Both are charged. No file was deleted or moved. Historical creation accounting and its existing ASP caveat are preserved; the closing transaction establishes the next audit baseline without granting resources.

## Closed local validation and resources

All 19 owners are closed, including three retained failures. Nine provider-request failures remain recorded. The fresh complete local run passes **395 tests, zero skips**. The [attestation](attestations/20261113_dq13_local.json) binds all 10,934 pre/post source-scope identities. No hosted CI is used. **353.93 owned seconds and 3,247,332,257 output bytes remain.** The approved layout is unused; no further allowance is requested. The completed retention audit examined 51,175 inventoried paths, measuring 35,125,928,797 currently retained bytes in that scope and identifying 31,387,657 bytes of verified duplicate opportunities. These remain retained until reference-preserving consolidation is prepared. No files were deleted or moved. The historical prospective creation total through this close is 50,056,846,867 bytes; it is preserved in the audit baseline before the next interval starts.

Wall-clock since reservation: 1087.036 seconds through this checkpoint.
Compute and disk consumed: 287.636474800 owned seconds; 362,903,123 conservatively inventoried bytes; no pre-owner charge.
Files added: 298 retained round files plus work record and attestation; shared metadata edits are inventoried.
Product value: native terrain and source-quality masks are verified; missing imagery remains a qualification gate.
