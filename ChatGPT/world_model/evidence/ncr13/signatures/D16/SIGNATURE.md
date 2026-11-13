# D16: rocky coastal mosaic

Stage 1 signature proposal, ncr13, 13 November 2026. Family: F1 only. This card defines a screening consumer; it does not qualify a bank, admit sources or authorize generation. Catalogue selection awaits the integrator's accepted signature hash.

## LP demand and authored obligations

2 class instances (LP-E049, LP-E050), block area 169,506.06640625 km2. Representative: LP-E050; native grid step 2.246173509136839 x 0.7980676830548968 km. Native slope p50/p90 is 0.6690229219354593/2.631783856396174 degrees. D16 demand only; no snapped coast, marine polygon or new LP island is approved. 

Demand comes from the independently supplied D3 FACTS identity, SHA256 `900850b8ac429f623b69aca364c89bd02a786db46cd8f409a31fd5dec64ad7a3`, verified by file hash in this task. Preserve authored shorelines, lakes, course/outlet obligations, fixed controls and retained parent carving. No numeric tile edge or Earth inventory polygon becomes authored geography. Terrestrial water surfaces provide no lake-bed or marine bathymetry. No marine polygon or spacing decision is changed.

## Mechanism and role boundaries

Exposed rock headlands, embayments and small nearshore rocky islands express substrate structure, erosion and inherited relief. Record documented glacial, structural and erosional histories rather than infer mechanism from outline complexity.

**Core:** Verified rocky mainland and island shores with adjacent dry land. Main shoreline geometry and detached rocky-island geometry are distinct roles. The landscape must contain both coast organization and dry-land support.

**Context:** Inland lowlands/uplands, mouths of deeper inlets and offshore water. Fjord-dominated relief, sediment barriers and engineered ports are separate context or exclusions.

Rock identity requires geology and dated imagery, not simply high shoreline complexity. Exclude engineering, uncertain vegetation proxies and intermittently exposed features from persistent skerry counts. Unknown bathymetry remains unknown.

Use a registered approximately 30 percent wider context window for border evidence. It supplies transitions, not district-core statistics. Keep uncertain role and shoreline bands out of role-specific summaries; derive their width from geolocation, date/stage and interpretation evidence. If uncertainty cannot be bounded, mark support unavailable. Distinguish gross landscape, eligible dry ground, mapped water, exclusions and context areas. Water geometry has its own support and cannot be smuggled into dry-land slope/relief summaries.

## Shared descriptors

Reuse `reference_use.py` under the manifest v6 source-use contract and the compliant `district_descriptors.py` path. Common comparison support is 50 m, with every contributing source cell, stencil, segment or window eligible in the same certain role. Record effective source support and datum; resampling cannot create measured detail.

Retain slope distributions including p50/p90; complete 1 km and 4 km relief windows (existing centre strides 250 m and 1 km); complete directional height-difference segments at 50/250/1000 m; existing plane-detrended Hurst support at 100/200/400/800/1600 m; and 4 km hypsometry. Honour existing minimum support counts, including null Hurst or hypsometry when unavailable. Fragmented dry ground may lack complete 4 km support. Do not fill water or excluded cells to manufacture it. Truncated-mask routing and drainage quantities remain diagnostics only. No absolute-height fusion, invented uncertainty weights, erosion-rate calibration or Earth patch seeding is allowed.

## Bank-specific measurement proposals

1. **Matched-scale shoreline indentation (dimensionless).** For the same open mainland shoreline segment with fixed endpoints, I=L50/L500, where L50 and L500 are polyline lengths after topology-preserving Douglas-Peucker simplification at 50 m and 500 m perpendicular tolerances. Islands, lake shorelines and artificial clip edges are excluded. Retain raw line, endpoints, simplified lines and rejected topology cases; no smoothing across uncertain gaps.

   Physical support: reach_length_km: 20; reach_definition: Non-overlapping reaches measured along the 500 m generalized line from a registered fixed start, including every full eligible reach. The final shorter reach is separately labelled.; simplification_tolerance_m: 50, 500; source_requirement: Verified native/effective geometry supports 50 m tolerance and one shoreline datum/date; otherwise unavailable, not upsampled.; shoreline: Persistent natural rock shore at a declared tidal datum; apparent/instantaneous shorelines are not silently mixed.

   Status: proposed definition, not implemented or independently validated. The cited model permits diverse geometries but provides no universal empirical L50/L500 interval for this 20 km support.

