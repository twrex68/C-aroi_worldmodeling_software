# Cëaroi: proposal for completing L3–L9 from the drawn maps

**Date:** 2026-09-19. **Status:** proposal for review, not a production rebuild or a new author ruling.

## Recommendation

Keep the approved extraction, registrations, drawings and explicit author decisions. Rebuild the contracts between them and the terrain, water, climate and rendering scripts. Prove the repaired method on Lishan–Palantine and a few complementary test areas, then complete the world in reviewable stages.

The intended result is a coherent, richly detailed physical atlas that can answer a writer's regional questions. It should explain why a place is wet, cold, navigable or isolated; preserve geography the author deliberately supplied; and distinguish established features from plausible elaboration. It does not need to simulate every atmospheric eddy or reconstruct billions of years of geology.

The important change is to make author intent a persistent input to every layer. A range membership, freshwater boundary, pass, waterfall or open strait must not exist only in a caption, a filename or the memory of one script.

## 1. Basis, scope and authority

This proposal builds on [the S5 audit](CEAROI_S5_AUDIT_2026-09-19.md), its saved measurements and source snapshot, the S5 session record/state, the physical master, current v3 constants, map/build instructions, high-detail build plan, rulings through R13, L3–L9 guidelines, the existing climate scripts and reports, the scope/stopping document, and the Carrand hydrology and material-property references. The v11 overview was also inspected. Historical climate documentation was reviewed for reusable methods and known failures; this is **not** a new numerical validation of every historical climate output.

Two audit clarifications are settled:

- R12's author wording governs: interior freshwater, levels slightly below surrounding land, and channels descending toward the falls.
- The two-versus-six-stamp example expresses relative range size; it is not a numerical height calibration.

The newer standalone R12 and R13 documents are now present. R13 opens **only the two identified LP fjords**. It does not reopen the classification of the remaining freshwater or authorize a general coastline reinterpretation.

Existing decisions retained in this proposal include:

- R3/R4 hill-art authority and R5 extraction approval; whole mountain stamps and authored range circles under R7; the R10 ambiguous-component treatment.
- The 8,424 m pre-erosion relief ceiling, R8 northern reduction, Polnaria's separate uniform 20% reduction, and Sil craters after erosion.
- Eleven native detail sheets, preservation of world-only islands, and Polnaria's complete native polar coverage.
- The 1024 × 481 main climate grid, native-detail terrain/hydrology, 16 seasonal phases, annual/four-season map sets, and the four globe overlay families in the high-detail plan.
- The SciPy erosion port, with no return to OpenCV.
- L9 means storms and physical weather hazards. Biomes, crops/species, mineral distribution, cultures and game mechanics belong to L10+ or sibling tracks.

The current v3 constants supersede the older planetary block: use the current 620-Earth-day year and current stellar/atmospheric inputs, not the older 616.5-day/F3V combination. The older reference's eccentricity and perihelion orientation need explicit reconciliation into the seasonal input manifest because the newer constants document does not restate them. This is a narrow missing-input check, not a reason to reopen settled radius, gravity or day length.

### Author clarifications received during this proposal

**13.9°C and 0.5–3% BW are design goals:** test the physics, then propose adjustments for the author's approval. They are not numbers to force into the output by unexplained tuning. This latest statement governs conflicting older descriptions of hard targets.

The author identifies the following regional requirements and wants geography/physics to refine the precise placement and interaction of existing cultural ideas:

| Region | Required character | Physical acceptance questions |
|---|---|---|
| Libera Sea | Warm, relatively shallow, rich in life; nursery for many marine giants | Are shelves, seasonal warmth, water exchange, nutrient-supply potential and nursery/migration corridors compatible? |
| Kunis Sea, east of Libera | Deeper, still rich in life; connected through the LP–UA channel | Is the depth contrast preserved? Can exchange and movement occur through the connecting channel? |
| Jenti Ocean | Open-ocean connection west of Libera, between LP/UA and Ela Tarëm/Sironia | Is that basin relationship correct in the accepted geographic frame, with suitable open routes? |
| Northern fjordlands | Cold, habitable and productive | Do seasonal ice, exposure, runoff and thermal conditions support productive coastal/valley environments without turning the region uniformly mild? |
| Connecting LP–UA peninsula | Rich jungle lands and plains | Does the seasonal water/temperature/terrain pattern provide both wet tropical habitat potential and substantial plains? |
| Riftlands | Sunken, mountain-ringed basin, altered by the Remnants over roughly the last millennium | Is ordinary basin geometry retained, with explicit regional anomaly effects rather than accidental global tuning? |

These are explicit project requirements, but not a claim that the present model already demonstrates them. If a requirement conflicts with a defensible calculation, diagnose the mechanism and propose a bounded adjustment. Exact cultural locations remain open to the world's results. An older warm-port example must not silently become a requirement to make all northern fjordlands warm.

Two follow-up clarifications were sent: the extent of the jungle/plains requirement across the old Iruth/Santhoman–Angthran terminology, and which Riftlands physical anomalies remain current. Their precise boundaries/effects can remain flagged in this proposal without inventing answers.

### World Anvil is source context with an explicit update path

