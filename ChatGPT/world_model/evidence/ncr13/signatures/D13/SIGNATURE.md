# D13: lake-rich lowland

Stage 1 signature proposal, ncr13, 13 November 2026. Family: H. This card defines a screening consumer; it does not qualify a bank, admit sources or authorize generation. Catalogue selection awaits the integrator's accepted signature hash.

## LP demand and authored obligations

4 class instances (LP-E037, LP-E038, LP-E039, LP-E040), block area 6,357,257.875 km2. Representative: LP-E037; native grid step 2.246173509136839 x 1.436408086041351 km. Native slope p50/p90 is 0/0.4960025525915731 degrees. Class demand only; no fine polygon or new lake/course binding. 84.50455474853516 m median and p5 in FACTS are water-influenced parent context. The flat Carrand surface is not a zero-relief land target.

Demand comes from the independently supplied D3 FACTS identity, SHA256 `900850b8ac429f623b69aca364c89bd02a786db46cd8f409a31fd5dec64ad7a3`, verified by file hash in this task. Preserve authored shorelines, lakes, course/outlet obligations, fixed controls and retained parent carving. No numeric tile edge or Earth inventory polygon becomes authored geography. Terrestrial water surfaces provide no lake-bed or marine bathymetry. No marine polygon or spacing decision is changed.

## Mechanism and role boundaries

A dry-land lowland mosaic containing multiple natural lakes, separating land and water roles. Glacial/scoured, depositional and other documented origins stay labelled; lake presence alone does not establish lowland morphology.

**Core:** Mapped lowland dry ground interspersed with multiple lakes and connecting drainage. Shared terrain descriptors use only supported dry-land core. Lake geometry uses a separate registered natural-landscape domain containing both land and water.

**Context:** Upland rim, wetlands, receiving streams and large-lake shore transitions. Large-lake shore-only landscapes belong to a separate D17-lake comparison; high plateaus are not accepted as lowland simply because they contain lakes.

Exclude engineered/unknown water types from natural-lake statistics, with unmapped classification retained as uncertainty. Do not count coastal pools, ice or radar/DSM flats as lakes. Reservoir status needs independent checks; a default inventory type is insufficient. Preserve true natural depressions.

Use a registered approximately 30 percent wider context window for border evidence. It supplies transitions, not district-core statistics. Keep uncertain role and shoreline bands out of role-specific summaries; derive their width from geolocation, date/stage and interpretation evidence. If uncertainty cannot be bounded, mark support unavailable. Distinguish gross landscape, eligible dry ground, mapped water, exclusions and context areas. Water geometry has its own support and cannot be smuggled into dry-land slope/relief summaries.

## Shared descriptors

Reuse `reference_use.py` under the manifest v6 source-use contract and the compliant `district_descriptors.py` path. Common comparison support is 50 m, with every contributing source cell, stencil, segment or window eligible in the same certain role. Record effective source support and datum; resampling cannot create measured detail.

Retain slope distributions including p50/p90; complete 1 km and 4 km relief windows (existing centre strides 250 m and 1 km); complete directional height-difference segments at 50/250/1000 m; existing plane-detrended Hurst support at 100/200/400/800/1600 m; and 4 km hypsometry. Honour existing minimum support counts, including null Hurst or hypsometry when unavailable. Fragmented dry ground may lack complete 4 km support. Do not fill water or excluded cells to manufacture it. Truncated-mask routing and drainage quantities remain diagnostics only. No absolute-height fusion, invented uncertainty weights, erosion-rate calibration or Earth patch seeding is allowed.

## Bank-specific measurement proposals

1. **Natural lake area fraction (dimensionless).** For pre-registered natural lowland domain C, f=A(C intersect union of dated natural lake water polygons with whole-lake area >= A_min))/A(C). C contains dry land plus lake water, excludes confirmed works before measurement and never substitutes the dry-land terrain mask. Clip water only for fraction. Report coverage and uncertain water area separately; if U is unresolved area, retain lower/upper fraction bounds A(Wcertain)/A(C) and [A(Wcertain)+A(U)]/A(C), without treating them as point estimates.

   Physical support: domain: Each complete 1000-5000 km2 proposed landscape plus registered context; comparison_geometry_m: 50; minimum_lake_area_km2: 0.1; minimum_area_status: Initial HydroLAKES inventory censoring floor, not verified local completeness. Raise to the common supported floor across compared sources when local evidence requires; retain the original censored result.; date: Per-polygon survey/acquisition or documented inventory epoch; unknown epoch yields an inventory-only diagnostic.; seasonality: Stable natural lakes are primary; seasonal expansion and temporary lakes are separate dated strata. Never union many dates into a single permanent-water mask.

   Status: proposed definition, not implemented or independently validated. No universal lowland lake-fraction envelope is supplied. HydroLAKES 10 ha is a detection/inventory definition, not a landform criterion.

