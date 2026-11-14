# Death Valley imagery recovery and LP progress, 13 November 2026

The dated imagery is recovered and the one authorized source-review layout is inspected. This closes the missing-image blocker for most of the retained Death Valley study. It does not complete D11 qualification or release the full Lishan/Palantine plate.

## Evidence from this pass

The USGS service returned all 20 outstanding metadata records, but both bounded image requests again timed out. The previous partial image showed that server startup had consumed 20.756 of its 22-second limit; the diagnosed 38-second follow-ups still returned no image bytes. The failures remain retained. California Department of Fish and Wildlife's [official NAIP service](https://wildlife.ca.gov/Data/GIS/Map-Services) supplied the same USDA NAIP 2022 imagery. This is a delivery mirror, not another independent provider or geographic example.

All 80 frame identities agree between the USGS and CDFW catalogues after removal of the CDFW delivery-date suffix. Acquisition dates are 25-26 June 2022; original pixel spacing is 0.6 m. Four retained exports contain 18,653,889 fully decoded and independently verified pixels: the study overview, one local detail and two approximately 8 m fan-field views. Service-returned extents, response hashes and native image files are retained.

The first registration check failed because a projected corner bounding box did not cover every cell of the curved study edge. The corrected registration holds 1,002 cells (2.505 km2) lacking complete image support instead of inventing coverage. Complete-cell image support is 2,497.495 km2. Independent geodesic-to-Mercator arithmetic checks all one million registered cells and all four corners; all 18 prior source arrays remain unchanged.

The images show branching fan channels, mountain-front catchments, saline/vegetated toes and a road corridor. Conservative observed holds add uncertain toe/vegetation enclosures of 115.1875 km2, a 3.3425 km2 visible road corridor and the 2.505 km2 image-edge hold. These overlap the prior source-quality holds. Their union is 129.135 km2, leaving **2,370.865 km2 of unqualified landscape/context**. No previous source-quality or contact hold is relaxed.

Mapped alluvial interiors after the current holds cover **123.620 km2**, with seven complete registered 1 km windows and no complete 4 km windows. Missing broad windows do not impose a new fan-core size minimum. Eight visual apex/toe leads are retained as leads, not a selected target population or qualified profiles. Complete mask, dilation, registration and block-window checks are in [the independent verifier](evidence/di13/verify_r1/out/VERIFY.json).

![Death Valley source review](evidence/di13/layout_r1/out/review_source_qualification.png)

The saved 3600 x 2600 plate is inspected: terrain, dated imagery, mapped roles and partial holds share the fixed study frame; locator, scale, direction, sources and open qualifications are legible. The house height tint, 315/45 lighting, 2x shading and fixed transfer are unchanged. Negative land is not treated as water. The eight blue lines are visibly and textually distinguished from qualified measurements. No replacement layout was made. [Inspection receipt](evidence/di13/LAYOUT_INSPECTION.json).

## Remaining source qualification

The current evidence cannot establish absence of every narrow work or separate every active channel from fan surface. Exact fan sectors, apex/toe boundaries, complete works screening, 2022-image versus 2024-terrain change uncertainty and source-use binding remain open. Regional geology and a visual line are insufficient substitutes.

Use the existing [D11 signature](evidence/ncr13/signatures/D11/SIGNATURE.md): map sectors and channel/works holds independently, then assess every applicable preregistered radial direction, with complete eligible 10-90 percent profiles and toe intervals. Coalescent or confined fans need an appropriate mapped geometry, not a forced ideal radial shape. Reuse the existing descriptor framework; unavailable measurements stay unavailable. Qualify a bounded retained sector before deciding whether more imagery is necessary. No new elevation or footprint expansion is justified by this pass. Repeat roster approval is unnecessary.

No new example or bank is admitted. No calibrated error weights, absolute-height fusion, erosion-rate calibration, Earth-patch seeding, new generated terrain or novelty acceptance is claimed. Manifest v6 and the full LP hold remain unchanged.

## Progress toward the requested 50 m plate

The target remains newly generated terrain for Lishan/Palantine informed by representative Earth examples, preserving authored geography. It is not a copy/paste Earth mosaic or the historical 7,774 km2 fitting-capacity exercise. Land targets remain 50 m, with later selective refinement and feedback from generated hydrology/climate. The accepted LP marine targets are 250 m shelves/coastal water and 1 km deep basins, covering Libera/Kunis and the remaining shelf to the break. Full stages are to be retained under a configured storage root on F:.

