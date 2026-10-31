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
