# D17-mouth: river-mouth lowland

Stage 1 signature proposal, ncr13, 13 November 2026. Family: G, T4 mouth bank. This card defines a screening consumer; it does not qualify a bank, admit sources or authorize generation. Catalogue selection awaits the integrator's accepted signature hash.

## LP demand and authored obligations

D17 is one parent class: 10 instances, LP-E057 to LP-E066, with block area 5,086,600.34375 km2. This amount is shared across mouth and lake-margin cards and must be counted once. Bank-specific area, instances and representative are **unassigned**. LP-E057 is the parent representative only. Its native grid step is 2.246173509 x 0.841229240 km; parent slope p50/p90 is 0.167962993/2.867514079 degrees. These mixed-role, kilometre-scale statistics are context, not 50 m Earth targets. Mouth/lake subtype split and representative remain unevidenced. Parent total appears once across the two banks and must not be summed twice.

Demand comes from the independently supplied D3 FACTS identity, SHA256 `900850b8ac429f623b69aca364c89bd02a786db46cd8f409a31fd5dec64ad7a3`, verified by file hash in this task. Preserve authored shorelines, lakes, course/outlet obligations, fixed controls and retained parent carving. No numeric tile edge or Earth inventory polygon becomes authored geography. Terrestrial water surfaces provide no lake-bed or marine bathymetry. No marine polygon or spacing decision is changed.

## Mechanism and role boundaries

Mouth-associated depositional lowland organized by river supply and receiving-water processes. Delta and estuary roles are stratified; a generic lagoon or coastal plain is not automatically mouth core.

**Core:** Mapped mouth-related depositional dry lowland, its active channels and supported receiving boundary. Deltaic lobes, estuarine floodplain and tidal-margin zones retain subtype labels; only dry certain core enters terrain descriptors.

**Context:** Upstream floodplain, tidal/coastal receiving water and neighboring uplands. Open water and wetland transitions describe boundary conditions without supplying terrain or channel-bed heights.

Register levees, canals, polders, road embankments, dredging and reclamation before metrics. Record historical modification even if present ground is bare-earth. Do not force an estuary to have distributaries or repair a real tidal network into a tree.

Use a registered approximately 30 percent wider context window for border evidence. It supplies transitions, not district-core statistics. Keep uncertain role and shoreline bands out of role-specific summaries; derive their width from geolocation, date/stage and interpretation evidence. If uncertainty cannot be bounded, mark support unavailable. Distinguish gross landscape, eligible dry ground, mapped water, exclusions and context areas. Water geometry has its own support and cannot be smuggled into dry-land slope/relief summaries.

## Shared descriptors

Reuse `reference_use.py` under the manifest v6 source-use contract and the compliant `district_descriptors.py` path. Common comparison support is 50 m, with every contributing source cell, stencil, segment or window eligible in the same certain role. Record effective source support and datum; resampling cannot create measured detail.

Retain slope distributions including p50/p90; complete 1 km and 4 km relief windows (existing centre strides 250 m and 1 km); complete directional height-difference segments at 50/250/1000 m; existing plane-detrended Hurst support at 100/200/400/800/1600 m; and 4 km hypsometry. Honour existing minimum support counts, including null Hurst or hypsometry when unavailable. Fragmented dry ground may lack complete 4 km support. Do not fill water or excluded cells to manufacture it. Truncated-mask routing and drainage quantities remain diagnostics only. No absolute-height fusion, invented uncertainty weights, erosion-rate calibration or Earth patch seeding is allowed.

## Bank-specific measurement proposals

1. **Mapped distributary centreline density (km/km2).** Within a geomorphically delineated complete delta-plain domain from apex to receiving boundary, sum unique active river-distributary centreline lengths and divide by domain area including interdistributary land and channels. Use dated bankfull or explicitly documented stage imagery and a common 100 m channel-width reporting floor. Collapse no loops merely to mimic a drainage tree. Mark tidal-only channels, canals and abandoned paths separately. For cropped/masked networks report only truncated diagnostic length/area with coverage; never use it as conditioning.

   Physical support: network_domain: Whole mapped delta and its complete relevant network, not an arbitrary square DEM window; comparison_line_support_m: 50; minimum_channel_width_m: 100; width_status: Protocol reporting floor, not a natural process threshold; mapping completeness must be verified. Unresolved narrow channels are censored.; subtype: Applicable to distributary deltas only. Estuary without distributaries is not_applicable, not failed or zero.; implementation: Existing mask-routed quantities do not implement this complete-network measure.

   Status: proposed definition, not implemented or independently validated. Published work is chiefly fluvial and uses differing image scales. It does not supply this density threshold or validate its use for all estuaries.

