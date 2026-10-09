# Detailed bathymetry creation: final operating instructions

Prepared 2026-09-25 under the author's request for a varied, feature-rich seafloor that preserves explicitly authored geography and the features supporting climate, reefs, habitability and ocean goals. This is a creation specification, not an executed marine build or a new author ruling. “Ocean surface variety” is interpreted here as the relief of the ocean floor.

**Create a coherent underwater landscape with the same care and hierarchy as the land: major geological provinces, connected regional structures, local erosion/deposition and resolved fine detail. Preserve every authored or functionally protected feature. Concentrate richness where the geology and sediment history support it, while retaining broad subdued floors. Do not cover the ocean with a uniform noise, canyon, ripple or seamount treatment.**

Use this document with [the reference and feature atlas](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/bathymetry_creation_instructions_20260925/REFERENCE_AND_FEATURE_ATLAS.md>) and [the protection/build contract template](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/bathymetry_creation_instructions_20260925/PROTECTION_AND_BUILD_CONTRACT.json>). The template requires real source paths, masks and tolerances before production. It is not a populated map of protected areas.

## 1. Freeze the baseline and protect designed geography first

Read the latest rulings, current-state pointer and accepted L2/L3/L4/L8 generations. Record native arrays, registrations, coast/island masks, marine structural bed, passages, climate freeze, material assumptions and source/code hashes. The inspected pointer selects structural bed `bathymetry_20260922_v7`; do not confuse this 481 × 1024 bed with a finished fine-detail ocean. New work enriches the accepted framework and produces a separate candidate generation.

Compile a **protection atlas before procedural placement**. For each protected feature record its authority, exact geometry or declared parameterized representation, horizontal/vertical datum, control sections, purpose, baseline signatures and test. If its extent is ambiguous, hold the affected area and continue elsewhere; absence from a convenient raster mask is not evidence of permission.

| Protected system | Required treatment |
|---|---|
| Authored coastline, islands, straits and land/water identities | Keep the accepted geometry, including world-only islands, island roots already authored, Polnaria's handoff and freshwater exclusions. No new emergent land, drowned islands, lake–sea contacts or coastal displacement. |
| Minith and Libera–Kunis exchange | Preserve R42's authored throat, shoulder banks, rocks, passable section, sill and receiving waters; preserve the applied passage contract at every consumer grid. No fan, slide, bank or channel may choke or enlarge it. |
| Northern Sill, Sea Walls, mouths and three walled seas | Preserve adopted ridges, controlling sections, sector identities, inflow/overflow routes and their supporting geometry. Do not reopen the corrected “14 versus 3 seas” issue or add a new deep beside the northern control. |
| Authored trenches and tectonic features | Keep location, footprint, axis, polarity, depth targets and protected flanks from the latest decisions. The third canonical deep follows R47/R50 to Karas Guran, not an older Kethara-west placement. CB-01 remains the ruled relict/non-volcanic system. |
| Designed circulation geography | Preserve southern circumpolar connectivity and bottlenecks, northern closure, adopted warm-water routes and designated productive/upwelling margins. The Jenti–Sironia ridge experiment remains at its recorded status; detail creation must neither move it nor silently promote it. |
| Reef and productive shallow-water settings | Protect mapped/authored reef substrate, shelf depth bands, banks, lagoon/entrance geometry and their necessary exchange approaches. Protect Libera's shallow productive character and Kunis's deeper connection. Do not improve one aggregate reef statistic while degrading an individual protected site. |
| Titha and the Farhold system | Keep the authored island layout and north-west bay reef, existing volcanic identities and one-hotspot rule, track direction and relative age order. No complete new reef ring, relocated reef, extra hotspot or invented collapse of an authored flank. |
| Other explicit goal-supporting features | Search rulings, registries and regional goals for additional controls. Add them to the atlas even if absent from this starter table. The table is a minimum inventory, not an exhaustive spatial mask. |

Apply three spatial classes:

