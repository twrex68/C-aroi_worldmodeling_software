# Earthdata pairing and resolution-led source checks, 11 November 2026

## Superseding author resolution decision during this round

Author, verbatim: **"change global land goal to 50m, we can selectively refine specific areas further as needed for campaign and writing. accept data of 50m or finer as representative"**. This supersedes the earlier 25 m global target and the earlier fine-source cutoff. The new global target is horizontal 50 m by 50 m cells; elevation values are not rounded into 50 m vertical steps. Finer local refinement remains available. Existing finer data and approvals are preserved; this is not a terrain rebuild, decimation or admission approval.

The 25 m eligibility language in the initial preflight below is historical to the start of this round and is superseded here. Sources with actual support of 50 m or finer can be representative, subject to the unchanged datum, imagery, vegetation, variety and qualification gates. Coarse infill hidden inside a nominally finer product remains a qualification issue. No interpolated grid is described as having detail finer than its source. Bathymetry spacing is not decided by this land ruling.

Implementation: update the planning validator to accept positive integer land spacing up to 50 m, require each stage to preserve the declared plan spacing or finer, and reject supplied source effective-resolution values above 50 m or nonfinite/invalid values. Historical pinned 25 m manifests and producer arrays retain their actual spacing. Test the 50 m boundary, stage loss within a finer plan and the source-resolution ceiling before the full suite. Continue source pairing with native GLO-30 crops and explicitly derived 50 m diagnostic grids; no composed terrain is generated.

Author: "proceed, we can use the earth data for other sets if it serves project resolution goals". Continue the expanded New Guinea calibration work and check suitable Earthdata products for other approved banks. At initial preflight the target was 25 m; the superseding ruling above now governs. Fine native support, 7-15 varied qualified examples per district, no-copy, datum, imagery and source-mask gates remain. This does not approve new terrain categories, admission, composition, terrain fitting or stereo production.

## Preflight and reuse

Starting authoritative allowance: 555.47 owned seconds, 117,778,565 new output bytes, one layout (106/107), attempts 7/14. All prior owners are closed. Use sequential two-CPU jobs, at most 4 GiB each, existing 64 GiB free-disk floor. Reserve up to 300 seconds and 70 MB across bounded preparation, metadata/coverage probes, small land-cover crops, local/source elevation pairing and independent verification. Requests have explicit time and byte bounds and retained failures. No whole-region raster, new installer, credential extraction or raw GEDI copy.

REUSE CHECK: extend the existing GEDI observation table and verifier, WorldCover native crop method in `priority_landcover_context_20261111_r3.py`, DEMNAS/GDB reader in `district_nc_samples_20261111_r3.py`, and verified Windows HTTPS transport v11. Keep the existing owner. Existing roster centres and accepted grids remain fixed. Small calibration diagnostics within the author's expanded GEDI box are not new generator examples or substituted source masks.

First select five 5 km diagnostic windows using observation density and independent orbit count, without looking at elevation residuals. Height strata are selection aids only. A southern near-sea-level candidate needs land-cover/imagery confirmation before calling it coastal land. Then retain 10 m WorldCover crop evidence and query fine DEM availability. Prefer reuse of existing native DEMNAS where it overlaps. Stop after a diagnosed source-service failure rather than repeat unchanged requests.

Earthdata coverage checks: G-LiHT GLDTMT (1 m bare-earth DTM, EGM96) at approved Puerto Rico and Alaska contexts; HMA_DEM8m_MOS/AT (8 m stereo surface models) at the approved Nagqu A5 context. Product resolution alone is not footprint coverage or admission. GEDI L2B could supply canopy-cover observations, but is not a continuous fine DEM. NASADEM/SRTM/ASTER were context-only under the initial 25 m requirement. Under the superseding 50 m ruling they may be representative candidates, subject to actual support, infill, quality and source-independence checks. The author's statement does not make every Earthdata product suitable terrain.

