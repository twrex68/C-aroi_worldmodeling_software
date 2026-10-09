# Cëaroi environmental data and calculation audit

Reviewed 23–24 September 2026 MDT. **Review and proposals only.** This document does not adopt pass 2, change canon, replace the current-state manifest, or authorize a production rerun.

**Cëaroi has a substantial terrain-to-seasonal-climate-and-drainage foundation. It does not yet have a physically closed, locally detailed environmental dataset for every layer.** The main obstacles are a handful of verified calculation defects, incomplete coupling and validation, and missing weather, tidal, substrate and ecological products. More pixels or more tuning of global climate percentages will not by themselves close those gaps.

The immediate recommendation is to preserve R71 and pass 2, correct the verified defects in a new candidate, and establish independent energy/water/coordinate checks before extending downstream inference. Preserve the drawn geography and authored exceptions while diagnosing conflicts. A full general circulation model is an optional independent comparison or future branch, not a prerequisite for fixing the identified code errors.

## 1. What this audit covered

The refreshed project registry indexes **7,169 files, 163.37 GiB and 743 generations**. I reviewed the current instructions and handoffs, prior audits and consolidation work, all four supplied `reference/external/` documents, relevant canon and method references, the current production/candidate code paths, and output reports. Three author-approved reviewers covered terrain/hydrology, oceans/atmosphere, and ecology/references. The review included explicit web research into creator blogs, Reddit discussions, institutional documentation and research papers.

Independent checks in this delivery:

- SHA-256 checks of **78 entries across the adopted v16 and candidate p2c-f7 freezes**. Seventy-seven match directly. The remaining entry is the already-explained loader-pointer change, registry erratum **E003**; it is not newly discovered data corruption. The checked frozen array artifacts match.
- Header inspection of **30 selected current NPZ files**, including the adopted/candidate climate chain and eleven candidate native routing outputs. Shapes, dtypes, available fields and coordinate axes are recorded.
- Static parsing of **327 top-level current Python scripts**, with no syntax errors. This is a source index, not evidence that every algorithm is correct.
- Source-level wind proofs checked against saved fields, all eleven candidate routing reports, a terminal-lake accounting counterexample, and independent planetary/time/grid/tide arithmetic.

This is a project-wide inventory and targeted scientific audit of the current dependency chain. It is **not** a replay of every historical generation, a numerical scan of every native terrain cell, a line-by-line review of every legacy script, or a new physical simulation. Where geographic impact has not been measured, findings say so. The registry's inventory scope and exclusions still apply.

Evidence and detailed domain reports:

- [Prioritized gap register — CSV](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/environmental_gap_audit_20260923/delivery_v2/GAP_REGISTER.csv>) and [layer matrix — CSV](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/environmental_gap_audit_20260923/delivery_v2/LAYER_MATRIX.csv>).
- [Machine-readable evidence summary](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/environmental_gap_audit_20260923/evidence_v2/summary.json>) and [array schemas](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/environmental_gap_audit_20260923/evidence_v2/array_headers.json>).
- [Terrain and hydrology review, TH-01–TH-14](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/environmental_gap_audit_20260923/reviewer_terrain_hydrology.md>).
- [Ocean and atmosphere review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/environmental_gap_audit_20260923/reviewer_ocean_atmosphere.md>).
- [Ecology and reference review, ECO-01–ECO-12](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/environmental_gap_audit_20260923/reviewer_ecology_references.md>).

The first evidence collector failed on a NumPy private API before producing evidence files. Its source and tracked failure log are preserved. Version 2 uses the public header reader and completed successfully. The first table exporter also stopped before writing tables because its heading filter was too broad; its corrected v2 is the delivered export. No production or experimental model arrays were changed.

## 2. Which world was audited

| State | Meaning for this review |
|---|---|
| **Adopted climate: R71-2, freeze v16** | The carried climate baseline: lag plus subtropical highs; no adopted upwelling. The freeze's version changed for preservation/closure, not because pass 2 became adopted. Design global mean 14.40 °C; reported Köppen A/B/C/D/E = 8.8/26.5/21.9/39.9/3.0%. |
| **L8 pass 1** | Substantial native hydrology exists. It must not be described as wholly missing merely because older instructions still say “next L8.” |
| **Pass 2 A–D: experimental, ADQ-53** | Lake surfaces, land-ET feedback, seasonal snow-albedo changes and lake buffering have been tested. Latest climate chain uses p2c-f7; native storage outputs are p2d. Reported Köppen = 9.1/17.5/25.4/45.3/2.6%. These are candidate outputs, not current canon. |
| **Current native LP terrain: v16** | The world stitch still uses LP v15. World-only island routing still consumes pass-1 hydrology. A single high-detail export would presently risk mixing generations. |
| **Old v12 archive** | Useful historical/schema evidence. Its 12-month storm maps, old geography and old habitat claims do not complete the current world's layers. |

The governing pointers are the [S11 handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S11_HANDOFF_2026-09-23.md>) and [S10 part-2 record](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S10_COMPLETE_RECORD_2026-09-23.md>), read with the current-state manifest and ruling chain. Several reference summaries remain partly stale; modification time and the largest version number are not authority.