2. **Persistent rocky-island density per coastal length (count/km).** N/L500: count independently verified natural rocky land polygons detached from the mainland at the declared high-water reference, with whole area >=0.1 km2 and resolved minimum width >=150 m, whose polygon centroid is in the seaward 5 km band of the same reach. L500 is eligible generalized mainland coastal length. Count each island once by nearest baseline reach; ties use stable reach ID. Exclude tidal rocks, sand bars, artificial islands and uncertain rock identity; report them separately.

   Physical support: reach_length_km: 20; seaward_band_km: 5; minimum_island_area_km2: 0.1; minimum_resolved_width_m: 150; comparison_geometry_m: 50; minimum_size_status: Pre-registered reporting cohort for 50 m comparison; not a literature-defined skerry class. Detection completeness and rock identity need source-specific verification. If unsupported, result is null.; water_level: Same dated high-water definition as shoreline metric; record datum and uncertainty.

   Status: proposed definition, not implemented or independently validated. No source establishes a universal skerry-density range or completeness at the proposed cohort size; full rock-island inventory evidence is still needed.

All physical support and detection settings above are pre-candidate **measurement protocol proposals**, not scientific acceptance thresholds. They require source-specific feasibility and independent implementation validation. No new extractor is implemented here and no second descriptor framework is created.

| Published observations | Native LP context | Proposed screening interval |
| --- | --- | --- |
| Rock-coast research allows varied geometry; NOAA defines shoreline by water elevation and survey convention. No transferable indentation or skerry-density range was established. | D3 native class statistics described above; incompatible support and roles prevent direct conversion into Earth targets. | Null for both measures. Use the documented ordinal screen while scientific thresholds remain open. |

## Screening and natural borders

Require mapped rock at the coast, multiple headland/embayment transitions and verified island status where present. A coast with zero resolved skerries is reported honestly; lack of small-island completeness is not zero density. No invented minimum indentation or density qualifies a source.

Natural neighboring types: D09 coastal/inland plain; rounded or structural uplands; D15 fjord transitions; D17 river-mouth margins; offshore shelf. These are potential natural-border types, not new LP assignments. Authored geography overrides adjacency. Default deviation from natural relations remains zero.

Cross-category confounders: fjord coast D15; cliff-only F2; barrier/lagoon/dune F3; tidal bars and reefs; harbor rubble, breakwaters and reclamation; water-level/DSM artifacts. Flag actual cross-bank reuse and shared geographic parents. Multiple tiles or overlapping views do not become independent regional examples.

The later roster aims for 7-15 distinct 1,000-5,000 km2 landscapes, at least 10,000 km2 per bank and three continents where possible. T6 can allow five only with documented open bare-earth shortage evidence; Stage 1 does not invoke it. Quality, complete support and dry-land area accounting remain mandatory.

## Read evidence and open gaps

- [NOAA C-COAST shoreline definitions](https://shoreline.noaa.gov/ccoast.html), SHORELINE; Apparent; Mean High Water; obstruction Rock; Bare; Covers/Uncovers. Accessed 2026-11-13. actual source text read with web open.
- [Baldassarri, Sapoval and Felix (2012), A numerical retro-action model relates rocky coast erosion to percolation theory](https://arxiv.org/html/1202.4286v1), Abstract; sections 1, 5 and 8. Accessed 2026-11-13. actual source text read with web open.

The local assembly brief and preserved 9 November reference-register snapshot were consulted. The live register was inaccessible and was not read or updated. Exact claims, access failures and applicability limits are retained in [SOURCES.json](SOURCES.json); machine-readable definitions and support are in [MEASURE_PLAN.json](MEASURE_PLAN.json).

- Chosen mapping tolerances require validation and do not calibrate a generator.
- Tidal-datum registration and persistent-island classification remain source-specific gaps.
- Rock exposure, fjord dominance and engineering cannot be resolved by outline metrics alone.

No catalogue selection, numerical measurement, source download, layout or terrain attempt occurred in this stage.