Primary references: [G-LiHT product and datum](https://data.nasa.gov/dataset/g-liht-digital-terrain-model-v001-1cd2d), [G-LiHT user guide](https://lpdaac.usgs.gov/documents/1416/G-LiHT_User_Guide_V3.pdf), [HMA 8 m mosaic](https://nsidc.org/data/hma_dem8m_mos/versions/1), [GEDI L2B V003](https://data.nasa.gov/dataset/gedi-l2b-canopy-cover-and-vertical-profile-metrics-data-global-footprint-level-v003), [NASADEM 1 arcsecond](https://data.nasa.gov/dataset/nasadem-merged-dem-global-1-arc-second-v001). Broader EarthDEM access remains subject to provider eligibility; Earthdata login alone does not establish it ([PGC](https://www.pgc.umn.edu/data/earthdem/)).

## Continuing author instructions and software contract

Author confirmed: "thats fine for a global scale map. as stated we will refine specific areas when needed for the use in ttrpg or writing".

Author: "remember earthdata as requestable grids, and feel free to suggest other sources to pull from that meet project detail and scope goals to serve the above prompt."

The attached current task directs generative terrain at 50 m, retained inputs for later refinement, and logical completion from other direction and neighboring terrain so that every district/grid need not be defined. The immediate application remains the Lishan/Palantine test plate with Libera Sea, Kunis Sea and remaining continental shelves, preserving authored geography. This does not select a bathymetry resolution. The linked Google document could not be read through the web tool; its content is not claimed reviewed. The pasted task and local governing records are available.

Author: "the software should also include the knowledge that first run will be refined once hydrology and climate are generated, that later data from the initial build will be fed back for finer refinement".

The world policy records initial terrain, then hydrology/climate, then terrain refinement and affected downstream recalculation. It retains source identities/native data, district assignments, controls, seeds, parameters, dependency versions, hydrology/climate outputs and uncertainty masks. Explicit authored features, prescribed drainage and prior accepted geography take precedence over inferred terrain. The planning checker exposes this requirement and a separate unverified-feedback blocker. No feedback executor is claimed implemented by a configuration record, and no obsolete output can be treated as current after a terrain change. Extend the existing producer/runner line when this cycle is integrated; do not build a parallel framework.

## Paired source evidence

Five 5 km windows were selected using height strata, observation density and orbit count before residual inspection. Saved native GLO-30 and 10 m WorldCover crops, derived 100 by 100 cell 50 m metric grids, shot tables and source URLs are in `evidence/LP_R04_20261025/gedi_pairing_crops_r2_20261111/out/`. Native elevation support is about 31 m at these latitudes, retained alongside the 50 m diagnostic. These are Earth calibration crops, not generated Cëaroi terrain or admitted new examples.

| Selection label, not qualified landform | Selected shots | Retained shots | Median DSM minus GEDI ground | p95 absolute difference |
|---|---:|---:|---:|---:|
| Southern coastal candidate | 239 | 238 | +10.0018 m | 16.1873 m |
| Lowland candidate | 319 | 314 | +19.8170 m | 36.0691 m |
| Hill candidate | 603 | 603 | +27.6288 m | 46.8387 m |
| Upland candidate | 400 | 400 | +23.6225 m | 38.3579 m |
| Highland candidate | 47 | 47 | +3.6090 m | 16.2041 m |

There are 1,608 distinct selected observations and 1,602 retained after local unknown/built/water exclusions. The highland window reaches approximately 4,266 m in the DSM. Independent readback verifies saved file identities, masks, geometry, source shot custody, exclusions, orbit split, residual arithmetic and manually evaluated four-corner interpolation; maximum discrepancy is below 1e-9 m. All five 50 m grids have valid 100 by 100 cells and exact metric bounds. This validates the calculation, not the terrain accuracy.

**None of these windows contains a reserved orbit under the preassigned orbit-modulo-five holdout.** Do not choose a new split after inspecting residuals or treat these medians as applied corrections. The original DEMNAS comparison retains its 2,011 strict shots and only 14 holdout shots. Science gaps remain: held-out support, exact tide/datum treatment, temporal mismatch, DSM canopy/slope effects, source infill/edit masks and geographic imagery. WorldCover labels and height bands alone do not establish coast/mountain type. No weights, admission, mask moves or terrain composition are made here.

The first crop attempt failed on all five rows with the retained GDAL certificate-path Unicode error (`'utf-8' codec can't decode byte 0xeb in position 90`). The corrected run used the previously verified ASCII certificate path and completed; failures remain preserved. Two verification launcher preflight failures were `absolute executable required after --` and `Absolute non-link project path required`. Inspection of the owner's path contract identified the cause: executable, output/work and report paths must all be absolute and the campaign parent must exist. Corrected launch passed. Charge two conservative seconds for those pre-owner failures; they produced no scientific outputs.

## Requestable grids and measured source leads

Earthdata is a standing acquisition option, not a separate terrain class or a guarantee that every product is suitable. For author-assisted requests provide the exact collection/version, approved footprint, required variables, datum, expected bytes, purpose and download destination. Prefer trimmed subsets and retain original metadata. Request new material only to close a measured gap; use existing inputs first. Ask the author to download through their session if protected access is required, without extracting credentials.

| Source option | Defined consumer | Evidence and remaining check |
|---|---|---|
| Earthdata G-LiHT GLDTMT V001, 1 m bare-earth DTM | Approved Puerto Rico and Alaska contexts, independent local terrain/DSM calibration | CMR bounding-box searches returned 490 Puerto Rico Cordillera, 415 Puerto Rico Karst and 223 Talkeetna granules; examples include 4-6 MB tiles. Hits are not exact whole-footprint coverage. Check flight-line support, EGM96 conversion and local voids before requesting. |
| Earthdata HMA_DEM8m_MOS V1, 8 m optical surface models | Approved Nagqu A5 basin context | Two catalogue hits, approximately 66.83 and 71.70 MB; the along-track HMA_DEM8m_AT query returned zero. Do not download both whole granules against the remaining allowance. Establish exact coverage and subset support first. |
| Earthdata NASADEM_HGT V001, 1 arcsecond | Bounded gap checks in already approved low/mid-latitude windows | Nominally fits the new 50 m goal; no payload acquired this round. It is SRTM-derived, so NASADEM and SRTM are not independent source families. Qualify vegetation and void-filling provenance. |
| Copernicus GLO-30 via public COG access | Current New Guinea elevation pairing and approved-window gaps | Five native crops acquired and read back. It is a DSM; source infill can be coarser than nominal spacing. Not Earthdata-hosted in this work, and not qualified solely by its 30 m label. |
| Existing national DTM/LiDAR providers | High-confidence bare-earth examples and local future refinement | Prefer approved local/national sources when coverage fits; avoid adding USGS concentration without a measured need. A1 already has 92.72 percent USGS contribution. DEMNAS and Uruguay gaps remain explicit. |

Coverage metadata and example URLs are retained in `evidence/LP_R04_20261025/earthdata_coverage_probe_20261111/out/REPORT.json`. No additional whole-provider acquisition occurred.

References: [Copernicus public DSM access](https://registry.opendata.aws/copernicus-dem/), [Copernicus product and infill documentation](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM), [WorldCover 2021 access](https://esa-worldcover.org/en/data-access), [G-LiHT bare-earth product](https://data.nasa.gov/dataset/g-liht-digital-terrain-model-v001-1cd2d), [HMA mosaic](https://nsidc.org/data/hma_dem8m_mos/versions/1), [NASADEM](https://data.nasa.gov/dataset/nasadem-merged-dem-global-1-arc-second-v001), [USGS 3DEP](https://www.usgs.gov/3d-elevation-program-standards-and-specifications).

Attribution for the derived DSM diagnostics: produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. WorldCover: © ESA WorldCover project 2021, CC BY 4.0; contains modified Copernicus Sentinel data (2021), processed by the ESA WorldCover consortium; [dataset DOI](https://doi.org/10.5281/zenodo.7254221).

## Shortest remaining product path

1. Keep source acquisition bounded to the demonstrated A1 area deficit and district/calibration gaps. Reuse the screened GEDI observations to predeclare a validation-bearing comparison before fitting confidence weights. Do not add arbitrary new provider rounds or reassign observed residuals to validation.
2. Finish datum, imagery, source-infill and exclusion qualification for the current candidate masks, then obtain the exact source-mask confirmations. A1 remains 6,920.196875 km2, short by 853.803125 km2 against 7,774 km2 under single use; 23/23 banks contain raw material, not 7-15 qualified examples each.
3. Bind the qualified modules and authored controls into the established runner, record inferred district assignments and adjacency decisions, and measure a complete 50 m unit through fitting, drainage and export. Existing 25 m slice evidence is preserved, not relabelled as a 50 m production proof.
4. Integrate the retained first-build terrain, hydrology and climate outputs into refinement through that same chain. Validate downstream dependency invalidation, authored-feature preservation and reproducible local refinement before calling the test-plate software ready. Marine/shelf qualification remains part of the plate; this land decision does not silently choose marine resolution or release a held production run.

No additional resolution or Earthdata-access decision is needed from the author. The remaining limitations above are evidence/integration work, not reasons to ask the author to reconfirm settled choices.

## Verification launch amendment

The first full suite ran 296 tests with one failure and zero skips: `AssertionError: False is not true : Controller/child did not start`. An isolated diagnostic retained stderr and the attempt record. The cause is observed `OSError: [WinError 1816] Not enough quota is available to process this command` at the fixture's child `CreateProcess`, not a slow-start timeout. The outer owner at two CPUs imposes six process slots; nested Windows venv launchers need more for this test. The inner job peak was only 31,338,496 bytes under 128 MiB, so the evidence does not indicate memory exhaustion. Rerun the unchanged suite using the standing four-CPU maximum, giving the unchanged owner eight process slots. Keep the same 4 GiB memory and 100 second bounds, inside the 300 second preparation/verification reserve. No test or production gate is weakened.

Separate observed fixture reporting defect, recorded outside this change: `run_supervisor_fixture_v1.py:28` attempts `.get` on a `None` completion value after a worker failure, obscuring the worker cause in controller stderr. The original attempt record correctly preserves the failure. It is recorded here, not silently fixed or treated as a production success.

## Verified close

**11 November - 50 m land, requestable Earthdata and refinement feedback checkpoint.** Author confirms 50 m horizontal global land, representative sources of 50 m or finer, and selected TTRPG/writing refinement with finer data retained. Earthdata grids are requestable; suggest other providers for measured scope/coverage/variety needs. Infer unspecified terrain logically from authored direction and natural neighboring districts. Initial terrain feeds hydrology/climate, whose versioned outputs feed terrain refinement and affected downstream recalculation; preserve authored features and prior builds. This cycle is required, not yet integrated. These decisions supersede older 25 m global/source limits without relabelling saved 25 m proofs. Five New Guinea crops retain 1,602 paired diagnostic observations; no reserved validation orbits occur in those windows, so no calibrated weights or source admission. Independent readback passed; 296 local tests pass with zero skips under the four-CPU owner after a diagnosed nested-process quota failure under two CPUs. All 11 owners are closed, failures charged, plus two seconds for pre-owner launch refusals. 420.41 execution seconds remain; one layout (106/107), attempts 7/14. A1 remains 6,920.196875 km2, short by 853.803125 km2, USGS 92.72 percent. Policy, evidence, sources, exact remaining bytes and next steps: ChatGPT/world_model/EARTHDATA_PAIRING_2026-11-11.md. No new source admission, composition, fitting or stereo production; bathymetry spacing remains separate.

The unchanged full suite passed under the four-CPU owner: 296 tests, zero skips. The three focused resolution regressions failed against the earlier implementation and passed after the change. The fourth test checks explicit, unimplemented feedback requirements. No new layout or terrain attempt was used. Git/CI publication follows this evidence checkpoint.

Wall-clock spent: 1206.69 seconds from first owner to close; later Git/CI excluded.
Compute and disk consumed: 133.056873 owned seconds plus 2 conservative pre-owner failure seconds; 6,533,724 newly charged bytes.
Files retained/accounted: 138 paths, including conservative changed-file payload charges; zero raw GEDI copies, layouts or terrain attempts. Remaining output allowance: 111,244,841 bytes; retention since audit: 46,692,934,283 bytes, below 50 GB.
Product value: checked 50 m planning policy, explicit refinement feedback requirement, five independently verified diagnostic crops and a bounded requestable-source shortlist. Feedback execution and source calibration remain unverified.