1. **Locked feature:** no new physical edit. Preserve native values/geometry exactly; at a new resolution use the accepted continuous/parameterized representation and its controls, not new procedural relief. Do not preserve a coarse pixel staircase as if it were authored morphology.
2. **Functional guard area:** also excluded from physical edits in this build. Include the feature's approaches, flanks, linked shelf/bank and depositional or exchange routes needed for its purpose. Derive guard extent from feature dependencies and operator reach; a generic fixed-width buffer is insufficient.
3. **Eligible ocean:** create detail subject to its province rules, whole-system checks and coarse-interface compatibility.

Any unresolved protection area stays unavailable for generation. A feature affecting protected terrain from outside—through sediment runout, a blocked passage, altered shelf area or a connected channel—is also refused. Author-designated exceptions override an Earth analogy. A generic ±3% convention is not permission to alter features the user has now excluded from this pass.

## 2. Separate design requirements from stale model numbers

Maintain a goal register with three columns: **authored requirement**, **currently accepted model result**, and **still unresolved or unmodelled**. Use R14's regional character requirements and the latest adopted climate release. R47/R65/R71 document why old northern temperatures, overflow totals, reef-area figures and upwelling claims cannot simply be copied from historical `canon_final/03` or old build prose.

Preserve the accepted baseline and its supporting geometry. Do not tune seabed depths to recover an obsolete climate number. Upwelling experiments do not become production merely because an old passage mentions fisheries. Keep the currently adopted ocean mean/depth constraints, shelf/reef controls and trench targets; do not change them to make a detail recipe fit.

## 3. Build an Earth reference calibration set

Use the supplied marine images for form and composition, and authoritative bathymetric grids for measurements. The atlas maps the references to eligible feature families and provides data sources. Select regional subsets rather than downloading entire global archives when small windows suffice.

For each calibration window retain the provider/version, survey or source identifiers, coordinates, licence, datum, actual measurement support, grid spacing, uncertainty/quality layers and hashes. GEBCO's TID distinguishes source types, including measured and interpolated areas; grid spacing alone does not establish effective resolution. Its documentation also flags shallow-water datum differences. [GEBCO grid](https://www.gebco.net/data-products/gridded-bathymetry-data), [TID documentation](https://www.gebco.net/gebco-tid-grid).

Measure comparable windows in physical kilometres/metres and at the intended Cëaroi output resolution. Record slopes, local relief by wavelength, cross-sections, feature widths/spacing, orientation, canyon hierarchy, density and quiet-floor share. Fit distributions, not a single roughness target. Use a separate comparison window where available, and include a quiet control so that adding detail everywhere cannot pass calibration.

Reject survey tracks, rectangular data boundaries, interpolation terraces, image labels and exaggerated illumination as terrain evidence. Do not infer depths from photograph/map brightness. Use Earth morphology as a measured analogy, not a terrain stamp: the new geometry follows Cëaroi's own boundaries and structures. Current radius, gravity and material properties come from current sources, not the older marine proposal's superseded constants. Do not multiply Earth depths by a planet-radius or gravity ratio.

## 4. Assign provinces before making texture

Create a continuous province registry with stable IDs, parent tectonic feature, material interpretation, sediment supply/burial state, relative event order, allowed families, protected exclusions and calibration windows. Useful classes include broad shelves, sediment-rich and sediment-poor slopes, canyon/fan systems, sedimented basins, exposed abyssal basement, ridge/transform terrain, subduction margins, island edifices, glacial shelves and conditional bank/current-shaped provinces.

Derive boundaries from accepted tectonics, slope, shelf geometry, sediment pathways and regional context; do not paint tiled rectangles or identical coast-distance bands. Transitions must have an explanation: sediment gradually buries basement, a fault creates a sharp scarp, or a fan overlaps an older slope. Reuse the existing structural bed rather than rebuilding approved basins simply to increase variety.

Do not silently invent missing B4/B8/B9 or other major axes. Where a named feature's geometry/adoption is unresolved, keep it reserved and demonstrate its recipe in an unplaced prototype. Continue independent eligible provinces. Ordinary derived subfeatures within the adopted province contract can be generated in batches without a new question for every canyon, knoll or lobe.