2. **Dry-land plain-to-receiving water gradient (m/km).** At uniformly registered cross-shore transects, fit an ordinary least-squares line to z(s)-eta_ref across the complete dry-land interval s=100 to 2100 m landward of the mapped shoreline, using 50 m comparison support. Report slope positive inland, per-transect residuals, observed shoreline clearance and datum uncertainty. eta_ref is observed receiving-water elevation for the reference date in the same vertical datum. It does not replace a measured terrain cell or imply the water bed. Constant water-level offsets cancel in slope but are essential to interpreting shoreline clearance.

   Physical support: transect_interval_m: 500; baseline_simplification_tolerance_m: 500; transect_length_m: 2000; landward_start_m: 100; comparison_spacing_m: 50; placement: All full transects from a fixed registered baseline origin, perpendicular to local generalized shoreline; no selection of visually flat profiles.; eligibility: Every terrain cell on the support must belong to the dry-land core. Reject channels, works, uncertainty bands and mixed roles; record exclusions. A narrower plain yields unavailable 2 km support, not a shorter unlabelled substitute.; water_reference: Date, stage, vertical datum and transformation uncertainty for receiving water; no assumed zero or chart-datum-as-stage.

   Status: proposed definition, not implemented or independently validated. No matched-support universal gradient interval was established. Relative slope and water-relative elevation must remain distinct, especially where vertical uncertainty is comparable to lowland relief.

All physical support and detection settings above are pre-candidate **measurement protocol proposals**, not scientific acceptance thresholds. They require source-specific feasibility and independent implementation validation. No new extractor is implemented here and no second descriptor framework is created.

| Published observations | Native LP context | Proposed screening interval |
| --- | --- | --- |
| The delta study uses two field deltas at 1 m image resolution, one 25 m numerical delta and one millimetre-scale experiment. Its primarily fluvial population does not define all estuaries. | D3 native class statistics described above; incompatible support and roles prevent direct conversion into Earth targets. | Null for both measures. Use the documented ordinal screen while scientific thresholds remain open. |

## Screening and natural borders

First establish mouth subtype, depositional context, dry ground and receiving-water connection. Compare delta with delta and estuary with estuary. Require dated water/network evidence; use a narrative organization screen while network completeness is unresolved.

Natural neighboring types: D09 lowland/coastal plain; D11 or other upstream piedmont where evidenced; D16 rocky coast; barrier/lagoon coast F3; marine receiving water. These are potential natural-border types, not new LP assignments. Authored geography overrides adjacency. Default deviation from natural relations remains zero.

Cross-category confounders: generic coastal prairie or lagoon lacking river-mouth organization; lake-margin lowland D17-lake; tidal creek networks mistaken for river distributaries; leveed/reclaimed/dredged or drained terrain; mangrove canopy surfaces; river avulsion history versus active network. Flag actual cross-bank reuse and shared geographic parents. Multiple tiles or overlapping views do not become independent regional examples.

The later roster aims for 7-15 distinct 1,000-5,000 km2 landscapes, at least 10,000 km2 per bank and three continents where possible. T6 can allow five only with documented open bare-earth shortage evidence; Stage 1 does not invoke it. Quality, complete support and dry-land area accounting remain mandatory.

## Read evidence and open gaps

- [Edmonds et al. (2011), Quantitative metrics that describe river deltas and their channel networks](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2010JF001955), Sections 1 and 3 paragraphs 4, 10-12, 16; Figure 1. Accessed 2026-11-13. actual source text read with web open.
- [Boyd, Dalrymple and Zaitlin (1992), Classification of clastic coastal depositional environments](https://www.sciencedirect.com/science/article/pii/003707389290037R), Publisher abstract, DOI 10.1016/0037-0738(92)90037-R. Accessed 2026-11-13. publisher abstract exposed by web search; direct open inaccessible.
- [NOAA C-COAST shoreline definitions](https://shoreline.noaa.gov/ccoast.html), SHORELINE; Apparent; Mean High Water. Accessed 2026-11-13. actual source text read with web open.

The local assembly brief and preserved 9 November reference-register snapshot were consulted. The live register was inaccessible and was not read or updated. Exact claims, access failures and applicability limits are retained in [SOURCES.json](SOURCES.json); machine-readable definitions and support are in [MEASURE_PLAN.json](MEASURE_PLAN.json).

- D17 mouth-specific LP assignment, area and representative are not yet established.
- A complete active network and stage record may not survive large works/vegetation exclusions.
- The new density measure remains diagnostic even if numerically computed until independent complete-network validation.

No catalogue selection, numerical measurement, source download, layout or terrain attempt occurred in this stage.

