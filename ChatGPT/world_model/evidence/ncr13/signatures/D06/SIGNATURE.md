# D06: Fault-block basin and range

Stage 1 signature proposal for ncr13, 2026-11-13. This defines the consumer before catalogue selection. It is not a qualified bank, calibrated envelope, implemented class extractor or accepted LP terrain.

## Identity and LP demand

Repeated normal-fault/tilted-block ranges alternating with mapped depositional basins. The bank requires a range-basin assemblage and extension evidence, not an isolated high ridge or any broad flat basin.

The exact D3 FACTS class is D06; its 2 instance(s) total 2,045,518.125 km2 of recorded block area. Representative parent district: LP-E067. One extensional family under T3; no new district reinterpretation. FACTS SHA-256: `900850b8ac429f623b69aca364c89bd02a786db46cd8f409a31fd5dec64ad7a3`.

| Published observations | Native LP context | Proposed screening interval |
|---|---|---|
| No read source provides a transferable range for the two exact class statistics below. Literature is mechanism evidence. | Parent slope p50 0.31425820096711377 degrees; p90 2.007019756244834 degrees. Representative native steps 2.246173509136839 x 1.84480257327718 km. | Null. Structural evidence and completeness support an ordinal screen; no scalar cutoff is invented. |

Native LP slopes are not 50 m Earth targets. No relief multiplier or absolute-height fusion follows. Authored district geography, prescribed watercourses, fixed controls and anomalies remain obligations. Natural endorheic Earth examples do not authorize new Cëaroi sinks or alteration of authored receiving water.

## Evidence and interpretation

The USGS framework describes the extensional range/basin assemblage. Hergarten shows why eroded fault-front facets cannot be read as exposed fault planes. [USGS framework](https://water.usgs.gov/nawqa-only/aq/pa_internal/brca/framework.html); [Hergarten 2024](https://esurf.copernicus.org/articles/12/1315/2024/index.html).

The support lengths below are preregistered measurement proposals, not observed landform bounds or calibrated thresholds. Their scientific adequacy still requires independent validation and matched-support examples. Sources and read scopes are in SOURCES.json.

## Core, context and eligibility

**Core:** At least one complete range-basin-range association, with mapped ranges and axial basin floor as separate core roles. Demonstrated repetition supplies the ordinal screen; no invented spacing cutoff.

**Context:** Fan and bajada margins, bedrock pediments, regional uplands, terminal water and onward drainage. Fans are context for slope/relief comparisons but a separately identified part of the composite basin-fill fraction.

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

1. **range_spacing (km).** Distance along a strike-normal transect between consecutive distinct mapped normal-fault range axes, with the intervening basin identity retained. Reject a fault scarp or subsidiary spur as a separate range unless geological mapping establishes a separate block.

   Support: {"analysis_spacing_m":50,"transect_length_m":50000,"along_strike_transect_step_m":5000,"placement":"Regular transects from registered sector origin, normal to mapped regional range strike. Retain every complete pair; mark boundary-truncated or longer-than-support pairs censored.","eligibility":"A full ridge-basin-ridge interval with qualified map and terrain support. One isolated range or a basin-only crop cannot supply this measure."}

   Status: proposed and unmeasured. Published matched-support range: null. Proposed numerical screening interval: null. Cite USGS_BR, HERGARTEN_2024 for mechanism and limitations, not for an invented range.

2. **basin_fill_area_fraction (fraction).** Planimetric area of mapped surficial basin-fill deposits divided by the total dry-land area of a complete 40 km square structural landscape. Numerator includes mapped axial alluvium, lacustrine/playa deposits and fan/bajada fill; excludes bedrock pediments, ranges, water and glacier surfaces. It is a composite landscape measure, not a slope threshold or subsurface sediment-volume estimate.

   Support: {"window_size_m":[40000,40000],"window_step_m":40000,"placement":"Nonoverlapping windows aligned to registered regional strike and origin, fixed before scoring.","analysis_spacing_m":50,"eligibility":"Complete geological classification and land/water mask over each window. All retained dry-land contributions must have qualified observation support; uncertain contacts make the exact scalar unavailable. Do not renormalize around missing or engineered areas.","roles":"Range, axial basin floor and fan-fill areas retained separately. Fan area participates only in this composite fraction, not in a D06 ridge core slope summary.","denominator":"Complete mapped dry land in window, including range and fill roles; water area reported separately."}

   Status: proposed and unmeasured. Published matched-support range: null. Proposed numerical screening interval: null. Cite USGS_BR for mechanism and limitations, not for an invented range.

## Neighbors, confounders and diversity

Natural neighboring types: D11 fans and bajadas; D09 basin-floor plains; D07 localized rift corridors; D08 regional plateaus; D13/D17 lake-related margins where present. These are reference relationships, not new LP district assignments. Default non-Earth border deviation remains zero unless authored geography requires otherwise.

Confounders: D02 contractional parallel ridges; D07 single dominant rift corridor without repeated block-range organization; D11 piedmont-only landscapes; D09/A5 isolated intermontane plains; structural relief or buried fill thickness mistaken for surface topographic relief.

The normal target is 7-15 distinct regional landscapes, each 1,000-5,000 km2, at least 10,000 km2 per bank and three continents where possible. Context and recovered tiles are not additional examples. Record shared orogenic/provincial parents and cross-bank reuse; do not count overlapping front/hinterland or basin/piedmont cores as independent diversity. T6 permits five only after an evidenced shortage and does not lower quality or total-area requirements. No T6 finding is made here.

## Open scientific checks and release

- Geological mapping must separate fill from bedrock pediments and identify extensional blocks.
- The repeated structure may exceed one allowed example's size; incomplete intervals remain censored.
- The fill fraction depends on a fixed mapped denominator and cannot be recovered from low elevation alone.
- Open bare-earth continental breadth and T6 feasibility remain untested.

The live register was inaccessible as recorded in CONTROL; the dated 9 November snapshot and assembly brief were consulted. Their obsolete 25 m/count/single-use wording does not override current instructions. No catalogue selection, screening payload, numerical measurement, layout, source admission or terrain generation occurred. The integrator must accept this signature hash in CONTROL.json before Stage 2.