For each eligible province require a deliberate account of its large, medium and smallest supported scales. Report family presence, occupied area, density and quiet areas. There is no quota requiring all families in every ocean, or the same roughness as land. Smooth sedimented country is a real province; completely featureless coarse interpolation is not an adequate substitute for completing the remaining ocean.

## 5. Construct connected geometry with family-specific operators

The atlas supplies placement and rejection rules. Implement these operations explicitly:

- **Shelves and banks:** vary width, slope and break geometry along accepted margins using coherent geological controls. Add eligible basins, shoulders, relict channels and local banks with graded transitions. Avoid a constant-depth platform or uniform concentric coastal rings. Keep all protected shallow/reef settings unchanged.
- **Canyons, channels and fans:** create a source-to-receiver graph before cutting. Place plausible heads on eligible slopes/shelf edges; merge tributaries into trunks; vary width, depth and wall asymmetry with confinement, material and downstream setting. Follow the bed into a receiving channel, fan or legitimate trap. Use actual path distance for profiles and shared nodes for junctions. Do not assume every modern river needs a canyon or every canyon needs a modern river.
- **Ridges, faults and abyssal hills:** follow adopted axes, segments, offsets and local geological orientation. Distinguish the rugged axial-valley and broader-rise families. Generate correlated but irregular fault-block/hill fabric, then modify its expression through sediment burial. Off-axis fracture traces belong to a consistent structural graph; they are not arbitrary stripes or additional active plate boundaries.
- **Subduction terrain:** preserve authored trench geometry; create only eligible unprotected subordinate structures supported by the same margin context. Use asymmetric profiles and along-strike variation. Never ring every island with a deep trench or place a new canonical deep to increase visual interest.
- **Volcanic terrain:** eligible seamounts and submerged flanks must have a permitted tectonic origin. Use irregular overlapping shoulders, saddles, rift-zone structure and appropriate aprons rather than identical cones. Flank failures require paired scars/runout deposits and may not disturb protected islands or reefs. Guyots/drowned platforms require an explicit relative exposure/subsidence interpretation.
- **Glacial, current-shaped and special material terrain:** place only when the required history/forcing/material exists. Model troughs and trough-mouth deposits together; distinguish downslope sediment transport from along-slope current drifts. Do not use surface-current arrows as a validated bottom-current field, latitude alone as proof of former ice flow, or a warm SST as proof of a living reef.

Residual noise is optional and subordinate. It must be limited to supported wavelengths, conditioned on material and province, and cannot supply the main structure. No uniform ocean speckle, repeating kernel stamp, checkerboard or fixed-frequency “detail” blanket is acceptable.

## 6. Treat marine incision, deposition and events honestly

Maintain separate geological, sediment-transport and water-exchange graphs. Bed depressions can coexist with connected ocean water; do not priority-fill the marine DEM into a terrestrial drainage surface. Canyon sediment flows are not rainfall-fed underwater rivers. Monterey's documented sediment gravity flows provide a useful process example. [MBARI](https://www.mbari.org/know-your-ocean/monterey-canyon/).

Represent `z_bed`, ocean water level, water identity, materials and optional nonnegative sediment thickness separately. Where bedrock depth/sediment thickness is unknown, label the adopted procedural interpretation; do not present an invented geological layer as measured. Lake beds remain under their separate freshwater/L8 contract.

Use a declared relative sequence: structural framework → incision/channel organization → deposition/drape → eligible collapse/reworking → local supported detail. Permit later incision through earlier deposits and partial burial of earlier faults/knolls. Record each process delta. An additive stack that leaves every older feature equally exposed is insufficient.

Pair fans and landslide deposits with a stated sediment source, inherited reservoir or boundary import. If claiming simulated transport, conserve solid mass or a clearly defined solid-equivalent volume using true cell areas, porosity/density assumptions and boundary exports. If reconstructing morphology procedurally, label the imposed deposits/construction and account for them without claiming a closed historical simulation. Do not infer sediment flux solely from water discharge; use L8 river mouths as geographic anchors unless a sediment-supply model exists.

Current/bedform parameters must refer to bottom forcing and sediment properties at adequate resolution. Terrestrial erosion constants, illiriac rock strength and loose submarine sediment behaviour are not interchangeable. Do not label a prescribed geometry “millions of years simulated” or assign precise ages without an adopted history.

