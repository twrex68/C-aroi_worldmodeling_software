# D07: Rift corridor

Stage 1 signature proposal for ncr13, 2026-11-13. This defines the consumer before catalogue selection. It is not a qualified bank, calibrated envelope, implemented class extractor or accepted LP terrain.

## Identity and LP demand

A structurally documented extensional corridor comprising a graben or half-graben floor and its flanking scarps/shoulders. Segment polarity, transfer zones and volcanic contribution are recorded. A broad river valley or intramontane basin alone is insufficient.

The exact D3 FACTS class is D07; its 1 instance(s) total 2,244,638.5 km2 of recorded block area. Representative parent district: LP-E011. D07 family only. Authored Riftlands anomalies remain fixed obligations. FACTS SHA-256: `900850b8ac429f623b69aca364c89bd02a786db46cd8f409a31fd5dec64ad7a3`.

| Published observations | Native LP context | Proposed screening interval |
|---|---|---|
| No read source provides a transferable range for the two exact class statistics below. Literature is mechanism evidence. | Parent slope p50 0.22831158928370435 degrees; p90 3.8378824394500275 degrees. Representative native steps 2.246173509136839 x 1.5743851692375443 km. | Null. Structural evidence and completeness support an ordinal screen; no scalar cutoff is invented. |

Native LP slopes are not 50 m Earth targets. No relief multiplier or absolute-height fusion follows. Authored district geography, prescribed watercourses, fixed controls and anomalies remain obligations. Natural endorheic Earth examples do not authorize new Cëaroi sinks or alteration of authored receiving water.

## Evidence and interpretation

The Rio Grande sources support segmented asymmetric basins and structurally defined flanks, with surface and buried relief kept distinct. [Malavarca et al. 2026](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2025TC009277); [Chapin 1971](https://nmgs.nmt.edu/publications/guidebooks/downloads/22/22_p0191_p0201.pdf).

The support lengths below are preregistered measurement proposals, not observed landform bounds or calibrated thresholds. Their scientific adequacy still requires independent validation and matched-support examples. Sources and read scopes are in SOURCES.json.

## Core, context and eligibility

**Core:** Floor plus bounding structural scarps and shoulders in the sampled landscape, measured as separate terrain roles. Both sides are required to support a complete width; a lake-only or single-flank crop cannot become a complete core example.

**Context:** Uplifted flanks, volcanic fields, lakes, fans and entering/leaving drainage. Preserve the authored Riftlands anomalies rather than replacing them with terrestrial expectations.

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

1. **structural_graben_width (km).** Distance normal to the mapped rift axis between the two opposing shoulder-side structural boundary lines delimiting the selected graben or half-graben segment. Record which edge is fault-bounded and which is a flexural hinge; do not infer boundaries from a river valley or from elevation alone. Nested faults do not silently replace the selected outer boundaries.

   Support: {"transect_length_m":60000,"transect_step_along_axis_m":5000,"placement":"Regular transects from registered segment start, oriented normal to mapped local rift axis. Use both pre-mapped shoulder boundaries. Widths exceeding available 60 km support are censored.","map_support":"Both boundaries and their geological identity must be observed in the full landscape/context. Record map scale and boundary uncertainty.","terrain_analysis_spacing_m":50,"eligibility":"Both flanks and the connecting floor are included in proposed sample support; one-flank-only or water-only support cannot yield a full corridor example."}

   Status: proposed and unmeasured. Published matched-support range: null. Proposed numerical screening interval: null. Cite MALAVARCA_2026, CHAPIN_1971 for mechanism and limitations, not for an invented range.

2. **shoulder_to_floor_relief (m).** For each registered width transect, calculate separately for each side the median ground height in a 2 km by 2 km shoulder patch immediately outside its mapped boundary minus the median ground height in a 2 km by 2 km axial floor patch centred on the mapped graben axis. Preserve signed left and right values; no forced symmetry. This is surface relief, not fault throw or buried basement relief.

   Support: {"analysis_spacing_m":50,"patch_size_m":[2000,2000],"transect_step_along_axis_m":5000,"placement":"Patches centred at the transect crossings: shoulder centre 1 km outside boundary, floor centre on registered axis. Do not move patches to higher peaks or flatter floors after seeing values.","eligibility":"Every cell of each patch must be eligible dry ground in its stated role. A lake, volcanic cone, major work, uncertain contact or missing shoulder makes that side unavailable; never substitute a lake surface for ground.","mixed_context":"Report volcanic and nonvolcanic segments separately and retain lithology and inherited glacial influence."}

   Status: proposed and unmeasured. Published matched-support range: null. Proposed numerical screening interval: null. Cite MALAVARCA_2026, CHAPIN_1971 for mechanism and limitations, not for an invented range.

## Neighbors, confounders and diversity

Natural neighboring types: D06 dispersed fault-block terrain; D11 piedmont fans; D08 uplifted plateaus/escarpments; D13 lakes and D17 lake margins; volcanic fields as labelled context. These are reference relationships, not new LP district assignments. Default non-Earth border deviation remains zero unless authored geography requires otherwise.

Confounders: glacial or fluvial valleys without extensional boundary evidence; pull-apart basins or post-orogenic intramontane depressions lacking the required rift context; D06 distributed extension without a defined corridor; volcanic fissure/plains crops with no floor-and-shoulder expression; buried basement relief mistaken for surface relief.

The normal target is 7-15 distinct regional landscapes, each 1,000-5,000 km2, at least 10,000 km2 per bank and three continents where possible. Context and recovered tiles are not additional examples. Record shared orogenic/provincial parents and cross-bank reuse; do not count overlapping front/hinterland or basin/piedmont cores as independent diversity. T6 permits five only after an evidenced shortage and does not lower quality or total-area requirements. No T6 finding is made here.

## Open scientific checks and release

- Shoulder, hinge and fault boundaries can be ambiguous, nested or buried.
- Wide rifts may exceed fixed transect or allowed example extent; context coverage cannot silently qualify missing core.
- Lake-filled floors make dry-ground relief unavailable; no lake-bed heights inferred.
- Natural distribution and open bare-earth access limitations require separate Stage 2 evidence; five neighboring rift segments cannot satisfy diversity.

The live register was inaccessible as recorded in CONTROL; the dated 9 November snapshot and assembly brief were consulted. Their obsolete 25 m/count/single-use wording does not override current instructions. No catalogue selection, screening payload, numerical measurement, layout, source admission or terrain generation occurred. The integrator must accept this signature hash in CONTROL.json before Stage 2.

