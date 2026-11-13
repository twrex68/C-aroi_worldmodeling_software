# Source roles and imagery qualification, 13 November 2026

The approved source pass has recovered local geological evidence and partial dated imagery for the existing Western Cascades, Flat Tops and Canterbury windows. Two provisional role masks are independently checked. **No new reference example or bank is qualified, and no area is admitted.** The full 50 m Lishan and Palantine plate remains held under D3.

The author approved +600 processing seconds for the prepared 840-second pass. The starting balance was 880.07 seconds and 4,015,744,170 output bytes, with 150 MB reserved from that existing output allowance. Approval: [sa13/APPROVAL.json](evidence/sa13/APPROVAL.json). The earlier [sq13 proposal](evidence/sq13/NEXT_ROUND_PLAN.json) is preserved. No new terrain, layout or footprint allowance was requested or inferred.

## What the mapped areas mean

The table reports projected areas of complete 50 m numeric study cells whose interiors do not touch mapped polygon boundaries or overlaps. It is a **provisional mapping screen**, not qualified core area or a positional-accuracy claim. Numeric study support remains 2,493.0975 km2 for Western Cascades and 2,493.0225 km2 for Canterbury. No retained heights changed.

| Window | Mapped role | Provisional interior km2 |
|---|---|---:|
| Western Cascades | Older Western Cascade volcanic candidate | 1,285.9175 |
| Western Cascades | Younger High Cascade volcanic context | 551.0600 |
| Western Cascades | Surficial-deposit hold | 417.8050 |
| Western Cascades | Sedimentary context | 17.1575 |
| Western Cascades | Mapped water hold | 3.1675 |
| Canterbury | Mapped alluvial-fan candidate | 106.5375 |
| Canterbury | Bedrock context, D02 core unproven | 794.2575 |
| Canterbury | River, terrace, plain and lake-deposit context | 1,083.1625 |
| Canterbury | Glacial-deposit or ice hold | 328.7825 |
| Canterbury | Mass-movement hold | 6.3175 |
| Canterbury | Mapped water hold | 11.8800 |

Western Cascades excludes 87,196 mapped boundary cells from these interior totals; Canterbury excludes 64,834. Neither has overlapping polygon centres or unmapped numeric study centres. Boundary cells are discretization holds, **not calibrated uncertainty bands**. The areas do not establish that the older volcanic candidate is fluvially dominated D05 or that Canterbury bedrock belongs to a contractional mountain front. Those interpretations still need terrain evidence and imagery. The 1,000-5,000 km2 sample law applies to the qualified representative landscape, including separately justified neighboring context, rather than requiring each mapped role in that landscape to exceed 1,000 km2.

The exact masks, feature identities, source hashes, raw provider descriptions, map citations and limitations are in [roles_r2/out/REPORT.json](evidence/sa13/roles_r2/out/REPORT.json). They remain outside the qualified source-use manifest.

## Provider evidence and access findings

