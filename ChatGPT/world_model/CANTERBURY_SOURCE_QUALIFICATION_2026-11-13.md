# Canterbury source qualification and partial exclusion review

The approved cq13 pass prepares and independently checks one reviewable Canterbury landscape for the D02-front and D11 banks. **No example or bank is newly qualified.** The 50 m Lishan/Palantine plate remains held. This is a completed bounded investigation with explicit scientific gaps, not a completed source admission.

Author authority: "Approve 600 seconds and one layout", for the exact [ci13 plan](evidence/ci13/NEXT_ROUND_PLAN.json). [Approval](evidence/cq13/APPROVAL.json) adds the allowance once: 857.79 owned seconds and 3,912,356,867 bytes available at the start, with 840 seconds and 100 MB reserved. The full local test reservation is 300 seconds. No terrain attempt, footprint enlargement or elevation acquisition was released.

## Review and measured result

The [single review plate](evidence/cq13/render_r1/out/review_canterbury_qualification.png) shows unchanged terrain, complete dated imagery, mapped roles/structures, and partial exclusions. It uses the house absolute-height tint, light 315/45, 2x shading, fixed transfer 0-1, geographic locator, grid-north arrows and 10 km scales. It was inspected at saved resolution; all panels and text remain legible. No replacement render was made. The standing content-acceptance instruction is retained; unmet scientific requirements are not treated as accepted by that instruction.

The exact retained study contains 997,209 complete 50 m cells, or **2,493.0225 projected km2**. These are horizontal projected areas, not terrain-surface areas or independently qualified landscape totals.

| Role | Mapped interior, km2 | Remaining after the known partial holds, km2 |
|---|---:|---:|
| Explicitly named alluvial-fan units | 97.6700 | 93.2075 |
| Bedrock context, not a delineated D02 core | 794.2575 | 643.8825 |
| Alluvial, terrace, plain and lake-deposit context | 1,083.1625 | 951.9125 |
| Ancient glacial deposits and outwash context | 326.1675 | 318.0075 |
| Slope, scree and colluvium context | 11.4825 | 8.6625 |
| Mapped mass movement | 6.3175 | 0 |
| Mapped water | 11.8800 | 0 |

The earlier role screen incorrectly treated incidental mentions of alluvial fans in slope-deposit descriptions as fan identity. The successor interprets the named mapped unit; 4,390 centre cells move from fan candidate to slope/scree context. Complete mapped fan interior falls from 106.5375 to 97.6700 km2. Ancient till/outwash is separated from active ice; none of the retained mapped units is ice, which does not establish absence of seasonal snow. Proper names such as Broken River Formation and Hinds River dacite remain bedrock, not river deposits. Both earlier provisional arrays are retained, with the final taxonomy checked independently against all mapped unit codes.

The union of partial holds is **477.3500 km2**, leaving **2,015.6725 km2 of unqualified candidate/context**. This remainder is not an eligible-area claim. Holds include mapped water/active river bed/mass movement, a conservative settlement enclosure, three forest/shadow review enclosures, mapped contact cells, and the unresolved source edge. Individual holds overlap and must not be added. The settlement and occlusion enclosures deliberately include ambiguous neighboring ground; they are not surveyed feature footprints. Their original image-pixel coordinates and reasons are preserved in [SCREENING.json](evidence/cq13/SCREENING.json).

The saved `qualified_measurement_support` mask is empty. No arbitrary boundary buffer, local error estimate, calibrated weight or eligibility area was invented.

## Survey attribution and source use

The pass verifies **571 of 584** underlying survey-item records against the checksums in the frozen national DEM lineage; there are **zero identity mismatches**. Of the 13 unresolved items, one request timed out, four were explicitly deferred for the time reserve and eight were never attempted. All belong to parent tile BY22. Holding its entire footprint conservatively touches only **187 study cells, 0.4675 km2**. It is not necessary to fetch those 13 items before investigating the rest of the landscape.

All study cells intersect at least one verified survey-item rectangle. Six possible collections intersect the study, from nine collections in the parent lineage: Canterbury 2010, 2016-2017, 2018-2019, 2020-2023, Christchurch/Selwyn 2015, and Selwyn 2023. The item metadata for the collection named 2020-2023 extends through March 2025; the title is not silently used as a capture-date cutoff. The other three collections intersect parent tiles but not the study. The exact items, date ranges and overlapping areas are in [the spatial attribution report](evidence/cq13/masks_final_r1/out/REPORT_v2.json) and [item table](evidence/cq13/masks_prepare_r2/out/SURVEY_ITEMS.json).

There are 390,947 study cells touched by one collection and 606,262 touched by multiple collections. These rectangles express possible contributors, not valid-pixel masks or a proven priority order. Their areas overlap. The retained national product and its source heights are unchanged; whole remote COG checksums were not downloaded and verified. The previous source readback remains the authority for the saved raster values.

The retained 25 m ground DEM was read from a 16 m overview of the 1 m national product and supports the project's 50 m resolution criterion. Current [LINZ product documentation](https://data.linz.govt.nz/layer/121859-new-zealand-lidar-1m-dem/) identifies NZVD2016 and national accuracy specifications. These are publisher specifications, not local measured error, proof of every historical contributor's datum transformation, or weights. Current national services can change; the saved source is bound by its existing hashes.