The author supplied [the Cëaroi World Anvil](https://www.worldanvil.com/w/cearoi-gengreen) and warned that much prose predates the present rebuild. Preserve its names, setting intent and useful relationships, while reconciling numerical geography, calendars and climate descriptions against newer rulings and accepted outputs. Do not assume every old sentence is either binding or discarded.

Relevant pages already identify the Minith Strait connection in [Roymer](https://www.worldanvil.com/w/cearoi-gengreen/a/roymer-organization), the jungle/plains setting in [Santhoman](https://www.worldanvil.com/w/cearoi-gengreen/a/santhoman-states-organization), and the northern Libera coast in [Caladran](https://www.worldanvil.com/w/cearoi-gengreen/a/caladran-freeholds-organization). These provide a useful location/intent crosswalk, not fixed modern coordinates or automatic approval of their old areas and climate figures.

Keep a prose reconciliation table: source URL, claim, current feature ID, status (retain/recompute/clarify/setting-only), accepted replacement evidence and proposed wording. The companion [source reconciliation note](CEAROI_WORLDANVIL_SOURCE_RECONCILIATION_2026-09-19.md) starts that work. Updating World Anvil itself is a later, reviewable publication task; this proposal makes no remote edits.

## 2. What “full detail” should mean

Keep three distinct levels of evidence, even when they share one attractive map:

| Product | What it contains | What its detail means |
|---|---|---|
| Authored geography | Coasts, islands, ranges, rough-country extent, named water, passes, drainage instructions, special features | Location/existence/relationships come from the author and identified drawings |
| Constructed terrain | Connected ridges, slopes, valley floors, unmarked tributaries, permitted coast elaboration, bed profiles | Plausible geography between constraints; procedural detail has a recorded method and seed |
| Derived environment | Seasonal climate, runoff, ice, currents, hazard likelihood | Predictions of the stated model, with sensitivity and effective resolution |

Native pixels are not surveyed elevations, and a finely colored climate texture is not a climate simulation at that pixel scale. Native terrain should support useful valleys, passes and drainage. Climate downscaling should add defensible local contrasts while retaining the uncertainty of its regional forcing.

The main-grid spacing is about **64.5 km east–west at the equator**, derived from 66,030 km circumference / 1024. That is suitable for regional circulation, not individual storm cells or harbor entrances. Detailed coastlines, narrow outlets and terrain barriers must remain available below that spacing without pretending that the circulation solver resolves them directly.

## 3. Repair the foundation once

### 3.1 A current specification and a release manifest

Create one compact effective specification that cites the author ruling for each interpretation. Keep original documents unchanged as history; mark conflicting old instructions as superseded in the new index. Generate short status summaries from the accepted release rather than copying numbers between prose files.

A complete release should identify:

- Source images and annotations, their hashes, dimensions and source frames.
- Accepted transforms and coordinate conventions, including the planetary radius and polar mapping.
- Each explicit override, its affected feature IDs, reason and ruling.
- Code/configuration/runtime versions and hashes, random seeds and dependency releases.
- All output arrays, units, shapes, validity masks and derived diagnostics.
- Which artifacts were rendered, which were approved, and the scope of each approval.

Use stable feature IDs such as `LP-CARRAND`, `LP-FALLS-01` and `LP-FJORD-A`. Integer connected-component labels are implementation details and may change when a mask changes. Approval of “lake 3” must never accidentally transfer to a different lake after relabeling.

Separate candidate, validated and author-accepted states. Missing approval evidence means “approval not established,” not “rejected.” Existing extraction approval remains valid; repair affected interpretations and downstream uses without making the author approve every unchanged pixel again.

### 3.2 Store geography separately from elevation

The common terrain package should carry at least:

| Field/group | Purpose |
|---|---|
| Bedrock/terrain elevation; ice thickness/surface when available | Distinguishes rock geometry from the atmosphere-facing surface |
| Marine mask, terrestrial fraction, freshwater fraction and stable water-body IDs | Prevents negative Riftlands from becoming ocean and freshwater from entering L4 |
| Lake reference surface levels | Exactly one level per standing body under R11; not lake bathymetry |
| Range ownership, mountain/hill masks, ridge/pass/valley geometry | Keeps R7 meaning through all terrain operations |
| Drainage and marine-connection graphs | Keeps authored channels, falls, open straits and barriers through resampling |
| Authored-island inventory and subgrid attributes | Preserves existence when a small island is smaller than a climate cell |
| Provenance and confidence/status layers | Distinguishes authored constraints, inferred forms and unresolved interpretation |

Use separate channel nodes and lake nodes. Several lakes connected by flowing channels are one drainage system without necessarily being a single level surface. Conversely, raster segmentation alone cannot establish distinct physical lakes. Review the semantic water-body map before assigning levels.

### 3.3 One geometry implementation

Build and reuse one tested coordinate/metric library for forward/inverse transforms, cell areas, physical distances, neighbor lengths, gradients and longitude wrapping. Operate in meters/kilometers when the process is physical; keep artistic stamp measurements explicitly in art space until their interpretation is established.

For rotated detail sheets, use the geographic transform with a local metric or suitable projected work areas. A scalar kilometers-per-pixel or a geometric-mean pixel length is insufficient. Great-circle nearest-coast distance and an actual water/land-constrained path distance are different quantities and need different functions.

Preserve the approved main-grid product, but add an explicit polar-domain adapter carrying the complete southern continent and the northern ocean beyond the map edge. Couple polar and main-domain area/flux accounting without gaps or double counting. Rendering blank caps or stretching the last row cannot satisfy the physical budget. The exact adapter should be proved on a small polar case before global climate work.

### 3.4 The audit findings become release gates

| Audit findings | Repair | Gate before dependent work |
|---|---|---|
| F01–F03, F13 | Whole-member ownership; persistent gap geometry; calibrated heights | All authored mountain membership preserved; only real passes/valleys treated as such; interpretable height distributions |
| F04–F07 | Real surrounding-terrain levels; drainage graph; topology-preserving handoff; saved final masks | Level bodies, valid connections, R13 fjords open, all other protected freshwater isolated from marine flow |
| F08–F09 | Shared geographic metrics; current Polnaria handoff and polar accounting | Distances/areas/gradients verified at latitude and wrap; full polar data included |
| F10 | SciPy port plus erosion algorithm repair | Flat routing, protection, speed sign, sediment accounting and restart behavior pass focused fixtures |
| F11–F12 | Manifest-only downstream inputs; complete retained-island inventory | No elevation-sign ocean inference; no stale masks; every retained island accounted for |
| F14–F15 | Effective specification, explicit inventory, immutable output directories, full failures | Reproducible complete release; no silent partial batches or implicit override discovery |

These gates address measured failure modes, not a general demand to rewrite all existing code.

## 4. L3: translate the drawings into continuous terrain

### 4.1 Start with a representative pilot

Use **LP as the main pilot**: ranges, isolated mountains, hills, passes, Carrand and its channels/falls, R13 fjords, Riftlands, coastline contacts and the later Sil treatment all meet there.

Add three bounded companion cases:

- **Polnaria:** native polar transform, complete cap, metric correctness and the once-only 20% reduction.
- **A northern range crop:** latitude taper plus uncertain/merged stamp measurements, preferably from Kal Torith or Maris.
- **A world-only island/strait crop:** preservation, subgrid representation and bathymetry connectivity.

At the global L3/L4 stage, promote **Libera–the connecting channel–Kunis and the western Jenti entrance** to a required regional ocean test. That test crosses LP and UA and cannot be certified from LP terrain alone.

Show each as source/interpretation/elevation/profile/difference panels. A visually attractive overview is useful but cannot expose an incorrectly connected lake or saddle by itself.

### 4.2 A defensible mountain calibration

Use the existing approved relief bands as **physical anchors** and the drawing as the ordering evidence. The initial anchor ladder is approximately 1,680 m rough-country scale, 4,640 m secondary ranges, 6,740 m typical major collision ranges, and an upper envelope of 8,424 m for the largest approved crests. The historical 2,950 m northern hard cap remains retired; it must not return under a new label.

The calibration procedure would be:

1. Select a small visual anchor set: a largest intended range, ordinary substantial range, smaller range, large lone mountain, modest lone mountain, and rough-country example. Add a pass profile. I prepare the examples from the existing art; the author confirms relative magnitude and any intended physical analogues.
2. Measure stamp size and local belt width separately. Avoid treating a merged ink component as one stamp or its maximum inscribed radius as a count of mountains across a range. Where segmentation cannot support a measurement, retain uncertainty and use the approved ordering rather than a fabricated exact count.
3. Fit a simple **monotone, piecewise calibration** from those measurements to approved crest/relief anchors. Larger intended stamps cannot receive a smaller local maximum solely because the fit changes; wider comparable ranges should receive the intended greater magnitude. Do not introduce an unexplained power law or six-stamp threshold.
4. Use density chiefly for ridge spacing and valley frequency, as R7 states. Use L2 as a plausibility check and explanation of landform character, not an excuse to reverse an author's explicit height ordering.
5. Distinguish **absolute elevation** from **local prominence**. R7's isolated mountains should rise more dramatically from their surroundings; distance from a range should not automatically award an 8,424 m summit. The mountain's approved size still controls its height envelope.
6. Generate connected ridges and valleys inside the approved mountain/range geometry, leaving actual hill masks as hills. Whole-stamp membership must survive beyond the hand-drawn circle; circle margins must not become false passes.
7. Apply the R8 northern reduction or Polnaria's R6 reduction once, with separate pre-/post-reduction and pre-/post-erosion reports.

The author reviews concrete cross-sections and height legends, not coefficients. Report crest percentiles, summit elevations, prominence, saddle elevations, width and class areas separately. A clipped overall maximum is not evidence that range calibration worked. The sustainable ceiling need not be attained on every sheet.

### 4.3 Passes, valleys and rough country

Persist actual gap masks plus a graph of adjoining mountain segments. Complete separations become reviewed pass corridors; enclosed gaps become valleys; generous empty circle margins do neither. A pass elevation is constrained relative to its approaches and adjoining crests, rather than imposed by lowering every non-mountain pixel in a circle.

Maintain the R3/R4 hill footprint and continuous roughness. Procedural dissection can make that country convincing without inventing a new climatic class or adding a broad unapproved foothill zone. Respect already approved apron/corridor exceptions explicitly.

Broad plains should acquire coherent small drainage relief where permitted, not uniform random texture. Fine elaboration must not create new strategic passes, disconnect a range, introduce a major unmarked lake, or relocate a coastline feature without review.

### 4.4 Surface water: solve the geometry jointly

First map bodies, channel directions, junctions, falls, freshwater/brackish transition and marine outlets. Use R13's two fjord overrides explicitly. Preserve the author's below-map-scale connections, including the western-lake connection to Carrand.

Estimate surrounding level from **saved actual terrain before lake insertion**, with the neighborhood and statistic reported. Then solve lake levels, shoreline support and channel endpoints together. The current 35 m offset and three-pixel sealing width are implementation choices recorded in R12; the author's confirmed qualitative instruction does not by itself establish them as universal physical constants.

Retain one level per standing body and grade channels by **distance along the channel**, not radial distance to the falls. A valid route needs connected endpoints and an outlet path, not merely a list of locally descending fragments. The lake surfaces must not be forced into an arbitrary staircase: R12 puts the progressive descent in the connecting channels.

Present longitudinal profiles with surrounding terrain, lake surfaces, channel floors and incision depths. If the existing local level constraints cannot support an authored direction, show the precise conflict and options: adjust a local sill/route, modestly revise a proposed level, or identify a missing annotation. Do not silently cut a several-hundred-meter canyon to satisfy an ordering artifact.

Preserve the nearest-coast instruction where drainage is unspecified, while finding a terrain-consistent route. It is not permission to tunnel straight through any intervening range. Flag cases where the specified default conflicts materially with the terrain or a known endorheic feature.

L3 establishes surfaces and outlet constraints. L8 supplies beds and water-budget-dependent discharge. Lake beds below sea level remain freshwater if their hydraulic connections keep them so.

### 4.5 Erosion and special features

Repair the erosion mathematics while porting its utilities to SciPy. Verify flat routing after depression handling; protect every deposition neighbor; correct downhill acceleration; avoid row-order artifacts; account for erosion, deposition and sediment leaving the domain; and make random streams reproducible across restarts/chunks.

Treat initial erosion as **bounded, process-informed terrain development**, not a validated geological age simulation. The current materials establish stronger, sharper, more weathering-resistant terrain; the 1.10× height allowance is not automatically an erosion-rate or ice-viscosity multiplier. Obtain a targeted material ruling before a model needs those unprovided quantities.

Use the least expensive tested process that creates the required valley and slope structure. Full droplet texture is a detail stage: benchmark it after correcting the kernel, preserve intermediate results, and do not silently thin it or claim that vectorization alone resolves its cost.

Protect approved coasts, water connections, pass relationships and special geometry during each process. Add Sil craters **after** general erosion. Recheck drainage and classification after their insertion. Keep bedrock, ice and water surfaces distinguishable; subsequent climate-driven ice is not another blanket erosion reduction.

### 4.6 Stitch, bathymetry and the coarse handoff

Stitch current native fields using the accepted transforms and an explicit sheet/island inventory. Any blending must preserve owned features and avoid false ridges, pits or shifted shores. Recompute the current Polnaria handoff, including its off-grid area, rather than consuming the older native elevation filename.

Build bathymetry from the reconciled L2 constraints: margin-dependent shelves, coherent ridge/trench geometry, Libera and other intended shallow seas, the northern sea walls/sills, and preserved deep separations. Maintain the approved mean/deepest-depth targets, but show whether a fit changes a strategically important strait or shelf. Reconcile old feature coordinates with the accepted v3 geography before using them.

Downsample continuous quantities conservatively where appropriate, but carry categorical ownership and connectivity separately. Keep cell-mean elevation, elevation distribution/relief and barrier orientation available to the climate model; averaging away a narrow range should not erase its rain-shadow role. Never replace cell means with native maxima just to retain a headline peak.

Subgrid freshwater sills and marine straits need explicit connectivity/conductance information or reviewed solver-grid treatment. Artificially widening every sill into a large land dam would alter geography. Test lake isolation, marine throughflow and island preservation at native, composite, solver and display resolutions.

**L3 acceptance package:** eleven native sheets; islands and complete polar domain; global topo/bathy; feature and water graphs; solver-grid package; source/height/difference/profile reviews; class-specific statistics; signed manifest and no unresolved downstream-critical topology defects.

## 5. L4–L7: one coherent seasonal climate calculation

### 5.1 Time and thermodynamics before climate tuning

Separate simulation timestep, saved phase, seasonal snapshot and classification month. Keep **16 phase outputs**, but integrate/summarize at a finer internal cadence sufficient to resolve the seasonal cycle and the existing **30-Earth-day Köppen convention**. Sixteen samples over 620 days average 38.75 days apart; they cannot simply be renamed thirty-day months.

The current instructions use a **360-Earth-day precipitation-rate basis** for classification, distinct from the actual 620-day accumulation. Store precipitation as a rate plus interval duration; publish both integrated Cëaroi-year amounts and the specified normalized amounts. Retain exact time bounds and duration-weighted annual means. Partial final classification intervals must not be counted as full months. The implementation should document/test the long-year Köppen adaptation rather than quietly feeding 16 or 21 values into a twelve-month Earth classifier.

Resolve the conflicting 4.46 versus 6.5°C/km lapse assumptions before production. Separate a thermodynamic adiabatic rate from an empirical environmental/downscaling lapse, with gravity, pressure, temperature and moisture dependence stated. Temperature fields must identify their reference height. Apply elevation corrections once; L7 must not cool an already terrain-adjusted temperature again.

Likewise distinguish air density, saturation vapor pressure, moisture mixing ratio and column water. A density ratio is not by itself a universal precipitation multiplier. Keep latent/sensible heat and water flux units consistent across the longer day and year.

CF metadata provides useful conventions for coordinate bounds, units, cell methods and explicitly defined calendars. Use those conventions where supported, with explicit model seconds/orbital phase as the robust interchange basis; do not disguise Cëaroi as an ordinary Gregorian year. [CF conventions](https://cfconventions.org/cf-conventions/cf-conventions.html)

### 5.2 Recommended level of physical modeling

Keep the planned intermediate-complexity approach: seasonal energy balance, geographic air-temperature transport, pressure-driven winds, a wind-driven ocean with explicit strait/island treatment, thermocline/overturning parameterizations, and moisture transport. Improve the coupled interfaces and conservation before adding model complexity.

Use a seasonal EBM with heat capacity and evolving ice/albedo, not just a fixed annual profile plus an arbitrary seasonal multiplier. A documented reference implementation such as climlab can inform an independent benchmark; installing it is optional, not a prerequisite to retaining good existing numerical code. Its seasonal EBM explicitly distinguishes heat storage, outgoing radiation, insolation and transport. [climlab EBM documentation](https://climlab.readthedocs.io/en/latest/api/climlab.model.ebm.html)

Re-derive on the accepted geography and current constants. Reuse tested algorithms after review, not old output fields whose inputs differ. For each coupled pass, preserve which current wind/SST/ice state was consumed. Report changes and physical budgets rather than describing a single pass as converged.

### 5.3 Layer-specific work and deliverables

| Layer | Build | Questions it should answer and checks it must pass |
|---|---|---|
| L4 ocean | Seasonal surface currents, transport, upwelling, SST and diagnostic thermocline; explicit northern exchange/overturning | Which coasts receive warm/cold water? Are sea gates open as intended? No freshwater in marine solve; valid island/throughflow treatment; bounded and budgeted heat transport |
| L5 air/ice | Seasonal pressure, near-surface winds, moisture supply, snow/sea-ice and land-ice diagnostics | Prevailing sailing winds, monsoon reversals, winter exposure and ice. Use both radius and rotation; no inherited annual wind repeated as all seasons |
| L4.5 temperature | Surface-reference air T and SST with maritime transport, terrain and seasonal heat storage | Summer/winter range, coastal moderation, highland cold. One lapse treatment; no unexplained coastal heat source or numerical hot spots |
| L6 precipitation | Moisture advection, uplift/lee drying, frontal/convection terms, lake evaporation and moisture recycling | Where water comes from, where it rains and when. Moisture sources/transport/sinks accounted for; no arbitrary inland moisture creation to hit a desert percentage |
| L7 classification | Tested full climate decision tree, aridity and continuous seasonal indicators | Climate class plus frost/warm-season duration, moisture deficit, snow and water availability. Correct time/rate conventions, area weights and threshold ordering |

Lake heat storage should use an explicit provisional effective mixed-layer parameter until L8 beds are available. That does not require carving beds into the L3 surface. Revisit only affected climate dependencies if the L8 lake model materially changes thermal storage.

An atmospheric moisture budget should include storage, evaporation, advective inflow/outflow and precipitation. If a regional moisture enhancement is used, charge it to a physical source or label the closure approximation. Precipitation should not be globally rescaled to a historical mean without explaining whether that number is a current target and where the necessary evaporative energy comes from.

For Köppen, use a published modern decision table as the Earth reference, retain the project's 0°C C/D convention, and document the long-year adaptation separately. The existing simplified script has older boundary and seasonal-count behavior that should not be reused unchanged. Report **area-weighted** fractions, explicitly defining whether the denominator is dry land, ice-covered land or freshwater-inclusive landmass. Report hot and cold BW desert separately as well as combined BW. [Beck et al., Köppen–Geiger classification](https://www.nature.com/articles/sdata2018214)

Do not equate all C+D climates with comfort. Present winter severity/duration, summer heat, water deficit, frost-free opportunity and exposure separately, then apply an author-approved comfort preference if a single ranking is useful. Species, crop success and cultural adaptation remain downstream questions.

### 5.4 Calibration, diagnostics and a stopping rule

Use an Earth/reference configuration to check signs, units, budgets and recognizable behavior before interpreting Cëaroi tuning. It validates the implementation's behavior, not fictional geographic truth.

Present the proposed 22°/24°/26° tilt experiment and any other empirical sweep with its range, purpose, comparison metrics and cost before running it. Preserve all candidates. Compare both global goals and a named regional panel: Libera/Kunis/Jenti, cold but productive northern fjordlands, the jungle/plains peninsula, Carrand's snow/glacier supply, the Riftlands margin, inland rain shadows and Polnaria. Retain separately any specifically approved warm northern coastal exceptions; do not generalize them over the fjordlands.

Adapt the existing scope/stopping rule: stop when planetary and required regional conclusions are stable at the stated reporting precision, conservation is acceptable, and remaining local variability is understood. Global stability must not conceal an unresolved failure at a binding story location. Do not demand an exact fully coupled fixed point if the approximations cannot justify it; do not reuse the old ±1.5°C uncertainty without measuring a new spread.

Set numerical tolerances before the production run, based on benchmark behavior and sensitivity of the intended conclusions. A fixed number of passes or a convenient clamp is not an acceptance criterion.

If the intermediate model cannot give stable, defensible answers to a consequential question, first diagnose the relevant mechanism. A **bounded ExoPlaSim comparison** is an escalation option for circulation/seasonality, not the default replacement for the entire project and not a source of automatically trustworthy local weather. Its published purpose includes non-Earth stellar spectra and surface pressures. [ExoPlaSim model paper](https://arxiv.org/abs/2107.07685)

### 5.5 A physical foundation for the marine nursery requirement

Warmth and shallow water alone do not establish a food-rich sea. Nutrient delivery, light, mixing, exchange and oxygen conditions matter; upwelling can supply nutrients while also cooling surface waters. This is a physical tradeoff to examine, not a reason to reject Libera's intended character. [NOAA: upwelling](https://oceanservice.noaa.gov/facts/upwelling.html)

Add a modest regional assessment using outputs already needed elsewhere: shelf-area/depth distribution, river discharge and sediment delivery, exchange/residence-time estimates, stratification/mixing, seasonal temperature, light availability and oxygen-stress risk. Nutrient inputs and habitat conditions should remain explicit assumptions where chemistry is not yet modeled. Do not convert an arbitrary “fertility multiplier” into an asserted population of monsters. Excess nutrients plus poor flushing can degrade oxygen conditions rather than guarantee abundant life. [NOAA: estuary monitoring](https://oceanservice.noaa.gov/education/tutorial_estuaries/est10_monitor.html)

The candidate physical picture to test is a varied Libera: extensive warm shelves and sheltered nursery areas, with deeper exchange/migration corridors and localized nutrient renewal, connected to a deeper Kunis and the open Jenti. This is a proposal, not a newly imposed map. Report whether the actual drawn bathymetry and seasonal circulation support it before adding features.

In L10+, test food-web productivity and carrying capacity against the intended adult/juvenile sizes, diets, populations and breeding season. Ask for those biological requirements when needed. Here, preserve routes and depth/exposure information so later biology can evaluate them. A channel might transmit water yet be unsuitable for a giant animal; their necessary clearance and salinity tolerance cannot be guessed.

### 5.6 Riftlands: baseline geography plus explicit physical anomalies

Model the ordinary sunken basin, mountain ring, weather, drainage and the post-erosion Sil geometry. Then store author-approved Remnant effects as a separately attributable regional field/process with extent, transition, time behavior and affected quantities. The older [Riftlands article](https://www.worldanvil.com/w/cearoi-gengreen/a/the-riftlands-location) supplies candidates for clarification, including persistent cloud and damped sound; it does not establish current numerical forcing.

If an effect changes cloud/shading, temperature, water routing or a heat/moisture source, propagate its physical consequences through affected downstream layers. Account for explicitly supernatural sources/sinks as authored exceptions, rather than hiding them inside ordinary model conservation error. Show both the natural reference and the present altered region for explanation. Effects such as corrupted ecology or muted sound may belong in later setting layers unless they materially change the modeled physical fields.

Do not require terrestrial geology to explain an intentional exception, and do not use that exception to excuse numerical errors elsewhere. Keep the millennium-scale history as a chronology constraint; it does not authorize inventing an exact erosion history or decay law.

## 6. Downscaling and L8: detailed, connected, seasonal water

### 6.1 Downscale fields before deriving native runoff

Build one shared downscaler consumed by hydrology, maps and queries. It should use native-minus-main-grid elevation, slope/aspect, coastal exposure, lake proximity and unresolved barrier structure to distribute regional climate. Preserve already modeled broad-scale effects; do not apply the same mountain rain shadow twice.

Temperature corrections need a stated reference elevation. Precipitation redistribution should preserve parent-area totals unless a separately budgeted process changes them. Keep a check of native-versus-parent water totals. Continuous climate can be interpolated; lake IDs, classes and connectivity cannot be bilinearly blended.

Report which local contrasts are modeled and which are unsupported, such as a village-scale cold-air pool or a particular afternoon storm. Maintain a consistent regional substrate so later story-area refinement fits the world instead of replacing it.

### 6.2 Native drainage with protected physical basins

Use full native terrain for drainage, organized by connected geographic land/catchments, not assumed to be independent merely because maps are separate files. At tile/sheet boundaries, maintain outlet identities and exchange upstream accumulation; padding alone cannot carry an entire upstream watershed.

Pysheds is a reasonable candidate for D8 routing, conditioning and network extraction, consistent with the prior plan. Its documented operations include pit/depression handling, flat resolution and drainage extraction. Wrap it in project-specific masks, physical metrics and fixtures; the library does not know the author's lakes or required falls. [pysheds documentation/source](https://github.com/pysheds/pysheds)

Keep a separate routing-conditioned surface or flat-resolution ordering. Preserve real lakes, the Riftlands, craters and approved endorheic basins; do not fill every depression in the canonical elevation field. Test artificial flat resolution, coast outlets, seam crossing and the complete Carrand-to-falls route.

### 6.3 Seasonal runoff, lake storage and beds

Add a modest seasonal water-balance model with snow accumulation/melt, soil-water storage, actual evapotranspiration, runoff and a simple delayed/baseflow component. Its parameters are physical approximations requiring sources and sensitivity, especially where soil/vegetation is not yet specified. Use neutral substrate/cover classes and expose sensitivity; do not silently invent L10 biomes to make L8 work.

Use Budyko/Fu as an annual plausibility benchmark, not as the sole predictor of seasonal river flow. Monthly/subannual budgets need storage and inflow information that the basic long-term formulation omits. [Du et al., extended Budyko water balance](https://hess.copernicus.org/articles/20/393/2016/)

Route **water volume per time**, using true contributing area and explicit units. A typical basin balance is:

`change in storage = precipitation + upstream inflow − evapotranspiration − downstream outflow`

Snow, soil, groundwater proxy and lake storage must be accounted for consistently. Lakes also receive direct rain/evaporation and may retain water between seasons; river high flow should not merely mirror the instantaneous rainfall map.

Carve lake beds now, preserving L3 water surfaces as the approved reference state. Reconcile inherited depth numbers with the current bodies before assigning them. Derive storage–area–level relationships and report seasonal deviations. If a prescribed freshwater body cannot sustain its outlet with available water, diagnose the cause and present bounded alternatives; do not relabel it saltwater or manufacture runoff.

Publish rivers and catchments, lake beds/volumes, outlet profiles, discharge cycles, perennial/seasonal status, snowmelt timing, potential floodplains and delta settings. A global atlas can show broad flood susceptibility; it cannot establish parcel-scale inundation depths or guaranteed ship draft without a local channel model. Brackish reaches, tide/wave exposure and sediment supply should qualify delta and navigation claims.

### 6.4 Control upstream feedback

The first L3 drainage/erosion pass secures morphology and known connections before climate. L8 then checks those against climate-derived water. If a correction changes a significant barrier, shoreline, lake extent or climate-relevant height, create a new L3 candidate and invalidate the affected downstream calculations. Never keep stale climate by calling a material change “detail.”

If only a bed beneath an unchanged lake surface changes, rerun its actual dependents, such as storage or lake thermal response, rather than rebuilding unrelated terrain. Dependency-aware reuse must be explicit and hash-verified.

## 7. L9: weather regimes and hazards with honest resolution

Build storm and hazard climatology from the accepted seasonal fields: tropical cyclone environments, extratropical storm belts, monsoon timing, convective potential, blizzards, drought, heat/cold episodes, mountain wind exposure and maritime rough-weather zones.

The author has already established that tropical cyclones exist. Preserve that requirement. However, surface SST and surface winds alone cannot substantiate precise annual counts, intensity or landfall tracks. Tropical cyclone environments also depend on the upper ocean and vertical atmospheric conditions, including shear. [NOAA/NHC mariner guide](https://www.nhc.noaa.gov/marinersguide.pdf)

I recommend a documented statistical hazard model with enough diagnostic vertical information to estimate shear and atmospheric instability, checked in an Earth configuration. Produce plausible frequency/intensity ranges and sample track ensembles, with seeds and calibration assumptions visible. If that calibration is not yet credible, label the interim output as relative favorability and keep numerical frequency/intensity explicitly unfinished. Do not claim the full requested L9 is complete merely because colored hazard bands exist.

Likewise, treat interannual ocean oscillations as scenarios unless a model actually resolves them. A useful writing tool can provide “an unusually wet monsoon year” with stated assumptions; it should not present an invented oscillation period as a derived discovery. Distinguish seasonal climate from generated example weather.

Retain the intended broad storm character as a design constraint, but validate its implementation; a uniform 17% size increase derived from rotation alone is not a complete storm-size/intensity law. Report conflicts instead of manufacturing exact two-day storm durations everywhere.

For sailing questions, include seasonal wind/current direction, sea-ice and storm exposure. Broad fetch/wave and tidal-potential diagnostics are useful; harbor tides, surf, surge and vessel-specific voyage performance require later local models and the current lunar/orbit inputs. Register that limitation rather than promising a navigation simulator from climatology alone.

## 8. Globe, maps and queries

Develop the globe shell alongside the data contracts, then connect only validated releases. Keep all four planned families: climate; wind/current dynamics; storms/snow/ice; hydrology/topography. Preserve the agreed relief style, legends, graticules, labels and seasonal sheet sets.

A point or selected region should return:

- Location, elevation/relief, land/water identity and relevant named feature IDs.
- Seasonal temperature/precipitation, wind/current summaries, snow/ice timing and climate class.
- Catchment, receiving lake/ocean, river seasonality and water-availability indicators.
- Main hazards and when they are most likely.
- Why the result occurs, its effective resolution, uncertainty and release/source references.

Add coordinate search, named pins, side-by-side phase comparison, transects and great-circle distance using Cëaroi's radius. Use the same data and interpolation in the globe, exported maps and query tool; the renderer must not quietly warp terrain or invent extra elevations.

The author-facing explanation should remain ordinary language. Technical provenance can sit behind a details control. A writer should see “windward coast with a long wet winter; late snowmelt keeps the main river flowing,” alongside the underlying seasonal chart—not only a Köppen code.

Save publication-quality global, hemisphere and continent maps independently of the interactive viewer. A viewer malfunction must not make the physical reference inaccessible. Preserve data for L10+: seasonal climate, growing-degree accumulations, moisture deficit, snow, substrate assumptions and water, without prematurely choosing species or societies.

## 9. Engineering and efficiency

- **Single owner of shared release pointers and rulings.** Independent work may produce isolated candidates, but a single integrator promotes a coherent release. This addresses the documented concurrent-edit collision.
- **Explicit stage entry points.** Scripts accept input/output manifests and fail on absent required fields. Do not discover work by traversing every subdirectory or activate an override merely because a conveniently named file exists.
- **Immutable outputs and transactional completion.** Write to a new run directory, preserve partial diagnostics on failure, validate completeness, then publish the release manifest. Retain old generations and approvals.
- **Use float32 where verified sufficient**, integer/boolean masks, memory-mapped large arrays, component crops and compact reports. Keep high-precision reductions/solves where needed. Do not adopt float16 terrain/storage purely for size savings.
- **Avoid redundant full-frame allocations.** Remove unused coordinate grids and unnecessary distance arrays; process sheets/tiles within a measured memory budget. Reuse invariant geometry only with declared matching hashes.
- **Separate cheap and expensive dependencies.** A targeted LP fjord correction should not automatically regenerate every continent. Conversely, a changed geographic transform invalidates physical distances and dependent terrain/climate.
- **Benchmark the actual current runtime.** The old VM limits and “no Python 3.12” statements are not reliable descriptions of the current Codex environment. Measure one representative tile/sheet and scale a memory/runtime estimate before a wide run. No speedup is promised without that measurement.
- **Retain meaningful regression fixtures.** Water graph, deposition protection, flats, antimeridian, polar area, units/calendar, classification boundaries, stale-input rejection and tiled-versus-whole behavior warrant tests. Cosmetic map tweaks do not need a large test suite.
- **Preserve full logs and failure status.** A final stdout line and file count alone do not certify success. Verify output hashes, finiteness, masks, field inventories and required diagnostics.

Use existing NumPy/SciPy infrastructure first. Add a chunked geospatial store only if profiling shows that memory mapping and the current formats do not meet access needs. Any new package installation gets its required separate approval; this proposal installs nothing.

## 10. Work sequence and review gates

| Milestone | Deliverables | Author review / exit condition |
|---|---|---|
| A. Effective specification | Ruling index, immutable baseline inventory, feature schema, dependency map, unresolved-input list | Confirm only unresolved interpretation and targets; preserve existing approvals |
| B. Repair pilot | LP plus polar/northern/island cases, candidate calibration and drainage profiles, focused regression results | Approve concrete terrain magnitude, pass character, water connections and material assumptions needed now |
| C. Complete L3 | Eleven native sheets, islands, complete poles, erosion, Sil, bathymetry, coherent solver package | Source/terrain/composite reviews; all topology and provenance gates pass |
| D. Seasonal global physics | Benchmark, proposed/approved calibration experiments, L4–L7 candidates and regional diagnostics | Climate goals/tradeoffs reviewed; energy/water behavior and seasonal fields acceptable |
| E. Native environment/L8 | Shared downscaler, catchments, lake beds/storage, seasonal river networks and hydrology budgets | Carrand and representative wet/dry/snow-fed basins pass; material upstream changes rebuilt |
| F. L9 and viewer | Calibrated hazard products or explicitly incomplete quantities; consistent globe/query/maps | Required hazard outputs delivered at stated fidelity; narrative-use questions work |
| G. Physical release | Accepted manifest, complete atlas/data, uncertainty register, canon-change proposal and L10+ handoff | Author promotes concrete approved results into canon |

The first implementation package should be **A+B**, not an immediate all-world rerun. That supplies reviewable evidence for the method and a measured estimate for C onward. This does not require stopping to ask about every small implementation decision; bundle interpretation choices by review package and proceed autonomously on the settled repairs.

The regional requirement table above is a release checklist, not an optional aesthetic review. Marine nursery support requires both the physical assessment here and an explicitly outstanding L10+ biological check. The World Anvil update list accompanies the final physical handoff so later prose revisions use the accepted geography.

Wide computation and empirical sweeps still receive the preflight required by the physical master: scope, assumptions/open decisions and estimated cost before execution. No such compute is being launched as part of this proposal.

## 11. How the author can communicate intent efficiently

The companion [map and verbal annotation guide](CEAROI_MAP_INTENT_GUIDE_2026-09-19.md) gives practical examples and a short reusable form. The essential information is:

1. **Where:** an identified feature on a known map/review image.
2. **What is fixed:** its existence, connection, relative size, direction, physical character or narrative requirement.
3. **What is flexible:** exact height, local path, shoreline elaboration, seasonal severity, or nothing.
4. **What a mark means:** literal boundary/crest/path, general area, membership circle, or comparison.

The author should not have to supply GIS files, every river or numerical climate parameters. I prepare numbered overlays, interpret replies into a constraint table and return a short confirmation showing what changed. Use a few representative height/roughness examples to authorize interpolation across similar areas; return only consequential exceptions.

Future review questions should be tied to specific evidence: “This outlet would require a 400 m incision through the marked ridge; here are the profile and two alternatives.” They should not be open-ended requests to redesign the world or repetitions of settled rulings.

## 12. Completion criteria

The work is complete when all L3–L9 products reference one accepted geography and compatible dependency chain; authored features survive every resolution; physical units, area/time accounting and water/energy budgets are checked; seasonal maps and query results agree; consequential uncertainty is stated; and the writer can explore undeveloped regions without finding contradictory terrain, drainage or climate.

It is acceptable to leave unresolved local weather, exact erosion ages and harbor-scale flow outside this release if those limits are explicit. It is not acceptable to leave lake-to-ocean leakage, missing polar land, inconsistent calendar units, arbitrary ceiling peaks, stale inputs or undocumented target tuning inside an apparently finished atlas.

**Production status:** this proposal changes no production scripts, terrain, climate, source art, master prompt, author ruling or locked canon. It defines the recommended next work and the review gates that would make that work dependable.
