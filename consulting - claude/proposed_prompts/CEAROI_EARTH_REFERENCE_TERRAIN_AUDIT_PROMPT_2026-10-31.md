# Cëaroi Earth reference terrain update audit prompt

Audit the 31 October 2026 terrain-reference update against the author's instructions below, the actual repository implementation and every source in this prompt. Treat the implementation and the previous assistant's conclusions as claims to test. Find missing requirements, scientific mistakes, superficial compliance, unenforced gates and failure mechanisms that could again produce insufficiently varied terrain. Deliver a reproducible audit and a concrete correction plan. Do not approve terrain on the strength of documentation, a source list, synthetic tests, amplitude statistics or successful hydrology gates alone.

## Working context and authority

Project root: `C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding`.

Read `AGENTS.md`, `consulting - claude/proposed_prompts/CEAROI_OPERATING_LAW.md`, the current `AUTHOR_DECISION_QUEUE.md`, and the latest entries in `ChatGPT/world_model/LP_DOWNSTREAM_RESULT_2026-10-30.md`, `LP_DRAINAGE_DETAIL_REPAIR_PREFLIGHT_2026-10-30.md` and `LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md`. Live author instructions supersede older plans. Preserve accepted geography, improved lone-225 carving, accepted outlet, source controls, arrays, checkpoints, failures and provenance. Do not launch the rejected baseline continuation, a new terrain variant, a full run or downstream/final release as part of this audit. Do not install packages or change resource caps by implication.

Current cumulative limits are 18,000 seconds compute, a separately bounded 7,200-second follow-on allocation, 1,200 path events, 40 GiB new output, 32 GiB memory, four CPUs, a 64 GiB free-disk floor and seven author comparison plates. Read the latest accounting before any execution; these are cumulative limits, not fresh allowances. The reference investigation's existing preflight is narrower: ten discovery tiles, one 600-second acquisition owner, at most 700 MiB downloaded and 15 new files. The author subsequently requested this audit prompt. Prefer read-only inspection and small existing qualification tests. Prepare a concrete bounded plan and identify approval-dependent changes before broader work. Audit findings do not authorize arbitrary retuning or release.

## Author requirements that must survive the audit

These requirements apply to **ALL terrain types and families**, including future or currently unlisted classes. Mountains, rivers, valleys, plains, coasts and islands were examples, never an exhaustive scope.

1. Use high-fidelity Earth elevation data and scientific geographic images to establish the intended terrain before shaping, and compare the actual saved result with those references afterward. The author's explicit demand was to pull detailed terrain data, not merely name a place or cite an image.
2. Each major terrain class must have meaningful, specific subclasses. There must be multiple appropriate subclasses within alpine mountains, Andean mountains, plains, coasts, roughlands, canyonlands, fjords, lakes, river valleys, rift systems and every other applicable family. Do not substitute a generic “mountains” or “plains” bank for subclass evidence.
3. **Each subclass needs its own set of 6–12 geographically varied Earth examples**, with appropriate high-fidelity data. The earlier request for 6–10 alpine examples was followed by the general 6–12 rule. Ten miscellaneous windows across several classes do not satisfy ten subclass banks, or even one bank without a demonstrated subclass match.
4. Avoid repeatedly using the same datasets or donor structures until different regions look alike. Record reference selection, geographic diversity, prior use and cross-region repetition. Mere filename or tile-ID diversity is not landform diversity. Reusing the same underlying dataset product at genuinely different locations is distinct from repeatedly using the same donor geography.
5. Earth terrain is a **starting seed/influence and final comparator for detail, organization, realism and fidelity**. The author explicitly prohibited exact copies. Adapt structure to Cëaroi's geology, geography, relief, drainage and boundaries; verify both sufficient Earth-like organization and absence of recognizable copying or repetitive donor patches.
6. The initial plains investigation must include North America, South America, Europe, Asia and Africa. Compare low-relief settings as well as dissected uplands. Kansas is not permission to produce featureless plains. Do not force every plain to resemble the Allegheny Plateau, or dismiss an obvious structural deficit merely because a region is called “quiet.”
7. Use geomorphology and relevant linked scientific material to inform the shaping process itself. A reference list, a taxonomy or a climate label is insufficient if the operative algorithm remains unrelated procedural noise.
8. Implement these requirements in code, including comments at the sections that run mountain, river, valley, plain, coastal, island and other shaping. Ensure affected families are covered before and after every applicable operation. Unknown or future classes must be identified and qualified, never silently sent to a generic fallback.
9. Inspect the author's reference images under `Review/3rd party Reference images`, including relevant topography and bathymetry images. Existing examples include the Kansas and Pennsylvania topographic maps, European shaded relief and South American satellite map. Retain their identities and distinguish visual inspiration from licensed/raw elevation data.
10. Preserve the accepted mountain rule: original cores and ridges rise with raised beds and are then shaped by erosion, glaciation and other relevant processes. R151 accepts sub-100 m height deviations on mountains above 2,000 m and natural higher shoulders unless artificial or conflicting with prescribed geography/hydrology. Do not reopen shoulder ranking merely to satisfy a numerical maximum. A geological rift shoulder is a different concept from a local mountain shoulder.
11. Retain improved carving and the accepted outlet while diagnosing fitting-created drainage blockage, seam-created depressions and downstream regressions. Source-cell equality alone does not prove preservation of downstream receiving-water identity.
12. Do not present another visibly inadequate result as a successful comparison plate. Match physical scale, effective resolution, framing and illumination; show enough complete feature/drainage context to judge the result. The author's estimate that earlier work reached “about 70%” is a qualitative complaint, **not an approved numerical acceptance target**.

## Sources supplied by the author

Read the relevant sections of **every** source below. Follow relevant reference links to primary research, official data documentation and geographic evidence. Preserve the bibliography and record additional links actually consulted. Wikipedia articles are starting points and classification/process overviews; they do not by themselves qualify a numerical model or a dataset. The statuses below describe access in the preceding investigation, not a substitute for your audit.