**Western Cascades.** The [DOGAMI OGDC6 map service](https://gis.dogami.oregon.gov/arcgis/rest/services/Public/OGDC6/MapServer/3) returns 1,093 matching identities. The initial page contains 1,000; a separate identity query and the remaining 93 records close the query without silently accepting a transfer-limit result. These are regional compilation polygons and retain their source-map citations. OGDC6 is not the latest available compilation, and this pass does not verify equivalence to later editions. Provider `IDConf` values are retained verbatim, never interpreted as error probabilities or percentages. The complete NAIP catalogue contains 88 records. Both bounded 44-image exports timed out; no Western Cascades image pixels were acquired in this pass.

**Flat Tops.** The 80-record NAIP query is complete. The saved overview has 2,566,979 opaque pixels out of 4,194,304, or 61.201549 percent, compared with the earlier 50.505781 percent image. The service advertises `maxMosaicImageCount=50`; the 80-ID export exceeds that limit and cannot establish complete coverage. This is a concrete request defect and a plausible contributor to missing pixels, not proof of the cause of every gap. A subsequent bounded 40-ID northern request timed out. The image remains a partial dated provider overview. No local mapped plateau, scarp or glacial boundaries were acquired, so the window has no new role mask.

**Canterbury geology.** The documented [GNS WFS](https://maps.gns.cri.nz/) provides the alternate route after the previous round's two timeouts from the 2023 FeatureServer. The query returns 490 features, matching both reported total counts, from `gns:NZL_GNS_250K_geological_units_scale500k`. This older service's edition is not verified as the 2023 edition. The fields used here contain lithology, mapped units, descriptions and identity confidence, but no numeric positional accuracy. Lithological classes alone are insufficient to assign a geomorphic district.

**Canterbury imagery.** The [ECAN latest-imagery service](https://gisimagery.ecan.govt.nz/arcgis/rest/services/Imagery/Latest_Imagery/ImageServer) is a mixed-date catalogue. Its broad response exceeded the transfer limit and was not treated as complete. Filtering for 2024 returns 17 records in the query, with a saved export covering only 26,941 of 4,194,304 pixels (0.642323 percent). It is not a substitute for the complete LINZ 2024 survey. A separate public basemaps bucket listing returns HTTP 403 and was not retried or bypassed.

The direct [LINZ Canterbury 2024 collection](https://data.linz.govt.nz/layer/121056-canterbury-02m-rural-aerial-photos-2024/) provides a working route. Of 345 candidate metadata records intersecting the bounding image, the bounded pass verifies 112 against the retained collection checksums and reads imagery from 46 tiles. The other 233 metadata records were not attempted, and 66 verified records have no image read yet. The provider's actual geographic metadata independently agrees with the inferred discovery tile grid. No guessed geometry becomes acquisition authority.

Native imagery is 0.2 m; this overview reads a factor-64 pyramid level (12.8 m effective input) and averages into a registered 25 m RGB/alpha image. It contains 506,642 observed pixels out of 4,131,056 (12.264225 percent). This is **bounding-image pixel coverage**, not qualified landscape support. The saved image and tile-owner array are hashed and independently checked. Native whole TIFF checksums are not verified because this is a range-read overview, not a full native-file download. Unread black areas indicate incomplete acquisition, not project exclusions or observed occlusion.

## Corrections and independent verification

Two defective provisional passes remain retained and charged:

- The first direct-COG worker omitted its metadata parent directory. All 345 metadata operations failed locally before network access, and the resulting zero-coverage image is rejected. The corrected worker creates the parent, bounds work, and stops after an all-failed batch.
- The first role screen treated the GNS broad `clastic sediment` label as loose sediment, although the provider also uses it for lithified greywacke and sandstone. The corrected screen uses explicit lithology and separately preserves unknowns. Canterbury bedrock context changes from 93.0225 to 794.2575 km2; mapped fan area is unchanged. Only r2 is the current provisional screen.

[Independent verification](evidence/sa13/verify_r1/out/VERIFY.json) checks 18 retained HTTP response identities, all 112 retained STAC checksums, both original elevation hashes, complete four-cell numeric support, every reported role count and saved mask consistency. It uses direct geographic ray intersections against the original polygons at 2,048 deterministic interior points per window, independently of the producer's GDAL rasterization. It also checks named Canterbury unit meanings, exact tile-owner/image agreement and identical lossless PNG/TIFF pixels. The point sample is not an exhaustive independent polygon test; uncertainty and imagery holds remain explicit.

The corrected role map, all retained failures and the later full-suite report are preserved separately. Five failed HTTP requests are retained in bounded workers: four timeouts and the public bucket-listing 403. A successful worker exit denotes completion of its bounded attempt, not scientific qualification of its contents.

Raw rasters, masks, native response bodies and large provider geometry stay local with hashes in the checkpoint inventory. Small reports, scripts, lineage and feature summaries are versioned. No additional composed review layout was made. The raw PNG is an exact format conversion of the registered image, with no tint, hillshade, annotation or assembled panels.

## Remaining work toward the LP plate

The next priority is complete, dated imagery inside these already approved windows and source-specific uncertainty and exclusion screening. Continue the working direct LINZ route with cached verified metadata and explicit remaining-tile accounting. For the US windows, choose a materially different bounded retrieval route or documented smaller spatial requests before retrying; do not repeat the failed full-window export requests automatically. Do not retry the twice-failed original GNS FeatureServer automatically.

Local mapped evidence still must distinguish district core from neighboring context, glacial overprint, water and human works. Flat Tops needs mapped plateau/scarp/glacial boundaries. Source date and error limitations must be attached to permitted measurement uses before any bank admission. Then evaluate count, sample size, total area, regional independence, provider concentration and continental variety. No T6 exception is invoked here.

Manifest v6's eight A1 landscapes, historical masks, producer pins and drainage-failed inland candidate remain unchanged. These new geology screens do not release carver targets, physical calibration, Earth-height patch seeding, a new terrain attempt, or the full LP plate. Attempts remain 15/15. Layouts remain 191 against the recorded allowance of 151, retaining the historical 40 overrun. No repeat approval of the eleven accepted rosters is needed; future resource or layout requests must be concrete and separately bounded.

## Closed resource checkpoint

All 12 owners are closed. Five failed HTTP requests and both rejected provisional passes are included in their elapsed charges. Exact spend: 347.975690100 owned seconds; no pre-owner launch charge. **532.09 seconds remain**. Conservatively inventoried new/changed payload: 62,768,119 bytes; **3,952,976,051 bytes remain**. All 395 local tests pass with zero skips under the existing 300-second cap. No terrain attempt or review layout was used. No additional resource approval is requested at this checkpoint. Publication status is supplied by the subsequent GitHub PR and exact-head CI checks.