2. **Censored natural lake-size distribution (km2 and dimensionless empirical cumulative fraction).** For natural lakes whose polygon centroid lies in C, use their entire verified polygon area, including parts outside C supported by context. Retain lake identifiers; connected-basin split rules and reservoir exclusions are fixed in metadata. Compute an empirical cumulative distribution of whole-lake area above common A_min and report count, median and p90 only when supported. Incomplete edge polygons are censored and counted separately, never measured as clipped small lakes.

   Physical support: domain: Same registered C as lake fraction; context must include whole sampled polygons; comparison_geometry_m: 50; minimum_lake_area_km2: 0.1; below_floor: Not observed; never estimate missing lake counts by extrapolating a power law.; date_and_seasonality: Same natural-lake cohort and dated water policy as lake_area_fraction.

   Status: proposed definition, not implemented or independently validated. No defensible universal size exponent or quantile range at matched mapping support is established; heterogeneous inventory completeness and segmentation prevent one.

All physical support and detection settings above are pre-candidate **measurement protocol proposals**, not scientific acceptance thresholds. They require source-specific feasibility and independent implementation validation. No new extractor is implemented here and no second descriptor framework is created.

| Published observations | Native LP context | Proposed screening interval |
| --- | --- | --- |
| HydroLAKES nominal inventory floor is 10 ha = 0.1 km2, with heterogeneous source scales and dates. This is a censored observation definition, not a D13 class threshold. | D3 native class statistics described above; incompatible support and roles prevent direct conversion into Earth targets. | Null for both measures. Use the documented ordinal screen while scientific thresholds remain open. |

## Screening and natural borders

Require mapped lowland morphology, several separated natural lake basins, dry-land core support and visible land-water transitions. Report lake fraction/size as unavailable until geometry/date/completeness permit measurement. No minimum lake fraction is invented.

Natural neighboring types: low-relief plain D09; lake-margin transition D17-lake; rounded or structural uplands; wetlands and connecting fluvial corridors. These are potential natural-border types, not new LP assignments. Authored geography overrides adjacency. Default deviation from natural relations remains zero.

Cross-category confounders: D17 single-lake shore band; high-elevation plateau or alpine tarn fields; coastal lagoon or salt-marsh mosaics; reservoirs and flooded mines; seasonal inundation and canopy-obscured wetlands. Flag actual cross-bank reuse and shared geographic parents. Multiple tiles or overlapping views do not become independent regional examples.

The later roster aims for 7-15 distinct 1,000-5,000 km2 landscapes, at least 10,000 km2 per bank and three continents where possible. T6 can allow five only with documented open bare-earth shortage evidence; Stage 1 does not invoke it. Quality, complete support and dry-land area accounting remain mandatory.

## Read evidence and open gaps

- [HydroLAKES version 1](https://www.hydrosheds.org/products/hydrolakes), Product overview and Technical Documentation link. Accessed 2026-11-13. actual source text read with web open.
- [Lehner and Messager (2016), HydroLAKES Technical Documentation v1.0](https://data.hydrosheds.org/file/technical-documentation/HydroLAKES_TechDoc_v10.pdf), Sections 1, 2.1, 2.2 Other comments and uncertainties; Table 2 Lake_type. Accessed 2026-11-13. actual source text read with web open.
- [JRC Global Surface Water FAQ](https://global-surface-water.appspot.com/faq), What data were used; Occurrence; Seasonality; temporal profiles. Accessed 2026-11-13. actual source text read with web open.
- [National Land Survey of Finland, Elevation model 2 m](https://www.maanmittauslaitos.fi/en/maps-and-spatial-data/datasets-and-interfaces/product-descriptions/elevation-model-2-m), Product description; Reference system; Quality information. Accessed 2026-11-13. actual source text read with web open.

The local assembly brief and preserved 9 November reference-register snapshot were consulted. The live register was inaccessible and was not read or updated. Exact claims, access failures and applicability limits are retained in [SOURCES.json](SOURCES.json); machine-readable definitions and support are in [MEASURE_PLAN.json](MEASURE_PLAN.json).

- Dry-land core area and complete 4 km window availability may be limited by water fragmentation.
- Local lake completeness, natural/regulated status, dates and vegetation-obscured shorelines remain unverified.
- Carrand water/shore geometry and authored outlets remain fixed obligations; no bathymetry is inferred.

No catalogue selection, numerical measurement, source download, layout or terrain attempt occurred in this stage.