Important strengths should be retained: approved map-derived terrain and exception contracts; fraction-aware areas; deterministic detail; explicit seasonal/calendar treatment; no-default loading; frozen inputs and stored code; R71's recorded byte-identical replay; acyclic native drainage; and preserved alternatives rather than overwritten experiments. These make repair and comparison much easier. Reproducibility demonstrates that a computation can be repeated; it does not independently validate its physical assumptions.

## 3. Findings that should precede another confidence claim

Priority **P1** means repair or explicitly limit the claim before a coherent environmental release. **P2** means needed for the requested detailed atlas, usually after the P1 foundation. **P3** is an optional deeper scope. These are audit priorities, not amendments to the author's decision queue.

### G01 — Land heating is disabled in both current wind branches — P1, verified defect

The wind producer first computes a land-interior factor, then reuses `interior` for an **ocean-only** subtropical calibration mask. Its subsequent land thermal terms multiply by that ocean mask and are finally restricted to land, making them zero everywhere. This affects adopted winds v6 and candidate v7.

Evidence: [winds v7](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_l5_winds_v7.py:263>) lines 263–301; v6 has the equivalent logic. The reviewer verified zero overlap with all 159,547 land cells and reproduced saved winds with the land thermal terms set to zero, to floating-point/output rounding tolerance. Elevation pressure and prescribed highs still operate; the entire wind field is not zero.

**Consequence:** the claimed land–sea seasonal pressure mechanism is absent. Seasonal movement of imposed belts or an L6 monsoon multiplier cannot validate that missing mechanism. Separate the variable names, test that land anomalies reverse with season, and compare winds, ocean transport and precipitation in a new candidate before adoption.

### G02 — Surface wind turning points up the pressure gradient in the north — P1, verified defect

