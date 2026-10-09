# Terrain and hydrology review — 23 September 2026

Read-only reviewer contribution to the project-wide environmental gap audit. This is an audit proposal, not a ruling or a new production generation. No physical producer was run and no approved array, root pointer or canon document was edited.

## Scope and authority

Reviewed current AGENTS, the S11 handoff, S10 part-2 complete record, physical master prompt, L8 dossier, derivations 42–44, current L8 source, sheet geometry, world-only island source/output, bathymetry producer/gates, and relevant local reference notes. Examined the small reports for all eleven `l8_routing_20260924_v16_p2d_<slug>` generations and the lever-C water-balance report. Source searches covered current scripts and existing ChatGPT audits to distinguish available earlier work from missing production layers. This is one focused pass, not an independent replay of every terrain array.

Authority distinction: R71-2 with climate freeze v16 plus pass-1 L8 remains production; pass-2 A–D remains experimental pending ADQ-53. A larger version number alone does not mean adoption: `cearoi_hydro_v3.py` and `c1_l8_water_balance_v3.py` are the R75-2 coefficient-calibration branch, declined when the Earth target was unreachable within the offered range (derivation 42, lines 72 onward). Current candidate routing explicitly imports hydro v2 and route v3.

Line references below use project-relative paths. `S/` means `v3_new_world/modeling/scripts/`; `RF/` means `v3_new_world/modeling/intermediates/rf1/`. Priorities: **P1** before claiming a physically consistent release; **P2** before claiming detailed environmental/hazard/local water data; **P3** useful refinement once the interfaces are sound. “New” means not found in the current handoff/debt narrative during this pass, not proof nobody has ever mentioned it.

## What is already substantive

The current system has approved native terrain, authored lake and channel contracts, deterministic seeded detail, true cell-area calculations, phase-resolved PET/snow/soil/groundwater runoff, native D8 routing, legal lake ports, closed-basin decisions, discharge and Strahler classes, and candidate lake buffering. All eleven candidate report files say `acyclic=true` and `unreached_px=0`. The annual unit conversion is explicit: L6 rates in mm per 360 Earth days become amounts using `38.75/360`, and discharge uses `620*86400` seconds per Cëaroi year. These are real advances over the retired annual Fu-only workflow; it would be wrong to describe hydrology as absent.

The existing erosion engine includes incision, sediment routing and deposition (`cearoi_erosion_v4.py`, including `route_sediment` at line 304). Therefore the correct gap is the absence of a current coupled fluvial/coastal sediment and substrate product, not the absence of any erosion/sediment code. Terrain modifications from L8 currently remain on a routing copy; this is an explicit approved design, not accidental alteration of the map.

## Evidence-based findings

### TH-01 — Canon pressure is not reaching the active PET kernel

**P1; new verified implementation mismatch; high confidence.** `S/cearoi_hydro_v2.py:27` says no Cëaroi pressure is in canon and line 53 sets `P0_KPA=101.3`. `pet_pt` uses that value in the pressure and psychrometric-constant calculation at lines 124–127. The candidate water-balance report confirms `params.p0_kPa=101.3`; this is not merely a stale comment. Current `canon_final/01_planet_and_system_REFRESHER.md:34` explicitly fixes surface pressure at **1.15 atm** under R53-11 (about 116.5 kPa), with density **1.420 kg/m³**. Hydro v3 also retains 101.3, so its existence does not fix this.

**Consequence:** PET, actual evaporation, runoff and lake deficits use an Earth-pressure approximation where the authored planetary value exists. The direction at a fixed radiation/temperature is lower PET when the correct higher pressure increases the psychrometric term; geographical magnitude was not recomputed here.

**Minimum remedy:** parameterize pressure, gravity and related atmospheric properties through one frozen planetary interface. Preserve a null path, run a one-lever bounded comparison of PET/runoff/lake deficits, and then propagate only after approval. FAO's reference ET formulation explicitly requires pressure-related meteorological adjustments; using PT rather than Penman–Monteith is not itself an error. [FAO-56](https://www.fao.org/4/x0490e/x0490e06.htm)

### TH-02 — Terminal-lake area uses inconsistent precipitation accounting

