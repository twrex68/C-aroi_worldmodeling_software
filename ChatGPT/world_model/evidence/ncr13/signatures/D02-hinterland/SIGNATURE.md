# D02-hinterland: Collision hinterland

Stage 1 signature proposal for ncr13, 2026-11-13. This defines the consumer before catalogue selection. It is not a qualified bank, calibrated envelope, implemented class extractor or accepted LP terrain.

## Identity and LP demand

Internal ridges and valleys within a geologically demonstrated collision belt. Structural inheritance, lithology and fluvial dissection supply the bank's organization; glacial overprint is an explicit role/stratum. Ruggedness alone cannot establish collision-hinterland membership.

The exact D3 FACTS class is D02; its 4 instance(s) total 10,103,208.75 km2 of recorded block area. Representative parent district: LP-E051. Front/hinterland allocation remains an LP author-review proposal; combined D02 demand must not be counted twice. FACTS SHA-256: `900850b8ac429f623b69aca364c89bd02a786db46cd8f409a31fd5dec64ad7a3`.

| Published observations | Native LP context | Proposed screening interval |
|---|---|---|
| No read source provides a transferable range for the two exact class statistics below. Literature is mechanism evidence. | Parent slope p50 4.891091606226454 degrees; p90 13.619415961898262 degrees. Representative native steps 2.246173509136839 x 1.2116284707703828 km. | Null. Structural evidence and completeness support an ordinal screen; no scalar cutoff is invented. |

Native LP slopes are not 50 m Earth targets. No relief multiplier or absolute-height fusion follows. Authored district geography, prescribed watercourses, fixed controls and anomalies remain obligations. Natural endorheic Earth examples do not authorize new Cëaroi sinks or alteration of authored receiving water.

## Evidence and interpretation

