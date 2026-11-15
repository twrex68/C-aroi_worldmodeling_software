# Cëaroi World Modeling Software

Cëaroi World Modeling Software is a toolkit in development for building scientifically grounded physical models of fictional worlds. It combines author-defined geography and planetary conditions with numerical and procedural methods to develop terrain, drainage, oceans, climate, and environmental hazards, and to make the results usable through GIS datasets and an interactive globe.

It supports author-supplied maps and the generation of additional geography within defined limits, refining detail the author may not have drawn while preserving author-defined features.

Cëaroi is the toolkit’s first application and its main development case. The goal is reusable software whose world-specific constants, geography, and creative decisions are supplied through explicit configuration and data. Development emphasizes physical plausibility, traceable assumptions, reproducible results, and author control over the world being built.

The initial target is **rocky worlds with atmospheres and liquid water**. Biomes, ecology and natural-resource mapping are future extensions within the toolkit.

Canonical repository: [twrex68/C-aroi_worldmodeling_software](https://github.com/twrex68/C-aroi_worldmodeling_software).

This README is written primarily for the project author and code assistants working on the software.

- [Goals and scope](#goals-and-scope)
- [Global detail and refinement targets](#global-detail-and-refinement-targets)
- [Generation process and feedback flow](#generation-process-and-feedback-flow)
- [Intended outputs](#intended-outputs)
- [Current capabilities](#current-capabilities)
- [Repository organization](#repository-organization)
- [Development setup](#development-setup)
- [Data and model runs](#data-and-model-runs)
- [Working with code assistants](#working-with-code-assistants)
- [Detailed documentation and status](#detailed-documentation-and-status)
- [License](#license)

## Goals and scope

These are development goals and intended scope; implementation status is described separately below.

- **Preserve author intent.** Work from supplied maps, identified features, prescribed relationships and approved constraints. Generate missing geography and finer detail within those limits. Present conflicts and their consequences before changing an authored feature.
- **Build a coherent physical world.** Connect planetary conditions, geological setting, terrain, oceans, climate and hydrology. Keep their outputs geographically consistent and document assumptions, approximations and uncertainty.
- **Produce realistic, varied geography.** Use qualified Earth examples and scientific references to inform landforms, drainage, transitions and detail. Adapt them to the fictional world without exact copying or repetitive placement. Fill unspecified terrain logically from authored direction, approved district modules and neighboring terrain. The initial terrain build feeds hydrology and climate; those outputs then inform terrain refinement and affected downstream recalculation.
- **Support multiple worlds.** Keep world-specific parameters, geography, material properties and author decisions in configuration and data. Document each model’s supported conditions and demonstrate reuse beyond Cëaroi.
- **Make results useful.** Deliver linked GIS datasets and an interactive globe for investigating locations, exploring seasonal conditions and extracting regions for further work. Preserve terrain detail and feature identities through processing and export.
- **Make development reproducible and practical.** Extend existing tools, validate representative examples, preserve provenance and useful evidence, support interrupted-run recovery, and manage memory, CPU and disk use.

| Area | Intended core scope |
|---|---|
| Planetary setup | Physical and orbital parameters, coordinate systems, seasonal time axes and consistency checks. |
| Geographic inputs | Map interpretation and registration; feature identities, classifications, author constraints and permitted generation areas. |
| Terrain and marine geography | Geologically informed landforms, relief, valleys, plains, coasts, islands, fjords, bathymetry and natural regional joins. |
| Water systems | Drainage, rivers, lakes, outlets, catchments, runoff, discharge and water accounting. |
| Climate, oceans and hazards | Circulation, ocean and air temperatures, winds, precipitation, climate classification and selected seasonal hazards. |
| Delivery and inspection | Standard GIS exports, linked physical layers, an offline interactive globe and reproducible build records. |

The physical model supplies a foundation for worldbuilding and writing. Cultures, nations, history, characters, narrative and game mechanics remain authored in their respective tracks. Cëaroi’s particular resolutions, release requirements and acceptance decisions belong to its application-specific instructions. Including biomes, ecology and natural resources in the toolkit’s future scope does not add them to Cëaroi’s currently agreed release.

## Global detail and refinement targets

**Current Cëaroi land target, confirmed 11 November 2026: 50 m by 50 m horizontal cells globally**, with finer local refinement for TTRPG campaigns and writing. Retain actual terrain at the declared spacing through shaping, hydrology interfaces, refinement, assembly and GIS export. Viewer levels of detail and regional overviews are derived from those retained data. Upsampling a coarse surface does not supply missing fine terrain detail.

| Target | Meaning |
|---|---|
| Global land | A 50 m horizontal terrain grid. Existing finer plans and accepted 25 m evidence retain their actual resolution and provenance. |
| Elevation values | Heights are not rounded to 50 m increments. Horizontal cell spacing and vertical accuracy are separate quantities. |
| Feature detail | A feature generally needs several cells to describe its shape reliably. Smaller features may affect a cell's height or be retained as vectors, but a 50 m grid does not promise a resolved outline for every 50 m feature. |
| Representative Earth sources | Elevation data of 50 m or finer, subject to native/effective-resolution, datum, registration, imagery, land-cover and licence checks. Preserve finer native sources. Prefer bare-earth DTM/LiDAR; eligible DSMs retain explicit vegetation uncertainty, with calibration before applying confidence weights. |
| Selected local refinement | Refine campaign or writing areas further when needed, using retained sources, controls, district assignments, seeds and dependency history. Choose the local spacing for the intended use and measured resource cost; preserve parent feature IDs and regional connections. |
| Bathymetry and climate | Bathymetry spacing is a separate decision and may be coarser. Climate and ocean fields retain their own declared spatial and temporal support; displaying them on terrain does not make their effective resolution 50 m. |

The [machine-readable terrain policy](ChatGPT/world_model/profiles/worlds/cearoi/policy_v1.json) records these decisions. The globe charter's separate feature-identification requirements, 4 km over most of the planet and 1 km throughout its named areas of interest, remain review criteria rather than raster-spacing targets.

## Generation process and feedback flow

The first terrain build is a versioned starting point for refinement. Hydrology and climate generated from that build supply later terrain passes with runoff, drainage and environmental context. Terrain changes then require affected downstream products to be recomputed and checked against the new geography.

```mermaid
flowchart TD
    A["World parameters and authored geography"] --> B["Registered controls and qualified district reference banks"]
    B --> C["Initial land and marine terrain"]
    C --> D["Hydrology, climate and ocean models"]
    D --> E["Terrain refinement from modeled feedback"]
    E --> F["Recompute affected physical layers"]
    F --> G{"Scientific checks and author review"}
    G -->|"Further refinement needed"| E
    G -->|"Accepted generation"| H["Linked GIS, offline globe and build package"]
```

1. **Define and register the world.** Supply planetary/orbital parameters, coordinates, time axes, authored maps, identified features and prescribed relationships. Record uncertainties and explicit controls before generating missing geography.
2. **Build district modules from qualified examples.** Each district and subdistrict needs 7-15 distinct Earth landscapes from different geographic regions. Each representative sample covers 1,000-5,000 km2, and each bank totals at least 10,000 km2, with at least three continents represented where possible. Samples must show terrain complexity, landform organization and transitions to neighboring terrain. Favor more good examples within the band; never lower data quality to meet count, area or geographic targets. Preserve imagery, datum, effective-detail, uncertainty and no-copy checks. Document genuine geographic/data limitations; raw downloads, neighboring crops and provider tiles do not complete a bank.
3. **Generate the initial physical geography.** District carvers consume the examples to reproduce terrain types and process behavior in new landforms under authored geography, geological context and neighboring terrain. Exact copy/paste mosaics of Earth landscapes are prohibited. Reference-bank area does not cap the generated area. Separate fitting tests establish erosion, carving, stitching, smoothing and preservation behavior. Fill unspecified terrain logically without requiring every cell or district to be drawn. Modules record natural neighboring terrain; the fraction of borders without an Earth corollary defaults to zero, with authored geography taking precedence.
4. **Model water, climate and their feedback.** Generate the applicable drainage, lakes, runoff, ocean and atmospheric fields on the initial geography. Feed versioned outputs into terrain refinement while preserving authored features, prescribed hydrology and accepted geographical obligations.
5. **Recompute and verify the changed generation.** Rebuild affected hydrology, climate, joins, morphology checks and exports. Check complete receiving context, every relevant drainage branch, Earth-like district organization and absence of recognizable copying. Preserve earlier generations and label stale dependent outputs until their replacements are verified.
6. **Review and deliver.** Reopen saved data independently, inspect regional context plates, obtain applicable author acceptance and assemble one consistent release. Retain inputs, code/runtime versions, parameters, seeds, uncertainty, provenance and recovery checkpoints for later local refinement.

This is the intended end-to-end process. The [implemented feedback step and its evidence](ChatGPT/world_model/CALIBRATION_REFINEMENT_INTEGRATION_2026-11-11.md) demonstrate a bounded diagnostic interface; the complete real-unit cycle and whole-world release remain in development.

## Intended outputs

The intended product is an explorable physical world and a reusable geographic dataset for worldbuilding, TTRPG preparation and writing. Cëaroi's [ratified product charter](ChatGPT/world_model/GLOBE_FINISHED_PRODUCT_CHARTER_2026-10-29.md) defines the agreed release:

| Output | Intended contents |
|---|---|
| Physical terrain and water layers | Land elevation, shoreline and island ownership, water surfaces and identities, lake beds/depths, fjord beds, bathymetry, connected rivers and catchments on the same accepted geography. |
| Climate, ocean and seasonal layers | Currents and sea-surface temperature; winds and air temperature; precipitation, aridity and climate classification; runoff/discharge; and the agreed tropical-cyclone, convection and monsoon hazard layers. Declare units, uncertainty and calibrated likelihood/frequency semantics. Cëaroi precipitation, winds and launch storm displays use 16 phases of its 620-Earth-day year. |
| Standard GIS package | Lossless tiled GeoTIFF/COG fields and linked GeoPackage features with persistent IDs, explicit CRS/vertical datum, masks, units, effective resolution and lineage. ArcGIS Pro readback gates Cëaroi's first final release; QGIS application validation follows as a compatibility milestone. |
| Offline interactive globe | A local browser bundle with global/regional zoom, three authored house styles, layer controls, point/source queries, saved pins, great-circle distances, polyline routes, elevation profiles and the seasonal slider. All styles and queries use the same accepted release data. |
| Reproducible build package | Release manifest, exact generation/dependency hashes, source and control identities, code/runtime versions, seeds, parameters, coverage, review decisions and rebuild/recovery instructions. Preserve finer source data for later selected refinement. |

Regional and fine-context maps support review and extraction for later work. Separate map extracts and a novel handoff are not additional final-sign-off deliverables under the current Cëaroi agreement. Biomes, ecology and natural-resource maps remain future toolkit extensions. Intended outputs are distinct from the implementation demonstrated below.

## Current capabilities

The [original-error path tests](ChatGPT/world_model/ORIGINAL_ERROR_PATH_SELECTION_2026-11-14.md) reject unsuitable routes before fitting new heights. The conservative pointwise proposal blocks part of the fixture; prior-pair guidance drains the complete fixture but has a provably excessive final-error lower bound. Other shared trees are not ruled out by the broader all-path bound. Controls, references and physical/morphology limits stay fixed. This adds experimental refusal evidence, not a terrain repair; production code is unchanged and the 443-test pass carries.

The [joint drainage topology experiment](ChatGPT/world_model/JOINT_DRAINAGE_TOPOLOGY_2026-11-14.md) now changes initialization and final paths together while preserving the original controls, physical limits, incision and maximum-error references. It drains the complete analytical fixture, but final squared error worsens and three terrain measures still fail. An independent lower bound excludes this particular shared tree from the old final-error gate, so further weight tuning on it is deferred. Other joint paths or coupled separate forests remain possible investigations. Production code is unchanged; the 443-test result carries and full LP remains held.

The [shared drainage feasibility tests](ChatGPT/world_model/SHARED_DRAINAGE_FEASIBILITY_2026-11-14.md) explain all 3,034 blocked cells and show that initialization affects both later cut intervals and required edge drops. A generic shared-witness corridor preserves original references, controls and limits, but returns the old terrain exactly. The next proposed test chooses initialization and carving paths together. The tested conservative corridor did not repair morphology; coordinated improvements outside it, even with retained trees, are not ruled out. Production code is unchanged; the 443-test result carries and full LP remains held.

The [drainage-aware guidance experiment](ChatGPT/world_model/DRAINAGE_HEADROOM_GUIDANCE_2026-11-14.md) improves three of four morphology measures and shortens typical straight drainage in the failure fixture, but fails the original final error reference and increases squared error. A stricter initialization still cannot support complete later drainage within the original reference and cut limits. Extra conservative constraints were separately identified and removed from that diagnosis. Initialization and carving need a shared feasibility obligation before this approach can be adopted. Production code is unchanged; the 443-test pass carries and full LP remains held.

The [stage-loss diagnosis](ChatGPT/world_model/STAGE_LOSS_AND_DRAINAGE_HEADROOM_2026-11-14.md) now separates request generation, clipping, routing constraints and carving. Exact replay and independent all-path certificates show that many requested valleys lie below any height that can drain to the fixed outlets. Carving temporarily restores detail, then final projection removes inadmissible cuts and restores most initial long straight paths. The next software test is drainage-aware request guidance under the original error reference, controls, limits and morphology ranges. This is evidence, not a production fix; the 443-test pass carries unchanged and full LP remains held.

The [ceiling-guided routing repair](ChatGPT/world_model/CEILING_GUIDED_ROUTING_2026-11-14.md) adds a generic opt-in path proposal to the existing district generator. It improves the frozen failure fixture by 21.96 percent in initialization squared error under the unchanged maximum-error cap, exact controls and physical limits. A shared represented-drop rounding defect is also fixed. All 443 local tests and independent saved-field checks pass. Three morphology ranges still fail and long straight drainage remains, so the full LP and real-attempt holds remain. No source patches or world-specific exception enter the method.

The [request-floor diagnosis](ChatGPT/world_model/REQUEST_FLOOR_CONFLICT_DIAGNOSIS_2026-11-14.md) localizes the rejected proposal to one algorithmic fitting-error cap. All 127 conflicts disappear in the unchanged physical bounds; preserving fixed ceilings does not change the proposal. Independent path certificates identify an 11 cm cap discrepancy for this forest, without changing controls or selecting new terrain. The next test must find a better route under the original error cap; morphology remains held.

The [shallow-baseline failure comparison](ChatGPT/world_model/SHALLOW_BASELINE_FAILURE_FIXTURE_2026-11-14.md) now reproduces the held terrain failure numerically in a 177,317-cell analytical fixture. The requested surface meets the original ranges, but v145 and v146 return identical failed slope/Hurst and long straight drainage. The new path proposal conflicts at 127 interval cells and falls back safely. Controls, bounds and ranges remain unchanged; the next repair must pass this frozen regression before another real attempt. No new production release or visual acceptance.

The [request-guided component repair](ChatGPT/world_model/REQUEST_GUIDED_PATH_REPAIR_2026-11-14.md) removes the proved unnecessary changes in the small outlier fixture and reduces initialization error on a manufactured 50 m component while preserving controls, bounds and the original morphology ranges. The existing flood proposes paths and the existing fitter judges them; invalid or non-improving proposals retain the old feasible result. Both old and new versions pass the four ranges on that component, so this does not demonstrate repair of the held real-frame banding. The opt-in route remains limited to manufactured components; real-unit execution is refused.

The [morphology gate](ChatGPT/world_model/MORPHOLOGY_GATE_AND_FAN_CONSUMER_2026-11-14.md) makes failed or unsupported reference-range measurements an explicit held result in the existing carver. The saved inland candidate still fails median slope and Hurst; a draining result is not accepted terrain. The [D11 consumer draft](ChatGPT/world_model/D11_CONSUMER_CONTRACT_DRAFT_2026-11-14.md) now names the fan geometry and source-role measurements needed before further collection. It is not a qualified fan bank or implemented fan carver. The [standing test allowance](ChatGPT/world_model/SHORT_TEST_EXECUTION_POLICY_2026-11-14.md) permits intended-short local test jobs up to 600 seconds without repeated small time requests.

**Progress updated 14 November 2026; setup review 11 November.** The project contains working modeling code, reusable utilities and substantial Cëaroi-specific results. Integration into a complete, portable workflow remains in progress. A fresh clone does not yet provide a complete world-generation run.

The [13 November progress review](ChatGPT/world_model/DEATH_VALLEY_IMAGERY_RECOVERY_2026-11-13.md) separates source qualification from software readiness. Death Valley dated imagery and partial holds are verified and its review is inspected; no new bank is admitted. Eleven rosters are approved, but their banks remain unqualified. The first real inland 50 m candidate exists and fails drainage; the complete plate also needs the 50 m manifest, tiling/dispatch and marine/export proofs. The full LP hold remains.

The [bounded drainage contracts](ChatGPT/world_model/BOUNDED_DRAINAGE_CONTRACTS_2026-11-13.md) now enforce finite-cut feasibility and witnessed fixed-control outflow. A full-size construction hold prevents a repeat of the failed recipe before generation; small analytic fixtures exercise refusal, retained diagnostics and valid draining cases. All 399 local tests pass with zero skips. These guards do not repair the saved inland terrain. The subsequent construction work below addresses feasibility; morphology and novelty remain open. Dated June 2024 Death Valley imagery now covers 33.1075 km2 of mapped alluvial candidate, including six registered 1 km measurement opportunities; exact roles, works, uncertainty and bank qualification remain open. No new terrain attempt or source admission.

The [feasible-construction and fan-window proof](ChatGPT/world_model/FEASIBLE_DRAINAGE_AND_FAN_WINDOWS_2026-11-13.md) now demonstrates bounded, fixed-control-preserving drainage on an analytic fixture. All 11.86 million unchanged real control cells admit feasible intervals under explicitly local physical grades, independently checked; no real height field was generated. Five Death Valley windows qualify for relative mixed-context comparison, while W1 retains an observed-feature hold. These are measurements within one landscape, not six examples or a qualified D11 bank. The subsequent [bounded construction integration](ChatGPT/world_model/FEASIBLE_CONSTRUCTION_INTEGRATION_2026-11-13.md) adds an explicit v142 component option with preserved historical defaults, local positive-grade intervals and separately retained requested/realized cuts. All 405 local tests pass with zero skips. Independent analytical checks preserve all controls and drain every cell within the declared bounds. The [saved component review](ChatGPT/world_model/BOUNDED_COMPONENT_REVIEW_2026-11-14.md) now verifies drainage across all 65,536 cells and exact controls, but holds v142 for stepped horizontal valleys. Forcing the incidental baseline witness directions was an excessive implementation constraint, not an authored requirement. Only 62.92% of requested cut volume survives; roughly half the interior witness edges bind. The subsequent [v143 repair](ChatGPT/world_model/REQUESTED_DRAINAGE_PATHS_2026-11-14.md) selects drainage paths from the requested terrain within the actual height/control bounds. It preserves a feasible transverse trough exactly and independently drains all 15,851 analytical fixture cells. All 410 local tests pass with zero skips. The [saved v143 comparison](ChatGPT/world_model/REQUESTED_PATH_COMPONENT_REVIEW_2026-11-14.md) now drains all 65,536 cells, preserves all 1,274 controls and substantially reduces the horizontal terraces: east-west channel edges fall from 66.22% to 31.68%, and retained requested cut volume rises from 62.92% to 92.73%. The author [accepted this component improvement](ChatGPT/world_model/COMPONENT_ACCEPTANCE_AND_SCALE_PLAN_2026-11-14.md) on 14 November; the unchanged component judgment is closed. Broader morphology, novelty, real-size applicability and the missing reference banks still precede full LP release. Header checks identify 1,186,418,100 raw bytes for the full inland checkpoint, exceeding the old internal 1 GiB journal guard. Analytical kernel checks pass through 262,144 cells, but do not establish whole-producer runtime or memory. The global memory allowance remains 32 GiB; the recent 4 GiB allocations were for small component jobs. The subsequent [scoped integration](ChatGPT/world_model/SCOPED_REQUESTED_INTEGRATION_2026-11-14.md) binds v144 to the existing real-unit route and budgets all 22 retained fields. The [completed validation](ChatGPT/world_model/SCOPED_INTEGRATION_VALIDATION_2026-11-14.md) now passes 413 local tests with zero skips. Both analytical memory probes pass, including iterative-search overlap; their approximately 4.95 GB full-frame planning projection is not a complete memory bound. The [full-frame continuation](ChatGPT/world_model/FULL_FRAME_REQUESTED_PATH_TEST_2026-11-14.md) binds the v141 helper and the author-approved v2 scope. Its one real attempt stopped at an inner validator cap before saving terrain. That scope-propagation omission is repaired; 415 local tests pass with zero skips, including the complete constructor above the old component limit. The approved [retry](ChatGPT/world_model/FULL_FRAME_DRAINAGE_RETRY_2026-11-14.md) now saves and independently drains all11.86 million cells, preserves every fixed control and respects local bounds without final raises. Whole-producer time is323.32 seconds at5.07 GB peak. Its single review remains held for parallel diagonal channels and three failed reference measures. Saved-stage analysis localizes flattening to initialization. The [opt-in selector repair](ChatGPT/world_model/INITIALIZATION_SELECTION_REPAIR_2026-11-14.md) now passes43 independent solver comparisons and421 local tests, preserving default behavior and physical bounds. Its analytical fixture improves height error, bias and median slope. The [approved inland attempt](ChatGPT/world_model/INLAND_L2_PUBLICATION_STOP_2026-11-14.md) wrote all22 field payloads but stopped before checkpoint commit because the1.25GB logical output cap omitted the temporary second hard-link name. Shared identity, hash/CRC/header checks pass; no completed terrain or morphology result is claimed. The [completed retained-array audit](ChatGPT/world_model/RETAINED_INLAND_ARRAY_AUDIT_2026-11-14.md) now independently verifies every cell, control, drainage path and physical bound without regenerating terrain. Its single diagnostic review still shows stepped bands and diagonal paths. Initial bias is reduced and final relief meets range, but median slope and Hurst remain outside; morphology and production publication remain held. The [analytical path diagnosis](ChatGPT/world_model/DRAINAGE_PATH_DIAGNOSIS_2026-11-14.md) now proves one avoidable forest restriction: on the existing 1,089-cell fixture, a physically admissible one-cell change attains the request-error lower bound while the selector changes 186 cells. The better field violates 95 chosen-forest edges. Rotation/reflection checks do not show traversal-order dependence. Real-frame applicability must be checked before a production repair or another terrain attempt. The [audit follow-up](ChatGPT/world_model/AUDIT_BASELINE_DROP_FOLLOWUP_2026-11-14.md) verifies baseline-dependent drops on 96.73% of near-binding real initial edges. A controlled flat/tilted fixture isolates sensitivity to that rule while keeping requests, controls and absolute intervals fixed. Both versions remain directionally structured, and the flat case has worse error; removing the fallback is not a demonstrated repair. Fixture morphology gates and explicit consumer obligations now precede more real attempts or source screening. Scientific and full-plate readiness remain unproved. Marine controls verify; P1f requires final shoreline before sea polygon extraction.

| Area | Demonstrated capabilities | Remaining work |
|---|---|---|
| World configuration and geometry | World, grid and field definitions; explicit units and datums; map registration, spherical geometry and cell-area calculations. | Selected utilities support multiple world profiles. A complete second-world workflow remains unproven. |
| Author-supplied maps | Tools for registering map sheets, extracting and classifying features, and carrying authored controls into terrain work. | Generalize remaining Cëaroi-specific conventions and retain author review of ambiguous interpretations. |
| Terrain | Producers for uplift, terrain evolution, glacial and fjord carving, plains, regional joins and drainage conditioning. Recent pilots retain actual 25 m terrain and use multiple fine-resolution Earth references. The complete first basin's [50 m coordinate/control grid is verified](ChatGPT/world_model/UNIT1_50M_CONTROL_SUPPORT_2026-11-11.md); it carries coarse controls, not newly generated fine terrain. | Complete terrain-subclass coverage, qualified source area, integration across all fine-resolution stages, connected fitting and production acceptance. Existing approvals apply to their specific examples and features. |
| Hydrology | Routing and graph validation, discharge calculations, lake-storage and water-budget tools, and historical river-network outputs. | Integrate and validate complete water systems on the rebuilt terrain. |
| Refinement feedback | An opt-in chain step verifies runoff from pinned climate and parent terrain, feeds it into runoff-aware terrain refinement, preserves protected cells and prior generations, and marks affected downstream products for rebuilding. A manufactured 50 m proof and recovery tests pass. | Calibrate physical parameters, regenerate climate/hydrology on an actual changed unit, and verify the full coupled cycle. The real 50 m Lishan/Palantine test plate remains pending. |
| Oceans, climate and hazards | Ocean, temperature, wind, precipitation and climate-classification models with saved Cëaroi results; historical hazard code. | Recompute and validate against updated geography and bathymetry, and complete the intended seasonal hazard outputs. |
| GIS export | Lossless raster-conversion pilot with coordinate, value and mask checks; saved ArcGIS Pro reader and rendering validation covering 99 rasters. | Whole-world production export, the complete persistent-ID vector package and QGIS application validation. |
| Reproducibility and testing | Provenance, dependency checks, completion records, checkpoints, resource controls and deterministic tests. Tests run locally with committed reports and source-bound attestations. GitHub is version control and evidence storage; the hosted test workflow is disabled. | Complete production-path recovery and integration proofs. Automated checks establish their tested behavior; scientific and author acceptance remain separate. |
| Interactive globe | Documented requirements and delivery design. | The offline globe application and accepted integrated release remain to be completed. |

Cëaroi remains the main integration and validation case. Detailed producer versions, experiments and evidence belong in the [current integration plan](ChatGPT/world_model/LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md), [production manifest](ChatGPT/world_model/profiles/lp_production_manifest_v6.json), [test guide](ChatGPT/world_model/TESTING.md) and [scientific work record](ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md). The work record is chronological: later decisions qualify or supersede earlier entries.

Current direction, author correction of 12 November: [collect representative landscapes for district carvers](ChatGPT/world_model/DISTRICT_REFERENCE_GOALS_2026-11-12.md), then demonstrate new 50 m Lishan/Palantine terrain informed by those examples. The 7,774 km2 estimate and rigid single-use source-capacity calculation belong to the historical fitting/reproduction test; they do not size generator banks or block their collection. No bank is complete from raw counts or fitting-mask acceptance. The [recurring audit prompt v3](consulting%20-%20claude/proposed_prompts/CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v3.md) checks this corrected path, the feedback cycle and intended outputs.

The author confirmed the Spanish, Southland and recovered Uruguay study windows with their recorded roles, exclusions and limitations. The [source-use qualification](ChatGPT/world_model/SOURCE_USE_QUALIFICATION_2026-11-12.md) binds **eight regional examples totaling 12,322.325625 km2 across North America, South America, Europe and Oceania** in manifest v6. They are qualified for relative landform comparison through an executable consumer that enforces eligible observation support and separate terrain roles. USGS supplies 54.95 percent of source area, IGN/CNIG 18.96 percent, the Southland/LINZ lineage 16.14 percent and IDE Uruguay 9.95 percent. This is use-specific source qualification, not acceptance of generated terrain.

The [12 November qualification checks](ChatGPT/world_model/A1_REFERENCE_QUALIFICATION_2026-11-12.md) close the four US landscape-complexity/context checks and support counting Cordoba and Guadalete as separate local examples, while recording their shared Andalusian parent and IGN provider. The confirmed Uruguay landscape contains **1,225.993125 km2**, with unchanged old heights and conservative exclusions shown in its [accepted review plate](ChatGPT/world_model/evidence/LP_R04_20261025/urp12/out/review_uruguay_reference.png). This replaces its earlier undersized representative-sample accounting; recovered tiles are not additional examples. The consumer now rejects absolute-height fusion, invented error weights, erosion-rate calibration and Earth-patch seed export. Local absolute error remains unknown; provider specifications and delivery agreement do not supply calibrated uncertainty. Other district banks retain their raw collection records; none is newly certified complete.

The eight landscapes retain **12,071.28 km2 of complete eligible 50 m comparison cells**, each still above 1,000 km2. Measurements at 50, 250 and 1,000 m use complete eligible line segments, preserve mixed-landscape roles and exclude uncertain role boundaries from role-specific summaries. Independent source readback verifies all nine frames and 240 distributions. The next integration route is to qualify the opt-in carver component below, bind the real-unit controls, generate a bounded 50 m Lishan/Palantine result, then check morphology/topology, novelty and hydrology. The historical Earth-patch fitting path cannot stand in for that carver. No further A1 source acquisition is indicated by these checks. Under the author's standing instruction, sources and plates that demonstrably meet the established qualifications are accepted without a repeat content-approval request; resource limits and unresolved exceptions remain explicit.

The [descriptor integration](ChatGPT/world_model/DESCRIPTOR_INTEGRATION_2026-11-12.md) repairs the concurrent carver study's source-use violations through that same eligibility boundary. Seven reviewed A1 cores have measured slope, complete 1 km relief and complete-segment roughness; Uruguay remains mixed context. Only Kansas and Cordoba have enough complete 4 km windows for the study's aggregate at that scale. Missing measurements remain missing. Per-example ranges describe spatial variation; they are not error weights or universal acceptance limits. Routing within fragmented eligible masks is retained solely as a truncated-domain diagnostic and excluded from conditioning targets. The prior v5 envelope is not qualified under v6.

The [first opt-in carver component](ChatGPT/world_model/DISTRICT_CARVER_PROTOTYPE_2026-11-12.md) creates new manufactured 50 m terrain from scalar reference ranges through the existing plains producer and chain. Earth height patches are not inputs. Its original final fill created comb-like drainage and remains held. The [connectivity repair](ChatGPT/world_model/DISTRICT_CONNECTIVITY_REPAIR_2026-11-12.md) bounds initialization and incision against fixed receiving heights, then uses protected cut-only breaches. The approved v134/v16 comparison exposes widespread parallel, grid-aligned drainage despite passing raw-flow checks. Its global reduction of initial noise is held. The diagnosed v136/v17 successor applies receiving-height limits locally and repairs equal/sub-resolution drainage edges. Independent readback verifies every cell reaching the boundary, all 1,274 fixed cells exact and no final conditioning raises; maximum additional cut is 11.19 m. It retains 91.15% of the requested perturbation RMS, with the local upward adjustment of negative initial excursions explicitly recorded. Four descriptor comparisons overlap observed ranges. Its approved comparison shows the widespread parallel-channel artifact is substantially reduced and branching varies across the domain; straight reaches remain beside the manufactured fixed channel. This closes the observed component defect, not reference-matched district morphology or novelty qualification. Real-unit course/receiving/edit-domain bindings, natural-neighbor integration and the full hydrology/climate/refinement cycle also remain open. The default production holds and historical terrain pins are unchanged.

The [real-unit registration](ChatGPT/world_model/REAL_UNIT_CONTROL_REGISTRATION_2026-11-12.md) verifies the full inland support and separates its accepted pilot outlet, parent-basin cut and distant Palan Sea endpoint. Historical Earth-source trees and coarse receiver traces are not fixed authored rivers. Existing variable-metric preparation and raw-flow checks process all 11.86 million unchanged control cells within a 1.08 GB measured peak; the full carver still needs metric, edit/context and receiving-interface integration before a real-unit attempt. No new terrain or review image was produced by that audit.

The [metric and receiving-interface integration](ChatGPT/world_model/METRIC_RECEIVING_INTEGRATION_2026-11-12.md) adds latitude-dependent cut-only repair, spherical channel-width distances and area-weighted cut volumes while preserving the scalar route. Its real-frame preparation records 5,318 incoming and 4,436 outgoing edges; independent readback checks every control cell reaches a witnessed exit and preserves the accepted pilot anchor. The context collar remains a numerical proposal. Initialization and final descriptors still require metric integration, so this preparation cannot execute terrain generation; the component cell guard and default production holds remain unchanged.

The subsequent [metric initialization preflight](ChatGPT/world_model/METRIC_INITIALIZATION_PREFLIGHT_2026-11-12.md) integrates physical noise coordinates, complete 1 km relief windows, spherical control taper and initial channel widths in the same plains producer. The opt-in metric component also measures its four conditioning quantities on the registered grid and retains checkpoint/resume checks. Its real-control headroom diagnostic verifies all 11.86 million cells without producing terrain: the accepted anchor and context remain exact, and every proposed editable cell has room for the current incision budget. Original Earth measurements and their code identities remain unchanged. The real Lishan/Palantine attempt still requires a complete working-set and publication bound, executable control/receiving bindings and an available attempt/layout allowance; the 262,144-cell component guard remains. Physical metric integration is no longer the missing kernel, but this does not establish district morphology, novelty or the full hydrology/climate/refinement cycle.

The [receiving-stencil and scaling checks](ChatGPT/world_model/RECEIVING_STENCIL_AND_SCALING_2026-11-12.md) complete incoming neighbor coverage with a two-cell outer witness and prove that editable interior cells cannot change the recorded boundary crossings. All 5,318 incoming and 4,436 outgoing edges remain unchanged. Compiled outlet tracing returns identical roots on all 11.86 million cells and is 6.6 times faster for that operation. The metric adapter now publishes through the existing journal using a file instead of a second complete byte buffer. Exact readback of a full-size unchanged height field passes. Complete retained stages require about 806.8 MB before compression; visible-array measurements project to about 3.10 GB before native workspace and temporaries. These observations guide the full-size plan but do not qualify its complete working set or release generation. Existing component, checkpoint, attempt and layout limits remain.

The author approved the [full-run execution plan](ChatGPT/world_model/FULL_RUN_EXECUTION_PLAN_2026-11-12.md), and the [first inland 50 m test](ChatGPT/world_model/INLAND_50M_TEST_2026-11-12.md) now retains actual generated terrain on all 11.86 million cells. It completed in 178.20 seconds with a 3.18 GB job peak, below its 900-second and 16 GiB caps. The scoped profile binds the exact registered frame, controls, recipe and authority; default component limits remain unchanged. The candidate is **held for failed drainage**, with 121,671 raw interior sinks despite all four scalar reference ranges passing. Maximum additional connectivity cut is 60.26 m and final repair raises no cells; initialization's receiving-height adjustment remains separately recorded. The saved stages support independent readback and one diagnostic review layout. This is an inland component test, not a completed Lishan/Palantine sheet. Complete receiving terrain to the sea, district morphology, novelty and the later hydrology/climate/refinement cycle remain open. Diagnose the retained failure before proposing another candidate; no further A1 source round is indicated.

The author's later 12 November decisions hold the **full LP plate until nine currently unbanked classes have qualified banks**, organized into eleven banks. The [complete Codex instructions and roster runbooks](ChatGPT/world_model/runbooks/nine_class_20261112/README.md) prepare signature cards, 15-20-candidate longlists, bounded screening and one approval plate per bank, stopping before fine acquisition. Normal banks still require 7-15 examples; only these eleven may use a documented shortage exception of at least five qualified examples, without lowering sample/total area or quality. Labelled temporary fill is limited to D09 instances bound to A2-A5, D01 alpine and D15 fjord; its proof gate remains open. No fill or two-pass placeholder build is allowed for the nine missing-bank classes. LP marine targets are 250 m on shelves/coastal water and 1 km in deep basins, covering Libera/Kunis and remaining shelf to the break. Full-stage retention uses configured F: storage; the 60% system-resource allowance applies to aggregate production, not roster work or unspecified proof runs. These decisions are recorded in a [non-executable policy draft](ChatGPT/world_model/runbooks/nine_class_20261112/PRODUCTION_POLICY_DRAFT.json); existing executable pins and production holds remain.

The [review evidence](ChatGPT/world_model/RETAINED_SOURCE_REVIEW_2026-11-12.md) preserves the approved 1,240.659375 km2 Cordoba, 1,096.086250 km2 Guadalete and 1,988.540625 km2 Southland windows. District cores remain separate from neighboring context, including Southland's structural hills and lowlands. Existing heights, exclusions, earlier manifests and runner/stage pins are preserved. Further acquisition should follow measured quality, count, area or variety gaps; current numerical size totals alone do not require another A1 download. The local test wall cap is 300 seconds.

The [13 November roster round](ChatGPT/world_model/NINE_CLASS_ROSTERS_2026-11-13.md) provides eleven signature cards, 165 candidate entries and eleven inspected review pages. The author has approved all eleven rosters and their proposed study windows. Each bank has 7-8 preferred regional leads across at least three continents; provider concentration, shared-parent sensitivity and cross-bank reuse remain explicit. Approval releases source qualification within existing resources. It does not qualify the examples or release terrain generation.

The [source qualification and supervisor repair](ChatGPT/world_model/ROSTER_QUALIFICATION_AND_SUPERVISOR_REPAIR_2026-11-13.md) checks complete 50 m numeric support in all 29 retained grids. Napf's gaps principally reflect unattempted tile downloads; Maniototo's retained lidar product has a survey-coverage gap, independently supported by regional documentation. Exact roles, dated imagery, exclusions, uncertainty and usable areas remain open. No new bank is qualified. The first Ruby Valley catalogue requests returned HTTP 504 and acquired no elevation data. The failed inland candidate and full-plate hold remain unchanged.

The [source-role qualification pass](ChatGPT/world_model/SOURCE_ROLE_QUALIFICATION_2026-11-13.md) retrieves complete bounded geology queries for Western Cascades and Canterbury and prepares provisional 50 m role masks. The [Canterbury continuation](ChatGPT/world_model/CANTERBURY_IMAGERY_COMPLETION_2026-11-13.md) completes all 345 dated imagery tiles, independently checks every saved image pixel and verifies complete overview support for the retained 2,493.0225 km2 study window. The [Canterbury qualification review](ChatGPT/world_model/CANTERBURY_SOURCE_QUALIFICATION_2026-11-13.md) now verifies 571 frozen survey items, maps potential contributor overlap, corrects the fan/scree taxonomy, and independently checks partial exclusion masks in one inspected layout. Explicitly mapped fan interior is 97.67 km2; 93.2075 km2 remains after known holds. The 2,015.6725 km2 landscape remainder is unqualified context/candidate support. The subsequent [core and works checks](ChatGPT/world_model/CANTERBURY_CORE_CHECKS_2026-11-13.md) verify complete finer geomorphology, land-cover and road queries. Original geometry recovery removes a temporary simplified-map hold. Final conservative screening leaves 1,394.0875 km2 of unqualified landscape/context, including 48.6950 km2 of dual-mapped fan candidate and 352.2725 km2 of general-bedrock candidate; these are not qualified D11 or D02 cores. A bounded 4 m imagery detail confirms relict, dissected fan settings with works and wooded margins. Exact fan sectors/apex/toe and structural mountain-front boundaries, measurement-relevant works exclusions and local uncertainty remain open; no example is newly admitted. Complete image coverage is not eligible source area. Flat Tops imagery remains partial at 61.20 percent of overview pixels; its local boundaries and Western Cascades imagery remain open. The [fan-support check](ChatGPT/world_model/CANTERBURY_FAN_SUPPORT_2026-11-13.md) finds zero complete 1 km or 4 km fan windows on the registered sampling grid; four possible 1 km centres lie off that phase. Two inspected 4 m details show multiple feeder sectors, relict surfaces and works. Smaller-scale support remains possible, so this is a limitation on available measurements, not a new core-area minimum or blanket landscape rejection. The next proposed checks use retained Guadix fan/glacis evidence and Canterbury structural-core opportunities. No new example or bank is qualified. Source-use manifest v6 and the full LP hold remain unchanged.

The local supervisor failure was reproduced as a Windows process-quota exhaustion caused by an extra Python launcher. Running the existing test entry in the owned process fixes the launch topology while retaining the original resource limits and deadlines. The controller fixture also preserves null-completion failures without masking their cause. The corrected full suite passes 395 tests with zero skips; software checks do not certify terrain or reference-bank quality.

## Repository organization

The repository currently preserves its inherited layout because imports, scientific records and saved assets refer to these paths. Use the [code map](ChatGPT/project_repository_20261009/CODE_MAP.md) and [source catalogue](ChatGPT/project_repository_20261009/catalog/code_inventory.csv) to find existing work before adding or moving code. The catalogue describes its recorded scan; check the current source and handoff for subsequent changes.

| Location | Purpose |
|---|---|
| [`ChatGPT/world_model/`](ChatGPT/world_model/) | Reusable modeling utilities, contracts, geometry, water accounting, provenance and recovery. |
| Its [`profiles/`](ChatGPT/world_model/profiles/), [`tests/`](ChatGPT/world_model/tests/) and [`tools/`](ChatGPT/world_model/tools/) directories | Configuration, automated tests and supporting commands. |
| [`v3_new_world/modeling/scripts/`](v3_new_world/modeling/scripts/) | Numerical producers, runners, renderers and validators. The selected pipeline determines which versions are active. |
| [`ChatGPT/gis_conversion_pilot_20261002_v1/`](ChatGPT/gis_conversion_pilot_20261002_v1/) | GIS conversion and validation tools. |
| [`ChatGPT/project_repository_20261009/`](ChatGPT/project_repository_20261009/) | Code catalogues and environment, data and version-control guides. |
| [`AGENTS.md`](AGENTS.md), [`prompts/`](prompts/) and the [Operating Law](consulting%20-%20claude/proposed_prompts/CEAROI_OPERATING_LAW.md) | Instructions for code assistants and project working rules. |
| Root author rulings and handoffs; [`reference/`](reference/), [`guidelines/`](guidelines/), [`Review/`](Review/) and [`canon_final/`](canon_final/) | Cëaroi-specific decisions, inputs and acceptance evidence. Large-asset availability follows the storage policy. |
| [`.githooks/`](.githooks/) and [local attestations](ChatGPT/world_model/attestations/README.md) | Local repository checks and source-bound test evidence; hosted tests are disabled. |
| [`modeling/`](modeling/), [`Claude outputs/`](Claude%20outputs/) and archive/source-snapshot trees | Earlier implementations and historical evidence. Inspect their recorded status before reuse. |

Earlier implementations and archived source remain available as evidence and reuse candidates. Their presence does not identify them as the current implementation.

## Development setup

Use **Python 3.13, Git and Git LFS**. Windows PowerShell is the primary documented environment; Linux notes follow. The setup below prepares code validation and small tests. Individual model stages and GIS applications may require additional dependencies and separately managed data.

Obtain a checkout of the [canonical repository](https://github.com/twrex68/C-aroi_worldmodeling_software), or reuse an existing working checkout. For a new environment, follow any applicable local installation approvals before installing dependencies. Existing approved environments may be reused by setting `$modelPython` to their executable and omitting environment creation and installation.

From the repository root in PowerShell:

```powershell
py -3.13 -m venv ChatGPT/world_model/.venv
$modelPython = (Resolve-Path 'ChatGPT/world_model/.venv/Scripts/python.exe').Path
& $modelPython -m pip install -r ChatGPT/world_model/requirements-local.txt

git config --local core.autocrlf false
git config --local core.hooksPath .githooks
git config --local cearoi.python $modelPython

$env:PYTHONPATH = (Join-Path $PWD 'ChatGPT') +
    [IO.Path]::PathSeparator +
    (Join-Path $PWD 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:NUMBA_NUM_THREADS = '1'

& $modelPython -B -m world_model check-world ChatGPT/world_model/profiles/example_world_v1.json
& $modelPython -B -m world_model.production_readiness ChatGPT/world_model/profiles/lp_production_manifest_v4.json

$testReport = 'test-results/local-' + [guid]::NewGuid().ToString('N') + '.json'
& $modelPython -B ChatGPT/world_model/tools/run_contract_tests_v5.py --report $testReport
```

Check each command’s result before continuing, particularly environment creation and dependency installation. Preserve the byte-preservation policy in [`.gitattributes`](.gitattributes). The repository hook uses the configured Python executable to check staged content; the push hook invokes Git LFS.

The [local dependency file](ChatGPT/world_model/requirements-local.txt) uses the existing numerical pins plus the approved solver dependencies. The isolated environment excludes the Windows user-site folder. The local test command fails if Clarabel cannot import; platform-specific skips remain explicit. It is not an installation specification for every historical producer or GIS application. Read the [test guide](ChatGPT/world_model/TESTING.md) for coverage, focused suites, failure reports and platform skips. The [13 November testing policy](ChatGPT/world_model/LOCAL_TEST_ATTESTATION_POLICY_2026-11-13.md) replaces hosted CI with [committed local-test attestations](ChatGPT/world_model/attestations/README.md). Run the complete local suite for code changes and verify that its tested inputs still match before push/merge; documentation-only carry-forward must be explicit.

The world-profile command validates metadata. The current production manifest should validate while reporting **`production_ready: false`** and **`production_authorized: false`**. Adding `--require-ready` makes unresolved readiness a failing check. Each test run writes a fresh report; retain failed reports as evidence.

**Linux notes:** create the environment using an installed Python 3.13 interpreter and use `ChatGPT/world_model/.venv/bin/python`. In Bash, set `PYTHONPATH` to `"$PWD/ChatGPT:$PWD/v3_new_world/modeling/scripts"` and apply the same thread limits. Configure `cearoi.python` to the environment’s absolute executable path. Windows-specific process tests report explicit skips. Cross-platform mathematical tests do not establish portability of every production stage or GIS application.

**Setup verification:** the profile and manifest commands were checked in the existing project environment during this README review. A fresh installation and complete clean-clone setup were not tested as part of that review. The [local-attestation index](ChatGPT/world_model/attestations/README.md) records the actual tested source and platform. The latest Windows run passes 415 tests with zero skips; no new Linux or clean-clone result is claimed. Hosted tests are disabled.

## Data and model runs

The [USGS pairing check](ChatGPT/world_model/GEDI_USGS_PAIRING_2026-11-11.md) retains 2,991 Georgia and 4,782 Nebraska observations within accepted source support and mapped land. Nebraska adds cropland and grassland calibration coverage. Vertical-datum conversion and independent validation remain unresolved; these diagnostics do not add reference area or block use of the already accepted DTM sources. The current test-plate path is the district carver and its generated-terrain checks described above. The historical fitting-area shortfall does not govern generator-bank readiness.

The [Georgia and Nebraska GEDI intake](ChatGPT/world_model/GEDI_COMPLEMENTARY_INTAKE_2026-11-11.md) verified 47,955 observations in place. Quality screens retain 3,563 and 5,826 observations respectively, with missing bias flags explicitly excluded. These are calibration observations, not elevation grids or calibrated terrain corrections; source pairing and independent validation remain.

Earthdata is an available request route for suitable elevation grids and calibration observations. The author can download bounded requests through their account. [Current source options and evidence](ChatGPT/world_model/EARTHDATA_PAIRING_2026-11-11.md) cover G-LiHT, HMA 8 m and NASADEM alongside Copernicus GLO-30 and existing national terrain sources. Select by the approved district need and actual 50 m-or-finer support, with datum, imagery, vegetation and licensing checks; catalogue hits alone do not qualify a source.

The automated tests use small fixtures. Real model runs additionally require the selected GIS inputs, authored controls, saved generations and provenance. Some controls and review assets use Git LFS; most large arrays, checkpoints and external map libraries are managed separately. A source checkout alone therefore does not reproduce the complete Cëaroi project.

Before a model run:

1. Select the exact stage, world configuration, source/control versions and authorized scope from the current records.
2. Locate its dependencies and verify their recorded identities, units, datum, geometry and approval state.
3. Qualify the environment, resource limits, restart path and independent output checks for that run.
4. Follow the applicable launch and author-review gates, preserving existing approvals and accepted work.

Use the [data guide](ChatGPT/project_repository_20261009/DATA.md), [run-control guide](ChatGPT/world_model/RUN_CONTROL.md) and current stage manifest. Historical absolute paths describe existing asset locations; they are not portable defaults. The README does not supply a one-command whole-world build at this stage.

## Working with code assistants

Use the shared master prompt at the start of a coding session, followed by the relevant task prompt. Replace placeholders with the actual task, world, component and authorized scope. For Cëaroi work, append its application addendum.

These prompts supplement the [active Operating Law](consulting%20-%20claude/proposed_prompts/CEAROI_OPERATING_LAW.md), [repository instructions](AGENTS.md) and recorded author decisions. Read their full requirements for the work being undertaken. Existing approvals retain their scope; the prompts themselves do not authorize a new terrain run, installation or resource allowance.

### Shared master prompt

> You are maintaining Cëaroi World Modeling Software, a reusable physical-world toolkit whose first application is Cëaroi. Your task is `{task}` for `{world/profile}`.
>
> Read the README, applicable repository instructions, active Operating Law, relevant master prompt, current handoff and author decisions. Establish the actual implementation, inputs, approval state and unresolved questions. Resolve historical documents against later decisions.
>
> Search existing code, catalogues and evidence before building anything. Record the required reuse check and extend or repair the established implementation. Keep one production pipeline; obtain the required author decision before introducing a replacement framework or duplicate capability.
>
> Keep world-specific geography, constants, material properties and author choices in configuration and data. Preserve explicit units, datums, masks, feature identities and reproducible randomness. State supported conditions and identify missing inputs.
>
> Preserve author-defined features and prescribed relationships. Generate additional geography only within defined limits. Before affecting an authored feature or resolving an ambiguous drawing, present the concrete overlap, consequences and alternatives. Numerical boundaries and incidental coarse-grid paths are not authored geography.
>
> Ground scientific changes in cited sources, equations and declared assumptions. Apply the selected world’s reference requirements before and after terrain shaping. Examine landform organization, detail, transitions, drainage and repetition alongside numerical metrics. Adapt references without exact copying.
>
> Ask informed questions before committed model cycles and follow the working law’s launch and review gates. Preserve prior approvals and continue already-authorized work without repeating settled questions. Before expensive execution or delegation, state measured costs, resource limits, recovery provisions and the cost of a mistaken assumption.
>
> Make focused changes and test meaningful behavior. Prove required default-path equivalence for opt-in numerical changes. Use independent comparisons, boundary and failure cases, saved-output readback and visual review where applicable. Distinguish implemented, tested, scientifically validated and author-accepted results.
>
> Preserve authored inputs, accepted results, useful failure evidence, provenance and active recovery data. Use existing checkpoint and retention mechanisms. Protect memory, CPU and disk; follow the 50 GB retention-audit protocol. File counts are audit information, not execution limits.
>
> Preserve concurrent work, inspect diffs and follow the repository’s testing and commit workflow. Publish within the current authorization. Before stopping, update the handoff with changes, evidence, limitations and next actions, including honest resource accounting.

### Implementation or repair prompt

> Implement `{change}` in `{existing component}` under `{authorized scope}`. Inspect its callers and reusable predecessors. Identify invariants and downstream effects, make a focused repair, and run meaningful regression checks. Report the changes, evidence, limitations and any invalidated downstream results.

### Failure-diagnosis prompt

> Diagnose `{failure}` from `{saved evidence}`. Verify inputs, code, environment and artifacts. Separate observations from hypotheses and locate the earliest incorrect stage. Reuse saved computation and choose the smallest discriminating check. Preserve failures and explain the proposed repair before spending another model attempt.

### Review prompt

> Review `{diff/component/generation}` without changing production code or outputs. Check author intent, reuse, interfaces, physical assumptions, tests, resources, recovery and saved evidence. Cite exact findings, rank actionable problems and state what remains unverified. Check rendered coverage against the underlying data.

### Model-run prompt

> Prepare `{run}` using the selected inputs, controls, code and author decisions. Bind complete physical context, reference coverage, acceptance checks, costs, resource limits and restart behavior. Resolve outstanding decisions before commitment. Execute only within existing authorization, independently reopen saved results and record their exact review status.

### Cëaroi addendum

> Follow Cëaroi’s physical master prompt, current phase records and ratified globe charter. Generate and retain 50 m global land through processing and export, preserving finer sources and reproducible inputs for selected TTRPG/writing refinement. Accept representative sources of 50 m or finer after qualification. Use 7-15 geographically varied, qualified Earth references per district category. Preserve authored geography, prescribed drainage, accepted detail, carving and outlets. Feed initial-build hydrology and climate back into terrain refinement and recompute affected downstream products. Read resource allowances from the active approved plan. Keep phase approvals, GIS validation and whole-globe acceptance distinct.

Cëaroi’s **7-15-reference requirement applies to each district category**. Other worlds specify their own reference requirements explicitly in their configuration and working instructions. A configurable requirement does not justify silently omitting reference qualification or scientific validation.

For Cëaroi, the [physical master prompt](prompts/CEAROI_MASTER_PROMPT_physical.md) supplies the full fine-GIS/source and physical-work requirements, and the [ratified globe charter](ChatGPT/world_model/GLOBE_FINISHED_PRODUCT_CHARTER_2026-10-29.md) defines its agreed delivery. The [existing globe task briefs](prompts/CEAROI_GLOBE_WORKING_PROMPTS_20261029.md) remain draft historical working material where marked; reconcile their version-specific directions against current decisions before use.

## Detailed documentation and status

| Need | Read |
|---|---|
| Current Cëaroi integration scope and open production gates | [Integration plan](ChatGPT/world_model/LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md) and [machine-readable manifest](ChatGPT/world_model/profiles/lp_production_manifest_v4.json). A proposal in these records is not an approval. |
| Current author decisions and scientific progress | [Author decision queue](AUTHOR_DECISION_QUEUE.md) and [chronological terrain repair record](ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md). |
| Current detail target, source access and feedback implementation | [50 m terrain policy](ChatGPT/world_model/profiles/worlds/cearoi/policy_v1.json), [Earthdata/source record](ChatGPT/world_model/EARTHDATA_PAIRING_2026-11-11.md) and [calibration/refinement work record](ChatGPT/world_model/CALIBRATION_REFINEMENT_INTEGRATION_2026-11-11.md). |
| Automated checks and their limits | [Local testing and attestations](ChatGPT/world_model/TESTING.md). |
| Reusable module interfaces and geometry | [Interface guide](ChatGPT/world_model/INTERFACES.md) and [geometry/field guide](ChatGPT/world_model/GEOMETRY_AND_FIELDS.md). |
| Code navigation and existing versions | [Code map](ChatGPT/project_repository_20261009/CODE_MAP.md), [model guide](ChatGPT/project_repository_20261009/MODELS.md) and [source catalogue](ChatGPT/project_repository_20261009/catalog/code_inventory.csv). These include historical states. |
| Environment, assets and repository workflow | [Environment observations](ChatGPT/project_repository_20261009/ENVIRONMENT.md), [data guide](ChatGPT/project_repository_20261009/DATA.md) and [version-control guide](ChatGPT/project_repository_20261009/VERSION_CONTROL.md). Historical setup observations are not current installation instructions. |
| Execution, checkpoints and recovery | [Run-control guide](ChatGPT/world_model/RUN_CONTROL.md). |
| GIS conversion evidence and application limitations | [GIS pilot](ChatGPT/gis_conversion_pilot_20261002_v1/README.md). |
| Cëaroi’s agreed globe and GIS release | [Ratified product charter](ChatGPT/world_model/GLOBE_FINISHED_PRODUCT_CHARTER_2026-10-29.md). |
| Earlier whole-project capability assessment | [Code and product inventory, 29 October](ChatGPT/world_model/GLOBE_CODE_AND_PRODUCT_INVENTORY_2026-10-29.md). Later scientific and integration records supersede its old running-version status. |

Dates, version numbers, saved test results and author acceptance describe specific states. Check their inputs and subsequent decisions before using them as current authority.

## License

The repository retains its existing [GNU Affero General Public License v3](LICENSE). Consult the source-specific terms and provenance for external datasets and other third-party material.