**P1; new source-confirmed equation defect; high confidence in the accounting defect, geographical impact unmeasured.** `S/c1_l8_route_sheet_v16.py:619–642` sets local input on the entire candidate reservoir to full precipitation, aggregates that input, and records `inflow`. Lines 645–651 subsequently revert endorheic pixels to land runoff for routing. But the terminal-water mask at lines 744–757 still uses the old `inflow[r_]` as its target and balances it against cumulative **E−P** on the selected lake pixels. Thus direct rain on the selected lake has already entered the target and is subtracted again from the loss side; rain on the rest of the candidate floor also remains in the target instead of its smaller dry-land runoff. The revised routing input is not used in this lake-area equation.

An explicit analytic counterexample, using arbitrary consistent annual volume/area units:

| Input | Value |
|---|---:|
| Potential depression area | 10 |
| External upstream runoff U | 80 |
| Precipitation per unit area P | 10 |
| Open-water evaporation per unit area E | 30 |
| Dry-floor runoff per unit area q | 2 |

The implemented first decision obtains `inflow = 80 + 10*10 = 180` and evaporation `30*10=300`, so the basin is endorheic. The later area target is `(30−10)*A=180`, or **A=9** in continuous form. In the literal ten equal-cell example, `searchsorted([20,40,…,200],180)` returns index 8 and `[:8]` marks **8** cells; that additional discretization convention does not remove the error.

The consistent balance is `80 + 2*(10−A) + 10*A = 30*A`, giving **A=100/22=4.545…**. More generally, if D is the potential floor and W the wet subset, use `U + sum_D(q*A) = sum_W((E−P+q)*A)` when q is the pre-inundation land runoff and there is no seepage, or solve the equivalent full wet/dry budget directly. The lake boundary and routing must then be mutually consistent.

**Minimum remedy:** add this synthetic counterexample and heterogeneous P/E/q cases to a small independent terminal-lake regression; solve the wet-area budget, route to the resulting water body, and check lake-by-lake closure. Recompute affected lake masks and their L6 feedback. Do not infer a world-wide percentage error from this example.

### TH-03 — Acyclic routing is demonstrated; the reported water closure is not an independent check

**P1; new validation weakness; high confidence.** Driver v16 lines 683–694 define `lost = tot_in − out_sea − out_term` and label that residual “reservoir evaporation.” The report emits those four values at lines 859–861. Their sum closes by construction, so agreement does not independently validate the already-computed `res_loss_ph`, deficits, lake storage change, aquifer exchange or terminal wet-area balance. This is distinct from the genuine acyclic/unreached checks.

**Minimum remedy:** independently sum actual soil AET, open-water evaporation, explicit source terms, terminal loss, aquifer export and storage changes; compare those to input precipitation and routed discharge by basin, by lake, per phase and per year. Preserve both residuals and tolerances as gates. Author-sustained sources must appear in the equation, not just as annotations. The annual water-balance report also has `land.closure_max_mm=9.20790785` for p2c; this is small in global context but is not exactly zero, and the current driver only prints it. Locate the affected cells and report relative and absolute tolerances before declaring complete periodic closure.

### TH-04 — Ten great-lake deficits remain, and the report overstates year-round outlets

**P1; known physical conflict, newly quantified from every candidate report.** The ten flagged candidate lakes total **2,845.631 km³ per 620-Earth-day Cëaroi year**. The source is each `RF/l8_routing_20260924_v16_p2d_<slug>/<slug>_l8_report.json`, fields `ruled_lakes[].FLAG/deficit_km3/outflow_m3s`.

| Sheet and lake | Deficit, km³/Cëaroi year |
|---|---:|
| Alturasia 1 | 140.869 |
| Alturasia 5 | 0.854 |
| Arisca/Ulthwain 1 | 6.806 |
| Arisca/Ulthwain 2 | 34.828 |
| Arisca/Ulthwain 3 | 45.371 |
| Arisca/Ulthwain 4 | 185.033 |
| Karas Guran 1 | 1,755.738 |
| Karas Guran 3 | 252.527 |
| Karas Guran 5 | 3.016 |
| Lishan/Palantine 4 | 420.589 |