The Nepal study supplies mapped internal-versus-front tectonic context. The upper Rhone study identifies intertwined glacial, lithological and tectonic influences, supporting explicit overprint roles. [Far Western Nepal study](https://esurf.copernicus.org/articles/7/969/2019/); [Stutenbecker et al. 2016, abstract](https://esurf.copernicus.org/articles/4/253/2016/).

The support lengths below are preregistered measurement proposals, not observed landform bounds or calibrated thresholds. Their scientific adequacy still requires independent validation and matched-support examples. Sources and read scopes are in SOURCES.json.

## Core, context and eligibility

**Core:** Mapped internal collision ridges and valleys with demonstrable structural organization. Use distinct nonglaciated structural core and structurally controlled, formerly glaciated mixed core roles; do not pool those role summaries.

**Context:** External front, high plateau, glaciated alpine massifs, major troughs, valley fill and adjoining plains. Current ice/snow and uncertain subsurface relief remain excluded. A wholly glacial crop without separable structural core is context only.

Uncertain role boundaries use the union of competing interpretations plus documented map/registration uncertainty. If that band cannot be bounded, the affected support is unavailable. All terrain windows, derivative stencils and complete line segments must remain in one certain eligible role. A context-only crop is not a core example.

Exclude water, current glacier/snow surfaces, unverified canopy ground, mines/quarries, substantial grading and engineered/reservoir surfaces from terrain descriptors. Retain mapped land-cover, works and survey-date evidence. Do not interpolate across exclusions to recover support. DTM lineage, effective resolution and datum need per-footprint qualification; provider specifications are not measured local errors.

## Common descriptors and framework

Reuse manifest v6 source-use rules through reference_use.py and compliant district_descriptors.py, with no new framework. Registered 50 m common support is produced only by the existing eligible integer-coarsening path; unsupported registration/reprojection stays open.

- Full-gradient slope distributions, including p50/p90, use complete derivative neighborhoods.
- Complete 1 km and 4 km relief windows use the existing 250 m and 1 km centre strides.
- Complete-segment height differences use 50, 250 and 1,000 m lags along both axes.
- The existing structure Hurst statistic uses complete 100, 200, 400, 800 and 1,600 m segments and keeps missing support null.
- Hypsometry uses complete 4 km windows; flat windows are undefined.

Report each example and core role separately, including counts and split support. Context supplies transition summaries only, except an explicitly declared composite landscape statistic. Truncated-mask drainage density and graph quantities remain diagnostics, never conditioning targets. Relative morphology does not establish process rates, physical erosion, novelty or drainage acceptance.

## Proposed class measures

1. **structural_ridge_spacing (km).** Distance along a strike-normal transect between consecutive distinct, geologically supported ridge-axis crossings. Count each mapped ridge once; do not count subsidiary spurs or equate every crest with a thrust. Retain all complete adjacent intervals and their distribution, not just the strongest periodicity.

   Support: {"analysis_spacing_m":50,"transect_length_m":40000,"along_strike_transect_step_m":2000,"placement":"Start at the mapped sector endpoint and advance regularly along its baseline; orient normal to mapped local strike, not image axes. Archive the baseline, strike, all transects and ridge identities before inspection of measurements.","role":"internal_collision_structural_core; glacial-overprint core reported separately","eligibility":"The full interval between both ridges must be supported by certain core and observed terrain. Boundary-cut intervals are censored, not measured. Transect portions in context do not supply core intervals.","map_scale":"Record original geological map scale and positional uncertainty; unmapped or disputed ridge identity is unavailable."}

   Status: proposed and unmeasured. Published matched-support range: null. Proposed numerical screening interval: null. Cite GODARD_2020, NEPAL_2019 for mechanism and limitations, not for an invented range.

2. **structural_ridge_strike_continuity (fraction).** For each systematically placed 20 km along-strike corridor, divide the union length of along-axis projections with a mapped and topographically expressed structural ridge by 20 km. A transverse valley or termination with no ridge counts as a genuine gap; do not bridge it. Overlapping projections count once.

   Support: {"corridor_length_m":20000,"corridor_width_m":2000,"corridor_step_m":10000,"analysis_spacing_m":50,"placement":"Tile mapped ridge sectors from their registered endpoint. Assign local strike before measurement. Report all complete corridors and shorten none to raise scores.","role":"internal_collision_structural_core; glacial-overprint core reported separately","eligibility":"Whole corridor has map and terrain support; uncertain intervals invalidate the scalar and are separately reported as unknown, not zero. Evidence of absence is needed to call a gap.","geometry":"Curved ridges use the pre-mapped strike baseline; projection is along that baseline, with geodesic/projected physical distances as appropriate."}

   Status: proposed and unmeasured. Published matched-support range: null. Proposed numerical screening interval: null. Cite GODARD_2020, NEPAL_2019 for mechanism and limitations, not for an invented range.

## Neighbors, confounders and diversity

Natural neighboring types: D02-front external collision terrain; D01 glaciated alpine massifs; D08 high plateau/escarpment sectors; D11 valley-margin fans; D09 intermontane lowlands. These are reference relationships, not new LP district assignments. Default non-Earth border deviation remains zero unless authored geography requires otherwise.

Confounders: D01 alpine/glaciated morphology without independent collision context; D05 rounded relict uplands; D06 post-orogenic extensional blocks; volcanic arcs or isolated rugged massifs; front core reused as an allegedly independent hinterland example.

The normal target is 7-15 distinct regional landscapes, each 1,000-5,000 km2, at least 10,000 km2 per bank and three continents where possible. Context and recovered tiles are not additional examples. Record shared orogenic/provincial parents and cross-bank reuse; do not count overlapping front/hinterland or basin/piedmont cores as independent diversity. T6 permits five only after an evidenced shortage and does not lower quality or total-area requirements. No T6 finding is made here.

## Open scientific checks and release

- Front/hinterland LP district allocation and bank area are unassigned.
- Inherited glacial form can mimic or obscure structural spacing; uncertain attribution is unavailable.
- A structural crest may follow resistant lithology rather than a single thrust; interpretation must be recorded.
- Interior catalogue coverage and bare-earth support have not been screened.

The live register was inaccessible as recorded in CONTROL; the dated 9 November snapshot and assembly brief were consulted. Their obsolete 25 m/count/single-use wording does not override current instructions. No catalogue selection, screening payload, numerical measurement, layout, source admission or terrain generation occurred. The integrator must accept this signature hash in CONTROL.json before Stage 2.