## 7. Keep the accepted ocean and climate inputs compatible

Use the detailed bed as a new physical geography product tied to the accepted structural/coarse bed. Before rollout, enumerate every actual consumer transformation: wet fractions/connectivity, effective depths, face sections, basin volumes, depth-dependent drag where used, shelf/reef masks and any roughness/overflow inputs. Recompute them from the candidate; compare with their frozen baseline counterparts under existing numerical contracts. Merely retaining the old L4 files is insufficient.

Prefer constrained detail synthesis that preserves these interfaces. Conceptually, for each consumed transformation `Tj`, require `Tj(candidate) = Tj(baseline)` within its established replay tolerance, while edit deltas vanish in locked and guard areas. Preserve whole-region and local protected depth-area/volume controls, not just a global mean. A zero-mean detail field alone does not preserve nonlinear drag, wet area, shelf habitat or sill connectivity.

If a recipe violates the constraints, reduce/re-site its free geometry inside the same eligible province or reject it. Any local sediment redistribution must be geologically plausible and declared; no global deepening, compensating trenches, artificial berms, block-by-block mean-restoration terraces or final clipping to force a depth target. Recheck all boundaries after any constraint adjustment.

If an otherwise desirable feature needs a changed coarse interface or protected geography, preserve it as an out-of-scope candidate with a located consequence report. Do not automatically rerun/tune climate, alter ocean parameters or promote it in this protected build. Exact preservation of a simplified model's inputs establishes compatibility with that model, not proof of zero real-world effect on unresolved tides, bottom mixing or ecosystems. Record those limits, especially around functionally sensitive areas.

## 8. Resolve the detail and generate it in stable subdivisions

Target the detailed master specified in the [world-stitch instructions](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_stitch_instructions_20260925/WORLD_STITCH_INSTRUCTIONS.md>): nominal 93,368 × 43,766 coverage, retaining native/regional refinements, with 32,768 × 15,360 as the reduced map. The fine master has about 707 m north–south/equatorial spacing; use the actual local metrics, not that value everywhere.

Measure each intended feature's width in cells on its narrow axis. Roughly 4–8 cells across a diagnostic shape is a starting pilot heuristic, not a guarantee. If canyons, banks or small bedforms need finer support, use bounded regional patches, for example 100–250 m where justified and affordable. Do not inflate metre-scale ripples, vents, coral heads or pockmarks into kilometre-scale terrain; retain unresolved features as attributed records or omit their geometric depiction explicitly.

Create shared province/feature graphs before raster tiling. Start with 2,048-pixel cores, one worker and dependency-sized halos; subdivide to 1,024/512 when memory requires. Use global feature IDs/seeds and physical coordinates so moving a tile boundary does not move geology. Nonlocal sediment routes and deposits require a shared dependency domain; a fixed halo cannot solve them independently.

Checkpoint each accepted process/tile, save deltas/masks and resume only with matching dependency hashes and verified read-back data. Preserve rejected and interrupted attempts. Wrap longitude correctly and keep polar metrics/native caps explicit. Blend only compatible representations under a declared boundary contract, never across a protected control or real scarp to hide a mismatch.

## 9. Run a bounded pilot before ocean-wide rollout

The pilot must include: a canyon–channel–fan system; a ridge/fault/hill family on an adopted or unplaced test axis; a quiet sedimented basin; an eligible volcanic flank or prototype; a glacial or current-shaped case with suitable support; and a shelf/bank transition. Add no-edit controls at Minith, a northern sill/sea-wall mouth and a protected reef/Titha setting. These controls must prove that the new operators leave protected geography unchanged.

Include adversarial cases: a depositional lobe that would enter a protected approach, a shallow bank that changes wet/reef area, a sub-resolution feature, and a feature spanning a tile corner/longitude seam. The first three must be refused or explicitly represented without a physical edit, not quietly clipped into apparent compliance.