The eight A1 landscapes retain 12,322.325625 km2 across four continents, including 12,071.28 km2 of complete 50 m comparison support. Their approval is specifically for relative landform comparison. It is not proof that the carver reproduces district morphology. The eleven new rosters and their 165 leads are approved; **none of those eleven banks is newly qualified**. Today's source work narrowed usable roles and holds in Canterbury/Guadix and recovered Death Valley evidence; it did not change that bank-completion count.

| Path piece | Verified state | Remaining condition |
|---|---|---|
| S1: real inland carver | One actual 11,864,181-cell 50 m candidate ran in 178.20 seconds, at a 3.18 GB job peak. All 292,993 fixed cells and 5,318 incoming/4,436 outgoing crossings are preserved. | Drainage fails: 121,671 interior sinks leave 11,213,295 cells disconnected from witnessed exits. Diagnose the retained stages before another attempt. Morphology and novelty remain unaccepted. |
| Reference banks required by D3 | Eleven rosters approved; retained sources, roles and uncertainty are being checked. A1 has use-specific qualified evidence. | Complete source-use and bank-level count/area/variety qualification for the nine no-bank classes, organized as eleven banks. No fill or two-pass placeholder is authorized for them. |
| S2: 50 m production binding | Existing manifest v6 remains an intentionally held 25 m planning contract; the software accepts a global ceiling of 50 m. | Bind the actual 50 m carver, dispatcher, tiler, marine and export route in a versioned manifest; changing the target text alone is insufficient. |
| S3: plate tiling and restart | Receiving witnesses, native routing helpers and file-backed checkpoint publication exist. | Integrated scheduler and a 3 x 3 seam, cross-tile flow and interrupted/restarted equivalence proof. |
| S4/S5: districts and preserved relief | Accepted parent geography and component producers are retained. Limited labelled-fill policy is recorded for D09 A2-A5, D01 and D15. | Executable dispatcher, fill proof, transitions and 50 m mountain/fjord/glacial topology checks. |
| S6/S7: seas, assembly and delivery | Marine scope/resolution decisions and GIS readback components exist. | Registered coastal footprints, shelf/sea joins, assembled plate, linked exports, independent readback and final review. |

Source qualification and the failed real-frame drainage are separate blockers. More undirected acquisition does not repair either software drainage or plate integration. The next source step is the retained Death Valley fan-sector/works qualification above; the next software step is diagnosis of the saved inland failure without generating a replacement candidate. The full plate stays held under D3 until the eleven banks qualify. There is no defensible single percent-complete figure combining these different gates.

Status is reconciled against the [README](../../README.md), [first inland run](INLAND_50M_TEST_2026-11-12.md), [author decisions](../../consulting%20-%20claude/2026-11-12_LP_TEST_PLATE_AUTHOR_DECISIONS.md), current manifest and today's source records. The attached 12 November prompt's older CI requirement, pending roster approval and unrun-carver description are superseded by the later local-attestation policy, eleven approvals and retained failed real run.

## Closed local validation and resources

All nine owned jobs are closed, including the retained registration failure. Two provider image timeouts remain recorded. The fresh complete Windows run passes **395 tests, zero skips**. The [attestation](attestations/20261113_di13_local.json) binds all 10,934 pre-run inputs, still identical after the later evidence-only work. The new evidence workers have separate full-population, geometry, mask and image checks; the contract suite does not test those workers. No hosted CI is used. **175.79 owned seconds and 3,167,709,716 output bytes remain.** The approved review is consumed; no terrain attempt was used. Layouts are 193 against allowance153 with the historical40 overrun retained, leaving zero newly available. Attempts remain15/15. No additional allowance is requested. The prior completed 50 GB retention audit is preserved; this pass starts the next accumulation interval without deleting or moving files.

Wall-clock since reservation: 891.228 seconds through this checkpoint.
Compute and disk consumed: 168.536433400 owned seconds plus 9.6 seconds of separately charged read-only advisory tool time; 79,622,541 conservatively inventoried bytes. Advisory time is not represented as an owned-process measurement or failed launch.
Files added: 148 retained round files plus work record and attestation; shared metadata edits are inventoried.
Product value: missing imagery recovered, exact observed partial holds verified and one contextual review inspected; source admission and the full LP software/science gates remain open.