ET lake 2 has a further **0.425 km³/Cëaroi year**, excluded above because R75-3 explicitly authorizes a spring/aquifer source. The driver uses that exception only for a report label/flag (`AUTHOR_SUSTAINED` at line 194 and lines 791–804); the source is not numerically inserted into the flow arrays. `cearoi_route_v3.py:270–274` marks a ruled lake as spilling even with negative net balance but sets its flow to zero. Hence derivation 44 and the complete record's statement that **every** great-lake outlet flows year-round is false as written: LP4, for example, explicitly has `outflow_m3s=0`.

**Minimum remedy:** retain the authored freshwater lakes; diagnose each deficit by catchment area, native rainfall, evaporation, missing orographic forcing and intended groundwater/author source. Do not add rain globally merely to fix one lake. Distinguish topologically allowed spill from actual continuous discharge. Make the ET exception an explicit source term with a defined flow/seasonality, or label it an unimplemented requirement.

### TH-05 — Three lake-storage solutions are rescaled before periodicity is reached

**P1; known debt with verified magnitude and an export gap.** `RF/l8_routing_20260924_v16_p2d_lp/lp_l8_report.json:lake_storage` reports **3 unconverged lakes after 400 years**, with maximum pre-rescale relative closure residual **0.06583472**, or 6.58%. `S/cearoi_route_v3.py:443–446` normalizes each outflow hydrograph to the required annual total whether or not it converged. This gives annual conservation by adjustment, not a demonstrated periodic storage solution. Per-lake diagnostic rows exist transiently as `sdiag` but are reduced to summary maxima/medians in driver lines 667–674 and are not saved in the NPZ at lines 844–850. Neither a per-phase lake elevation nor a reusable storage history is exported.

**Minimum remedy:** solve the one-dimensional periodic initial condition (bracket/root solve or suitably verified fixed point), require both state and budget convergence, and persist stable lake ID, datum, area/storage/outlet curves, per-phase level/storage/discharge and residual. A failed convergence flag must travel with every dependent dataset. Candidate annual river means may remain useful, but these three seasonal hydrographs should stay provisional. USACE's reservoir framework requires linked storage/elevation/discharge relationships, supporting a simple level-pool approach when those relationships are specified. [USACE reservoir storage methods](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/reservoir-modeling/available-reservoir-routing-and-storage-methods)

### TH-06 — Lake outlets and storage geometry are universal empirical proxies

**P2; declared approximation requiring validation.** Route v3 lines 374–395 use constant area, `Q=1.7*w*h^1.5`, and `w=5*sqrt(Qmean)` for all spilling lakes. There is no native stage–area curve or authored outlet cross-section in that operator. Its stylized Ladoga check reports ±29.5% seasonal half-range at the adopted width coefficient 5, versus the code's stated observed ±15–20%; coefficient 2.5 gives ±19.2%. Matching peak month is not validation of amplitude, nor does one synthetic lake determine every world's outlet. The dimensional weir coefficient also bundles gravity and geometry; its portability from Earth should be stated and tested (for geometrically similar critical flow, the gravity component scales with sqrt(g)).

