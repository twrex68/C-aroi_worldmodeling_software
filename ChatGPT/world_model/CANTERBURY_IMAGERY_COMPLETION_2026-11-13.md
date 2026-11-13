# Canterbury imagery completion, 13 November 2026

The approved Canterbury study window now has complete **dated overview imagery** from the retained LINZ 2024 collection. All 345 candidate tiles have verified metadata and successful imagery reads. The registered image contains 4,131,056 observed pixels with no acquisition holes, and all 997,209 complete 50 m numeric study cells pass the conservative image-support check (2,493.0225 projected km2). This closes the imagery acquisition gap; it does not admit a reference example or qualify either candidate bank.

The author said "proceed with work" after merged PR #62. This round uses the existing 532.09-second balance and output allowance. No second credit was added for the late reply confirming the earlier +600-second approval. The initial reservation is 525 seconds: 200 imagery, 25 verification and the required 300-second full-suite cap. Released acquisition/verification time also supports one bounded 60-second lineage-metadata job while preserving that full test reserve. No terrain attempt, layout or footprint expansion is authorized or used.

## Acquisition and preservation

The reader is the next version of [sa13's COG worker](evidence/sa13/canterbury_cogs_r2.py), with its source identity recorded. It reuses 112 checksum-verified metadata records and the existing 46 tile reads, fetches the remaining 233 metadata records, and reads the remaining 299 image tiles once. Four reader threads each open their own dataset handles, with one GDAL thread per reader. Shared image composition and publication remain serial, inside one four-CPU, 4 GiB owned job. The resource and disk safeguards are unchanged. This follows the [Rasterio concurrency guidance](https://rasterio.readthedocs.io/en/stable/topics/concurrency.html) without sharing an unprotected reader or writer.

The same [LINZ Canterbury 2024 aerial collection](https://data.linz.govt.nz/layer/121056-canterbury-02m-rural-aerial-photos-2024/) remains the source. Its 0.2 m native imagery is read through a factor-64 overview (12.8 m effective input) and averaged into the existing registered 25 m RGB image. These are overview pixels, not a native 0.2 m download. Whole native TIFF checksums remain unverified; metadata checksums, retained tile arrays and the completed local image are verified separately.

The 506,642 previously observed image pixels remain bit-exact. The continuation adds 3,624,414 observed pixels. Every new tile's RGB and valid mask is retained independently, alongside the final image and tile-owner array. No old image, source DEM, scientific mask or closed evidence record was overwritten. Acquisition finished without HTTP or tile-read failures in this round.

The raw PNG was inspected at its saved size. It shows a mixed landscape of mountain ridges and valleys, braided river corridors, lake water, terraces, extensive agricultural fields, roads and settlements. These observations identify screening work, not final mapped exclusions. Mountain shadow, forest cover, fine works and possible terrain alteration still need local review. Farmland is not automatically excluded from a bare-earth reference, and a visible river is not automatically assigned to a district core.

The PNG is an exact lossless conversion of the acquired image. No styled map, hillshade, annotation, composed review plate or replacement layout was produced.

## Independent checks and coverage

[Verification](evidence/ci13/verify_r1/out/VERIFY.json) reads the saved bytes independently of the producer's composition slices. It checks all 345 metadata identities against the retained collection, compares previous pixels exactly, derives tile sample coordinates from projected pixel centres, and checks every final observed RGB pixel against its retained source or previous image. Every new source-tile valid mask and hash is checked. TIFF and raw PNG pixels match exactly.

For the existing 50 m study grid, the verifier transforms four cell corners and four edge midpoints into the image CRS. It encloses them in an image-pixel rectangle padded by 5 cm and requires every pixel in that rectangle to be observed. All 997,209 cells pass. This is a conservative overview-support diagnostic; the padding is not a provider positional-error estimate, and image coverage does not certify native accuracy or scientific eligibility.

Every provisional mapped role from sa13 has complete overview support:

| Provisional role | Image-supported mapped interior km2 |
|---|---:|
| Alluvial-fan candidate | 106.5375 |
| Bedrock context, D02-front core unproven | 794.2575 |
| River, terrace, plain and lake-deposit context | 1,083.1625 |
| Glacial deposit or ice hold | 328.7825 |
| Mass-movement hold | 6.3175 |
| Mapped water hold | 11.8800 |

These are unchanged provisional geology areas, not admitted reference areas. The two roster uses are D02-front and D11. They share one physical landscape and cannot become distinct geographic examples by counting their roles separately. Source area does not limit generated terrain area. The old 7,774 km2 fitting test is not a generator-bank target.

## Elevation lineage and uncertainty

All nine survey collections named by the 12 retained national DEM parent tiles were retrieved successfully. Their metadata describes LiDAR DEM products under CC-BY-4.0. The retained parent lineage contains 584 distinct underlying item links. The current collection titles span Canterbury 2010, 2016-2017, 2018-2019 and 2020-2025; Christchurch/Selwyn 2015; Kaikoura/Waimakariri 2022; Selwyn 2023; Timaru Rivers 2014; and West Coast 2020-2024. Exact URLs, hashes, dates, titles and licenses are in [the lineage report](evidence/ci13/lineage_r1/out/REPORT.json).

These are **potential contributors to entire parent tiles**, not nine proven contributors to the approved study window or exact acquisition dates for its individual pixels. The current collection at the `canterbury_2020-2023` path now describes 2020-2025, and the `west-coast_2020-2022` path describes 2020-2024. Current mutable collection metadata does not replace the frozen metadata or heights used by the earlier download. Survey-footprint attribution, source-specific accuracy and temporal differences from the 2024 image remain open. No scalar error weights are inferred from a collection title, native spacing or licence.

## Remaining qualification

The next bounded pass should intersect the retained survey lineage with this exact window, resolve usable source/date/accuracy statements, and delineate the D02-front/D11 candidates and neighboring context against the now-complete image. It must retain holds for water, human works, uncertain contacts, glacial overprint and unsupported roles. Bedrock alone does not prove a contractional front; mapped fan deposits alone do not qualify the whole surrounding landscape as a fan example.

An exact-mask review layout should show both candidate uses, all exclusions and remaining limitations in the existing R117 conventions. Standing content acceptance still applies when the evidence meets the articulated laws; no repeat roster decision is required. A new layout allowance is needed because the recorded layout balance remains zero. Any proposal for more processing must include the 300-second full-test reservation and state its output reservation.

No new example or bank is qualified. Manifest v6's eight A1 examples, production pins, original DEMs and historical masks are unchanged. Western Cascades and Flat Tops gaps from sa13 are unchanged. Attempts remain 15/15; layouts remain 191 against allowance 151, preserving the historical 40 overrun. The full LP plate remains held until the required banks qualify.

## Concrete next-pass proposal

[The prepared plan](evidence/ci13/NEXT_ROUND_PLAN.json) requests **600 additional processing seconds and one review layout**, using 100 MB from existing output allowance. It is a new, unapproved request for Canterbury role/exclusion qualification, separate from the earlier +600-second pass already completed in PR #62.

The 840-second reservation comprises 180 seconds for survey attribution, 240 for evidence-bound roles and exclusion masks, 60 for independent verification, 60 for one review layout and the required 300-second full suite. The measured remaining balance is 257.79 seconds, leaving a 582.21-second shortfall against that reservation; +600 leaves a small contingency. No new terrain attempt, elevation download, study-window expansion or storage increase is requested. Reuse the approved roster and exact existing window.

The proposed single layout combines both candidate bank roles for this one landscape, preserves R117 conventions and displays all quality holds. Render it only if the masks are reviewable, with no automatic replacement. Approval of resources would not guarantee admission. If complete source attribution or defensible roles remain unavailable, preserve the limitations and report the measured gap rather than converting a missing proof into a source acceptance.

## Closed resource checkpoint

All four owners are closed. No HTTP request, tile read or owned worker failed in this round. Exact spend: 274.298404800 owned seconds; no pre-owner launch charge. **257.79 seconds remain**. Conservatively inventoried new/changed payload: 40,619,184 bytes; **3,912,356,867 bytes remain**. All 395 local tests pass with zero skips under the existing 300-second cap. No terrain attempt or review layout was used. The next 840-second plan requests +600 seconds and one layout; no new allowance is assumed. Publication status is supplied by the subsequent GitHub PR and exact-head CI checks.