Benchmark memory, time, storage and independent replay on the hardest cases. Calibrate family parameters against the atlas and freeze their envelopes before rollout; do not run an unbounded parameter sweep. Show native/region/32k-scale plates with the same lighting and physical scale as their references. Once the pilot policy is adopted, complete eligible provinces in tracked bounded batches. Missing authority in one region need not stall unrelated work.

## 10. Required integrity and fidelity gates

| Gate | What must be demonstrated |
|---|---|
| Authored/functional protection | Zero physical edits in locked and guard domains; correct baseline realization at new resolution; unchanged protected geometry, reef substrate, controls and receiving routes. Test effects originating outside masks too. |
| Authority and scope | Every province/feature has a source, allowed family and stated assumption. No added hotspot, invented adopted ridge, reactivated relict margin or hidden climate retuning. |
| Bed/water consistency | Correct datum/sign, marine mask and freshwater exclusions; no unintended emergence, lake–sea contact or deleted island. Real bed basins are retained; ocean exchange uses the water graph. |
| Structure and connectivity | Canyon tributaries join their trunks and permitted receivers; fan/lobe connections make sense; fault/ridge geometry is coherent across tiles; traps and inactive/relict features are distinguished. |
| Sediment and material honesty | Thickness nonnegative where defined; process deltas and sources recorded; transport budgets close when a simulation is claimed; deposits do not block protected water routes. |
| Coupling and regional goals | All consumed coarse interfaces reproduce baseline; basin/shelf/depth-area controls and every protected region pass separately. Upstream physical hashes remain unchanged and unknown effects are not marked passed. |
| Natural variety | Family-specific relief, widths, spacing, orientation and network hierarchy match calibrated envelopes; quiet controls stay quiet; no survey stripes, crater/cone wallpaper, rings, combing or cosmetic RMS-only success. |
| Resolution and joins | Actual support documented; effective resolution honest; tile/halo/order independence, coast/island-root continuity, polar and longitude joins pass. No new feature exists only because of upsampling. |
| Reproducibility and files | Complete provenance, checksums, checkpoints and independent numeric replay; incomplete/corrupt tiles refused. Tolerances frozen before production, not relaxed after failure. |
| Visual acceptance | Overview plus equal-scale regional/native/32k crops, neutral hillshade, depth colour, cross-sections, protected-boundary differences and worst cases. Numeric gates do not replace review. |

Maintain explicit `pass / fail / deferred / not_applicable` states with evidence. The historical bed-v7 gate file contains deferred tests and an earlier visual-review state; later rulings separately record its acceptance. Reconcile that history and rerun the new generation's applicable gates—never copy “all green” into a detail build with new sediment and coupling obligations.

## 11. Delivery and handoff

Deliver the protection/goal atlas and unresolved-area map; frozen input manifest; reference-window catalogue; province registry; feature/event graphs; recipe parameters and seeds; bed/material/sediment fields with interpretation flags; process deltas; coarse-interface comparisons; sediment reports; protected-region certificates; native/region/world review plates; resolution/uncertainty maps; replay records and a new generation manifest.

Supply the accepted fine bathymetry, its structural parent and coast/passage contracts to the world compositor as explicit inputs. Preserve numeric beds independently of shading. The map, globe and query use the same accepted marine generation and supported resolution. Follow the existing tracked-run/provenance, immutable-generation, registry and integrator-promotion rules. No production physical array is changed by this instruction package.

**Completion means a varied, connected and reviewed ocean floor in every eligible province, with protected systems demonstrably intact.** An unfinished ridge decision, an unverified reef guard or interpolated coarse region stays named and incomplete; it is not hidden by attractive rendering.

### Project authority

This handoff extends the adopted [marine detail annex](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md>) under the current user instruction; later rulings and current constants supersede its historical state. Key sources are [R14 regional goals](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-19_R14.md>), [R42 Minith](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-21_R42.md>), [R45 Titha and designed geography](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-21_R45.md>), [R47 siting/validity](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-22_R47.md>), [R65 sea sectors](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-22_R65.md>), [R67 ridge limits](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-22_R67.md>) and [R71 adopted climate](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-22_R71.md>). Resolve the latest versions at execution; source snapshots preserve the basis of this instruction set.
