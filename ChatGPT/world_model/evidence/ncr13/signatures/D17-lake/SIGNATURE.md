# D17-lake: lake-margin lowland

Stage 1 signature proposal, ncr13, 13 November 2026. Family: G, T4 lake-margin bank. This card defines a screening consumer; it does not qualify a bank, admit sources or authorize generation. Catalogue selection awaits the integrator's accepted signature hash.

## LP demand and authored obligations

D17 is one parent class: 10 instances, LP-E057 to LP-E066, with block area 5,086,600.34375 km2. This amount is shared across mouth and lake-margin cards and must be counted once. Bank-specific area, instances and representative are **unassigned**. LP-E057 is the parent representative only. Its native grid step is 2.246173509 x 0.841229240 km; parent slope p50/p90 is 0.167962993/2.867514079 degrees. These mixed-role, kilometre-scale statistics are context, not 50 m Earth targets. Mouth/lake split remains a proposal. Carrand is authored lake context, not a verified assignment of D17 districts or an Earth sample. Do not duplicate D17 parent total.

Demand comes from the independently supplied D3 FACTS identity, SHA256 `900850b8ac429f623b69aca364c89bd02a786db46cd8f409a31fd5dec64ad7a3`, verified by file hash in this task. Preserve authored shorelines, lakes, course/outlet obligations, fixed controls and retained parent carving. No numeric tile edge or Earth inventory polygon becomes authored geography. Terrestrial water surfaces provide no lake-bed or marine bathymetry. No marine polygon or spacing decision is changed.

## Mechanism and role boundaries

Dry lowland organized around a lake shore, including mapped lacustrine plains, depositional shore sequences and separately labelled erosional platforms or terraces. Modern and relict shores remain distinct.

**Core:** Verified lake-margin dry plains and mapped shore transitions. Terrace treads/riser roles and depositional strandplains remain separate; a DEM flat alone does not establish lacustrine origin.

**Context:** Lake surface, inland catchment, adjacent uplands, wetlands and inflow deltas. Lake water never supplies dry-land slope or measured bathymetry.

Separate natural, regulated natural and reservoir histories. Exclude works and uncertain seasonal inundation from primary terrain support. Do not infer submerged platform width or lake-bed shape; terrace origin requires geomorphic or sediment evidence.

Use a registered approximately 30 percent wider context window for border evidence. It supplies transitions, not district-core statistics. Keep uncertain role and shoreline bands out of role-specific summaries; derive their width from geolocation, date/stage and interpretation evidence. If uncertainty cannot be bounded, mark support unavailable. Distinguish gross landscape, eligible dry ground, mapped water, exclusions and context areas. Water geometry has its own support and cannot be smuggled into dry-land slope/relief summaries.

## Shared descriptors

Reuse `reference_use.py` under the manifest v6 source-use contract and the compliant `district_descriptors.py` path. Common comparison support is 50 m, with every contributing source cell, stencil, segment or window eligible in the same certain role. Record effective source support and datum; resampling cannot create measured detail.

Retain slope distributions including p50/p90; complete 1 km and 4 km relief windows (existing centre strides 250 m and 1 km); complete directional height-difference segments at 50/250/1000 m; existing plane-detrended Hurst support at 100/200/400/800/1600 m; and 4 km hypsometry. Honour existing minimum support counts, including null Hurst or hypsometry when unavailable. Fragmented dry ground may lack complete 4 km support. Do not fill water or excluded cells to manufacture it. Truncated-mask routing and drainage quantities remain diagnostics only. No absolute-height fusion, invented uncertainty weights, erosion-rate calibration or Earth patch seeding is allowed.

## Bank-specific measurement proposals

1. **Dry-land plain-to-lake gradient (m/km).** At uniformly registered cross-shore transects, fit an ordinary least-squares line to z(s)-eta_ref across the complete dry-land interval s=100 to 2100 m landward of the mapped shoreline, using 50 m comparison support. Report slope positive inland, per-transect residuals, observed shoreline clearance and datum uncertainty. eta_ref is observed receiving-water elevation for the reference date in the same vertical datum. It does not replace a measured terrain cell or imply the water bed. Constant water-level offsets cancel in slope but are essential to interpreting shoreline clearance.

   Physical support: transect_interval_m: 500; baseline_simplification_tolerance_m: 500; transect_length_m: 2000; landward_start_m: 100; comparison_spacing_m: 50; placement: All full transects from a fixed registered baseline origin, perpendicular to local generalized shoreline; no selection of visually flat profiles.; eligibility: Every terrain cell on the support must belong to the dry-land core. Reject channels, works, uncertainty bands and mixed roles; record exclusions. A narrower plain yields unavailable 2 km support, not a shorter unlabelled substitute.; water_reference: Date, stage, vertical datum and transformation uncertainty for lake; no assumed zero or chart-datum-as-stage.

   Status: proposed definition, not implemented or independently validated. No matched-support universal gradient interval was established. Relative slope and water-relative elevation must remain distinct, especially where vertical uncertainty is comparable to lowland relief.