**Minimum remedy:** specify channel/outlet classes and plausible uncertainty ranges, preserve the physical outlet and lake-bed semantics, and validate several lake-area/throughflow regimes. Do not silently substitute coefficient 2.5 everywhere. USACE notes weir coefficients vary with head and crest geometry; 1.7 is plausible for some Earth geometries, not a universal natural-outlet constant. [USACE high-flow computations](https://www.hec.usace.army.mil/confluence/rasdocs/ras1dtechref/6.5/modeling-bridges/hydraulic-computations-through-the-bridge/high-flow-computations)

### TH-07 — Seasonal accumulation does not supply travel times, flood levels or navigability

**P2; known missing process and data.** Route v3 lines 478–482 transfer all phase volume to the next receiver in the same phase; only lake nodes delay water. The complete record/derivation 44 correctly identify extreme unbuffered seasonal flow (ET example 621–184,654 m³/s). Phase means at **38.75 Earth days** cannot determine event peaks, flood return periods, daily channel depth/velocity, crossing safety or navigability. No channel cross-sections, roughness, reach storage, channel travel time or floodplain inundation output is written by driver v16.

**Minimum remedy:** retain seasonal flows as seasonal means. Derive a reach graph with geodesic length, slope, cross-section/roughness classes and justified travel-time/storage parameters; add a conservative reach router where needed. Event hazards require a finer-time forcing/generator, not just more substeps applied to unchanged 38.75-day means. The necessary timestep must be considered against reach travel time. [USACE Muskingum model](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/channel-flow/muskingum-model)

### TH-08 — Soil, groundwater and cryosphere support are too uniform for the desired local layers

**P2; known declared simplifications, missing downstream state.** Hydro v2 lines 29–34 and 56–62 fix soil capacity at 150 mm, quickflow fraction at 0.5, groundwater release at 60 Earth days, degree-day melt at 3 mm/°C/day, glacier SWE cap at 3,000 mm and glacier release at one Cëaroi year. Rain/snow uses phase-mean temperature; sublimation is zero; snow-covered ground has no AET (lines 174–205). From year 3, some accumulating snow cells are filled to the cap as a steady-state initialization (211–212). This is a useful runoff bucket, not mapped geology/soil/aquifer/ice dynamics.

There is no laterally connected water table, permeability/transmissivity, spring network or aquifer recharge/storage/discharge field. Riftland aquifers are authored routing sinks with export totals, not underground hydraulics. The saved climate NPZ has runoff/AET/PET/SWE and glacier release, but not the soil water W, groundwater G, glacier storage GL, freeze/thaw state or their seasonal changes (`c1_l8_water_balance_v2.py:216–224`). Native output reduces SWE to an annual peak and likewise lacks these states.

**Minimum remedy:** first export the already-computed storage states and separate quick/base/glacier flow. Then introduce soil/substrate/vegetation classes with bounded storage/infiltration/recession parameters; add snow sublimation and phase-mean uncertainty, and glacier/permafrost diagnostics appropriate to the final use. Groundwater gaining/losing reaches depend on water-table relationships, rather than a universal fixed recession alone. [USGS groundwater–river exchange](https://www.usgs.gov/special-topics/water-science-school/science/rivers-contain-groundwater) Snow sublimation is an observed water-budget term, so omission can matter especially in dry windy mountains. [USGS snowpack hydrodynamics](https://www.usgs.gov/mission-areas/water-resources/science/colorado-river-basin-focus-area-study-snowpack-hydrodynamics)

### TH-09 — Native routing resolution exceeds native climate information

**P2; declared approximation and delivery risk.** Driver v16 lines 543–606 rerun the hydro kernel for climate-cell/elevation-band combinations, then bilinearly blend four corners. Temperature is adjusted by **6.5 K/km** in 50 m bands; precipitation receives no native-scale correction. The driver declaration expressly says L6 orography is already at 100 km. This produces native-grid runoff values, but it does not recover unresolved windward/leeward rainfall, valley inversions, slope/aspect radiation, local shelter or rain/snow extremes. The 656×1312 full-sphere climate spacing is roughly **50 km north–south/equatorial east–west** on the current sphere; operator/source smoothing may be coarser. The native pixels span roughly 0.26–2.40 km by axis across sheets.

**Minimum remedy:** attach both output spacing and effective forcing scale. Add a conservative orographic/topographic downscaler with catchment precipitation totals preserved, and uncertainty or alternative realizations. Reconcile the 6.5 environmental downscaling lapse with the planetary-reference prose claiming 7.9: those can represent different quantities, so this is an interface/definition question, not evidence that all temperatures should automatically be changed.

### TH-10 — Routing distances and the 100 km² floor use a mid-sheet approximation

**P2; new verified approximation; effect not yet measured.** Driver line 271 gets one `mean_step_km()` for an entire continent. Route v3 lines 165–166 and 200–201 construct all eight neighbor distances from these constants, treating diagonals as `hypot(dy,dx)`. Driver line 428 retains depressions using `pixel_count*dy*dx >=100`. In contrast `cearoi_native_geom_v1.py:125–150` explicitly offers latitude-dependent rotated-Jacobian step lengths and true area; `mean_step_km` is defined at mid-sheet latitude. On rotated geographic grids, the metric also has an off-diagonal term, so equal diagonal lengths are not generally exact. True cell areas are correctly used later for volumes, which does not repair the earlier direction/significance decisions.

**Minimum remedy:** derive true neighbor edge lengths (or the full local metric tensor), true area-weighted basin thresholds, and geodesic reach lengths. Test a rotated sheet and polar fixture, then quantify how many receivers/basin decisions materially change. Until that measurement, describe this as a known numerical approximation rather than asserting it explains any particular lake deficit.

### TH-11 — Current world/island products do not share the current native/candidate state

**P1 for a single coherent release; P2 for small-island detail; known partial debt.** `cearoi_sheet_geom_v2.py` points LP to approved v16, while `c1_world_stitch_v1.py:67` still reads LP v15. The S11 handoff openly marks the 481×1024 stitch stale. `c1_l8_world_islands_v1.py:27–28` additionally pins that stitch and **pass-1** `l8_water_balance_20260923_v2_a2`; its existing `islands.json.inputs` confirms these. Only **six world-only connected island components** are in this product, not the full authored island gazetteer. Titha is 237 ~64 km cells, about 978,703 km² in this representation, with annual totals/main-mouth flow only. It has no regional native drainage network or 16-phase island hydrograph output. Other islands embedded in continental sheets are not absent merely because they are not in this six-component file.

**Minimum remedy:** refresh geometry/stitch and coast/water IDs under the accepted state, route world-only islands from the same freeze, preserve gazetteer-to-component IDs and distinguish small-feature contracts from raster occupancy. Build Titha's already-authored regional tier; do not invent new geography. Export coverage/effective resolution per island.

### TH-12 — Bed, sediment, substrate and coastal-process products remain incomplete

**P2; known unbuilt production scope.** S11 handoff lines 126 onward states land lake beds and channel carve are absent. The proposed cosmetic carve is a separate visual terrain class; it cannot silently become the bed used for flow depth, storage, flood risk or surface-route length. The same handoff defers marine stages C–G. `c1_bathymetry_stageb_v7.py:611–613` expressly excludes the connected ridge/transform system and crust-age-derived abyssal depth; `c1_bathymetry_gates_v4.py:169–176` records sediment unmodelled, stage D unrun. Synthetic marine proofs and the existing erosion operator demonstrate tools, not a complete current-world geological layer.

**Minimum remedy:** map a coherent substrate/geological-history class field, connected marine structural framework, and river sediment source/transport/deposition links before claiming detailed deltas, estuaries, alluvial fans, floodplains, turbidity, aquatic substrates or marine nutrient inputs. Add channel and lake hypsometry as physical data if the requested use needs them; otherwise mark render-only geometry clearly. Keep the authored single hotspot and exceptional Riftlands rather than replacing them with generic blog defaults.

### TH-13 — Validation is presently too aggregate to justify “the kernel is right”

**P1 for confidence claims; P2 for the benchmark work.** The current p2c water-balance report gives model runoff ratio **0.504427**, ET ratio **0.495572**, Fu fit **2.35**. Its Earth anchor is **0.246 runoff**, **0.754 ET**, Fu **2.84**, generated from eight approximate northern zonal climate rows, five rainfall multipliers and imposed seasonality (`c1_l8_water_balance_v2.py:47–54,68–110`). The S10 complete record nevertheless says the kernel is “right for Cëaroi” because pass-1 happened to match Earth's global partition. That inference is unsupported: agreement of one global ratio can arise from compensating climate and hydrology errors, and Cëaroi need not match Earth's fraction in the first place.

The Earth run changes orbit/year/S0 but does not parameterize every planetary kernel constant; it retains `G_REL=1.198`, although this particular anchor uses zero elevation so that gravity-dependent pressure exponent has no effect there. This is an interface weakness, not an explanation of the measured 0.246.

**Minimum remedy:** use independent Earth forcing/catchments spanning humid, arid, snow, glacier and large-lake regimes; compare annual totals, seasonal timing, low flow, SWE/ET and physical budgets. Show parameter/structural sensitivity rather than tune Cëaroi to one Earth target. Hydrological regionalization literature explicitly warns about nonunique parameter solutions and evaluates transfer with more than one aggregate condition. [Bárdossy 2007](https://hess.copernicus.org/articles/11/703/2007/hess-11-703-2007.html)

### TH-14 — Stable basin/lake/reach identities and full seasonal state are missing from the handoff product

**P2; product/interface gap.** Driver v16 saves receiver pixel indices, `reservoir` labels, destination kind, Strahler/river class and river phase flow (lines 844–850), but not a stable geographic reach/basin/lake graph and per-lake state table. `dest` is computed but only destination kind is saved. Per-sheet integer reservoir labels are generation-local; changes in detail/depression grouping can renumber them. Its report also incorrectly says `router="cearoi_route_v1"` at line 855 while the actual import is route v3. This is lower risk than the physical gaps but can mislead downstream extraction.

**Minimum remedy:** emit stable feature IDs connected to the authored gazetteer, topology/geometry, catchment polygons, phase/state variables, field-level units/calendar/datum and source/effective resolution. An ID and lineage crosswalk should survive changes of raster resolution. Keep the existing NPZs, but add a validated query/export interface; no storage-format migration is needed to repair the science.

## Local reference comparison

The requested `reference/external/` notes supply useful coverage prompts, not numeric validation datasets. Artifexian's notes ask for explicit named rivers, permanent/intermittent systems and geological layers. Madeline James's physical sections ask for headwater/transport/depositional zones, closed drainage, wetlands, substrate and mineral histories; those categories reveal real product gaps here. But suggested Earth percentages, river spacing in degree boxes, plate/hotspot counts and blanket “one outlet” rules should not override Cëaroi's approved input maps or exceptional features. `references/worldbuildingpasta-reference.md:267–340` similarly emphasizes floodplains, fans, glacial landforms and sediment transport; these need linked physical data rather than cosmetic labels.

The current method already exceeds those craft guides in deterministic terrain/routing, phase water balances, provenance and legal lake-port handling. Its chief remaining issue is not lack of a plausible pipeline: it is incomplete closure/coupling, hidden empirical assumptions, missing state fields and the gap between native/display resolution and actual environmental information. The old `reference/external/MANIFEST_v12_data.md` documents retired outputs, not evidence that their layers exist on the current map. `guidelines/L8_hydrology.md` still calls the method pysheds/Fu and says the v3 rerun is pending, while `guidelines/L2_tectonics.md` still claims three hotspots; those are stale guides, not current authority.

## Suggested order and author decisions

1. Preserve current R71/pass-2 outputs; settle the release state under ADQ-53. Repair the pressure/interface discrepancy, terminal-lake equation and independent budget gates before extending inference from the current hydrology.
2. Diagnose the ten lake deficits locally, represent ET lake 2's authorized source numerically, complete the coupled L4–L8 water loop, and solve lake periodicity without unexplained annual rescaling.
3. Refresh shared geometry/world-only island forcing, emit stable geographic IDs and full seasonal states, then produce conservative climate downscaling and reach/soil/substrate detail for chosen priorities.
4. Treat physical lake/channel geometry, wetland/sediment/coastal products and weather-driven event routing as additional layer work. The cosmetic carve can proceed separately under its own decision and provenance, without being called physical precision.

Questions worth batching with the root audit: Should ordinary groundwater only redistribute an already-closed planetary water budget, with explicit exceptions only where authored? Which named river/lake regions require navigation/flood/local-water answers first? Should river and lake beds become physical geometry or remain illustrative in the first high-detail map release? These decisions materially change the data contract and validation burden.

## Review limits

No full production rerun, numerical sensitivity sweep, native raster scan or mass-balance reconstruction was performed. The all-sheet deficit sum and status checks used existing report values. The terminal-lake counterexample is an exact algebraic analysis of the inspected code path; the magnitude on Cëaroi remains to be measured. Approximation findings identify requirements for the stated high-detail goal, not demands to replace the project with a comprehensive Earth-system model. Existing authored exceptions, rejected tuning branches and resolved prior errors have not been reopened as new defects.