| ID | Author source | Previous access and audit purpose |
|---|---|---|
| U01 | [Geographical feature](https://en.wikipedia.org/wiki/Geographical_feature) | Relevant text read; breadth of features and classification. |
| U02 | [Geomorphology](https://en.wikipedia.org/wiki/Geomorphology) | Relevant process sections read; must inform shaping, process interactions and scale. |
| U03 | [Geological modelling](https://en.wikipedia.org/wiki/Geological_modelling) | Relevant text read; structure, lithology, heterogeneity and uncertainty. |
| U04 | [Erosion prediction](https://en.wikipedia.org/wiki/Erosion_prediction) | Relevant text read; distinguish landscape evolution from agricultural soil-loss prediction. |
| U05 | [Drainage system geomorphology](https://en.wikipedia.org/wiki/Drainage_system_(geomorphology)) | Relevant text read; network patterns and their geological context. |
| U06 | [Concepts and Techniques in Modern Geography](https://en.wikipedia.org/wiki/Concepts_and_Techniques_in_Modern_Geography) | Catalogue read; the listed books were not thereby read. |
| U07 | [Glossary of landforms](https://en.wikipedia.org/wiki/Glossary_of_landforms) | Relevant classifications read; check missing families and transitions. |
| U08 | [Orogeny](https://en.wikipedia.org/wiki/Orogeny) | Relevant text read; distinguish tectonic settings and inherited structures. |
| U09 | [Hydrology](https://en.wikipedia.org/wiki/Hydrology) | Relevant text read; water movement, catchments and drainage constraints. |
| U10 | [Physiographic region](https://en.wikipedia.org/wiki/Physiographic_region) | Relevant text read; regional hierarchy and geological history. |
| U11 | [Geomorphometry](https://en.wikipedia.org/wiki/Geomorphometry) | Relevant text read; quantitative form, landform objects and resolution effects. |
| U12 | [British Society for Geomorphology](https://en.wikipedia.org/wiki/British_Society_for_Geomorphology) | Relevant text read; route to specialist material, not a numerical model. |
| U13 | [Coastal biogeomorphology](https://en.wikipedia.org/wiki/Coastal_biogeomorphology) | Relevant text read; biological construction, protection and erosion. |
| U14 | [Coastal erosion](http://en.wikipedia.org/wiki/Coastal_erosion) | Relevant text read; original author URL retained, including HTTP. |
| U15 | [Geological shoulder](https://en.wikipedia.org/wiki/Geological_shoulder) | Relevant text read; tectonic rift shoulder, not summit-shoulder ranking. |
| U16 | [Bioerosion](https://en.wikipedia.org/wiki/Bioerosion) | Relevant text read; process applicability and resolved scale. |
| U17 | [Dynamic topography](https://en.wikipedia.org/wiki/Dynamic_topography) | Relevant text read; long-wavelength context, not a substitute for fine dissection. |
| U18 | [USGS GIS data download](https://www.usgs.gov/the-national-map-data-delivery/gis-data-download) | Official source read; elevation, hydrography, imagery and source metadata. |
| U19 | [ScienceDZ free GIS data sources](https://www.sciencedz.net/en/blog/free-gis-data-50-best-sources-to-download-geospatial-data-2026/) | Request returned HTTP 429; content not read. Retry or document the limitation. |
| U20 | [Robin Wilson free GIS data directory](https://freegisdata.rtwilson.com/) | Directory read; verify selected datasets at their original providers. |
| U21 | [OpenTopography datasets](https://portal.opentopography.org/datasets) | Catalogue checked; dataset coverage, access conditions and resolution require individual review. |
| U22 | [Esri National Geospatial Open Data](https://livingatlas.arcgis.com/esri_ngda_datasets/) | Direct extraction returned no readable body; indexed collection text and Esri's official explanatory sources were checked. Do not claim every catalogue item was inspected. |

## Additional sources checked while following those links

Retain these links, including unsuccessful attempts. “Checked” is not synonymous with “read in full.” Search-excerpt checks below must be followed by direct reading before relying on substantive claims. This list includes consulted material and retrieval attempts, not unrelated search results that merely appeared beside them.

### Landforms, processes and scientific methods

| ID | Source | Previous access and relevance |
|---|---|---|
| S01 | [Landform](https://en.wikipedia.org/wiki/Landform) | Linked article read for hierarchy and spatial scale. |
| S02 | [British Society for Geomorphology official site](https://www.geomorphology.org.uk) | Retrieval timed out; not read. |
| S03 | [CATMOG collection](https://quantile.info/catmog) | Retrieval returned 502; monographs not read. |
| S04 | [Roering and colleagues 1999 DOI](https://doi.org/10.1029/1998WR900090) | Relevant hillslope-process reference attempted; full text retrieval failed. Read the actual paper before adopting its equations. |
| S05 | [USDA ARS WEPP software](https://www.ars.usda.gov/research/software/download/?softwareid=436) | Official source checked; application scale and model purpose. |
| S06 | [NRCS Water Erosion Prediction Project](https://www.nrcs.usda.gov/resources/tech-tools/water-erosion-prediction-project) | Official description checked; do not treat a soil-loss model as a universal terrain generator. |
| S07 | [WEPP documentation chapter 1](https://www.ars.usda.gov/ARSUserFiles/50201000/WEPP/chap1.pdf) | Search excerpt checked; full chapter not established as read. |
| S08 | [US physiographic divisions](https://catalog.data.gov/dataset/physiographic-divisions-of-the-conterminous-u-s) | Official catalogue checked; regional classification and reference selection. |
| S09 | [Pennsylvania landforms](https://www.pa.gov/agencies/dcnr/conservation/geology/geology-of-pa/landforms) | Official geological context checked for the user's Pennsylvania comparison. |
| S10 | [Kansas Geological Survey drainage discussion](https://www.kgs.ku.edu/Publications/Bulletins/99/07_drain.html) | Geological reference checked for drainage organization. |
| S11 | [Kansas Geological Survey Welch contribution](https://www.kgs.ku.edu/Publications/Bulletins/GB5/Welch/) | Geological reference checked for Kansas landscape/loess context. |
| S12 | [British Geological Survey relief](https://www.bgs.ac.uk/discovering-geology/geological-processes/relief/) | Official process/relief reference checked. |
| S35 | [Fluvial processes and rivers](https://en.wikipedia.org/wiki/Fluvial) | Linked article opened from Geomorphology; relevant river/process context checked. |
| S36 | [Burbank 2002 Rates of erosion and their implications for exhumation](https://projects.crustal.ucsb.edu/tectgeomorphfigs/Min_Mag_exhumation_ms.pdf) | Exact attempted link recovered from this chat's tool history; retrieval failed, full paper not read. |

The Roering DOI request used the encoded URL [10.1029/1998WR900090](https://doi.org/10.1029%2F1998WR900090), and also failed. The coastal-erosion article was accessed through [HTTPS](https://en.wikipedia.org/wiki/Coastal_erosion); U14 retains the author's original HTTP link. The drainage-system response used the equivalent [encoded article URL](https://en.wikipedia.org/wiki/Drainage_system_%28geomorphology%29). These aliases are retained for exact retrieval traceability.

### Elevation products and acquisition documentation

| ID | Source | Previous access and relevance |
|---|---|---|
| S13 | [NOAA ETOPO Global Relief Model](https://www.ncei.noaa.gov/products/etopo-global-relief-model) | Official product source read; global reference and source limitations. |
| S14 | [ETOPO 2022 user guide](https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/docs/1.2%20ETOPO%202022%20User%20Guide.pdf) | Relevant guide sections checked; native versus resampled resolution, datum and source IDs. |
| S15 | [ETOPO 2022 dataset DOI](https://doi.org/10.25921/fd45-gt74) | Citation recorded in the existing acquisition producer; not separately established as opened in this investigation. |
| S16 | [NOAA 30 arc-second surface OPeNDAP dataset](https://www.ngdc.noaa.gov/thredds/dodsC/global/ETOPO2022/30s/30s_surface_elev_netcdf/ETOPO_2022_v1_30s_N90W180_surface.nc) | Existing producer endpoint inspected in code; original stored windows use this product. Do not describe them as native 15 arc-second data. |
| S17 | [Copernicus DEM on AWS](https://registry.opendata.aws/copernicus-dem/) | Product/access documentation read; GLO-30 is a DSM, including vegetation and built structures. |
| S18 | [Copernicus DEM AWS layout and licensing](https://copernicus-dem-30m.s3.amazonaws.com/readme.html) | Read for exact tile layout, pixel registration, latitude-dependent column count, COG format and licence link. |
| S19 | [Copernicus official product description](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) | Official page opened; datum, product characteristics and attribution checked. |
| S20 | [Copernicus DEM product handbook issue 5](https://dataspace.copernicus.eu/sites/default/files/media/files/2024-06/geo1988-copernicusdem-spe-002_producthandbook_i5.0.pdf) | Located and search excerpt checked; full handbook not established as read. |
| S21 | [Copernicus DEM API documentation](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM.html) | Official search excerpt checked for datum and source infill; direct review required before use. |
| S22 | [USGS 3DEP elevation image service](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer) | Official service metadata checked. |
| S23 | [USGS 3DEP exportImage endpoint](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage) | Endpoint documentation checked; qualify resolution, response format and datum for any actual request. |

The ten actual Copernicus donor URLs are individually recorded, with hashes and geographic bounds, in `ChatGPT/world_model/evidence/LP_R04_20261025/earth_plains_discovery_20261031/manifest.json`. They are also listed here so this prompt retains the acquisition links:

- [Eastern Kansas N38 W097](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N38_00_W097_00_DEM/Copernicus_DSM_COG_10_N38_00_W097_00_DEM.tif)
- [Western Kansas N39 W101](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N39_00_W101_00_DEM/Copernicus_DSM_COG_10_N39_00_W101_00_DEM.tif)
- [Georgia N32 W083](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N32_00_W083_00_DEM/Copernicus_DSM_COG_10_N32_00_W083_00_DEM.tif)
- [Pampas S34 W061](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S34_00_W061_00_DEM/Copernicus_DSM_COG_10_S34_00_W061_00_DEM.tif)
- [Brazil S21 W050](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S21_00_W050_00_DEM/Copernicus_DSM_COG_10_S21_00_W050_00_DEM.tif)
- [Paris Basin N48 E002](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N48_00_E002_00_DEM/Copernicus_DSM_COG_10_N48_00_E002_00_DEM.tif)
- [Polish lowland N52 E019](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N52_00_E019_00_DEM/Copernicus_DSM_COG_10_N52_00_E019_00_DEM.tif)
- [Ganges plain N26 E080](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N26_00_E080_00_DEM/Copernicus_DSM_COG_10_N26_00_E080_00_DEM.tif)
- [Loess landscape N35 E108](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E108_00_DEM/Copernicus_DSM_COG_10_N35_00_E108_00_DEM.tif)
- [Highveld S27 E027](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S27_00_E027_00_DEM/Copernicus_DSM_COG_10_S27_00_E027_00_DEM.tif)

These are discovery labels and provisional landform assignments. Read the actual terrain before accepting them. A tile may contain several subclasses, agriculture, cities, quarries, reservoirs or DSM artifacts; a place name is not proof of suitability.

### Scientific geographic imagery and linked catalogue context

| ID | Source | Previous access and relevance |
|---|---|---|
| S24 | [USGS Oxbows Bolivia](https://eros.usgs.gov/media-gallery/earth-as-art/4/oxbows-bolivia) | Geographic imagery/context checked; distinguish visible channel pattern from elevation evidence. |
| S25 | [NASA Kalahari and Okavango Delta](https://science.nasa.gov/earth/earth-observatory/kalahari-and-okavango-delta-38367/) | Geographic imagery/context checked; dryland/fan/wetland organization. |
| S26 | [ArcGIS Living Atlas browse](https://livingatlas.arcgis.com/en/browse/) | Opened; no extractable page body. No claim that individual layers were reviewed. |
| S27 | [Esri open access to federal geospatial data](https://www.esri.com/about/newsroom/announcements/esri-provides-open-access-to-key-federal-geospatial-data) | Official explanatory search text checked for the user-supplied NGDA catalogue. |
| S28 | [Living Atlas September 2021 announcement](https://www.esri.com/arcgis-blog/products/arcgis-living-atlas/announcements/arcgis-living-atlas-news-september-2021) | Official indexed text checked for federal-source caching, updates and export. |
| S29 | [Esri support for geospatial open standards](https://www.esri.com/arcgis-blog/products/arcgis/national-government/arcgis-and-geospatial-standards-support) | Official indexed text checked for service/access context. |
| S30 | [FGDC National Geospatial Data Assets](https://www.fgdc.gov/ngda) | Official indexed text checked for catalogue governance and source agencies. |
| S31 | [FGDC technical guidance](https://www.fgdc.gov/technical-guidance) | Official search text checked; relevant metadata guidance located, not all linked standards read. |
| S32 | [FGDC portfolio management](https://www.fgdc.gov/what-we-do/manage-federal-geospatial-resources/a-16-portfolio-management/index_html) | Official indexed text checked for data portfolio context. |
| S33 | [Official NGDA dataset list](https://catalog.data.gov/dataset/list-of-national-geospatial-data-assets-ngdas-portfolio-datasets-as-endorsed-by-the-federa) | Official catalogue search text checked; source identity and provenance routes. |
| S34 | [NOAA GIS and geospatial assets](https://www.noaa.gov/data/gis) | Official indexed text checked for elevation, coastal, bathymetric and imagery sources. |

Do not treat a catalogue's reputation as blanket qualification of its contents. For each selected layer, inspect the originating agency, actual source resolution, effective resolution, datum, acquisition date, processing, voids, access/licence and geographic representativeness. A rendered basemap is not automatically raw scientific elevation data. ETOPO remains useful for broad context and matched large-scale comparison; finer data are needed where its effective resolution cannot resolve the target features.

## Audit the actual update

Inspect the versioned additions under `v3_new_world/modeling/scripts`:

- `_s12_patchers/make_earth_reference_lifecycle_v1.py`, `s13_complete_v6.py` and `c1_s12_medium_chain_v43.py`.
- `_scratch/earth_reference_lifecycle_check_20261031.py`.
- `_s12_patchers/make_etopo_windows_v2.py` and `c1_etopo_windows_v2.py`.
- Their frozen parents, the active runner/profile selection, `cearoi_carve_families_v2.py`, `l3_plains_stage_v16.py`, relevant mountain/glacial/seam/interior/coastal producers, and the existing ETOPO acquisition/comparison code.

The new taxonomy contains 24 major classes and 133 subclass entries. Treat that as a proposed inventory, not proof of complete geomorphological coverage, qualified datasets or implemented physical solvers. Test overlaps, missing types, mixed landscapes, scale dependence and registration of future subclasses. Separate terrain class, geological setting and process history rather than conflating them.

Trace a real shaping command from selected profile through input signatures, pre-comparison, actual producer, saved-array readback, post-comparison, COMPLETE and reuse. Check every entry path, not just the helper in isolation. Verify that the new runner is selected when appropriate and that legacy/historical launchers cannot be mistaken for compliant future execution. Preserve frozen files; identify any necessary versioned change rather than editing provenance-bound code.

Test absent contracts, unknown/broad classes, omitted affected subclasses, five or thirteen examples, duplicate geography under different names, duplicate DEM contents, unsuitable resolution, missing independent geographic imagery, invalid datum/extent, altered evidence, incorrect inputs/outputs, incorrect command binding, changed evidence on reuse and partial/interrupted writes. Test the actual content of the family inventory and reuse ledger. Boolean fields such as `high_fidelity_reviewed`, `coverage_reviewed`, `visual_reviewed` and `morphology_pass` are assertions requiring supporting evidence, not scientific validation by themselves.

Confirm that the after-comparison can actually be produced through a bounded, reproducible workflow before COMPLETE. A runner that refuses every job because no comparator produces the required receipt is an admission barrier, not a finished terrain pipeline. Check how accepted historical outputs can be explicitly requalified without rewriting their original COMPLETE records. Do not quietly waive the reference requirement or retroactively mark them compliant.

Audit whether reference selection and actual seed adaptation are implemented, or merely required as metadata. Measure donor reuse across stages and regions, not only whether two subclass lists happen to be identical within one contract. Examine geographically distinct but adjacent/overlapping windows and duplicated products of the same terrain. Test transformed-seed provenance and spatial repetition without encouraging large arbitrary deformation that destroys geological realism.

## Diagnose why terrain detail was lost or never generated

Reproduce or falsify the existing observations. Separate proven code behavior, measured saved-array behavior, plausible mechanisms and unresolved hypotheses.

- The family module names real-world references, but Stage F appears to consume scalar recipe settings rather than Earth DEM structure. Trace the data flow to establish whether any donor geometry, drainage hierarchy or landform distribution reaches the shaping calculation.
- In `dissect`, `rel = acc / acc0`, selected channels have `rel >= 1`, and `clip(rel ** 0.35, 0, 1)` therefore saturates at 1 on selected channels. Verify the resulting depth dependence and what hierarchy remains through other terms. Do not claim this single expression explains every visual failure without measurements.
- Check pixel-based widths and 24-pixel recipe smoothing, unscaled distance transforms, anisotropic cell geometry, accumulation units and wavelength assumptions. Determine physical consequences on LP and other sheets. Distinguish clearly between intentionally physical-metric operations and those still expressed in pixels.
- Measure hierarchy, tributary density, branching, ridge/divide organization, valley-width variation, slope/curvature distributions, local relief, spectral/band structure and transition continuity. Use appropriate hydrological and geological context. More noise or greater RMS relief alone does not demonstrate success.
- Saved inset 6–15 km band relief was about 3.64 m incoming, 4.05 m after pre-relief, 5.35 m after carving and 5.38 m after final conservation/restore. Recheck support and computation before concluding that final restoration erased the detail; these measurements suggest it was already deficient earlier.
- The rejected depth-share pilot reached about 8.00 m versus the compared Appalachian value of 23.60 m, but reference mismatch and organization still matter. Do not promote either number into a universal plains threshold.
- The pilot changed 2,580,683 cells outside its parameter district and produced adjacent changes about −905.906/+898.932 m. Trace global routing, connected-component ordering, meander construction, receiver constraints and profile propagation. The exact operation responsible for those extremes has not yet been proven; retain that uncertainty until isolated.
- Do not confuse numeric district code 6, which selects the existing D09 quiet-veined-plain recipe, with semantic label D06 for Basin and Range. Audit joins using explicit identities, not similar-looking numbers.
- Inspect source fitting, mean restoration, caps, coarse-to-native resampling, seam grading and downstream replay for attenuation, saturation, artificial flattening, pits and changed receiving-water identity. Preserve the accepted source/core/bed rule and outlet while testing.

## Scientific process and reference qualification

For each affected subclass, require a justified geological and process model: tectonic setting, structure/lithology, climate and water, erosion/transport/deposition, sediment supply and sinks, relevant glacial/coastal/aeolian/karst/biological processes, boundary conditions, time and length scales, and resolution limits. Do not run every process everywhere. Check whether the model supports observed forms and network patterns rather than treating every landform as isotropic roughness.

Use at least six and no more than twelve qualified examples for each subclass under audit. Record where the bank is incomplete rather than padding it with unsuitable examples. Check datum, native/effective resolution, pixel registration, crop support, land cover, void/infill artifacts, source quality and scientific-image context. GLO-30 surface elevations can contain buildings and vegetation; these are not automatically geomorphic detail. ETOPO, DSM, bare-earth DTM, hydrography and imagery serve different evidentiary roles.

Compare native high-fidelity evidence and a version resampled to the actual model's physical support. Do not upsample coarse data and call it high fidelity. Show what genuine structure survives resampling. If required features cannot be resolved by the chosen output grid, identify the needed multiresolution change and its cost rather than substituting unresolved noise or claiming visual equivalence.

Use the Earth references as conditioned starting structure, then demonstrate adaptation to Cëaroi. Preserve authored primary divides, water bodies, receiving-water identities, passes, relief and coast constraints. Evaluate complete connected features and relevant neighboring terrain. Local parameter masks do not necessarily bound global routing effects. Detect hard seams, repeated donor fingerprints, artificial depressions, straight/periodic artifacts and collateral changes outside the intended region.

## Required audit output

1. An instruction-to-evidence matrix covering every author requirement, with exact code locations, input/receipt identities, source IDs and **PASS / PARTIAL / FAIL / UNTESTED**. Explain each status. Do not equate “code exists” with “requirement met.”
2. A source ledger covering all U and S entries, the ten acquisition URLs and every further relevant link followed. Record access outcome, relevant section/page, supported claim, limitations and implementation implication. Do not claim inaccessible material was read.
3. A classified diagnosis of the detail deficit with reproducible measurements and separated hypotheses. Report the earliest stage where required structure is absent or attenuated, and quantify subsequent changes where evidence permits.
4. A subclass/reference-bank coverage report, geographic diversity and reuse analysis, dataset-quality assessment and actual seed-data-flow audit. State plainly which banks, imagery, transformations and comparators are missing.
5. Adversarial results for pre/post evidence, real input/output binding, replay/reuse, source/hydrology preservation and negative cases. Explain what the existing synthetic checks do and do not establish.
6. Findings ranked by consequence, with specific fixes and meaningful qualification steps. Include any mismatch between active code, documentation and claims in the handoff.
7. A bounded correction plan identifying reused components, required code changes, reference acquisition, resource accounting and any approval-dependent changes. No more arbitrary amplitude-only pilots. Do not launch new terrain under this audit prompt.
8. A clear verdict on whether the update implements the author's process, merely establishes prerequisites, or still permits the old failure. Withhold visual success and final terrain approval until saved results demonstrably satisfy both morphology and prescribed geography/hydrology.

Write candidly. The purpose is to find and correct the persistent gap between Earth-level terrain organization and the generated result, not to defend previous work or manufacture a passing audit.

## Search discovery appendix

The following additional links appeared in the research search responses. They are included to preserve the complete discovery trail, **not as claims that their pages were opened, read, endorsed or used to support the implementation**. Some are tangential, duplicate product documentation, community questions or unsuitable references. Triage them for relevance; follow primary research and official providers where useful, and record which ones you actually read. Do not substitute an unreviewed search snippet or forum answer for scientific evidence. The U/S lists above identify the sources actually selected for examination and known failed retrievals.

- D001: [ETOPO 2022 15 Arc-Second Global Relief Model](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.dem%3Aetopo_2022) — search lead only.
- D002: [The World in Relief on ETOPO | News | National Centers for Environmental Information (NCEI)](https://www.ncei.noaa.gov/news/world-relief-etopo) — search lead only.
- D003: [NESDIS Science Report, 2022](https://repository.library.noaa.gov/view/noaa/50450/noaa_50450_DS1.pdf) — search lead only.
- D004: [KANSAS GEOLOGICAL SURVEY](https://www.kgs.ku.edu/Publications/OFR/1971/KGSOFR1971-5.pdf) — search lead only.
- D005: [ksne-poster-frnt_jc_v5.eps](https://store.usgs.gov/assets/MOD/StoreFiles/Ecoregion/21635_ne_ks_front.pdf) — search lead only.
- D006: [The Kansas Flint Hills](https://www.govinfo.gov/content/pkg/GOVPUB-I29-PURL-LPS89274/pdf/GOVPUB-I29-PURL-LPS89274.pdf) — search lead only.
- D007: [clawpack.github.com/tsunamidata.html at master · clawpack/clawpack.github.com · GitHub](https://github.com/clawpack/clawpack.github.com/blob/master/tsunamidata.html) — search lead only.
- D008: [The Earth Topography 2022 (ETOPO 2022) global DEM dataset](https://repository.library.noaa.gov/view/noaa/71027) — search lead only.
- D009: [pastclim source: R/download_etopo.R](https://rdrr.io/cran/pastclim/src/R/download_etopo.R) — search lead only.
- D010: [Index of /mgg/global/relief/ETOPO2022/data/15s/15s_surface_elev_gtif](https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/15s/15s_surface_elev_gtif/) — search lead only.
- D011: [ETOPO1 Bedrock relief model | Africa Knowledge Platform](https://africa-knowledge-platform.ec.europa.eu/dataset/etopo1-bedrock-relief-model) — search lead only.
- D012: [Overview of Water Resources in and Near](https://pubs.usgs.gov/wri/1996/4070/report.pdf) — search lead only.
- D013: [ETOPO 2022 (NOAA) · CC0](https://tmhsdigital.github.io/Free-Game-Dev-Assets/entry/etopo-2022/) — search lead only.
- D014: [ESSD - The Earth Topography 2022 (ETOPO 2022) global DEM dataset](https://doi.org/10.5194/ESSD-17-1835-2025) — search lead only.
- D015: [Global relief model](https://en.wikipedia.org/wiki/Global_relief_model) — search lead only.
- D016: [Dissected Till Plains](https://en.wikipedia.org/wiki/Dissected_Till_Plains) — search lead only.
- D017: [Earth DEM Data](https://www.reddit.com/r/QGIS/comments/15xg2ac) — search lead only.
- D018: [Elevation](https://en.wikipedia.org/wiki/Elevation) — search lead only.
- D019: [Digital elevation model](https://en.wikipedia.org/wiki/Digital_elevation_model) — search lead only.
- D020: [Terrain](https://en.wikipedia.org/wiki/Terrain) — search lead only.
- D021: [Loess Hills](https://en.wikipedia.org/wiki/Loess_Hills) — search lead only.
- D022: [Where can I download ETOPO1 files after ETOPO 2022 released?](https://www.reddit.com/r/NOAA/comments/14fbjya) — search lead only.
- D023: [(Removed)](https://www.reddit.com/r/gis/comments/1uok4z0/removed/) — search lead only.
- D024: [Positional Accuracy Assessment of Historical Google Earth Imagery](https://arxiv.org/abs/2205.01969) — search lead only.
- D025: [National Oceanic and Atmospheric Administration](https://www.reddit.com/r/opendirectories/comments/18vzmay) — search lead only.
- D026: [Episodic gullying and paleomonsoon cycles on the Chinese Loess Plateau | Quaternary Research | Cambridge Core](https://www.cambridge.org/core/journals/quaternary-research/article/abs/episodic-gullying-and-paleomonsoon-cycles-on-the-chinese-loess-plateau/998CE68626BC6D2657B89E2A29AEC5BD) — search lead only.
- D027: [Determining the influence of catchment area on intensity of gully erosion using high-resolution aerial imagery: A 40-year case study from the Loess Plateau, northern China - ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0016706118312230) — search lead only.
- D028: [Gully morphological characteristics and evolution in the compound water-wind erosion region of the Loess Plateau - ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0169555X26003521) — search lead only.
- D029: [ESSD - 25-year, quarterly land change maps of China's Loess Plateau reveal long-term and substantial water-induced soil erosion mitigation](https://essd.copernicus.org/articles/18/3303/2026/essd-18-3303-2026.html) — search lead only.
- D030: [Humans can rebuild severely eroded resilience: Demo with millennia-long records in China's Loess Plateau | PNAS Nexus | Oxford Academic](https://academic.oup.com/pnasnexus/article/5/5/pgag127/8654692) — search lead only.
- D031: [Principal aquifers in England and Wales | Aquifer, shale and clay maps | Aquifers and shales | Groundwater | Our research | British Geological Survey (BGS)](https://www2.bgs.ac.uk/groundwater/shaleGas/aquifersAndShales/maps/aquifers/Chalk.html) — search lead only.
- D032: [Drainage evolution in south-central Africa since the breakup of Gondwana | South African Journal of Geology | GeoScienceWorld](https://pubs.geoscienceworld.org/gssa/sajg/article-abstract/104/1/47/121824/Drainage-evolution-in-south-central-Africa-since?redirectedFrom=fulltext) — search lead only.
- D033: [Research on Visual Interpretation and Spatial Distribution Pattern of the Erosion Gully in Luoyugou Watershed of China | Zhang | Environment and Natural Resources Research | CCSE](https://ccsenet.org/journal/index.php/enrr/article/view/0/39874) — search lead only.
- D034: [Reframing gullies as recharge zones in dryland landscapes of the Loess Plateau, China](https://egusphere.copernicus.org/preprints/2025/egusphere-2025-4065/egusphere-2025-4065-ATC2.pdf) — search lead only.
- D035: [Ephemeral gully development in the hilly and gully region of China's loess plateau - the UWA Profiles and Research Repository](https://research-repository.uwa.edu.au/en/publications/ephemeral-gully-development-in-the-hilly-and-gully-region-of-chin/) — search lead only.
- D036: [Soil moisture decline in China’s monsoon loess critical zone: More a result of land-use conversion than climate change](https://www.pnas.org/doi/pdf/10.1073/pnas.2322127121) — search lead only.
- D037: [EGU2020, Sharing Geoscience Online](https://presentations.copernicus.org/EGU2020/EGU2020-2041_presentation.pdf) — search lead only.
- D038: [Figure 2. Location of the Loess Plateau and its normalized difference vegetation index (NDVI) trend from 2000 to 2015.](https://esd.copernicus.org/articles/13/795/2022/esd-13-795-2022.pdf) — search lead only.
- D039: [National Aeronautics and](https://www.nasa.gov/wp-content/uploads/2021/06/703154main_earth_art-ebook.pdf) — search lead only.
- D040: [THE LANDSCAPE OF BRITAIN](https://s3-euw1-ap-pe-df-pch-content-store-p.s3.eu-west-1.amazonaws.com/9780203444115/f906d139-55e0-4ddf-a560-f00093cf3001/relatedobjects/preview.pdf) — search lead only. The returned preview URL contained temporary signing credentials; those query parameters are omitted. The unsigned path is retained for identification, not guaranteed download access. A subsequent [candidate publisher DOI](https://doi.org/10.4324/9780203444115) access check failed; publication identity/full text remain unverified.
- D041: [Loess Plateau](https://en.wikipedia.org/wiki/Loess_Plateau) — search lead only.
- D042: [Water Erosion Prediction Project (WEPP)](https://www.usf.edu/engineering/cee/faculty-projects/gaim-wbmp/model-library/wepp.aspx) — search lead only.
- D043: [<visual_element id="e1">](https://www.srs.fs.usda.gov/pubs/gtr/gtr_srs234.pdf) — search lead only.
- D044: [MODELING POTENTIAL EROSION DIFFERENCES OF SMALL](https://www.srs.fs.usda.gov/pubs/gtr/gtr_srs234/gtr_srs234-32.pdf) — search lead only.
- D045: [Project : USDA ARS](https://www.ars.usda.gov/research/project/?accnNo=441760&fy=2025) — search lead only.
- D046: [WEPP](https://wepp.cloud/weppcloud/usersum/doc/usersum.weppcloud.models.wepp) — search lead only.
- D047: [Windows WEPP User Summary 2024](https://wepp.cloud/weppcloud/usersum/doc/usersum.weppcloud.wepp_usersum_2024) — search lead only.
- D048: [WEPP Model Documentation : USDA ARS](https://www.ars.usda.gov/midwest-area/west-lafayette-in/national-soil-erosion-research/docs/wepp/wepp-model-documentation/) — search lead only.
- D049: [WEPP Model](https://wepp.cloud/weppcloud/usersum/doc/usersum.weppcloud.wepp_model) — search lead only.
- D050: [WEPP FAQ: | ui-weppcloud](https://doc.wepp.cloud/FAQ.html) — search lead only.
- D051: [2  The WEPP Model and Its Applicability for Predic](https://www.tucson.ars.ag.gov/unit/publications/pdffiles/1049.pdf) — search lead only.
- D052: [User Guide](https://wepp.cloud/weppcloud/usersum/doc/usersum.weppcloud.user_guide) — search lead only.
- D053: [WEPP version 95.x user summary](https://www.ars.usda.gov/ARSUserFiles/50201000/WEPP/usersum2024.pdf) — search lead only.
- D054: [Soil Erosion and Conservation 245](https://infosys.ars.usda.gov/WindErosion/publications/Andrew_pdf/02-181-B.pdf) — search lead only.
- D055: [Physiographic regions of the United States](https://en.wikipedia.org/wiki/Physiographic_regions_of_the_United_States) — search lead only.
- D056: [Geography of the United States](https://en.wikipedia.org/wiki/Geography_of_the_United_States) — search lead only.
- D057: [WEPP](https://en.wikipedia.org/wiki/WEPP) — search lead only.
- D058: [List of physiographic regions](https://en.wikipedia.org/wiki/List_of_physiographic_regions) — search lead only.
- D059: [Soil erosion](https://en.wikipedia.org/wiki/Soil_erosion) — search lead only.
- D060: [Universal Soil Loss Equation](https://en.wikipedia.org/wiki/Universal_Soil_Loss_Equation) — search lead only.
- D061: [Data source: USGS 3DEP DEMs (onshore US terrain) — dynamic image service + staged tiles · Issue #933 · vamseeachanta/worldenergydata · GitHub](https://github.com/vamseeachanta/worldenergydata/issues/933) — search lead only.
- D062: [3. Sharing Strategy for Static Legacy ADF Types — ADF Auxiliary Data](https://cpm.pages.eopf.copernicus.eu/adf-auxiliary-data-file/main/adfs/sharing-static.html) — search lead only.
- D063: [Frequently Asked Questions – Documentation](https://documentation.dataspace.copernicus.eu/FAQ.html) — search lead only.
- D064: [3D Elevation Program | U.S. Geological Survey](https://www.usgs.gov/3d-elevation-program) — search lead only.
- D065: [Cannot download CopDEM COG from s3 anymore - S3 Access - Copernicus Data Space Ecosystem | Community forum](https://forum.dataspace.copernicus.eu/t/cannot-download-copdem-cog-from-s3-anymore/5520) — search lead only.
- D066: [Copernicus DEM global digital surface model, 30 m and 90 m — Data Hub](https://cgiar-climate-data-hub.github.io/catalog/copernicus-dem/) — search lead only.
- D067: [Sen2Cor_Quick_Guide_v_2_1_0](https://step.esa.int/thirdparties/sen2cor/2.12.0/docs/Sen2Cor_Quick_Guide_V_2_1_0.pdf) — search lead only.
- D068: [Sen2Cor 2.12.03 Configuration and User Manual](https://step.esa.int/thirdparties/sen2cor/2.12.0/docs/OMPC.TPZG.SUM.002%20-%20i1r0%20-%20Sen2Cor%202.12.03%20Configuration%20and%20User%20Manual.pdf) — search lead only.
- D069: [PowerPoint Presentation](https://rockyweb.usgs.gov/outgoing/CRitmiller/NGIS/NGIS%20presentation%20April%202024.pdf) — search lead only.
- D070: [PowerPoint Presentation](https://nsgic.org/wp-content/uploads/2024/07/3DEPJune2022Slides-compressed.pdf) — search lead only.
- D071: [Copernicus Contributing Mission Activity: Data access Portfolio (DAP)](https://s3.waw3-1.cloudferro.com/swift/v1/portal_uploads_prod/DAPReleasePhase2_V3.1_2024_Latest.pdf) — search lead only.
- D072: [CopernicusDEM: Copernicus Digital Elevation Models](https://mlampros.r-universe.dev/CopernicusDEM/CopernicusDEM.pdf) — search lead only.
- D073: [USGS 3DEP service requesting LERC format?](https://www.reddit.com/r/gis/comments/jr3kdj) — search lead only.
- D074: [(Removed)](https://www.reddit.com/r/gis/comments/yb6l5i/removed/) — search lead only.
- D075: [How do I download data from USGS?](https://www.reddit.com/r/QGIS/comments/mjzm4u) — search lead only.
- D076: [Are there any free DEMs covering North Africa with a resolution higher than 30m?](https://www.reddit.com/r/gis/comments/12a3e98) — search lead only.
- D077: [Where to find elevation data files for the Appalachian Trail](https://www.reddit.com/r/gis/comments/1h5tq1o) — search lead only.
- D078: [Looking for US elevation data](https://www.reddit.com/r/gis/comments/12pw89i) — search lead only.
- D079: [UgCS Map Server](https://www.reddit.com/r/UAVmapping/comments/xk8ubr) — search lead only.
- D080: [Are you able to export topographic lines as vectors instead of images?](https://www.reddit.com/r/gis/comments/pxikbc) — search lead only.
- D081: [Having trouble loading USGS base maps into Qgis](https://www.reddit.com/r/QGIS/comments/17btpel) — search lead only.
- D082: [Copernicus Digital Elevation Model (DEM) - Registry of Open Data on AWS](https://diw9s4r18eiyi.cloudfront.net/copernicus-dem/) — search lead only.
- D083: [open-meteo/docs/downloading-datasets.md at main · open-meteo/open-meteo · GitHub](https://github.com/open-meteo/open-meteo/blob/main/docs/downloading-datasets.md) — search lead only.
- D084: [pyroSAR Documentation](https://pyrosar.readthedocs.io/_/downloads/en/v0.30.1/pdf/) — search lead only.
- D085: [open-data-registry/datasets/copernicus-dem.yaml at main · awslabs/open-data-registry · GitHub](https://github.com/awslabs/open-data-registry/blob/main/datasets/copernicus-dem.yaml) — search lead only.
- D086: [pyroSAR Documentation](https://pyrosar.readthedocs.io/_/downloads/en/v0.29.0/pdf/) — search lead only.
- D087: [pyroSAR Documentation](https://pyrosar.readthedocs.io/_/downloads/en/v0.15.0/pdf/) — search lead only.
- D088: [stactools-cop-dem/README.md at main · DLR-terrabyte/stactools-cop-dem · GitHub](https://github.com/DLR-terrabyte/stactools-cop-dem/blob/main/README.md) — search lead only.
- D089: [Copernicus DEM: built-in path applies EGM96, while the data is EGM2008 - Problem Reports - STEP Forum](https://forum.step.esa.int/t/copernicus-dem-built-in-path-applies-egm96-while-the-data-is-egm2008/46041) — search lead only.
- D090: [GitHub - stactools-packages/cop-dem: stactools package for working with Copernicus DEM data · GitHub](https://github.com/stactools-packages/cop-dem) — search lead only.
- D091: [CopernicusDEM: Copernicus Digital Elevation Models](https://mirror.math.princeton.edu/pub/CRAN/web/packages/CopernicusDEM/CopernicusDEM.pdf) — search lead only.
- D092: [Digital Elevation Model (DEM) Data – Documentation](https://documentation.v1.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM.html) — search lead only.
- D093: [Open dataset: per-location terrain + geoid for computing AGL from ADS-B (H3/Parquet)](https://www.reddit.com/r/ADSB/comments/1tvxrjg/open_dataset_perlocation_terrain_geoid_for/) — search lead only.
- D094: [Copernicus Digital Elevation Model](https://de.wikipedia.org/wiki/Copernicus_Digital_Elevation_Model) — search lead only.
- D095: [Esri World Elevation Terrain layer](https://www.reddit.com/r/gis/comments/1s9ko3v/esri_world_elevation_terrain_layer/) — search lead only.
- D096: [GNIS - Populated Places - Overview](https://www.arcgis.com/home/item.html?id=c839ecf831424e25bae5c91b6d3a86a4&sublayer=2) — search lead only.
- D097: [How FAIR are the UK's National geospatial data assets? - GOV.UK](https://www.gov.uk/government/publications/how-fair-are-the-uks-geospatial-assets) — search lead only.
- D098: [What's New with ArcGIS Online](https://www.esri.com/content/dam/esrisites/en-us/events/conferences/2022/gis-sw/whats-new-with-arcgis-online-and-living-atlas.pdf) — search lead only.
- D099: [Southern Africa Esri UC 2025](https://www.esri-southafrica.com/wp-content/uploads/2025/12/Unpacking_the_ArcGIS_Platform.pdf) — search lead only.
- D100: [How FAIR are the UK's national geospatial data assets? - Assessment of the UK's National Geospatial Data](https://assets.publishing.service.gov.uk/media/62029959e90e077f6ffa5dc1/How_FAIR_are_the_UK_s_national_geospatial_data_assets.pdf) — search lead only.
- D101: [NSDI | About — Federal Geographic Data Committee](https://www.fgdc.gov/nsdi/nsdi_about) — search lead only.
- D102: [DoS Geospatial Data Strategy - Signed](https://2021-2025.state.gov/wp-content/uploads/2021/09/DoS-Geospatial-Data-Strategy_Digital-Version_Accessible-9162021-with-Signature-page_Accessible-9222021.pdf) — search lead only.
- D103: [Temas de datos fundamentales](https://architecture.arcgis.com/es/pdf/technical-papers/evolving-sdi.pdf) — search lead only.

## Repair plan continuation sources and audit extension

Also audit `ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md` and its resolution diagnosis. These are a proposed mechanism and measured read-only evidence, not a repaired terrain result. Test the fine/coarse interface, survival of fine detail into eventual downstream products, exact domain/support selection and actual pre/post evidence production.

- [Zhou and colleagues Terrain Synthesis from Digital Elevation Models](https://www.howardzzh.com/research/terrain/doc/terrain_TVCG2007_lowres.pdf): relevant introduction/method outline read. Feature-aware DEM synthesis is a design lead; the paper explicitly does not establish geological accuracy, and direct patch copying conflicts with the author's rule.
- [Génevaux and colleagues hydrology-based terrain PDF](https://cs.purdue.edu/homes/bbenes/papers/Genevaux13ToG.pdf): located, then full-text fetch timed out. Search abstract is not proof that an equation is suitable.
- [USGS Iwahashi–Pike topographic classification summary](https://www.usgs.gov/publications/automated-classifications-topography-dems-unsupervised-nested-means-algorithm-and-a): official summary read. Slope, convexity and texture can inform classification; unsupervised categories require empirical interpretation.
- The Copernicus layout documentation and both Kansas Geological Survey sources already listed above were reopened and their relevant sections read for the resolution/process plan.

Additional search leads returned during this continuation (not opened unless explicitly identified above):
- [Terrain generation using procedural models based on hydrology](https://www.cs.purdue.edu/cgvlab/www/resources/papers/Genevaux-ACM_Trans_Graph-2013-Terrain_Generation_Using_Procedural_Models_Based_on_Hydrology.pdf) — search lead only.
- [Terrain Generation Using Procedural Models Based on Hydrology (Publication) | CGVLab](https://www.cs.purdue.edu/cgvlab/www/publications/Genevaux13ToG/) — search lead only.
- [Terrain Generation Using Procedural Models Based on Hydrology | Adrien Peytavie](https://perso.liris.cnrs.fr/apeytavi/website/publication/hal-01339224/) — search lead only.
- [Terrain Synthesis from Digital Elevation Models | OpenAlex](https://openalex.org/works/W2110610472) — search lead only.
- [(PDF) Terrain generation using procedural models based on hydrology](https://www.researchgate.net/publication/248703095_Terrain_Generation_Using_Procedural_Models_Based_on_Hydrology) — search lead only.
- [Terrain synthesis from digital elevation models - Illinois Experts](https://experts.illinois.edu/en/publications/terrain-synthesis-from-digital-elevation-models/) — search lead only.
- [dblp: Jean-David Génevaux](https://dblp.org/pid/12/8414.html) — search lead only.
- [Eric Galin](https://perso.liris.cnrs.fr/eric.galin/articles.html) — search lead only.
- [Bibliographies: 'Procedural Terrain Generation' – Grafiati](https://www.grafiati.com/en/literature-selections/procedural-terrain-generation/) — search lead only.
- [GitHub - bmelaiths/terrainHydrology: Terrain Generation inspired by the 2013 paper Terrain Generation Using Procedural Models Based on Hydrology · GitHub](https://github.com/bmelaiths/terrainHydrology) — search lead only.
- [SIGGRAPH 2013 - Terrain Generation using Procedural Models based on Hydrology - YouTube](https://www.youtube.com/watch?v=JCsj0v-wmIM) — search lead only.
- [Scale issues in digital terrain analysis and terrain modeling](https://www.dlyj.ac.cn/EN/abstract/article/1000-0585/8504) — search lead only.
- [A Practical Terrain Generation Method Using Sketch Map and Simple Parameters](https://www.jstage.jst.go.jp/article/transinf/E96.D/8/E96.D_1836/_article) — search lead only.
- [Integrating hydrology-based map generation in a voxel engine](https://www.reddit.com/r/proceduralgeneration/comments/hw29md) — search lead only.
- [SIGGRAPH 2013 procedural terrain generation based on hydrology](https://www.reddit.com/r/proceduralgeneration/comments/1ck9zwp) — search lead only.
- [Génération procédurale](https://fr.wikipedia.org/wiki/G%C3%A9n%C3%A9ration_proc%C3%A9durale) — search lead only.
- [An Automatic Digital Terrain Generation Technique for Terrestrial Sensing and Virtual Reality Applications](https://arxiv.org/abs/1910.04944) — search lead only.
- [A step towards procedural terrain generation with GANs](https://arxiv.org/abs/1707.03383) — search lead only.
- [Getting Started in Procedural-Generation](https://www.reddit.com/r/proceduralgeneration/comments/drc96v) — search lead only.
- [Procedural noise function for terrains with coherent hydrology](https://www.reddit.com/r/proceduralgeneration/comments/ymwadh/procedural_noise_function_for_terrains_with/) — search lead only.


## Audit follow-up and author resolution decision, 31 October

Read the supplied audit `consulting - claude/2026-10-31_earth_reference_terrain_update_audit.md` and its `2026-10-31_earth_reference_audit/SOURCES.md`, then the maintainer response `ChatGPT/world_model/LP_EARTH_AUDIT_RESPONSE_2026-10-31.md` and the revised repair plan. Preserve the source links above and verify actual reading depth; discovery/search leads are not reviewed scientific evidence. Reaudit every F1–F10 disposition against code and saved bytes. Runner v44 is only a pre-compute mitigation, not proof of functional comparison or legacy/direct admission. The author approved image cap 18 and actual retained 250 m terrain/map data with increased compute/storage. Do not recommend rendering-only fine detail as satisfaction of this requirement. Audit fine-grid physical metrics, source ownership, tile boundaries/halos, drainage context, deterministic recovery and preservation through downstream/GIS export. 250 m spacing alone does not establish morphology: actual adapted Earth seeds and per-subclass scientific comparisons remain required. Check the sigma-versus-wavelength measurement qualification, native-versus-matched slopes, weighted-versus-geometric accumulation and the measured 13.69 GiB full-LP single-field area equivalent. Do not import unsupported channel-density thresholds, automatic PixelIsPoint half-cell shifts, exact Earth copies or arbitrary similarity percentages. No 250 m terrain run has yet been qualified or accepted.


## Fine-GIS source revision and executed repair evidence

**Session-primer continuation:** read the appended 31 October results in `LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md`: anchors v4 / completion v9 / runner v47, 20 checks, real USGS PixelIsArea comparisons, retained CP1252-startup failure and a full-frame raw catchment too large for the 3-million-cell pilot. Reaudit actual geometry and same-source null arrays; this does not close qualified banks, scientific imagery, production admission/completion or fine terrain generation. Added checked links: [GDAL RFC33](https://gdal.org/en/stable/development/rfc/rfc33_gtiff_pixelispoint.html) read; [OGC GeoTIFF HTML](https://docs.ogc.org/is/19-008r4/19-008r4.html) direct timeout/indexed excerpts only; [alternate OGC file](https://portal.ogc.org/files/83583) returned 404; [USGS raster-type guidance](https://www.usgs.gov/ngp-standards-and-specifications/gtrastertypegeokey-requirement) indexed official text checked. These statuses are not full-paper/data qualification. The already listed USGS service metadata was reopened.

Author: “Remove expectations around etopo, use fine Gis data from various sources instead.” Audit against fine-resolution GIS from multiple independent acquisition lineages. ETOPO links/measurements elsewhere in this prompt are historical evidence only, not required seed/comparator/acceptance targets. Retain 6–12 geographically varied examples per subclass; duplicate sites across providers are cross-source checks, not new geographic examples.

Read `ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md`. Recheck the class-10-versus-class-12 correction, actual raster registration, unresolved sub-grid metrics, provider/lineage diversity and all remaining open production gates. The comparator is read-only and no new terrain has been produced.

- [1: checked source/request](https://copernicus-dem-30m.s3.amazonaws.com/readme.html) — Read: source DSM limitations and point-grid conventions; not sole-bank qualification.
- [2: checked source/request](https://www.usgs.gov/publications/automated-classifications-topography-dems-unsupervised-nested-means-algorithm-and-a) — Read official summary: geometric classes require empirical interpretation.
- [3: checked source/request](https://www.usgs.gov/3d-elevation-program/about-3dep-products-services) — Official source located; full-page retrieval timed out in this continuation. Use retained service/catalogue evidence for actual acquired data.
- [4: checked source/request](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer?f=pjson) — Actual acquisition request; response retained in fine_gis_raw.zip.
- [5: checked source/request](https://developers.arcgis.com/rest/services-reference/enterprise/export-image/) — Read export parameters, registration/extent and pixel-type controls.
- [6: checked source/request](https://geoservices.ign.fr/rgealti) — Followed redirect; no readable body. Dataset discovery lead, not reviewed local source data.
- [7: checked source/request](https://cartes.gouv.fr/rechercher-une-donnee/dataset/IGNF_RGE-ALTI?redirected_from=geoservices.ign.fr) — Redirect target; local data not acquired.
- [8: checked source/request](https://www.gub.uy/infraestructura-datos-espaciales/) — Read official portal and links; specific MDT product not yet qualified.
- [9: checked source/request](https://www.eorc.jaxa.jp/ALOS/en/dataset/aw3d30/) — Official discovery result; version information in returned English result is old. Do not adopt a version or claim data downloaded.
- [10: checked source/request](https://naip.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer?f=pjson) — Retrieval unavailable in web tool; no imagery acquired or qualified.
- [11: checked source/request](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/query?where=Category%3D1&geometry=-96.84473995885213%2C38.230203696209365%2C-96.15526004114787%2C38.769796303790635&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=Name%2CMinPS%2CMaxPS%2CLowPS%2CHighPS%2CProductName&returnGeometry=false&f=json) — Actual acquisition request; response retained in fine_gis_raw.zip.
- [12: checked source/request](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage?bbox=-96.84473995885213%2C38.230203696209365%2C-96.15526004114787%2C38.769796303790635&bboxSR=4326&imageSR=4326&size=4096%2C4096&format=tiff&pixelType=F32&interpolation=RSP_BilinearInterpolation&renderingRule=%7B%22rasterFunction%22%3A%22None%22%7D&adjustAspectRatio=false&f=json) — Actual acquisition request; response retained in fine_gis_raw.zip.
- [13: checked source/request](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/query?where=Category%3D1&geometry=-100.84964710767267%2C39.230203696209365%2C-100.15035289232733%2C39.769796303790635&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=Name%2CMinPS%2CMaxPS%2CLowPS%2CHighPS%2CProductName&returnGeometry=false&f=json) — Actual acquisition request; response retained in fine_gis_raw.zip.
- [14: checked source/request](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage?bbox=-100.84964710767267%2C39.230203696209365%2C-100.15035289232733%2C39.769796303790635&bboxSR=4326&imageSR=4326&size=4096%2C4096&format=tiff&pixelType=F32&interpolation=RSP_BilinearInterpolation&renderingRule=%7B%22rasterFunction%22%3A%22None%22%7D&adjustAspectRatio=false&f=json) — Actual acquisition request; response retained in fine_gis_raw.zip.
- [15: checked source/request](https://elevation.nationalmap.gov/arcgis/rest/directories/elevation_output/3DEPElevation_ImageServer/_ags_f9affb77_6019_45a0_8c05_073bb15970df.tif) — Actual public temporary GeoTIFF download URL; preserved bytes/hash, URL may expire.
- [16: checked source/request](https://elevation.nationalmap.gov/arcgis/rest/directories/elevation_output/3DEPElevation_ImageServer/_ags_91732565_8185_493e_af9e_107920c71a99.tif) — Actual public temporary GeoTIFF download URL; preserved bytes/hash, URL may expire.

## Approved continuation: additional source register and audit instructions

Audit the consolidated source/domain/code record in `ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md`. Do not promote the 16 discovery locations to a qualified subclass bank. Inspect raw source bytes and saved scientific images; opaque PNG coverage is not cloud/artifact qualification. Check the source-locked Kansas USGS item separately from the older multiresolution mosaic. Confirm that the same place from two providers counts once geographically. Confirm that source-derived fine relief survives downsampling before promising fidelity at 250 m. The finer-retained-resolution question is pending author disposition; no new resolution has been adopted.

Read/opened primary sources this continuation (depth and limitations):

- https://nasa-gibs.github.io/gibs-api-docs/access-basics/ — service/request documentation read.
- https://nasa-gibs.github.io/gibs-api-docs/python-usage/ — usage lead consulted; existing acquisition line retained.
- https://gibs.earthdata.nasa.gov/layer-metadata/v1.0/Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual.json — actual metadata retained and parsed; underlying GWELDYR031, 30 m, scientific visualization.
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetCapabilities&VERSION=1.1.1 — actual XML retained and parsed, explicit epoch domain. Web XML rendering limitations did not prevent bounded acquisition.
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi — exact individual GetMap requests are in the raw acquisition manifests, not inferred from this base URL.
- https://lpdaac.usgs.gov/documents/2085/GWELD_ATBD_V32.pdf — overview/contents reviewed, not full algorithm verification; v3.2 is not the actual GIBS v031 product.
- https://www.kgs.ku.edu/Publications/Bulletins/99/07_drain.html — regional drainage/erosional and alluvial surface discussion read, not exact-crop lithological certification.
- https://www.kgs.ku.edu/Physio/osage.html — cuesta and alternating-rock landscape discussion read; exact Kansas crop match unproven.
- https://ceregeo.github.io/Ceregeo/pages/carta_suelos/ — official academic soil-map landing read; map data not acquired.
- https://cartes.gouv.fr/aide/fr/guides-utilisateur/utiliser-les-services-de-la-geoplateforme/calcul-altimetrique/ — official IGN altimetry API documentation read (source/accuracy reporting, limits and missing-value semantics). No IGN elevations acquired yet.
- https://data.geopf.fr/altimetrie/resources/ign_rge_alti_wld — resource identifier from that documentation; not an acquired local DTM.
- https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/elevation.json — documented point-elevation endpoint, not executed.
- https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/query?objectIds=4771&outFields=*&returnGeometry=true&outSR=4326&f=json — actual successful retained catalogue response despite web-view failure. Dataset n39w097, NAVD88, native 1/3 arcsecond. Footprint/date/source fields remain in raw ZIP.
- https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n39w097/USGS_13_n39w097.tif — provider source URL from retained item; source-locked service export acquired, not this full direct TIFF.

Opened but retrieval failed or only indexed excerpts available (do not cite as fully read):

- https://www.usgs.gov/faqs/what-projection-horizontal-datum-vertical-datum-and-resolution-a-usgs-digital-elevation-model — indexed excerpt; direct timeout.
- https://www.usgs.gov/3d-elevation-program/about-3dep-products-services — indexed excerpt; direct timeout.
- https://geoportal.lneg.pt/download/maps/50k/news/44-A.pdf — indexed geomorphology excerpt; direct retrieval exceeded tool size (17.58 MB).
- https://www.gub.uy/ministerio-ambiente/sites/ministerio-ambiente/files/documentos/publicaciones/Pan%20Nacional%20de%20Aguas%20%281-79%29.pdf — indexed geological/topographic section; direct timeout.
- https://www.geoportail-urbanisme.gouv.fr/api/document/82002eff29a87d08d4fec85460bc21e0/download-file/200067130_rapport_1_20161212_C.pdf — indexed Puisaye context; direct 404.
- https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/query?where=Name%3D%27n33w083%27&outFields=OBJECTID%2CName%2CLowPS%2CVerticalDatum%2CDEM_Type%2CResolution_X%2CResolution_Y%2CURL%2CMetadata&returnGeometry=false&f=pjson — web request unavailable; no Georgia USGS source acquisition.

Additional followed/search leads (not qualified datasets or fully read papers):

- https://viale.gob.ar/wp-content/uploads/2022/03/EsIA-Ampliacion-Red-de-Gas-Natural-Viale-INSU-SERV-SRL.pdf
- https://ide-fcyt.github.io/IDE-FCyT/pages/carta_de_suelos/
- https://www.argentina.gob.ar/node/150703
- https://revista.geologica.org.ar/raga/article/view/1407
- https://www.lneg.pt/area/geologia-e-recursos-geologicos/geoinformacao/geoportal/
- https://infoterre.brgm.fr/page/geoservices-ogc
- https://run.unl.pt/bitstream/10362/11882/1/Santos_2013.pdf
- https://ferreiradoalentejo.pt/wp-content/uploads/2020/10/VOLUME-II.-O-CONHECIMENTO-BIOF%C3%8DSICO-E-O-ORDENAMENTO-DO-TERRIT%C3%93RIO_DP.pdf
- https://pubs.usgs.gov/tm/11b9/tm11B9.pdf
- https://www.data.gouv.fr/datasets/rge-alti-r
- https://cartes.gouv.fr/aide/fr/partenaires/ign/observations-regulieres-territoire/relief/rge-alti/
- https://www.data.gouv.fr/dataservices/api-geoplateforme-calcul-altimetrique
- https://gis.utah.gov/products/sgid/elevation/usgs-3d-elevation-program/
- https://www.kgs.ku.edu/Publications/KR/kr_geol.html
- https://geokansas.ku.edu/physiographic-regions
- https://www.kgs.ku.edu/Publications/OFR/2016/OFR16_01/index.html
- https://kgs.ku.edu/generalized-physiographic-map-kansas
- https://infoterre.brgm.fr/rapports/RP-64002-FR.pdf
- https://sigessn.brgm.fr/spip.php?article323=
- https://pubs.usgs.gov/wri/1996/4179/report.pdf
- https://water.usgs.gov/nawqa-only/aq/pa_internal/nacp/hydrogeologicframework.html
- https://ngmdb.usgs.gov/docs/pamphlets/2416_t.pdf
- https://ga.water.usgs.gov/www2/projects/coastal/wrir_01_4107.pdf

The exact Copernicus TIFF URLs, GIBS image requests, USGS export requests and returned service hrefs are retained in these manifests beneath `ChatGPT/world_model/evidence/LP_R04_20261025/`: `earth_plains_discovery_20261031/manifest.json`, `earth_plains_discovery_20261031_r2/manifest.json`, `scientific_imagery_20261031/manifest.json` (failed), `scientific_imagery_20261031_r2/manifest.json`, `source_qualification_acquisition_20261031/imagery/manifest.json` and `source_qualification_acquisition_20261031/gis/manifest.json`. Audit them as part of this link register; raw retained metadata is authoritative over mutable endpoint contents.

### Exact retained acquisition request URLs

These requests are retained-byte acquisition provenance, not additional scientific reading. Transient service-download URLs may expire; use the hashed raw archive.
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N26_00_E080_00_DEM/Copernicus_DSM_COG_10_N26_00_E080_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N32_00_W083_00_DEM/Copernicus_DSM_COG_10_N32_00_W083_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E108_00_DEM/Copernicus_DSM_COG_10_N35_00_E108_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N38_00_W008_00_DEM/Copernicus_DSM_COG_10_N38_00_W008_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N38_00_W097_00_DEM/Copernicus_DSM_COG_10_N38_00_W097_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N39_00_W101_00_DEM/Copernicus_DSM_COG_10_N39_00_W101_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N40_00_W097_00_DEM/Copernicus_DSM_COG_10_N40_00_W097_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N47_00_E003_00_DEM/Copernicus_DSM_COG_10_N47_00_E003_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N48_00_E002_00_DEM/Copernicus_DSM_COG_10_N48_00_E002_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N52_00_E019_00_DEM/Copernicus_DSM_COG_10_N52_00_E019_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S21_00_W050_00_DEM/Copernicus_DSM_COG_10_S21_00_W050_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S27_00_E027_00_DEM/Copernicus_DSM_COG_10_S27_00_E027_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S33_00_W060_00_DEM/Copernicus_DSM_COG_10_S33_00_W060_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S34_00_W057_00_DEM/Copernicus_DSM_COG_10_S34_00_W057_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S34_00_W061_00_DEM/Copernicus_DSM_COG_10_S34_00_W061_00_DEM.tif
- https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S35_00_E019_00_DEM/Copernicus_DSM_COG_10_S35_00_E019_00_DEM.tif
- https://elevation.nationalmap.gov/arcgis/rest/directories/elevation_output/3DEPElevation_ImageServer/_ags_c1d5cdb6_d568_4a70_8097_43ba18ffe882.tif
- https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer?f=pjson
- https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage?bbox=-96.84473995885213%2C38.230203696209365%2C-96.15526004114787%2C38.769796303790635&bboxSR=4326&imageSR=4326&size=4096%2C4096&format=tiff&pixelType=F32&interpolation=RSP_BilinearInterpolation&renderingRule=%7B%22rasterFunction%22%3A%22None%22%7D&adjustAspectRatio=false&f=json&mosaicRule=%7B%22mosaicMethod%22%3A%22esriMosaicLockRaster%22%2C%22lockRasterIds%22%3A%5B4771%5D%2C%22mosaicOperation%22%3A%22MT_FIRST%22%7D
- https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/query?objectIds=4771&outFields=*&returnGeometry=true&outSR=4326&f=json
- https://gibs.earthdata.nasa.gov/layer-metadata/v1.0/Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual.json
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetCapabilities&VERSION=1.1.1
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=-100.61654903589088%2C39.41006789873646%2C-100.38345096410912%2C39.58993210126354&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=-49.59601235341012%2C-20.589932101263546%2C-49.40398764658988%2C-20.410067898736454&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=-56.6075374746248%2C-33.33993210126354%2C-56.3924625253752%2C-33.16006789873646&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=-59.35639555428731%2C-32.38993210126354%2C-59.14360444571269%2C-32.210067898736455&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=-60.60784702039976%2C-33.58993210126354%2C-60.39215297960024%2C-33.41006789873646&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=-7.914359777863079%2C38.060067898736456%2C-7.685640222136921%2C38.23993210126354&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=-82.60663150748093%2C32.41006789873646%2C-82.39336849251907%2C32.58993210126354&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=-96.61491331961737%2C38.41006789873646%2C-96.38508668038263%2C38.58993210126354&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=-96.61826853724455%2C40.41006789873646%2C-96.38173146275545%2C40.58993210126354&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=108.38953397983973%2C35.41006789873646%2C108.61046602016027%2C35.58993210126354&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=19.35227036901798%2C52.41006789873646%2C19.64772963098202%2C52.58993210126354&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=19.691136318931104%2C-34.38993210126354%2C19.908863681068897%2C-34.210067898736455&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=2.3642780255355844%2C48.41006789873646%2C2.6357219744644156%2C48.58993210126354&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=27.39950983544474%2C-26.589932101263546%2C27.60049016455526%2C-26.410067898736454&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=3.1163738051547534%2C47.61006789873646%2C3.3836261948452466%2C47.789932101263545&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&SRS=EPSG%3A4326&BBOX=80.39950983544473%2C26.410067898736454%2C80.60049016455527%2C26.589932101263546&WIDTH=1280&HEIGHT=1280&LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual&STYLES=&FORMAT=image%2Fpng&TRANSPARENT=TRUE&TIME=2000-12-01
- https://nasa-gibs.github.io/gibs-api-docs/access-basics/
- https://registry.opendata.aws/copernicus-dem/
- https://www.usgs.gov/3d-elevation-program/about-3dep-products-services

## 75 m / larger-domain continuation: consulted sources

The author approved the 8-million-cell pilot amendment and then allowed up to 10 million if needed. Reaudit the actual saved fine-source adapter v17: maximum physical cardinal spacing across latitude, no lost native basin cells, conservative categorical ownership, unknown exterior, unchanged parent functions and saved-array readback. It prepares a coarse-derived baseline; it does not create fine detail, validate a solver halo, or close reference-bank gates. Do not confuse a prepared support payload with final 75 m terrain. Reuse the already approved project GIS environment rather than installing or reimplementing projection support.

Sources read:

- https://www.kgs.ku.edu/Publications/OFR/2012/OFR12_6/index.html — regional Flint Hills geology/ecoregion summary and cited source identification read. A regional account does not by itself locate a crop in a mapped formation.
- https://home.nps.gov/articles/000/flint-hills-geology.htm — geology/land-use descriptions read. Differential erosion of layered rock creates benches and varied valley profiles; Kansas is not a justification for flat generic plains. No Cëaroi limestone assignment follows automatically.
- https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2022JF006609 — abstract, introduction and study-area/method sections read. Field study of lithology-dependent hillslope transport; not a numerical calibration for this pilot, and block-scale processes are not explicitly resolved at 75 m. No Earth transport coefficient adopted.
- https://catalogodatos.gub.uy/dataset/ide-ortoimagen-mdt-de-cobertura-nacional/resource/e33f0906-3b82-4a98-ad83-c9862eb5e86e — official national 2.5 m terrain product page read and retained; coverage 2017–2018. CRS84 refers to the index until TIFF headers are checked.
- https://catalogodatos.gub.uy/dataset/cd4b81ab-3943-4bc5-8075-bb1fab4bef9c/resource/e33f0906-3b82-4a98-ad83-c9862eb5e86e/download/mdt_nacional_grilla.geojson — actual 6,597-feature index retained. Selected TIFF URLs and exact source features are in `national_gis_tiles_20261031.catalog.json`; count geographic examples, not tiles.
- https://www.gub.uy/infraestructura-datos-espaciales/geoservicios — official service directory read.
- https://www.gub.uy/infraestructura-datos-espaciales/geoservicios-ide — followed redirect to https://www.gub.uy/infraestructura-datos-espaciales/geoservicios-ide-uruguay ; official WMS/WFS listing read. A rendered elevation WMS is not raw terrain data.
- https://visualizador.ide.uy/geonetwork/srv/spa/catalog.search — metadata landing followed; dynamic page did not expose a full dataset record. Do not claim metadata review from this page alone.
- https://www.gub.uy/agencia-gobierno-electronico-sociedad-informacion-conocimiento/sites/agencia-gobierno-electronico-sociedad-informacion-conocimiento/files/documentos/publicaciones/licencia_de_datos_abiertos_0.pdf — one-page open-data licence read and retained: source/provider/licence attribution and identification of modifications required.

Relevant indexed leads not fully read or acquired in this increment:

- https://www.govinfo.gov/content/pkg/GOVPUB-I29-PURL-LPS89274/pdf/GOVPUB-I29-PURL-LPS89274.pdf
- https://store.usgs.gov/assets/MOD/StoreFiles/Ecoregion/21635_ne_ks_back.pdf
- https://www.kgs.ku.edu/Publications/OFR/2016/OFR16_01/index.html
- https://www.kgs.ku.edu/Publications/KR/kr_geol.html
- https://kgs.ku.edu/kansas-springs
- https://storymaps.arcgis.com/stories/82ce9392d2a84f4ba0f1caaac2e4ce26
- https://www.kansasacademyscience.org/files/sympos96/aber/aber.html
- https://academic.oup.com/book/51102/chapter-abstract/421885893
- https://www.kgs.ku.edu/Publications/Bulletins/ED5/
- https://www.gub.uy/ministerio-vivienda-ordenamiento-territorial/sites/ministerio-vivienda-ordenamiento-territorial/files/2023-12/Informe%20ambiental%20estrat%C3%A9gico.pdf
- https://visualizador.ide.uy/descargas/datos/Documentos_IDE/Proyecto_de_produccion_y_control_de_informacion_geografica/Informe_de_Metacalidad_RU08.pdf — urban report, not national delivery-02 datum proof.
- https://www.gub.uy/infraestructura-datos-espaciales/comunicacion/noticias/ide-comienza-disponibilizar-modelos-digitales-terreno-superficie-uruguay
- https://www.gub.uy/ministerio-ganaderia-agricultura-pesca/tramites-y-servicios/servicios/modelo-digital-terreno — a different older contour-derived 30 m product, not the acquired 2.5 m national photogrammetric product.
- https://www.idee.es/segun-tema-inspire — Spanish national terrain WCS lead.
- https://www.colibri.udelar.edu.uy/jspui/bitstream/20.500.12008/36953/1/MV23.pdf — academic usage/source-access lead.
- https://repository.tudelft.nl/file/File_a71be49b-c02a-42cc-931d-1f5253b127c7 — DeltaDTM native-source table lead.
- https://doi.org/10.5194/ESSD-17-1835-2025 — indexed FABDEM lineage description only; historical ETOPO source has no required role here. FABDEM is derived from Copernicus and cannot count as a fully independent elevation acquisition lineage.

### 31 October recovery-source follow-up

Read official national production/quality report, general production sections and delivery-03 quality scope: https://visualizador.ide.uy/static/html/metacalidad/RN03_IIC.pdf . It supports national production method/datum context, not delivery-02 measured accuracy. The national resource page was reopened: https://catalogodatos.gub.uy/dataset/ide-ortoimagen-mdt-de-cobertura-nacional/resource/e33f0906-3b82-4a98-ad83-c9862eb5e86e . Exact-source API attempts failed: https://visualizador.ide.uy/geonetwork/srv/api/records/7f44a30c-9321-9647-9f71-d70ed0b9674a and https://visualizador.ide.uy/geonetwork/srv/api/records/7f44a30c-9321-9647-9f71-d70ed0b9674a/formatters/xml ; delivery-02 report attempt failed: https://visualizador.ide.uy/static/html/metacalidad/RN02_IIC.pdf . These failures do not waive the qualification gap.

Search-result metadata leads (not our acquired tiles; do not substitute their individual quality claims):
- https://visualizador.ide.uy/geonetwork/srv/api/records/c0f552cd-8602-7e4c-88cc-976a354c5b45
- https://visualizador.ide.uy/geonetwork/srv/api/records/c2fd1d93-88d5-a545-9c55-b91865ffb31c
- https://visualizador.ide.uy/geonetwork/srv/api/records/6d31b2fa-6c93-2244-9c76-2850f2cfa8a0
- https://visualizador.ide.uy/geonetwork/srv/resources/registries/vocabularies/Productos%20y%20remesas/concepts/MDTCN_2019
- https://visualizador.ide.uy/geonetwork/srv/search?topicCat=elevation
- https://visualizador.ide.uy/geonetwork/srv/api/records/a2685ce5-4455-3f4f-b609-a63603c55972
- https://visualizador.ide.uy/geonetwork/srv/api/records/7ee66591-824d-444a-9875-5bb05ebe4fba

Actual 25-tile acquisition URLs (one geographic example; source index and hashes in the frozen catalogue):
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K21A1_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K21A2_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K21A3_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/L20D3_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/L20D2_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/L20D5_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K20A1_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K20A3_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K20A2_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K20A5_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K20A4_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K20A6_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/L20B3_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/L20D6_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/L21B2_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/L21B3_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/L20B2_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/L20B6_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/L20B5_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K20C6_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K20C5_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K20C4_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K20C3_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K20C2_MDT_Remesa_02.tif
- https://visualizador.ide.uy/descargas/datos/CN_Remesa_02/01_MDT/02_MDT_GeoTIFF_Resolucion_250cm/K20C1_MDT_Remesa_02.tif

### 31 October continuation — projected data, source separation and service diagnostics

Audit the continuation against the author's selected rolling, dendritically dissected plains target, retained 75 m data and no-exact-copy rule. The latest approved limits are 2,000 path events and 22 generated comparison layouts; all earlier failures count. Examine saved sources and actual masks, not documentary flags. Compare bare-earth versus surface-model structure before admitting a seed. Do not treat 128 delivery tiles as 128 geographic examples. Verify native/fine drainage closure: the saved 75 m interpolation does not reproduce the native single-cut basin. No six-member bank or new terrain has been certified by these readbacks.

Primary technical material read/used for the projected-source repair:
- https://rasterio.readthedocs.io/en/stable/topics/virtual-warping.html
- https://gdal.org/en/stable/development/rfc/rfc33_gtiff_pixelispoint.html

Official source descriptions and API material read in this continuation; catalogue availability is not local data qualification:
- https://www.dgterritorio.gov.pt/atividades/cartografia/cartografia-topografica/modelos-digitais
- https://www.dgterritorio.gov.pt/descarregamento-de-dados-lidar-de-portugal-continental
- https://cartes.gouv.fr/aide/fr/guides-utilisateur/utiliser-les-services-de-la-geoplateforme/calcul-altimetrique/
- https://www.data.gouv.fr/datasets/referentiel-a-grande-echelle-rge
- https://www.data.gouv.fr/datasets/rge-alti-r
- https://cartes.gouv.fr/aide/fr/partenaires/ign/observations-regulieres-territoire/relief/rge-alti/
- https://www.dgterritorio.gov.pt/loja/cartografia
- https://www.dgterritorio.gov.pt/produtos/Cartografia/mdt_continente.htm
- https://www.data.gouv.fr/dataservices/api-geoplateforme-calcul-altimetrique
- https://smos.dgterritorio.gov.pt/index.php/cartografia-de-base
- https://www.ign.es/web/ign/portal/ide-area-nodo-ide-ign
- https://www.ign.es/web/es/ign/portal/ide-area-nodo-ide-ign
- https://api-coverages.idee.es/collections
- https://api-coverages.idee.es/collections?f=json
- https://api-coverages.idee.es/collections?f=html
- https://api-coverages.idee.es/collections/EL.ElevationGridCoverage_25830_5_PB?f=json
- https://api-coverages.idee.es/collections/EL.ElevationGridCoverage_25830_5_PB/schema?f=json
- https://api-coverages.idee.es/openapi?f=json
- https://api-coverages.idee.es/openapi?f=html
- https://blog-idee.blogspot.com/2024/08/servicio-ogc-api-de-coberturas-ogc-api.html
- https://educativo.ign.es/atlas-didactico/relieve-eso/las_unidades_interiores_de_la_meseta.html
- https://educativo.ign.es/atlas-didactico/relieve-bach/las_unidades_interiores_de_la_meseta.html
- https://educativo.ign.es/atlas-didactico/relieve-bach/las_depresiones_exteriores.html

Access limitations: the Portugal portal requires account registration; no account, plugin or installation was made. France's altitude point API is not a justification for millions of point requests. Spain's WCS request failed TLS verification (verification was not disabled). Web extraction could not read OpenAPI/schema MIME types, so exact JSON was acquired through the existing owner. Two bbox requests and a 20 km native-subset request failed HTTP 500; the retained diagnostic response says the maximum native width is 2,500 m. Native 2 km subset succeeds. Preserve these distinctions when auditing the source catalogue.
- https://cdd.dgterritorio.gov.pt/dgt-fe/catalogos/colecoes — JavaScript shell only.
- https://data.geopf.fr/altimetrie/resources/ign_rge_alti_wld — failed web retrieval.
- https://servicios.idee.es/wcs-inspire/mdt — TLS failure on acquisition request.
- https://centrodedescargas.cnig.es/CentroDescargas/modelo-digital-terreno-mdt05-primera-cobertura — failed web retrieval.
- https://www.ign.es/web/resources/docs/IGNCnig/ANE/Capitulos/03_3_Geomorfologia_2020_20230606.pdf — search excerpt; full web retrieval exceeded tool size. Do not claim the PDF was read.

Additional search leads/relevant linked material checked for discovery, not adopted scientific evidence unless separately noted:
- https://www.sig-gr.eu/dam-assets/sig-gr/convention-change-donnes/20250619-convention-annexes-vereinbarung-anhaenge.pdf
- https://demo-cis2.02pre.eea.europa.eu/data/900/
- https://www.ign.fr/publications-de-l-ign/institut/Publications/pa_ign_2026.pdf
- https://data.geopf.fr/annexes/gpu/documents/DU_244500419/386998c5680cbdab37356c05b0365df2/244500419_PPRi_Loing_20240711.pdf
- https://www.dgterritorio.gov.pt/sites/default/files/ficheiros-cartografia/NormasEspecificacoesTecnicasCartTopV2.0.pdf
- https://geoservices.ign.fr/sites/default/files/2025-01/Cosia_Documentation_Technique_IGN_2023.pdf
- https://data.geopf.fr/annexes/ressources/documentation/Documentation_experimentation_France_RELIEF_2025.pdf
- https://fr.wikipedia.org/wiki/RGE_ALTI
- https://plugins.qgis.org/plugins/dgt_cdd_downloader/ — registration requirement checked; not installed.
- https://www.dgterritorio.gov.pt/sites/default/files/ficheiros-artigos/Apresentacoes/2025/5-Webinar_LiDAR_15jul2025.pdf
- https://github.com/qgispt/dgtcd_downer — README checked; not cloned or installed.
- https://gisplugins.dev/plugins/dgt_cdd_downloader
- https://plugins.qgis.org/plugins/tags/dgt/
- https://plugins.qgis.org/plugins/tags/download/?page=1
- https://plugins.qgis.org/plugins/tags/download/?sort=created_on
- https://plugins.qgis.org/plugins/tags/download/?sort=author
- https://plugins.qgis.org/plugins/dgt_cdd_downloader/version/0.2.1/
- https://plugins.qgis.org/plugins/tags/download/?sort=average_vote
- https://www.nsloureiro.pt/_files/ugd/fe2549_39f4ace61dd646c795116a38803d2a9e.pdf
- https://hub.qgis.org/screenshots/1/
- https://qgis.org/project/overview/screenshots/
- https://ogcapi.ogc.org/coverages/overview.html
- https://github.com/opengeospatial/ogcapi-coverages/blob/master/ogcapi-ogc-org-coverages-overview.md
- https://www.dgterritorio.gov.pt/jiide2023/pdfs/Apresentacoes/02-ESW_Apresentacao_JIIDE2023.pdf
- https://educativo.ign.es/atlas-didactico/relieve-eso/las_depresiones_exteriores.html
- https://datos.gob.es/es/catalogo/e0dat0002-api-de-acceso-y-descarga-de-coberturas-api-coverages-del-sistema-cartografico-nacional-de-espana
- https://api-coverages.idee.es/conformance?f=html
- https://api-processes.idee.es/processes/simplifiedStatistics?f=html
- https://github.com/opengeospatial/ogcapi-coverages
- https://api-coverages.idee.es/?f=html
- https://www.ign.es/resources/acercaDe/libDigPub/Libro-IDE-2020.pdf
- https://www.ign.es/web/resources/acercaDe/libDigPub/MICE_Evol_Imagen_Carto_Esp_2025.pdf
- https://www.ign.es/resources/docs/IGNCnig/Bibliografia_indices_Espana_Mapas.pdf
- https://www.ign.es/resources/IGR/Hidrografia/IGN_especificaciones_IGR-HI.pdf

FABDEM discovery leads only: not downloaded/adopted, licence/use limitations unresolved for this project, and its Copernicus derivation is not an independent elevation-acquisition lineage. Do not treat a mirror's licence wording or search excerpt as a legal conclusion.
- https://huggingface.co/buckets/links-ads/fabdem
- https://huggingface.co/buckets/links-ads/fabdem?direction=desc
- https://huggingface.co/buckets/links-ads/fabdem?sort=uploadedAt
- https://huggingface.co/buckets/links-ads/fabdem/tree/README.md?code=true
- https://hydrological.org/?dataset=fabdem
- https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/
- https://www.fathom.global/insight/fabdem-download/
- https://serapeum-org.github.io/earthlens/develop/reference/fabdem/fabdem/
- https://huggingface.co/datasets/links-ads/fabdem-v12/blob/main/README.md
- https://foss4g.tistory.com/2132
- https://research-information.bris.ac.uk/en/datasets/fabdem-2/
- https://www.hydrological.org/datasets/fabdem/
- https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/FABDEM-V1-2%20Changelog.pdf
- https://www.cnr.it/sites/default/files/public/media/attivita/editoria/collana_cnr_proceedings/GEOMORPHOMETRY2025.pdf
- https://commons.un-spider.org/sites/default/files/RP_FLEXTH_S1S2.pptx.pdf
- https://hess.copernicus.org/preprints/hess-2024-175/hess-2024-175-ATC2.pdf
- https://visioterra.fr/telechargement/A003_VISIOTERRA_COMMUNICATION/HYP-106-VtWeb-E_Comparison_of_FABDEM_releases_1.0_vs_1.2.pdf

Exact query/export/subset URLs, including failed attempts, are preserved in the hash-bound catalogues under `ChatGPT/world_model/evidence/LP_R04_20261025/`: `additional_dtm_metadata_20261031*.catalog.json`, `additional_bare_earth_20261031.catalog.json`, `coverage_contract_20261031.catalog.json`, `campina_dtm_20261031*.catalog.json`, and the four `campina_*_tiles_20261031_p*.catalog.json` files. The diagnostic owner start/result/DIAGNOSIS records preserve the two native probe URLs and HTTP responses. These are part of this audit's reference register, not separate unlinked source lists. Request presence does not certify a successful download; read each manifest.

## Spanish source qualification follow-through, 31 October

Audit the saved national-source readback, named-year imagery, source inspector v6 and F5 v4 against the following additional references and the author's 75 m / rolling-dendritic / no-exact-copy instructions. Preserve distinctions between full read, retained raw metadata, search lead and failed access. Source readbacks are not qualified six-example banks. Assess eligibility masks, human works, mixed landforms, vertical/horizontal datum, source dates, effective resolution, measured filter support and the unresolved coarse/fine hydrological interface. No new terrain or final acceptance has occurred.

Read/used during source qualification:

- https://pnoa.ign.es/pnoa-lidar/primera-cobertura
- https://pnoa.ign.es/resources/archivos/EspTec/2014_Especificaciones_VL.pdf
- https://pnoa.ign.es/resources/archivos/EspTec/2015_Especificaciones_VL_Andalucia.pdf
- https://pnoa.ign.es/web/portal/pnoa-lidar/modelo-digital-del-terreno
- https://pyproj4.github.io/pyproj/stable/api/crs/crs.html#pyproj.crs.CRS.equals
- https://www.ign.es/resources/licencia/Condiciones_licenciaUso_IGN.pdf — raw acquired licence.
- https://api-coverages.idee.es/collections/EL.ElevationGridCoverage_25830_5_PB — collection and source request lineage; actual TIFFs report EPSG:3042, retained without relabelling.

Exact WMS GetCapabilities and named-layer GetMap URLs are in `ChatGPT/world_model/evidence/LP_R04_20261025/source_context_metadata_20261031.catalog.json` and `national_orthophoto_context_20261031.catalog.json`; raw capabilities/metadata/licence and successful source images are retained in their manifest-bound archives (imagery completion in `_r2`). Treat these exact parameterized URLs as part of this register. Named PNOA2013/PNOA2016 layers have no TIME dimension; do not invent one. Raw delivery/request bounds and all failed/partial acquisition requests remain in the previously registered tile catalogues and owner records.

Failed retrievals, not read evidence:

- https://pnoa.ign.es/web/portal/pnoa-lidar/modelos-digitales-elevaciones
- https://pnoa.ign.es/modelos-digitales-de-elevaciones
- https://www.ign.es/web/ign/portal/avisolegal

Search leads encountered; no full reading or local source certification is asserted:

- https://pnoa.ign.es/pnoa-lidar/especificaciones-tecnicas
- https://pnoa.ign.es/web/portal/pnoa-lidar/productos-a-descarga
- https://pnoa.ign.es/pnoa-lidar/estado-del-proyecto
- https://pnoa.ign.es/pnoa-lidar/presentacion
- https://pnoa.ign.es/web/portal/pnoa-imagen/visualizadores-y-servicios-web
- https://pnoa.ign.es/pnoa-lidar/productos-a-descarga
- https://pnoa.ign.es/pnoa-imagen/visualizadores-y-servicios-web
- https://pnoa.ign.es/pnoa-lidar/segunda-cobertura
- https://pnoa.ign.es/pnoa-lidar/visualizadores-y-servicios-web
- https://pnoa.ign.es/resources/archivos/convenio/Andalucia/240910-PNOA-SPC-IMA-0082-IGN_Ed_1_1_Esp_Tec_Vuelo.pdf
- https://pnoa.ign.es/
- https://pnoa.ign.es/pnoa-imagen/estado-de-los-vuelos
- https://datos-geodesia.ign.es/geoide/Licencia_License/Licencia_License.pdf
- https://www.ign.es/web/resources/docs/IGNCnig/folletos/TripticoRecursosEducativosIGN.PDF
- https://www.ign.es/web/eu/politica-datos
- https://educativo.ign.es/atlas-didactico/recursos/Manual_Ayuda_AtlasDidactico_IGN.pdf
- https://www.ign.es/web/resources/docs/IGNCnig/ANE/Capitulos/01_Representacion_cartografica_del_conocimiento_geografico_2025.pdf
- https://www.ign.es/web/es/ign/portal/info-aviso-legal
- https://www.ign.es/web/guia-didactica-de-uso-web-educa-ign
- https://www.ign.es/web/ign/portal/guia-didactica-de-uso-web-educa-ign
- https://educativo.ign.es/atlas-didactico/glosario_completo/_crditos_y_aviso_legal_.html
- https://educativo.ign.es/atlas-didactico/agua-eso/_crditos_y_aviso_legal_.html
- https://educativo.ign.es/atlas-didactico/vegetacion-eso/_crditos_y_aviso_legal_.html
- https://contenido.ign.es/web/catalogo-cartoteca/resources/html/023387.html
- https://www.ign.es/web/ca/ign/portal/publicacion-del-tesauro-del-ane
- https://educativo.ign.es/atlas-didactico/clima-eso/_crditos_y_aviso_legal_.html
- https://educativo.ign.es/atlas-didactico/servicios-infraestructuras-bach/_crditos_y_aviso_legal_.html

A further long IGN news-result URL was surfaced in the source-search tool history but is not recoverable from this compacted record; do not claim this addendum reconstructs that exact URL or that the page was read. Its search lead remains unverified. PROJ's runtime warning also referenced https://proj.org/faq.html#what-is-the-best-format-for-describing-coordinate-reference-systems — warning reference only, not a read source. Existing author links and all earlier registered source paths remain applicable.

## 31 October continuation — drainage-interface literature and reuse audit

Audit the current repair against the source-status distinctions below as well as all author instructions in this prompt. No new coupled flow model has been adopted. Do not claim that the source count, a conserved total, or a nearest-cell connection proves correct flow geometry. Current local evidence is the final milestone in `ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md`.

Primary material opened and read in relevant part:

- https://hydrology.usu.edu/dtarb/dinf.pdf — Tarboton 1997; abstract/background and facet-method equations through (1)–(5) inspected. Relevant to D8 directional bias and the existing erosion-v7 option; not a proof of a coarse/fine interface. The existing engine was inspected, not adopted for this repair.
- https://www.mssanz.org.au/modsim09/F4/tarboton_F4.pdf — Tarboton et al. 2009; terrain flow data model and flow-algebra sections inspected, including conservation of outgoing proportions, non-circulation and area accumulation. These are necessary invariants, not sufficient spatial coupling validation.
- https://hess.copernicus.org/articles/11/1243/2007/hess-11-1243-2007.pdf — Banninger 2007; introduction, mesh topology/cross-section derivation, flow calculation, test descriptions and the returned conclusions excerpt inspected. The paper cautions against naive centre-to-centre routing on irregular meshes. Its triangular-cell moisture model is not installed, and no equivalent validation is claimed for a proposed nested raster.

Failed access; full method not read or adopted:

- https://perso.liris.cnrs.fr/eric.galin/Articles/2013-river-networks.pdf — repeated web fetch timeout. Search abstract is a lead only.
- https://hpcg.purdue.edu/papers/Genevaux13Sigg.pdf — inaccessible through the web tool.
- http://hpcg.purdue.edu/papers/Genevaux13Sigg.pdf — alternate HTTP search lead, not fetched.

Other search results/links encountered during this continuation and the immediately preceding design search; no full reading, authority endorsement or algorithm adoption is asserted:

- https://doi.org/10.1145/2461912.2461996
- https://perso.liris.cnrs.fr/apeytavi/website/publication/hal-01339224/
- https://hydrology.usu.edu/dtarb/96wr03137.pdf
- https://hydrology.usu.edu/taudem/taudem5/help/DInfinityFlowDirections.html
- https://digitalcommons.usu.edu/cee_facpub/3212/
- https://digitalcommons.usu.edu/cee_facpub/2927/
- https://hydrology.usu.edu/taudem/taudem4.0/index.html
- https://csdms.colorado.edu/wiki/Reference%3AReference-000463
- https://www.mendeley.com/catalogue/057ff870-47a4-3fa5-b856-df85940f3e53/
- https://www.ian-ko.com/ET_Surface/ETSUG_WEB/ets/ETG_FlowDirectionDinf.htm
- https://www.scribd.com/document/1070363365/1997-New-Method-Determination-Flow-Directions-Upslope-Areas-Grid-Digital-Elevation-Models-Tarboton
- https://www.scribd.com/document/720102027/Water-Resources-Research-1997-Tarboton-A-new-method-for-the-determination-of-flow-directions-and-upslope-areas-in-1
- https://onlinelibrary.wiley.com/doi/10.1111/cgf.70389
- https://citeseerx.ist.psu.edu/document?doi=085de744d77617d2c4731c0a7a6e3f6741c14eb9&repid=rep1&type=pdf
- https://en.wikipedia.org/wiki/Watershed_delineation
- https://arxiv.org/abs/2201.02369
- https://arxiv.org/abs/2009.08014
- https://arxiv.org/abs/2304.09626
- https://arxiv.org/abs/2308.16725
- https://www.reddit.com/r/proceduralgeneration/comments/hw29md
- https://www.reddit.com/r/proceduralgeneration/comments/g4hbib
- https://www.reddit.com/r/gamedev/comments/g4jl99
- https://www.redblobgames.com/x/1723-procedural-river-growing/
- https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2003WR001989
- https://hess.copernicus.org/articles/11/1243/2007/hess-11-1243-2007.html
- https://doi.org/doi%3A10.1080/13658816.2017.1358365 — search engine's returned URL retained verbatim; canonical DOI not verified here.
- https://onlinelibrary.wiley.com/doi/10.1029/2006WR005128/full
- https://www.mdpi.com/2073-4441/12/12/3516
- https://www.tandfonline.com/doi/abs/10.1080/13658810210149425
- https://irrigate.whu.edu.cn/CN/Y2011/V0/I4/36
- https://www.sciencedirect.com/science/article/pii/S0022169404004482
- https://ascelibrary.org/doi/10.1061/%28ASCE%290733-9429%282008%29134%3A11%281603%29
- https://www.iahr.org/library/infor?pid=5684
- https://doi.org/10.1002/jgrf.20127
- https://onlinelibrary.wiley.com/doi/10.1029/2008WR007536/full
- https://citeseerx.ist.psu.edu/document?doi=f1666bf131b9dd4df813165f723a774564965d59&repid=rep1&type=pdf
- https://www.ittc.ku.edu/~jsv/Papers/ACH01.terraflow.pdf
- https://core.ac.uk/download/pdf/29824688.pdf
- https://johnwilson.usc.edu/wp-content/uploads/2016/09/chp3A10.10072F978-3-540-77800-4_12.pdf
- https://cs.au.dk/~gerth/advising/thesis/svend-christian-svendsen.pdf
- https://www.nature.com/articles/s41598-018-24122-7.pdf
- https://arxiv.org/abs/2606.12800
- https://arxiv.org/abs/1211.1857
- https://arxiv.org/abs/1511.04463

Local reuse checked: installed E4 receivers/metric kernels; erosion-v7's existing D-infinity water/incision/sediment option; route-v3 graph order and destinations; source-support-v17 fine preparation; anchors-v8; source-inspector-v6; metrics-v4; the source/routing catalogues, actual owner commands and current handoffs. The method/physical-quantity searches for multiresolution coupling did not identify a qualified existing nested interface. The current extension remains inspector-v7 plus read-only diagnostics. A full-size coupled solver, the source-conditioned Stage F recipe and final terrain are not delivered by these checks.

## 31 October continuation: feature-aware Earth-height adaptation

Primary research actually opened: [Zhou et al. project page](https://www.howardzzh.com/research/terrain/) and [2007 paper](https://www.howardzzh.com/research/terrain/doc/terrain_TVCG2007_lowres.pdf), introduction, feature extraction, matching/deformation, merging and limitations. It supports feature-aware DEM adaptation as a visual synthesis method, not geological or hydrological validity. The new Stage F numerical kernel uses paired feature controls and inverse thin-plate interpolation; it does not implement or claim the paper's complete matcher, graph cuts, seam removal or empirical cost weights. Terrain launch remains held.

Attempted full-paper retrieval failed: https://perso.liris.cnrs.fr/eguerin/download/eg2016.pdf (timeout). Do not claim that paper's method was read/adopted.

Additional search-returned leads (not read or adopted; preserve provenance rather than treating snippets as science):

- https://citeseerx.ist.psu.edu/document?doi=39a718aa9674d52d54c58bc39782c57186abefc6&repid=rep1&type=pdf
- https://cs.purdue.edu/homes/bbenes/papers/Guerin17ToG.pdf
- https://onlinelibrary.wiley.com/doi/pdf/10.1111/cgf.12821
- https://graphics.cs.yale.edu/sites/default/files/edge-based_procedural_textures.pdf
- https://www.scribd.com/document/830844000/Terrain-Synthesis-from-Digital-Elevation-Models
- https://www.dlyj.ac.cn/EN/abstract/article/1000-0585/8504
- https://diglib.eg.org/items/8692c6af-d645-424e-be86-a25aab0b1400
- https://www.usgs.gov/publications/automated-classifications-topography-dems-unsupervised-nested-means-algorithm-and-a
- https://www.scitepress.org/PublishedPapers/2006/13572/pdf/index.html
- https://perso.liris.cnrs.fr/apeytavi/website/publication/hal-01258986/
- https://www.cs.purdue.edu/cgvlab/www/publications/guerin2017interactive/
- https://digital.library.unt.edu/ark:/67531/metadc622793/
- https://www.researchgate.net/publication/320345887_Interactive_Example-Based_Terrain_Authoring_with_Conditional_Generative_Adversarial_Networks
- https://pdfcoffee.com/advances-in-digital-terrain-analysis-pdf-free.html
- https://en.wikipedia.org/wiki/Digital_elevation_model
- https://arxiv.org/abs/1111.1651
- https://arxiv.org/abs/1909.07685
- https://en.wikipedia.org/wiki/Watershed_delineation
- https://en.wikipedia.org/wiki/Shuttle_Radar_Topography_Mission
- https://en.wikipedia.org/wiki/Geomorphometry
- https://arxiv.org/abs/2304.09626

### 31 October continuation: recovered primary hydrology-generation paper

Original Purdue `https://cs.purdue.edu/homes/bbenes/papers/Genevaux13ToG.pdf` again timed out. The primary laboratory mirror was successfully read: https://www.cs.purdue.edu/cgvlab/www/resources/papers/Genevaux-ACM_Trans_Graph-2013-Terrain_Generation_Using_Procedural_Models_Based_on_Hydrology.pdf . Read the introductory scope, network/crest generation, junctions, terrain primitives and blending sections (1–7); no claim that its arbitrary controls or empirical Earth flow law are suitable for Cëaroi. It reinforces the need to bind terrain to a coherent network and receiving elevations. Its procedural framework and parameters are not installed or adopted. This reading does not certify the source-datum helper as a physical erosion solver.

The search returned these additional leads; their full contents were NOT read or adopted in this continuation:
- https://doi.org/10.1145/2461912.2461996
- https://www.cs.purdue.edu/cgvlab/www/publications/Genevaux13ToG/
- https://citeseerx.ist.psu.edu/document?doi=c2a8cb060c5270aec2204dbcfa84a0c809f1d373&repid=rep1&type=pdf
- https://m.sheaf.less.rest/DMTA8Y
- https://perso.liris.cnrs.fr/apeytavi/website/publication/hal-01339224/
- https://www.researchgate.net/publication/248703095_Terrain_Generation_Using_Procedural_Models_Based_on_Hydrology
- https://arches.liris.cnrs.fr/publications/page/8/
- https://perso.liris.cnrs.fr/eguerin/new/recherche/publications/
- https://fliphtml5.com/lmcl/zgiv/Terrain_Generation_Using_Procedural_Models_Based_on_Hydrology/
- https://scispace.com/papers/terrain-generation-using-procedural-models-based-on-31thbsx1j8
- https://github.com/bmelaiths/terrainHydrology
- https://cgvlab.github.io/cgvlab/www/team/bedrich-benes/
- https://perso.liris.cnrs.fr/apeytavi/website/categories/terrain/
- https://www.reddit.com/r/proceduralgeneration/comments/hw29md
- https://fr.wikipedia.org/wiki/G%C3%A9n%C3%A9ration_proc%C3%A9durale
- https://www.reddit.com/r/proceduralgeneration/comments/drc96v
- https://www.reddit.com/r/proceduralgeneration/comments/y21cov
- https://www.reddit.com/r/proceduralgeneration/comments/1dhksiz
- https://www.reddit.com/r/proceduralgeneration/comments/1ck9zwp
- https://arxiv.org/abs/2210.14496
- https://www.reddit.com/r/gamedev/comments/g4jl99
- https://www.reddit.com/r/proceduralgeneration/comments/ymwadh
- https://www.reddit.com/r/proceduralgeneration/comments/g4hbib

### 31 October continuation — mesh-interpolation primary documentation

- https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.Delaunay.html — inspected triangulation/simplex, coplanar and Qhull behavior as an alternative. No Delaunay-based terrain interpolator was adopted.
- https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.LinearNDInterpolator.html — inspected piecewise-linear interpolation and convex-hull behavior as an alternative. The approved stored source mappings were preserved; Stage F v21 validates their explicit triangular grid instead.

Audit the update against these sources and the author's complete source/fidelity instructions above. Distinguish the finite stored-map embedding proof from continuous TPS injectivity, complete geomorphic feature transport, source naturalness, hydrology and final visual acceptance. The latter are not established by a successful interpolation-library call.

### Source-join implementation sources read, 31 October continuation

- https://www.howardzzh.com/research/terrain/doc/terrain_TVCG2007_lowres.pdf — re-read §V-B and Appendix B. Gradient-domain fitting informs the join; its zero-slope seam is not adopted as a drainage rule. Its stated visual-synthesis scope does not certify geological fidelity.
- https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.cg.html — current solver interface/SPD and convergence conditions.
- https://web.stanford.edu/~boyd/papers/pdf/admm_distr_stats.pdf — §§3.1, 3.3 (scaled splitting and primal/dual stopping conditions), not the entire monograph. Used for explicit convex downhill constraints; not a physical erosion law.
- https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.splu.html — factor/solve reuse and sparse ordering; actual cost/memory still requires measured host qualification.

Audit all join updates against the author's fidelity rules, actual connected features, prescribed geography/hydrology and unchanged approvals. Check both saved morphology and downhill/interface evidence. Do not substitute low spectral error, solver convergence, an approved source-method picture or source-atlas edge outlets for a qualified Cëaroi terrain artifact.

### Complete transport and interface sources read, 31 October continuation

- https://matplotlib.org/stable/api/tri_api.html — explicit supplied triangle connectivity, TriFinder validity/lookup and piecewise-linear interpolation. The implementation uses the already checked stored map, not automatic Delaunay or a continuous TPS inverse. Audit complete source-cell and receiving-cell support separately from point inclusion.
- https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csgraph.dijkstra.html — nonnegative sparse costs, one explicit source index, predecessors, directionality and tie/version limitations. The static proposal-derived excavation-volume proxy is documented in `modeling/derivations/earth_feature_adaptation_v1.md`; it is not attributed to SciPy as a physical geomorphology model.

Audit Stage F v25-v27 against these sources and all author instructions. Verify actual proposal sensitivity, complete retained source membership, true fixed receiving continuations versus re-entry, all fixed inflows and the independent full-grid raw transfer. Numerical feasibility on the baseline is not Earth-bank qualification, real source placement, novelty, full hydrology or terrain acceptance. Preserve the failed v26 record and its narrow unchanged-NaN comparison correction.

### Coupled-solver diagnosis and prepared dependency, 31 October

- https://web.stanford.edu/~boyd/papers/pdf/admm_distr_stats.pdf — §3.4.1 was read for residual-balanced penalty changes and required scaled-dual rescaling. V28's numerical opt-in still failed the coupled fixture; do not call the heuristic a convergence guarantee.
- https://ergo-code.github.io/HiGHS/dev/options/definitions/ — active-set QP/nullspace options. Installed SciPy's private HiGHS 1.12.0 was inspected locally; its nullspace limit is 4,000. This is a limitation to assess, not a benchmark proving universal unsuitability.
- https://osqp.org/docs/solver/index.html — sparse quadratic form, ADMM systems and residuals; considered, not installed/adopted.
- https://pypi.org/project/osqp/ — package/release metadata; considered, not installed.
- https://clarabel.org/stable/ — sparse quadratic/conic interior-point formulation and scope.
- https://clarabel.org/stable/python/getting_started_py/ — exact inequality/slack signs, upper-triangular quadratic data, solver construction and full versus reduced-accuracy statuses.
- https://clarabel.org/stable/api_settings/ — precision, thread/time/iteration limits, direct solver and refinement settings. Actual runtime/full-grid qualification is still pending.
- https://pypi.org/project/clarabel/ and https://pypi.org/pypi/clarabel/json — Clarabel 0.11.1 official Windows ABI3 wheel and metadata.
- https://pypi.org/pypi/cffi/json and https://pypi.org/pypi/pycparser/json — required dependency versions/wheels; installed environment had neither.
- https://files.pythonhosted.org/packages/41/e6/4eee3062088c221e5a18b054e51c69f616e0bb0dc1b0a1a5e0fe90dfa18e/clarabel-0.11.1-cp39-abi3-win_amd64.whl
- https://files.pythonhosted.org/packages/60/a6/8b149b2c3f2e11aaa1618ef64500b45f50f22c57a977a4dff1aff1f91042/cffi-2.1.1-cp313-cp313-win_amd64.whl
- https://files.pythonhosted.org/packages/b6/ae/315bbeee126a769cbde43cf4908acb4b40408d8bf8bbf334dd7368d8dadf/pycparser-3.12-py3-none-any.whl

The three proposed wheels were read in memory for metadata/file inventory and checked against published SHA256s; nothing was installed, extracted or executed. Audit v29's exact P/q/-C/-lower conversion, unchanged default path, explicit user consent under R119-2, resource accounting including user-site paths, and independent unscaled KKT/downhill checks. A capture-only conversion test cannot establish actual library behavior, convergence, full-grid resources, morphology or final acceptance.

31 October repair sources checked: Barnes et al., Priority-Flood, https://arxiv.org/abs/1511.04463 ; Cordonnier, Bovy & Braun (2019), https://esurf.copernicus.org/articles/7/549/2019/ (sections 2.1–2.3.1 and limitations). Audit source-branch preservation and distinguish connectivity-only rerouting from physical carving; do not certify terrain by filled/graph drainage alone. Scientific source claims do not waive Cëaroi geography, reference fidelity or visual sign-off.

### 2 November receiving-profile audit addendum (latest)

Audit the accepted alignment separately from the rejected F82/F83 numerical
cut profile. The alignment acceptance survives; it does not approve 44.694 km
of epsilon-grade channel. F84 blocks the unqualified terrain solve; no physical
erosion attempt has used that profile. Compare longitudinal geometry, branching
and lateral terrain against all six GIS examples, not only a positive descent
certificate. Do not impose one universal slope or concavity from these sources.

- https://esurf.copernicus.org/articles/7/549/2019/ — abstract/introduction
  re-read; distinguishes graph enforcement from physical correction.
- https://esurf.copernicus.org/articles/6/505/2018/ — abstract/introduction read,
  including slope–area relation and uncertainty in channel concavity. No
  exponent calibrated or adopted from this reading.
- https://www.usgs.gov/publications/longitudinal-slope-characteristics-rivers-midcontinent-and-atlantic-east-gulf-slopes
  — official abstract read; several real longitudinal-profile forms, including
  constant-slope segments. Constant slope alone is not a universal defect.
- https://pubs.usgs.gov/publication/70207261 — direct retrieval failed (403);
  alternate official abstract above succeeded, full article not read.
- https://www.sciencedirect.com/science/article/pii/S0169555X15001567 — search
  abstract lead about extracting profiles from unfilled DEMs; direct retrieval
  failed (403). Do not claim its algorithm was read or implemented.
- https://www.usgs.gov/3d-hydrography-program/3dhp-elevation-derived-hydrography-specifications
  — prior retrieval result was truncated before inspection; not reviewed evidence.

Measured GIS courses use original heights on routing-conditioned traces; all
six longer paths are footprint-censored. Keep that limitation and original
source DTM/DSM, datum, cover and imagery qualifications visible. Do not present
conditioned heights as Earth truth, or treat those courses as complete surveyed
watersheds. Exact local measurements and hashes are in
`holistic_profile_scale_check_20261102/READBACK.json` under the current LP evidence.

### 1 November placement-admission reading and findings (continued)

- https://www.howardzzh.com/research/terrain/doc/terrain_TVCG2007_lowres.pdf — §§III–IV read for curvilinear features, branch/path control points, neighbour matching and tree-ordered placement. The paper explicitly excludes geological accuracy. Do not adopt its copying or arbitrary weighting parameters as author rulings.
- https://cs.purdue.edu/homes/bbenes/papers/Genevaux13ToG.pdf — successful retrieval of abstract/introduction supersedes the earlier timeout note for that limited reading. No detailed physical equation or complete framework was adopted.
- https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.RBFInterpolator.html — formulation, exact interpolation, rank/degree and scale behavior.
- https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html — initial-value formulation, high-accuracy DOP853, error controls and solver-success limitations.

Audit F v34–v39 against all author instructions: exact cell-footprint sampling and whole-feature geometry do not certify naturalness, source-to-target adaptation, useful variety or final hydrology. The v35 map audit exposed near-identical repeated valleys despite unique nonaffine control records. V38 direct multi-landmark maps mostly fold; v39 avoids many folds but can exceed eligible source bounds or stretch source information beyond the output scale. Both are unadmitted diagnostics. Verify the retained failures, numerical-versus-geological-time distinction, source-map effective resolution and actual multiscale morphology. Reject attempts to pass by stronger warps, changed correlation thresholds, a cosmetic high-resolution grid or unchanged source scenes with unique names. The next proposed correction must meet the author's no-exact-copy rule through connected branch recomposition and actual target geography, with new-field review and the existing resource limits preserved.

### 2 November numerical-solver reading for the unchanged GIS-gradient fit
- https://pypi.org/project/pyamg/ — official release/distribution listing; selected exact 5.3.0 CPython 3.13 Windows64 wheel.
- https://pypi.org/pypi/pyamg/5.3.0/json — exact release metadata and wheel URL/size/SHA, retained locally in amg_adapter_preflight_20261102/pypi_metadata.json.
- https://pyamg.readthedocs.io/en/latest/generated/pyamg.aggregation.html
- https://pyamg.readthedocs.io/en/latest/_modules/pyamg/aggregation/aggregation.html
- https://pyamg.readthedocs.io/en/latest/generated/pyamg.multilevel.html
- https://github.com/pyamg/pyamg/blob/main/pyamg/multilevel.py
The latter latest/main documentation is discovery material, not a version pin; the saved 5.3.0 wheel source was inspected for the actual supported API and metadata. This is numerical preconditioning of the same equations, not a new geomorphological model. The project already used this approach in modeling/scripts/05_l4_stommel_v12_amg.py. No package is installed yet, and capture-only adapter tests do not qualify actual convergence, memory, runtime, physical terrain or source fidelity. Audit those separately, preserving original GIS and every author constraint.

2 November local-repair continuation: reread https://esurf.copernicus.org/articles/7/549/2019/ abstract/introduction and routing-versus-physical-enforcement discussion. Apply it only to routing structure, not as a physical valley-width prescription. The existing local hybrid diagnostic is withheld from fine-terrain acceptance. Its source-code kilometre-cell width assumption is invalid at25m; new raw cross-sections retain6approved GIS examples, actual imagery and original elevations. Review those before using them to guide lateral adaptation. No new erosion coefficient, universal profile or fill-height rule is taken from this reading.

### 5 November — wider fine-GIS source-variety repair
- https://www.usgs.gov/3d-elevation-program/about-3dep-products-services — direct retrieval initially timed out; official search description inspected. 3DEP source identity, not a local accuracy certificate.
- https://catalogodatos.gub.uy/dataset/ide-ortoimagen-mdt-de-cobertura-nacional — official description read: 2017–2018 photogrammetry and national2.5mDTM delivery grid. Cached Uruguay context retained; no broader native mosaic adopted.
- https://pnoa.ign.es/modelos-digitales-elevaciones — retrieval inaccessible; do not cite as read technical evidence.
- https://centrodedescargas.cnig.es/CentroDescargas/modelo-digital-terreno-mdt05-primera-cobertura — official description inspected for ground-terrain5m lineage.
- https://api-coverages.idee.es/collections?f=html — official coverage collection description inspected. Existing Spanish data use savedEPSG:3042GeoTIFF identifiers with EPSG:25830request bounds; do not substitute metadata identifiers without inspecting actual raster CRS.
- https://www.idee.es/csw-codsi-idee/srv/api/records/spaignMDT05 — official catalogue description inspected for MDT05 lineage.
Exact service/query/export/imagery URLs, frozen layers/epochs and byte hashes are retained in source_variety_acquisition_20261105_r2 and_r3 catalogues/manifests. Three source-locked USGS4096²exports completed; Spanish outer requests returnedHTTP500, preserved as failures. No unavailable data is certified or silently replaced. Original references remain intact.

Audit against the author contract: F103's default/null path is exact, and exposure accounting is correct, but frequency balancing still produces repeated landforms. Do not confuse a count fix, greater source area, unique offsets/rotations or close detail statistics with novel natural organization. The new proposed US footprints need author art-direction review and selected-window engineered-feature screening; actual adaptation and final reference comparisons remain mandatory. The local25mreadback compares the broader grids with the existing18kmcontext (maximum difference0.08741m); it establishes sample consistency, not native survey accuracy. No physical erosion or target generation was performed in this repair batch. All nine owners and failures remain counted. Exact candidate masks and viewed proposal are in source_variety_proposal_20261105; they are not yet adopted.
### 6 November — source water-surface attribution and qualification references

Official pages checked during the source-method drainage diagnosis:

- https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer — service metadata and local locked raster metadata; acquired Nebraska2022-07-23image, native catalogue0.6m. Export spacing is not native accuracy; imagery and DEM epochs differ.
- https://giscat.ne.gov/Image/rest/services/NAIP2020WM/ImageServer/info/iteminfo — Nebraska2020alternative metadata inspected, not acquired.
- https://3dhp.nationalmap.gov/arcgis/rest/services/usgs_3dhp_all/MapServer — mixed EDH/legacyNHDcoverage and service provenance.
- https://3dhp.nationalmap.gov/arcgis/rest/services/usgs_3dhp_all/MapServer/60 — waterbody types and fields; exact-ID paged GeoJSON acquisitions retained. Initial webJSONrequest failed; durable acquisition subsequently retained exact metadata.
- https://www.usgs.gov/faqs/what-are-urls-imagery-services-national-map-and-are-they-cached-or-dynamic — official service guidance/search description checked.
- https://www.usgs.gov/3d-hydrography-program/access-3dhp-data-products — official access description checked.
- https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer — legacy service description checked.
- https://www.usgs.gov/media/images/3dhp-web-feature-service — official service description checked.
- https://www.usgs.gov/ngp-standards-and-specifications/3d-hydrography-program-3dhpall-waterbody — official waterbody product description checked.

Audit the update against the author instructions and these sources: water-surface elevations must not be treated as observed river/lake beds or dry-valley gradients. The mapped-water exclusion does not certify dam/road-free surrounding terrain, shoreline precision, currentness or other countries. Original GIS, scientific imagery, exact source geometry, source identities and accepted Cëaroi carving/outlet must remain preserved. Do not solve source contamination by shrinking connected landforms to tiny fragments, setting unknown gradients to zero, or claiming an inferred bed was measured. Distinguish geographic support from valid observations and qualify any inferred terrain against withheld known-ground morphology, full reference comparisons, drainage and novelty. F107/F108 are source admission/control-flow repairs only, not proof that the remaining terrain method is production-ready.

Exact image-query/raster-lock/export URLs, acquisition records and hashes are in LP evidence/source_reach_imagery_20261106; official waterbody queries, raw GeoJSON/archive hashes and registered25mflags are in source_water_inventory_20261106. The author accepted the source-quality exclusion plate and exact flags; source_dryland_capacity_20261106 records the resulting complete-landform selection limitation. Prior accepted reference and budget approvals remain valid.


### 6 November — held-out gap reconstruction is not qualified
The six author-approved dry-ground cases, unknown-water exclusions and hidden-truth separation are retained in source_gap_screen_20261106. Boundary-height matching and its single contact-gradient/integer-registration correction both fail to establish connected source morphology. Full known-hidden stencils show donor guidance is already too low in relief in several cases; the fit increases donor gradient RMS, so attributing all loss to solver smoothing is wrong. In Kansas four new raw minima lie on unchanged ground beside the edit, despite no new minima inside it. Audit the entire dependency/contact collar, not just modified cells. A shifted Earth course is not automatically a failed adaptation; distinguish changed paths from newly blocked observed inflows, and distinguish finite-window edges from authored production outlets. Detailed evidence: LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md final6November sections and evidence/LP_R04_20261025/source_gap_final_diagnosis_20261106 plus source_gap_contacts_20261106. No reconstruction is admitted; no new erosion or accepted-terrain change. Next proposed qualification binds branch/section compatibility before residual minimization, with author direction required after the completed one-candidate/one-correction pair.

### 6 November — official detailed-imagery recovery references and audit checks
Audit exact bounds, CRS/axis order, dated source metadata and spatial image variation against the retained source_gap_imagery_20261106{,_r2,_r3}, source_gap_image_protocol_20261106 and source_gap_screen_20261106/IMAGERY.json receipts. Five valid aerial downloads were reused. Uruguay's advertised CRS84 request returned a constant-color image; the old whole-RGB variance test wrongly passed inter-channel differences. Inspector52 now checks spatial variance per channel. WMS1.1.1 EPSG4326 lon/lat and1.3 latitude-first test requests returned identical usable imagery; full2048image is retained. Do not claim the service-export spacing as native accuracy or an unrelated tile's date as the test tile's date. Rejected images, failures and receipts remain preserved.

- https://www.gub.uy/infraestructura-datos-espaciales/servicio-geoportal — official service discovery; search description checked.
- https://catalogodatos.gub.uy/dataset/ide-ortoimagen-mdt-de-cobertura-nacional — national catalogue discovery; search description checked.
- https://www.gub.uy/infraestructura-datos-espaciales/geoservicios-ideuy — retrieval unavailable; not claimed read.
- https://visualizador.ide.uy/geonetwork/srv/api/records/bc36d09e-f81a-8341-93e9-a2a88399054a — official metadata read: national32cm2017–18programme, not proof of local acquisition day for the test window.
- https://mapas.ide.uy/geoservicios/WMS/WMS_Uruguay_IDEuy_Ortofotos — official gateway/catalogue link; actual GetMap query returned capabilities.
- https://mapas.ide.uy/geoserver-raster/ortofotos/ows — retained capabilities advertise this endpoint; the tested CRS84 map was spatially blank.
- https://mapas.ide.uy/geoserver-raster/ortofotos/wms — working exact-site EPSG4326 requests; parameters and raw imagery retained.
- https://sig.rocha.gub.uy/metadatos/?gid=23 and https://sig.rocha.gub.uy/metadatos/?gid=24 — official municipal source/service metadata checked.
- https://mapas.ide.uy/geoserver-raster/gwc/service/wmts — official catalogue link, retrieval400; not used for acquisition.

### 6 November — connected-donor admission lesson
The held-out source-gap matcher uses only the other five reviewed test crops. It is not a search of the entire approved wider GIS bank. Three donor routes with compatible endpoint heights can coexist with unresolved surrounding contacts and section relief discrepancies exceeding an order of magnitude. Independent source_gap_match_readback_20261106 rejects these before fitting. Do not describe its partial numerical feasibility as morphological admission, force it through the gradient solver, or generalize a rigid finite-crop failure to all Earth reference data or holistic Cëaroi production. Distinguish test-geometry locks from authored obligations. Guidance acceptance remains intact; no reconstructed terrain was generated in this continuation. Next proposals must use complete observed landforms, explicit missing-observation support and appropriate subclass/section organization before numerical residual minimization.

### 6 November — author stopped Earth-gap reconstruction; production applicability gate

Earth-gap reconstruction and connected matching are closed by author instruction; preserve their evidence and costs, but do not resume them as a production prerequisite. Carry forward water/unknown-observation exclusion, compatible branch/section selection and drainage checks across both sides of edits. Use the already approved larger GIS banks for actual Cëaroi landform selection and holistic receiving-terrain adaptation. Artificial hole boundaries, frozen Earth context and exact hidden Earth heights are not authored Cëaroi obligations. Every further technical test must identify the actual target decision or defect it resolves; do not refine the synthetic benchmark for its own sake. Unknown water-covered beds remain unknown, not terrain guidance. The canonical LP repair plan's final production-focused section governs the new sequence, proposed review allowance and unresolved actual-support/author-feature gates. Existing caps remain unchanged until an explicit amendment is approved.