2. **Mapped dry shore-platform or terrace-tread width (m).** On cross-shore transects, measure horizontal distance from the mapped inner break of the same geomorphic tread to its mapped outer break. Both edges require corroborated landform interpretation. Separate erosional rock platform, lacustrine terrace tread and depositional strandplain in output; do not pool widths. Ridge crests, wet lake beds and submerged extensions are not edges. A missing or underwater edge yields censored/unavailable width, not zero.

   Physical support: transect_interval_m: 500; baseline_reach_length_km: 20; baseline_simplification_tolerance_m: 500; landward_search_limit_m: 5000; comparison_spacing_m: 50; minimum_resolvable_width_m: 100; minimum_width_status: Two-cell reporting floor only; actual edge-position uncertainty can require larger supported widths. Features narrower than support remain unresolved.; edge_rule: Use mapped geomorphic breaks and retained interpretation evidence, never a slope cutoff tuned to candidates. Treads extending beyond the 5 km support are right-censored.

   Status: proposed definition, not implemented or independently validated. Read publications support geomorphic interpretation of relict shores, not a transferable width interval. Full-text site-specific survey tables were not available and are not invented.

All physical support and detection settings above are pre-candidate **measurement protocol proposals**, not scientific acceptance thresholds. They require source-specific feasibility and independent implementation validation. No new extractor is implemented here and no second descriptor framework is created.

| Published observations | Native LP context | Proposed screening interval |
| --- | --- | --- |
| Relict-shore studies distinguish mapped shore features and water-level history. No universal dry-land gradient or terrace-width interval was established. | D3 native class statistics described above; incompatible support and roles prevent direct conversion into Earth targets. | Null for both measures. Use the documented ordinal screen while scientific thresholds remain open. |

## Screening and natural borders

Require demonstrable lake-shore organization, dry-land core and mapped shore transition. A margin lacking a terrace can remain a plain subtype with terrace measure not_applicable; do not invent a terrace to satisfy the card. Shared-lake regions are correlated in diversity sensitivity.

Natural neighboring types: D13 multi-lake lowland; D09 lowland plain; lacustrine inflow delta; adjacent piedmont/upland; wetland and open-lake water. These are potential natural-border types, not new LP assignments. Authored geography overrides adjacency. Default deviation from natural relations remains zero.

Cross-category confounders: D13 many-lake mosaic rather than a shore-organized plain; coastal lagoon/estuary; reservoir drawdown margin; temporarily exposed lake bed; fluvial terrace or structural bench; beach ridge/dune crest mistaken for terrace tread. Flag actual cross-bank reuse and shared geographic parents. Multiple tiles or overlapping views do not become independent regional examples.

The later roster aims for 7-15 distinct 1,000-5,000 km2 landscapes, at least 10,000 km2 per bank and three continents where possible. T6 can allow five only with documented open bare-earth shortage evidence; Stage 1 does not invoke it. Quality, complete support and dry-land area accounting remain mandatory.

## Read evidence and open gaps

- [Baedke et al. (2004), Reconstructing paleo lake levels from relict shorelines along the Upper Great Lakes](https://www.usgs.gov/publications/reconstructing-paleo-lake-levels-relict-shorelines-along-upper-great-lakes), USGS author publication summary paragraphs 1-6; DOI 10.1080/14634980490513274. Accessed 2026-11-13. actual source text read with web open.
- [Bowman (1971), Geomorphology of the shore terraces of the late pleistocene Lisan lake (Israel)](https://www.sciencedirect.com/science/article/pii/0031018271900319), Publisher abstract; DOI 10.1016/0031-0182(71)90031-9. Accessed 2026-11-13. publisher abstract exposed by web search; direct open inaccessible.
- [NOAA, Do the Great Lakes have tides?](https://oceanservice.noaa.gov/facts/gltides.html), Main explanation, updated 2026-09-23. Accessed 2026-11-13. actual source text read with web open.
- [NOAA, Great Lakes Low Water Datums](https://www.tidesandcurrents.noaa.gov/gldatums.html), Opening update note and datum table headings. Accessed 2026-11-13. actual source text read with web open.

The local assembly brief and preserved 9 November reference-register snapshot were consulted. The live register was inaccessible and was not read or updated. Exact claims, access failures and applicability limits are retained in [SOURCES.json](SOURCES.json); machine-readable definitions and support are in [MEASURE_PLAN.json](MEASURE_PLAN.json).

- No assigned D17 lake-margin area or representative; Carrand must not be recast as an Earth example.
- Datum/stage alignment, regulation, rebound and seasonal exposure can dominate apparent margin form.
- Dry mapped tread widths cannot establish submerged platforms; unresolved or absent features stay unavailable/not_applicable.

No catalogue selection, numerical measurement, source download, layout or terrain attempt occurred in this stage.