The complete January-April 2024 imagery from ci13 remains unchanged: 345 source tiles, 4,131,056 retained pixels, complete overview support for every study cell. The native source is 0.2 m, the read overview 12.8 m, and the retained image 25 m. The whole image and four unstyled quadrant crops were inspected. No apparent cloud gap was found at this scale. Fine works and forest-floor ground are not thereby screened.

## Structural evidence and unresolved qualification

The bounded [GNS WFS](https://maps.gns.cri.nz/) queries retain complete responses for 201 fault features, 106 folds and 1,369 geological-boundary features in the geographic bounding rectangle; not all necessarily intersect the exact study. The [structure report](evidence/cq13/masks_prepare_r2/out/STRUCTURES.json) records exact study intersections. Reverse/thrust evidence includes Mt Somers, Rockwood, Staveley and Winterslow structures. This supports a contractional setting, but it does not turn every bedrock cell into a D02-front core.

The boundary attributes are categorical: accurate, approximate, inferred or concealed. The acquired evidence does not establish a local numerical error envelope for these generalized mapped roles. Contact raster cells are held for discretization; they are **not** presented as an adequate map-accuracy buffer. GNS describes these maps as regional evidence, and distinguishes positional accuracy from other geological attributes in its [usage guidance](https://www.gns.cri.nz/our-science/land-and-marine-geoscience/geology-of-new-zealand/geological-maps/using-our-geological-maps/). No blanket buffer is borrowed from unrelated districts or fault-hazard studies.

Remaining work is specific:

1. Delineate fan apex, toe, sectors and adjacent outwash/terrace surfaces from independently corroborated local evidence. A broad Canterbury plain is not all fan core.
2. Delineate the contractional mountain-front core and neighboring/glacial-overprinted sectors. Mapped faults and steep bedrock establish context, not the required core boundary.
3. Complete road, embankment, quarry, ski-field, irrigation and other engineered-ground screening where those features affect measurement windows. Cultivation alone does not establish leveling. The saved partial masks must not stand in for this inventory.
4. Bound the role contacts and source-use uncertainty appropriate to relative landform measurements. Source priority, seam effects and absolute error remain uncalibrated; absolute-height fusion and erosion-rate calibration are unreleased.
5. Only then assess qualifying landscape/core support, complete measurement windows, and bank diversity. Canterbury reused across two banks remains one geographic example. The 7-15 examples, 1,000-5,000 km2 per landscape, at least 10,000 km2 per bank and continental-variety laws remain unchanged.

The next investigation should use the retained elevation/image and local geological evidence to resolve those core boundaries and works, rather than acquiring more national elevation or retrying all unresolved parent metadata. No additional resource allowance is inferred. Any replacement/new layout requires its own allowance, since this pass consumes the one approved layout. No further content confirmation is requested for criteria already accepted by the author.

## Verification and retained failures

[Independent verification](evidence/cq13/verify_r2/out/VERIFY.json) checks the entire height frame against the retained 25 m source, reconstructs all mapped roles from an explicit unit-code taxonomy, verifies every saved mask and its exclusion algebra, checks manual polygon registration through a separate coordinate API, and verifies all 571 metadata hashes and potential survey footprints. It confirms empty qualified measurement support and zero admission.

The first preparation worker exited before saving output. Its original traceback was not captured; the successor avoids the absent local Shapely/Pillow dependencies and uses installed Rasterio/pyproj. The first independent verifier then failed on a path-join typo; that traceback is retained, the corrected successor passes, and both failed owners are charged. The intermediate role array that misread proper names containing River remains retained and is superseded by the explicit corrected taxonomy. No failure is erased or counted as a scientific pass.

Source-use manifest v6, original source hashes, historical masks, terrain candidates and production gates remain unchanged. Large rasters, raw response bodies, masks and the PNG stay in local retained evidence; committed scripts, reports, metadata and the payload inventory provide their identities. Publication and exact-head CI status are recorded by the subsequent GitHub PR.

## Closed resource checkpoint

All ten owners are closed, including both failed workers and the retained HTTP timeout. Exact spend: 298.791488800 owned seconds; no pre-owner launch charge. **559.00 seconds remain**. Conservatively inventoried new/changed payload: 45,837,471 bytes; **3,866,519,396 bytes remain**. All 395 local tests pass with zero skips under the 300-second cap. One reviewed layout is charged: cumulative192 against allowance152, preserving the historical40 overrun and leaving zero newly available. Terrain attempts remain15/15. No further resource request is made for this completed pass.

## Metadata review correction

The final report v2 explicitly labels its inherited 18,877-cell change count as preparation-stage metadata; it is not the final role difference after correcting proper names. The original report is retained. All final per-role areas, saved arrays, independent checks and the inspected plate are unchanged. No numerical rerun or replacement layout is required. Supplementary payload accounting is in `evidence/cq13/metadata_correction/CHECKPOINT.json`.