[Winds v7](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_l5_winds_v7.py:320>) applies the same clockwise rotation to geostrophic perturbations in both hemispheres; v6 does likewise. With its sign conventions, the cross-isobar component has positive dot product with the pressure gradient in the Northern Hemisphere. Surface friction should turn flow toward lower pressure. The reviewer supplies an isolated gradient proof; this is not inferred from an unattractive map. [NOAA NWS circulation explanation](https://www.weather.gov/jkl/education).

Use hemisphere-aware turning and test eastward/northward pressure gradients in both hemispheres, plus the equatorial regularization. Quantify downstream effects rather than assume all rainfall errors have this cause.

### G03 — Hydrology uses Earth pressure despite an authored Cëaroi value — P1, verified mismatch

[Hydrology v2](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/cearoi_hydro_v2.py:53>) sets sea-level pressure to **101.3 kPa**; the output report confirms it. R53-11 specifies **1.15 atm, about 116.5 kPa**. Pressure enters PET through the psychrometric term. At fixed radiation and temperature, correcting this term lowers PT evaporation; the geographic impact on runoff and deficits has not been measured.

Provide one frozen planetary parameter interface, correct this input in a new version, and run a bounded one-change comparison. Priestley–Taylor itself is a legitimate simplification; using the wrong available planetary input is the defect. TH-01 provides detailed evidence and [FAO meteorological parameter guidance](https://www.fao.org/4/x0490e/x0490e06.htm).

### G04 — Terminal-lake area counts precipitation inconsistently — P1, verified equation defect

[Native routing v16](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_l8_route_sheet_v16.py:619>) includes precipitation over the whole candidate wet depression in `inflow`, later changes the dry floor back to runoff, but uses the original inflow to solve lake area against **evaporation minus precipitation**. Direct rain is consequently counted twice for the retained lake and dry-floor contributions are inconsistent.

TH-02 gives an exact counterexample: the continuous implemented balance gives wet area 9 units where a consistent wet/dry budget gives 4.545. This establishes the defect, **not** a world-wide doubling of lake area. Repair the wet/dry budget and routing together; test heterogeneous rainfall/evaporation and explicit seepage/source terms before propagating lake masks back into climate.

### G05 — The reported river budget closes by assigning its residual to evaporation — P1, validation defect

[Native routing v16](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_l8_route_sheet_v16.py:691>) defines reservoir evaporation as total input minus sea and terminal outflows. Those reported terms close algebraically; this is not an independent check against the evaporation actually applied, storage change, groundwater exchange or authored sources.

Independently accumulate every physical source/sink and storage change, then calculate the residual. Require per-phase and annual checks by cell, lake and basin, in addition to global totals. The existing acyclic and unreachable-cell checks remain useful and genuine. The candidate land bucket also reports a maximum annual residual around 9.21 mm; locate and explain it instead of calling every local budget exact.

### G06 — An authorized spring source is annotated but not supplied numerically — P1, unimplemented requirement

R75-3 authorizes a spring/aquifer source for ET lake 2. The current driver changes its report label, but does not insert that source into the flow arrays. Its reported shortfall is 0.425 km³ per Cëaroi year. A ruled lake can be topologically allowed to spill while carrying zero discharge.

Implement the authorized source as a named, quantified term with seasonality and provenance, or mark it explicitly unimplemented. Distinguish an external authored source from groundwater that redistributes water already counted upstream. This does not reopen the permission to sustain the lake. Evidence: TH-04 and the driver `AUTHOR_SUSTAINED` handling.

### G07 — Ten other ruled lakes remain unsupported by the candidate water balance — P1, known conflict quantified

The eleven p2d reports flag ten lakes, totaling **2,845.631 km³ per 620-Earth-day year**. Karas Guran lake 1 accounts for 1,755.738; LP lake 4 for 420.589. ET's authorized source is excluded from this total. TH-04 lists all ten.

These are deficits **under the present model**, not proof that the authored lakes cannot exist. Resolve calculation defects first, then diagnose catchment capture, local precipitation, evaporation, leakage and source assumptions per lake. Storage smooths flow but cannot provide a persistent annual deficit in a periodic solution. Avoid compensating with a global rainfall increase merely to fill particular lakes. The narrative statement that every great-lake outlet flows year-round is not supported by reports containing zero outlet flow.

### G08 — Three large-lake storage cycles are normalized before convergence — P1, known unresolved approximation

The LP report records three unconverged lakes after 400 years, with a maximum **6.58% pre-normalization residual**. [The storage kernel](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/cearoi_route_v3.py:443>) rescales annual outflow anyway. Annual equality after that adjustment does not establish a periodic storage trajectory.

Solve the periodic initial storage directly or demonstrate convergence; export each lake's phase level, storage, inflow, outflow and residual. Existing annual discharge estimates may remain useful, while those seasonal hydrographs remain provisional. A level-pool model is an appropriate starting point when its stage/storage/outlet relations are explicit. [USACE reservoir methods](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/reservoir-modeling/available-reservoir-routing-and-storage-methods).

## 4. Cross-layer methods and data gaps

| ID / priority | Finding and consequence | Minimum next capability / evidence |
|---|---|---|
| **G09 / P1** | **Atmospheric moisture is an index, not a conserved water mass.** L6 v10 transports a source based on saturation-vapour-pressure and AET/PET, then separately multiplies a rainfall recipe. The diagnosed rain is not the moisture equation's matching sink; actual AET mass is not returned as that source. | Either retain this as an explicitly calibrated rainfall model with uncertainty, or transport water in physical units with matching E/P/advection/storage. Do not interpret solver residual or a recycling fraction as atmospheric water closure. See ocean/atmosphere report and L6 v10 lines 269–333. |
| **G10 / P1** | **The full climate–water–snow–vegetation loop has not converged.** Successive pass-2 steps use earlier ET/snow inputs; a seasonal-lag fixed point does not establish convergence of P, ET, runoff, lake area, snow, energy and ecology. | Keep input-generation IDs per feedback edge; iterate a chosen coupled candidate with damping if needed, monitoring spatial fields and independent budgets. Define stopping tolerances and report oscillation/multiple solutions. Snow's annual-neutral treatment is an authored experiment, not accidentally missing physics. |
| **G11 / P1** | **Ocean transport and mixing have limited physical support.** Production uses the flat-depth barotropic branch, with parameterized thermal structure/heat exchange; the rejected topographic branch and unadopted upwelling are not solved capabilities. No complete salinity/3D density/overturning/nutrient state follows from the current fields. | Separate solved horizontal transport from assumed mixed-layer, upwelling, overflow, mixing and heat terms. Validate passage transports and heat budgets; add salinity/freshwater/vertical exchange only to the fidelity required. Preserve D-ACC/D-UPW and related known debts. |
| **G12 / P1** | **Shared geography is stale or mixed.** Native LP v16, world stitch v15 and pass-1 world-island hydrology are not one release. | Refresh the shared geometry and dependent products under a selected candidate; prove authored coastline/lake/exception contracts and match the same climate forcing for island routing. Do not silently adopt pass 2. See TH-11. |
| **G13 / P1** | **Validation relies too heavily on aggregate targets and in-model checks.** The designed 14.40 °C mean, global Köppen shares, annual runoff fractions or a small linear-solver residual do not independently validate regional climate, monsoons, moisture closure or hydrographs. | Add held-out Earth analogue cases, physical synthetic tests, geographic transects, conservation tests and parameter/structural sensitivity. Record which quantities were fitted. A disagreement with Earth is not automatically a Cëaroi error, and a fitted match is not an independent success. See TH-13 and the climate reviewer. |
| **G14 / P2** | **Spatial conventions differ across consumers.** Wind files store longitude centres; several regridders reconstruct longitudes from zero-edge index formulas. Native routing uses one mid-sheet spacing and equal-length diagonals, while true geographic metrics are available. | Standardize cell centres/bounds, planet radius, seam/pole treatment, vector basis and conservative remapping; test labelled features and rotated/polar fixtures. Do not quote an exact world displacement until every source/target convention is traced. Use actual area for the 100 km² depression threshold. See TH-10 and climate review. |
| **G15 / P2** | **Fine pixels inherit coarse climate.** Native routing changes temperature with elevation but adds no native precipitation physics. Slope/aspect radiation, sheltered valleys, inversions and small windward/leeward gradients are unresolved. | Terrain-conditioned downscaling with conserved parent-cell/catchment totals, physically bounded corrections and multiple plausible realizations. Export effective information scale separately from pixel spacing. |
| **G16 / P2** | **Channel/lake geometry and routing are insufficient for local water questions.** Instantaneous within-phase downstream accumulation, universal outlet rules and constant lake area cannot yield event floods, reliable depths, velocities, inundation or navigation. | Reach graph, actual geodesic lengths, roughness/cross-section classes, travel time/storage, physical bed and lake hypsometry where needed. Persist basin/lake/reach IDs and state. Keep cosmetic carving separate from hydraulic bed geometry. See TH-05–07/12/14. |
| **G17 / P2** | **Soil, groundwater and ice are simplified and partly unexported.** A uniform soil bucket/recession and snow/steady glacier reservoir do not provide aquifers, water tables, permafrost, glacier motion or wetland hydroperiod. | Export computed W/G/glacier states and partitioned flow first. Add substrate/soil classes, recharge/baseflow/spring links, sublimation and freeze–thaw/ice diagnostics as required. See TH-08 and ECO-02/03/07. |
| **G18 / P2** | **Physical geology, sediment and coastal processes are incomplete products.** Terrain-generation erosion code exists, but current fluvial/coastal sediment budgets, substrate/permeability maps, complete marine detail stages C–G, and Titha's regional tier remain absent/incomplete. | Map lithology/parent materials/deposit history and connected sediment pathways; link them to soils, groundwater, deltas, estuaries and aquatic substrates. Do not claim every erosion process is absent. Preserve authored hotspot/tectonic rulings. |
| **G19 / P2** | **Tides lack a spatial dynamical layer.** Orbital/equilibrium estimates do not predict a harbour's range, phase, tidal stream, mixing or intertidal extent. | Planet-specific tidal frequencies/epoch, gridded or regional hydrodynamic response, coastal bathymetry and dissipation; export harmonics, tidal currents, datum and uncertainty. Section 6 details a bounded approach. |
| **G20 / P2** | **Weather and storm data are not implemented on the current world.** Seasonal means do not determine daily extremes, storm sequences, return periods or interannual oscillations. Vertical humidity/stability/shear/front information is largely missing. | First separate seasonal susceptibility maps from event-frequency claims. For histories, add a calibrated conditional weather generator or atmospheric model branch, spatial coherence and finer-time routing. Never label a warm-SST threshold a cyclone frequency. Section 7. |
| **G21 / P1 for ecology** | **Computed ecology has no clear data contract/owner.** One instruction says L9 biomes, another L9 storms, another all L10+ is authored. | Define derived environmental suitability/productivity and authored organisms/history separately. Add terrestrial, freshwater, marine and transitional ecology sublayers. See ECO-01/04. |
| **G22 / P2** | **No functional substrate/soil/vegetation dataset.** Köppen is a climate classifier, not a soil profile or ecosystem. | Parent material, soil depth/texture/capacity/nutrients, growing-season heat/water/light, vegetation functional traits and fractional cover; retain transition confidence. See ECO-02–04. |
| **G23 / P2** | **Aquatic ecosystems and resource budgets are absent.** SST alone cannot establish reefs; runoff alone cannot establish oxygenated streams or permanent wetlands. | Freshwater temperature/residence/oxygen/sediment/connectivity; marine light/nutrients/mixing/substrate/oxygen/salinity; wetland inundation/saturation duration. See ECO-06–08. |
| **G24 / P2** | **Illiriac ecology lacks mapped energy/productivity constraints.** Noon UV, photon conversion efficiency and metabolic contribution are different quantities. | Surface PAR/UV, cloud/shade/water attenuation and seasonal exposure; ordinary photosynthetic carbon budget plus separately accounted supplemental energy/storage. Keep authored non-Earth efficiencies explicit. See ECO-05. |
| **G25 / P2** | **No realized landscape/disturbance layer.** Potential vegetation cannot decide fire/flood/storm succession, grazing or authored land use. | Disturbance susceptibility and recovery; separate potential natural ecosystems from story-date landscapes. Do not invent return periods without an event model. See ECO-09/10. |
| **G26 / P3** | **Species, ranges, food webs and evolutionary provinces need more authored inputs.** Environmental suitability does not uniquely determine organisms or populations. | If included, define lineage pools, dispersal/history/traits, then resource-limited habitat and food-web scenarios. See ECO-12. |
| **G27 / P1 for release** | **Planetary configuration and prose pointers still conflict.** The constants file retains older gravity, density, greenhouse, day/calendar and relief values; several canon/guideline headings and claims reflect old maps. | Publish one immutable machine-readable scenario, generate a short current reference from it, and propose an integrator canon reconciliation. Preserve historical text with explicit scope. The accepted bulk-density licence is not a newly discovered flaw. |
| **G28 / P2** | **The data are not yet a self-describing, queryable atlas.** Several NPZs omit longitude/time coordinates, native IDs are generation-local, and uncertainty/effective scale are not a consistent contract. | Add validated metadata and feature tables, consistent units/datum/calendar, lineage and coverage, plus point/route queries and exports. Existing NPZs can remain; migration alone does not fix scientific gaps. Section 8. |
| **G29 / P1 for energy claims** | **A complete energy ledger is missing.** The coupled model adjusts its radiation intercept to hold a chosen global mean, and the 2D air field is offset to retain zonal means; the candidate's largest removed offset is about 4.99 °C. Surface latent/sensible heat, storage and imposed corrections are not one independently verified ledger. | Preserve the target-constrained approach if desired, but export every calibration/pinning tendency and radiative/transport/storage term. Validate heat conservation and sensitivity. The thermal core also retains its earlier 1.05 greenhouse reference while later coupling uses 1.065; quantify that fixed-structure approximation. See OA-08. |

For G09's wet high-latitude band, the climate reviewer identifies mechanisms to isolate after the wind fixes: an imposed zonal rain profile, a −2 °C floor in source-vapour calculations even over cold land, absent sea-ice suppression of ocean evaporation, and moisture/rainfall floors and multipliers. Their individual contributions have not been measured. These are testable model assumptions; they are not evidence that Cëaroi must be forced to Earth's rainfall totals.

## 5. Layer completeness against the requested goal

| Layer | What currently exists | What a high-detail environmental release still needs |
|---|---|---|
| Star/orbit/rotation/atmospheric bulk inputs | Authored constants and derived calendar/orbit; accepted fiction seam documented | One consistent parameter package; spectral/surface radiation implications for ecology; explicit time epoch |
| Authored maps, registration and feature authority | Source art, sheet geometry, ownership, map-derived controls and gazetteer | Unified current world/island state; feature-ID lineage and coverage by scale |
| Tectonics/geology | Authored structural controls and detailed landform classes | Spatial lithology, geological/deposit history and hydrogeological/soil properties |
| Native topography | Approved detailed elevations and terrain operators | Physical channel/lake beds when needed; consistent local metric; uncertainty in generated sub-map detail |
| Bathymetry/coasts | Stage-B bathymetry, passage contracts and marine proofs | Remaining connected marine detail, coastal substrates/sediment, nearshore resolution for tides/hazards |
| Ocean circulation/heat | Barotropic circulation plus reduced thermal/coupling models | Corrected wind forcing, transport/heat validation, declared vertical mixing/overturning, salinity/freshwater and seasonal ocean support |
| Atmospheric circulation | Prescribed belts, pressure perturbations, 16 phases | Wind defects repaired; actual thermal response; vertical humidity/stability/shear and boundary-layer specification if storms/local weather are required |
| Temperature/radiation | Seasonal surface temperature and lapse treatment; designed mean | Radiation/cloud/humidity fields, local downscaling, extremes and surface-energy validation |
| Precipitation/moisture | Seasonal index-transport rainfall model; lake/ET experiments | Conserved or transparently calibrated moisture/rainfall system, local orographic detail and event distribution |
| Climate classification | Calendar-aware Köppen and growing-window diagnostics | Sensitivity/uncertainty; optional alternate bioclimate; no claim that the class is an ecosystem |
| Snow/ice/freeze | Snow reservoir and steady glacier-release proxies; reduced ocean-ice treatment | State export, sublimation, freeze–thaw/permafrost and selected ice dynamics; local rain/snow uncertainty |
| Rivers/catchments | Native D8 graph, annual and phase discharge, Strahler classes | Budget repairs, IDs/reach geometry, travel times, event flows and channel/floodplain hydraulics |
| Lakes/wetlands | Authored lakes, terminal-basin decisions, candidate lake storage | Correct lake accounting, supported annual budgets, periodic levels, bathymetry and wetland hydroperiod |
| Groundwater | Recession bucket and explicit Riftland routing sinks | Recharge/storage/permeability, lateral exchange and springs, with authored sources accounted |
| Tides/waves/surge | Lunar system and approximate equilibrium tide magnitudes | Local tides/streams, wave exposure and surge scenarios; datum and event-level time support |
| Seasons/weather/storms | Sixteen seasonal states; L9 specification and old archived maps | Current susceptibility layers, daily/subdaily histories if requested, interannual variability and calibrated hazard probabilities |
| Soils/terrestrial ecosystems | Biological canon and climate inputs | Functional soils, potential vegetation, productivity, disturbance and habitat products |
| Freshwater/marine ecology | Habitat expectations in canon | Environmental resource/chemistry/light/mixing layers and connected aquatic ecosystem maps |
| Species/biogeography | Broad canon traits; exact species open | Optional authored evolutionary/history/trait inputs and spatial ecological calculations |
| High-detail map/globe/data access | Existing plates, proposed render styles and export/globe plans | Conservative multiscale dataset, tiles/query interface, physical-vs-cosmetic semantics, uncertainty and provenance |

## 6. Tides: retain the orbital work, add local response

A small independent calculation from the current authored mass/radius/orbits reproduces the broad equilibrium scale: about **1.879 m ideal equatorial spring range** and **1.491 m neap range**, within the project's rounding tolerance of the current approximations. The solar/lunar tide-generating ratio is about **0.115**. These are rigid ideal-equilibrium estimates, **not coast-specific tide heights**. They neither invalidate the moon nor supply a usable harbour tide table.

Using the 28-hour solar day and derived lunar orbit gives a lunar day about **29.437 Earth hours**, hence a principal lunar semidiurnal forcing period about **14.719 Earth hours**; the solar semidiurnal forcing period is **14 Earth hours**. Do not copy Earth's 12.42-hour constituent periods. The stored arithmetic and its inputs are in [independent_arithmetic.json](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/environmental_gap_audit_20260923/evidence_v2/independent_arithmetic.json>).

The weaker spring–neap modulation is still nonzero; local resonance can change the apparent importance of different constituents. NOAA distinguishes astronomical forcing from the coastline-dependent response and describes prediction through constituent amplitudes/phases. [Tide-generating forces](https://oceanservice.noaa.gov/education/tutorial_tides/tides02_cause.html), [harmonic constituents](https://tidesandcurrents.noaa.gov/about_harmonic_constituents), [coastal geometry and tidal range](https://oceanservice.noaa.gov/facts/highesttide.html).

A practical staged addition:

1. Freeze epoch, lunar orientation/reference plane, orbital phase and any chosen nodal/apsidal treatment. Current inclination/eccentricity/period alone do not identify a local tide on a named date.
2. Build a linear shallow-water tidal response on the actual connected ocean/bathymetry, with planet-specific gravity, rotation, forcing and declared friction. Decide how self-attraction/loading and unresolved shelves are approximated.
3. Nest selected straits, estuaries and harbours where local water depth and streams matter; shallow-water nonlinearities and wetting/drying need finer geometry.
4. Save amplitude/phase and east/north current constituents, reference datum, mean/spring/neap ranges, and uncertainty. Derive time histories from those fields; derive intertidal habitat from tides **and shore elevation**, not a global fixed-width coast band.

Wave climate and storm surge are separate missing coastal processes. They require wind/event forcing, fetch/depth and coastal response; astronomical tides cannot stand in for them. No tide or coastal solver was installed or run in this audit.

## 7. Resolution, seasons and weather

On Cëaroi's 10,512.07 km radius:

| Product | Spacing/information currently supported |
|---|---|
| World stitch / winds, 1024 columns | About **64.50 km** east–west at the equator; winds cover the truncated authored world band |
| Climate/ocean grid, 656×1312 | About **50.34 km** north–south/equatorial east–west; actual resolved features can be broader than one cell |
| Native terrain sheets | Roughly **0.26–2.40 km by axis**, depending on sheet/location; generated terrain detail does not imply equally fine observations or climate |
| Proposed 32768-wide world art | About **2.016 km per equatorial pixel**; this is display spacing |
| Proposed 93368-wide pyramid | About **707 m per equatorial pixel**; still not 707 m climate physics |
| Seasonal axis | 16 phases, **38.75 Earth days / 33.21 local solar days** each |

One Cëaroi year is 620 Earth days, about 1.69747 Julian Earth years. L6's internal rainfall rate is explicitly **mm per 360 Earth days**, which is neither mm per 365.25-day Earth year nor total mm per Cëaroi year. Existing converters correctly use their declared basis in important paths; the remedy is consistent field-level labels and checks, not indiscriminate scaling. L7's author-approved 20×30-day plus 20-day classification windows are preserved.

For a fictional planet there is no measured local climate archive to train ordinary statistical downscaling. A defensible approach is terrain-conditioned physical/statistical parameterization tested on Earth analogues, with parent-grid water/energy constraints and explicit uncertainty. Merely interpolating cells adds no independent weather information. [NOAA climate model resolution](https://www.climate.gov/maps-data/climate-data-primer/predicting-climate/climate-models), [US Climate Resilience Toolkit on downscaling](https://toolkit.climate.gov/course-lesson/translating-climate-science-hydrology).

Two weather endpoints are possible and should remain distinct in the data contract:

- **Seasonal environmental atlas:** temperature/rain/wind seasonality, snow/ice regimes, storm-conducive conditions, drought/heat/cold susceptibility and conditional coastal exposure. This can be built with relatively modest additional modeling, but proxies must be named as proxies.
- **Local weather/tide histories:** coherent daily or subdaily precipitation occurrence/intensity, temperature range, humidity/cloud/radiation and winds; storms with tracks/duration; interannual variation; and tides on the actual clock. Use a calibrated stochastic generator or a suitable dynamical branch, and pass events through hydrology/coasts. An ensemble of synthetic histories describes plausible variability, not a unique historical record unless the author selects one.

Warm SST and latitude alone are insufficient for tropical-cyclone probability; vertical shear, moisture, stability and ocean heat supply matter. Likewise monthly rainfall ratios do not establish a physical monsoon, a temperature-gradient proxy does not generate frontal tracks, and a repeating sinusoid does not establish an ENSO-like mechanism. Current L9 descriptions should state which product is intended before advertising event frequencies or return periods.

## 8. A concrete data contract for the intended atlas

Each field should carry:

| Required metadata | Why it matters here |
|---|---|
| `release_id`, status, input hashes, producer/version, parameters, seed | Prevents adopted/candidate/legacy mixtures and preserves reproducibility |
| Grid/projection, custom radius, coordinate centres and bounds, vector basis, cell area | Prevents Earth-radius defaults, half-cell drift, rotated-grid direction errors and area inflation |
| Physical quantity, units, vertical datum, mask and missing-value semantics | Distinguishes lake surface/bed, soil mask/water, climate amount/rate, zero/no-data and land/ocean fractions |
| Time coordinate in seconds or Earth days, epoch, bounds, local-calendar conversion and aggregation | Distinguishes instantaneous state, phase mean, phase amount, maximum and recurrence; supports the non-Earth day/year |
| Native input scale, output pixel spacing, effective process scale and downscaling method | Prevents a rendered 707 m cell being mistaken for a resolved 707 m climate estimate |
| Method class and uncertainty | Marks authored constraints, physical solves, empirical models, downscaled fields and cosmetic detail; carries ranges/ensemble IDs/quality flags |
| Stable feature IDs and lineage | Joins rivers, basins, lakes, aquifers, islands and habitats across raster generations and gazetteer changes |
| Independent physical residuals and contract checks | Makes a budget/convergence failure visible to every downstream consumer |

The [CF 1.12 conventions](https://cfconventions.org/Data/cf-conventions/cf-conventions-1.12/cf-conventions.html) are useful for coordinates, bounds, units and averaging semantics. A fictional calendar/custom planet must be represented explicitly and checked with the chosen libraries; do not assume an Earth-calendar label correctly represents a 620-day year. Existing NPZ storage can remain alongside metadata and feature tables. Chunked queryable storage/tiles are a delivery choice after the field contract is stable.

For terrain retain distinct, named surfaces: **approved physical elevation**, **routing-conditioned elevation**, **physical channel/lake bed when constructed**, and **cosmetic illustration relief**. A globe route or flood calculation must declare which it samples. The earlier three style previews are useful art direction; they are not evidence that an array-driven environmental renderer exists.

## 9. What the supplied references contribute

| Supplied local reference | Assessment |
|---|---|
| Artifexian worldbuilding extract | Useful worked-world checklist and thematic-map presentation. It prompts astronomy, circulation, weather, geological maps and named/permanent/intermittent rivers. Its example world's numbers are not Cëaroi validation. |
| Madeline James guide extract | Strong coverage of landforms, soils/vegetation, hydrology, coasts and geological resources. Its stated Earth-like assumptions limit direct transfer to this planet. A confirmed error in the original air-currents article reverses Northern Hemisphere low-pressure rotation; use primary science for equations/signs. |
| v12 data manifest | Cëaroi's own legacy inventory, not independent evidence. Its old geography/month axis and internal grid-description inconsistency make blind reuse unsafe. |
| World Anvil Cëaroi wiki note | The author's parallel canon/context, not a third-party physical validation source. Reconcile conflicting world facts through author authority. The local note was reviewed; this audit does not claim to have re-audited the entire live wiki. |

The ecology reviewer records the exact original pages and limitations. Worldbuilding guides are most valuable here as **coverage checklists and alternative workflows**. Cëaroi already exceeds them in many aspects of provenance, terrain constraints and native routing. Their usual one-way sequence needs explicit feedback loops for this project's more ambitious calculations: vegetation/soil affect ET; lakes affect humidity; snow/ice affect energy; runoff affects coastal freshwater; circulation/mixing affect marine resources.

Selected additional sources and how they affect the recommendation:

- [Worldbuilding Pasta's ExoPlaSim workflow](https://worldbuildingpasta.blogspot.com/2021/11/an-apple-pie-from-scratch-part-vi.html): a practical path from custom geography to a climate comparison, and a discussion of the limits of hand-built climate rules. Useful for a bounded independent benchmark, not automatic replacement of the approved world.
- [Pasta's bioclimate system](https://worldbuildingpasta.blogspot.com/2025/03/beyond-koppen-geiger-climate.html) and [assessment](https://worldbuildingpasta.blogspot.com/2025/05/beyond-koppen-geiger-climate.html): useful alternate diagnostics for seasonal biological stress. They still cannot replace soils, nutrients, disturbance or biogeographic history.
- Reddit discussions on [climate simulation tools](https://www.reddit.com/r/worldbuilding/comments/15sz72c/), [a dynamic climate tool](https://www.reddit.com/r/worldbuilding/comments/11n40pu/), and [applying Artifexian's method to Earth](https://www.reddit.com/r/worldbuilding/comments/1b5cp4j/) expose practical expectations and encourage controlled Earth comparisons. They are community experience, not validation of numerical accuracy.
- [ExoPlaSim's own API documentation](https://exoplasim.readthedocs.io/en/latest/source/exoplasim.html) describes configurable radius, gravity, pressure/composition, rotation, orbit and surface inputs. If selected for comparison, explicitly check the ocean configuration and temporal/spatial limitations; do not assume it resolves all ocean currents or local storms.
- [NASA's ROCKE-3D project](https://www.giss.nasa.gov/projects/astrobio/) and [ROCKE-3D 2.0 paper](https://gmd.copernicus.org/articles/18/5825/2025/) demonstrate a more coupled planetary atmosphere–land–ocean route. This would be a separate modeling commitment with compatibility/compute validation, not an unannounced dependency installation.
- [USDA soil formation](https://www.nrcs.usda.gov/resources/education-and-teaching-materials/soil-facts), [IUCN functional ecosystems](https://iucn.org/resources/conservation-tool/iucn-global-ecosystem-typology), [EPA wetlands](https://www.epa.gov/wetlands/classification-and-types-wetlands), and [NASA marine biogeochemistry](https://gs6101-gmao.gsfc.nasa.gov/gmao-products/merra-nobm/model-description_merra-nobm/) support the missing soil, hydroperiod, aquatic-resource and functional-habitat dependencies. Adapt drivers and methods; do not import Earth's species map into Cëaroi.

The detailed reviewer reports contain the broader bibliography, including further Reddit ecology discussions and primary hydrological sources. No quantitative model coefficient was adopted merely because a blog or Reddit comment suggested it.

## 10. Proposed order, deliverables and acceptance gates

| Step | Deliverable | Gate before extending it |
|---|---|---|
| **A. Preserve and label** | Current baseline/candidate lineage, one planetary configuration, scope/scale contract and explicit defects register | No silent adoption, no changed approved geography, no unresolved units or input generation on a critical edge |
| **B. Repair demonstrated defects** | Separate land/ocean wind variables; hemisphere turning; PET pressure; terminal-lake balance; explicit authorized source; independent budgets | Small synthetic proofs, null/regression cases, all affected comparisons preserved; inspect geographic deltas before accepting new climate |
| **C. Reconcile the physical candidate** | Shared current geometry; corrected L4–L8 loop; per-lake budget/periodicity; same forcing for islands | Coupled state and energy/water residuals within declared tolerances; lake conflicts individually explained; author visual/constraint sign-off |
| **D. Establish local environmental support** | Substrate/soil classes; exported storage states; conservative terrain-conditioned climate; stable reach/lake/basin IDs | Parent-grid/catchment totals preserved; metric/seam/polar fixtures; local transects and uncertainty maps |
| **E. Add atmosphere/coast variability** | Current L9 susceptibility products; chosen daily-weather path; tidal response; wave/surge scope | Labels distinguish indices from probabilities; consistent planet clock; physical budget and temporal-resolution checks |
| **F. Build ecological layers** | Functional soils/vegetation, freshwater/wetland/marine habitats, radiation and productivity, disturbance | Resources/energy/time/area accounted; ecosystem prerequisites checked; authored biology preserved; optional feedback iterated explicitly |
| **G. Deliver the atlas** | Physical data package plus styled world/continental tiles and globe/point/route queries | Every visible result reports release, units, support scale and uncertainty; query and rendered maps agree; physical/cosmetic surfaces remain distinguishable |

Pilot geographically distinct cases before global rollout: a coastal mountain-to-interior rain-shadow transect; a monsoon-like coast; a large throughflow lake; a deficit terminal basin; a cold snow/glacier catchment; Titha; and a shelf–estuary–deep-ocean transect. These expose more failure modes than another global percentage alone. Preserve the authored Riftland exception as an explicit test case.

No runtime estimate is offered for unchosen production methods: the cost of correcting a scalar parameter, iterating the existing reduced model, and installing/running a new coupled GCM differs greatly. Each proposed production step should receive the project's normal concrete preflight when implementation is requested.

## 11. Clarifications that materially change the endpoint

The audit can be used without answering these first. The detailed layer contract above includes the broader environmental atlas; species/evolution and event histories are conditional extensions.

1. **Temporal product:** seasonal means/hazard susceptibility only, or reproducible daily/subdaily weather and local tidal histories as well? Seasonal arrays cannot answer the latter alone.
2. **Ecological depth:** functional terrestrial/freshwater/marine ecosystems and productivity, or also species ranges, food webs and evolutionary/biogeographic history?
3. **Physical geometry:** should the first delivered river/lake beds support water levels, navigation and flooding, or should the planned carve remain an illustration layer while hydraulic geometry is deferred?
4. **Landscape date:** potential natural ecosystems, the inhabited landscape at a particular story date, or both as separate overlays? Land use and historical dispersal need authored inputs.
5. **First local priorities:** which named regions need route, farming, flood, sailing or habitat answers first? Regional pilots can deliver useful detail before a whole-planet event model exists.

The already-approved planetary density licence, single hotspot, freshwater rulings, Riftlands and illiriac biology are preserved. Gaps identify calculations/data needed to express those decisions consistently; they do not grant permission to replace them with generic Earth defaults.
