# Canterbury core and works checks

The cf13 continuation narrows Canterbury's potential D11 fan and D02-front support using the existing 2,493.0225 km2 landscape. **It does not admit a new example or qualify a bank.** The full 50 m Lishan/Palantine plate remains held. The author said "Proceed"; the [control record](evidence/cf13/CONTROL.json) reserves 540 seconds and 150 MB from the existing 559.00 seconds and 3,866,479,596 bytes, including the unchanged 300-second test reservation. No new terrain attempt, review layout, study expansion or elevation acquisition is authorized or used.

## More specific source evidence

Complete frozen ID populations are checked against every returned feature: 1,371 geomorphological units, 2,916 geomorphological boundaries, 4,257 land-cover features and 868 road records. These are bounding-query populations, not counts of distinct Earth examples or features wholly within the study. Geometries and source identities are retained locally; compact reports and hashes accompany the code.

The [official ECan-hosted GNS geomorphology service](https://ecanmaps.ecan.govt.nz/server1/rest/services/SurfaceWater/Geomorphology/MapServer/layers) distinguishes fans, outwash, moraines, ice-modified bedrock and other landforms. Its CSIGG database supported the 2011 GNS Monograph 27 map at 1:100,000; the [GNS digital-package record](https://shop.gns.cri.nz/mon27a/) dates the digital release to 2013. This is more specific role evidence than the earlier regional geology. Both maps have GNS lineage, so their agreement is not independent provider confirmation. Boundary accuracy remains categorical: the query contains 2,853 "accurate" and 63 "approximate" records, without a local numerical error bound.

The [ECan LCDB v6 service](https://gis.ecan.govt.nz/arcgis/rest/services/Public/SOE_LCDB_2025_v6/MapServer/0) supplies nominal 2023/24 land cover, released in October 2025. LCDB is designed for mapping compatible with 1:50,000 topography. Explicit class codes distinguish built-up land, transport, mines, water, landslides and woody cover. It is not a complete inventory of small engineered works. The Ashburton District Council [public RAMM carriageway layer](https://services9.arcgis.com/NytpEGq96Tbi1rIl/arcgis/rest/services/RAMM_Carriageway_Public/FeatureServer/0) contributes named roads and recorded widths of 1-15 m. It does not establish coverage of private roads or other council jurisdictions.

These are attributed public evidence queries. Endpoint availability is not an inferred redistribution licence or scientific use approval. No purchased dataset, user credentials or new provider account was required.

## What the comparison establishes

The finer geomorphology map identifies 138.0550 km2 of fan-centre cells, 784.2900 km2 of general bedrock and 53.9975 km2 of explicitly ice-modified bedrock. The older fan interior and finer fan map agree on **74.2875 km2** after finer-map edge cells are removed. The symmetric difference between the older interior mask and finer fan-centre mask is 76.5500 km2; it combines differing map interpretations and discretization conventions, not a measured error rate.

Mapped works occupy 4.9150 km2. The road-centreline touched cells cover 47.9100 km2; their one-cell neighborhood guard covers 138.4900 km2. These are conservative raster holds, not actual paved-road areas or a measured positional-accuracy buffer. They include the recorded carriageway widths; unknown embankments, drainage engineering and local positional error remain open. Existing source and manual holds are preserved. Agricultural cover alone is not treated as proof of leveled ground.

The provisional comparison was superseded once explicit LCDB classes replaced name matching: mapped landslides, hardwoods and shrub cover must not evade screening because their labels omit "forest". Both comparison outputs remain retained. No production consumer uses either as qualified support.

Three initial land-cover pages exceeded their response caps and two long road requests returned HTTP 404. Smaller ID batches recovered the roads and most land cover. The last 57-feature page exceeded 10 MB; a provisional 5 m generalized response therefore held its entire footprint, 922.1925 km2. That was a temporary data-handling hold, not obscuration or damaged source terrain. A final bounded request recovered the **complete original 11,565,191-byte page**, removing the need for any generalized geometry in the final comparison. All six failed responses and both provisional comparisons remain retained. No repeated identical request was needed.

The final [comparison report](evidence/cf13/compare_r3/out/REPORT.json) and [independent verification](evidence/cf13/verify_r5/out/VERIFY.json) establish:

| Final support category | Projected km2 | Status |
|---|---:|---|
| Unchanged representative study | 2,493.0225 | Mixed landscape |
| Combined conservative holds | 1,098.9350 | Partial screening, overlapping categories |
| Remaining landscape/context | 1,394.0875 | Unqualified |
| Dual-mapped fan interior after holds | 48.6950 | Unqualified D11 candidate |
| General-bedrock candidate after holds | 352.2725 | Unqualified; not a D02 core |
| Qualified measurement support | 0 | No admission |

The final fan list prioritizes object 20493 (7.0000 km2 surviving mapped candidate), then 21515 (4.9975 km2) and 21529 (4.0700 km2). These are sectors within one Canterbury landscape, not separate regional examples. The provisional 26.3300 km2 fan result and 922.1925 km2 geometry hold are superseded. Neither the remaining landscape size nor a clean data read certifies eligibility.

## Finer image inspection

Nine already-identified 2024 LINZ imagery tiles supply a bounded **4 m raw detail**, read from 3.2 m overviews of the 0.2 m source. Every one of its 2,507,904 pixels is covered and independently reconstructed from retained tile arrays. Existing whole-study imagery and elevation remain unchanged. The raw PNG was inspected without adding a styled review layout. Full remote native-file checksums were not downloaded and verified.

The detail covers mapped fan objects 21391 and 21376: Late Otiran and older fan surfaces. It shows wooded flanks, dissected fields, incised channels, roads, buildings, shelterbelts and an engineered linear watercourse. These are relict, modified settings; neither the unit label nor the highest DEM point establishes one active apex, radial channel pattern or clean toe. [The inspection record](evidence/cf13/DETAIL_INSPECTION.json) preserves that conclusion. Cultivation does not by itself prove grading, and the image does not complete small-works or forest-floor screening.

## Verification and interpretation limits

The independent verifier separately checks raw feature identities, source hashes, saved masks, exclusion algebra and all finer-image pixels. Its provisional tiled reconstruction exposed three land-cover line-rasterization differences in the generalized response. Direct segment/box tests confirm boundary intersections at those cells; every cell was already held, so that provisional candidate support was unaffected. After the original geometries were recovered, **all seven final mapping arrays match their independent four-window reconstruction exactly**, with zero remaining tiled differences. The geometry library is shared; this is independent readback/orchestration, not independent survey accuracy.

Two failed verifier owners preserve the tiled-boundary assertions; a third preserves an image-index type error, corrected by explicit integer conversion. All failures are charged and retained. The existing source DEM, cq13 masks, source-use manifest v6, terrain candidates and production code remain unchanged.

Remaining qualification is concrete:

1. Delineate fan sectors and competing apex/toe/terrace boundaries, including the relict and dissected character demonstrated here. Count complete usable measurement windows, not merely mapped fan area.
2. Delineate contractional structural ridge/valley cores separately from generic bedrock and glacial overprint. Faults plus steepness do not define a D02-front core.
3. Finish measurement-relevant works exclusions and local role/source uncertainty. RAMM and LCDB provide partial evidence, not blanket clearance.
4. Apply the existing shared descriptor framework only to qualified complete stencils; absolute error, weights, height fusion and erosion-rate calibration remain unreleased.

Canterbury remains one geographic landscape even if eventually useful in two banks. Mixed neighboring context may support a representative landscape, but it does not become district core. Existing sample-size, bank-area, regional-diversity and continental-variety laws remain unchanged. More national elevation is not indicated by these checks. Any future styled review needs a new layout allowance; there is no repeat content decision for sources meeting the already accepted requirements.

## Closed resource checkpoint

All 16 owners are closed, including three failed verifiers. Six failed request responses and all provisional outputs are retained. Exact spend: 217.731336400 owned seconds; no pre-owner launch charge. **341.27 seconds remain**. Conservatively inventoried new/changed payload: 105,369,514 bytes; **3,761,110,082 bytes remain**. All 395 local tests pass with zero skips under the 300-second cap. The final data-only recovery is separately verified; production and test source identities remain unchanged. No new layout or terrain attempt: layouts192/allowance152 preserve the historical40 overrun with zero newly available; attempts15/15. No additional resource request is made for this completed pass.
