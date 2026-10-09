# Cëaroi: separate bathymetric detail proposal

**20 September 2026 — Codex review and proposal; not an adopted ruling or generated bathymetry.**

Build the seabed as a set of connected geological provinces, then add sediment transport, burial, collapse and current-shaped detail appropriate to each province. Reuse the land system's geometry, feature graphs, masks, seeds and review tools; give marine processes their own rules. The desired richness comes from coherent structures and contrasting environments, including genuinely quiet basin floors. A uniform roughness pass, or terrestrial erosion applied unchanged below sea level, would miss the references.

This document analyzes all **eleven bathymetric references present at completion**, proposes **25 feature families**, and connects them to the world's existing physical constraints and author goals. It supplements the [independent topographic proposal](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/CEAROI_REFERENCE_FIRST_DETAIL_PROPOSAL_2026-09-20.md>) and [comparison with Claude's terrain proposal and implementation](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/CEAROI_TERRAIN_DETAIL_COMPARISON_2026-09-20.md>). That comparison's statement that deep-ocean references were absent describes its earlier review cutoff; the new additions resolve that gap.

**Completion update:** the final source check found Claude's newer [rev 2 plan](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md>) and [R29 approval](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-20_R29.md>). They adopt the prior review's engine repairs, graph/structure inputs and stronger validation, and authorize three underwater proof cases during this phase. This document incorporates that change. It extends the marine design within that approved sequence; it does not reopen R29's four answered questions or require all 25 families before the authorized proofs.

## 1. What the new references show

The source folder contains the earlier 15 land/coastal/lake references plus these eleven. Three arrived during final verification and were included before closing the review. Exact filenames, dimensions and SHA-256 hashes are preserved in the [updated reference inventory](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/bathymetry_reference_review_20260920_01/bathymetry_reference_inventory_v2.json>). The [updated labelled contact sheet](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/bathymetry_reference_review_20260920_01/bathymetry_reference_contact_sheet_v2.jpg>) provides a compact visual index. All eleven originals were visually inspected. The initial eight-image inventory and sheet remain preserved.

| ID / exact filename | Observed character | Design consequence |
|---|---|---|
| BREF-01 — `Bathymetric 1.jpg`, 474×406 | Monterey Bay: branching canyon heads feed larger, winding trunks; steep walls alternate with intervening ridges and a shallower shelf. | Generate a connected canyon hierarchy with variable cross-sections, tributary junctions and receiving deep-water channels. Independent scratches will not reproduce it. |
| BREF-02 — `bathymetry 2.jpg`, 474×453 | Southern Africa/Indian Ocean: long ridges, fracture-zone lineaments, large plateaus and rises, isolated highs and comparatively quiet basins. | Establish basin-scale tectonic geometry before local texture. Fracture zones must relate to ridge segmentation. Yellow annotations are not terrain. |
| BREF-03 — `bathymetry 3.jpg`, 474×355 | Arctic: broad shelves, deep basins and long intervening ridges remain distinct in a polar view. | Treat the polar ocean as real geometry with its own provinces. Do not stretch the last equirectangular row into a cap or infer glaciation from latitude alone. |
| BREF-04 — `bathymetry and topo global.jpg`, 640×422 | Global land/seafloor relief, labelled NOAA ETOPO1: major underwater structures remain legible at overview scale. | Maintain a coherent global bed beneath the close-up tiles. The image label identifies the depicted source; the raster itself is not an elevation dataset. |
| BREF-05 — `carribean bathy and topo.jpg`, 474×315 | Gulf/Florida/Bahamas/Cuba: wide banks and shelves contrast with steep margins, a deep basin and locally complex slope texture. | Provide multiple shelf and slope styles, including bank margins and localized deformation. A textured slope is not by itself evidence of a particular material or salt history. |
| BREF-06 — `island topo and bathy.jpg`, 1300×1093 | Hawaiian chain: entire submarine edifices, asymmetric flanks, labelled slides/slumps, aprons, deeps and smaller offshore highs. Survey-resolution blocks and line textures are also visible. | Build each island's submerged mountain and its history, not concentric depth rings around a coastline. Separate natural features from mapping artifacts. This is the strongest close-detail reference in the set. |
| BREF-07 — `nathymetry global.jpg`, 474×267 | Small global view: continuous ridge systems and broad basin contrasts dominate. | Judge the hierarchy at world scale as well as at native resolution; fine noise cannot replace the major geometry. Filename spelling is preserved. |
| BREF-08 — `shore bathymetry with labels.jpg`, 474×190 | Oblique relief labelled seamount, channel, ripple marks and linear ridge. | Distinguish current-aligned sediment bedforms from structural ridges and gravity-driven channels. The small illustration cannot establish physical ripple widths or depths. |
| BREF-09 — `Bathymetry-and-main-currents-in-the-northern-Norwegian-Sea-Red-arrows-represent-the-420597630.png`, 850×759 | Depth bands, a plateau/basin contrast, shelf-edge and offshore current arrows, coastal branches and basin recirculation are shown together. | Review circulation overlays against bed geometry. A warm-current route can be localized beside a cold setting. These arrows are a published interpretation in the image, not a flow solution transferable to Cëaroi. |
| BREF-10 — `North-Atlantic-Bathymetry-Topography-map-Etopo2-NOOA-with-location-of-the-Grand-611351650.jpg`, 850×555 | Whole-basin view: a long spreading system, cross-cutting fracture fabric, broad continental shelves, steep margins and northern connecting highs. | Structural coherence must extend beyond individual detail tiles. Preserve differences between the spreading axis, flanks, margins and quieter basins; do not infer exact amplitudes from exaggerated relief. |
| BREF-11 — `The-general-bathymetry-of-the-North-East-Atlantic-Ocean-including-the-North-Sea-Seep-4230935988.png`, 566×407 | British Isles/North Sea: broad shallow shelf, distinct deeper shelf routes, a strong shelf edge and adjacent oceanic relief. | A shallow sea needs internal channels and deep connections, not a single flat surface. This is particularly useful for the Libera/Minith and northern-sill contracts. Abbreviations and marked sites lack their source caption, so they are not assigned new geological meanings here. |

These are rendered maps and illustrations, not calibrated depth grids. Shadows, perspective, colour, watermarks, labels and compression prevent reliable depth reconstruction or quantitative roughness fitting. Their strongest evidence is **shape, connectedness, scale hierarchy and contrast**. Do not reproduce ship tracks, rectangular survey boundaries or exaggerated shading as geology.

The canyon reference especially needs a process distinction: submarine sediment flows can scour and build connected canyon/channel systems; underwater rainfall is not their driver. MBARI describes sediment-laden flows through Monterey Canyon, supporting a marine transport model rather than a submerged copy of rainfall-runoff erosion. [MBARI, Monterey Canyon](https://www.mbari.org/know-your-ocean/monterey-canyon/).

## 2. Authority and constraints to preserve

The [physical master prompt](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/prompts/CEAROI_MASTER_PROMPT_physical.md>) and ruling chain govern. This proposal adds implementation options, not new geography. Fixed author requirements take priority; Preferred and Discover quantities remain distinguishable. A physical conflict should produce a diagnosis and proposed adjustment, not an unannounced alteration of canon.

| Existing requirement | Consequence for bathymetry |
|---|---|
| R5/R6 and later map authority: authored coastlines, detail-sheet precedence, retained world-only islands and native polar coverage | Freeze the accepted land/water geometry. Submerged relief may enrich it, but must not quietly create islands, close channels or erase small authored features. Use explicit exceptions if a later author decision requests a change. |
| R14 regional goals: Libera warm, relatively shallow and productive; Kunis deeper but productive; northern fjord country cold, habitable and productive | Evaluate depth, exchange, sediment, light and circulation together. Do not equate warmth or shallowness with guaranteed biological productivity. |
| R15: Minith stays open, roughly 40 miles at its narrowest and almost 200 miles at its mouths; it deepens east toward Kunis, with 1,000 m+ deeps also on the Libera side | Treat passage cross-sections as protected controls. The older general Libera depth band cannot be used to cap every cell of the passage. |
| Existing build brief: marine mean depth about 3,760–3,870 m; three trench targets of −12,000, −11,800 and −11,500 m | Check the area-weighted mean over the complete ocean, including polar coverage. Trench targets need approved tectonic locations; do not place three decorative grooves merely to meet the numbers. |
| Existing Libera shallow-sea brief, approximately 90–650 m, subject to later exceptions | Use a variable shelf/sea-floor profile within the actual basin and its approved exceptions. Avoid an elliptical shallow patch or a constant-depth terrace. |
| Northern Sill and Northern Sea Wall are submerged controls | Preserve water connection and diagnose sill depths, widths and exchange implications. Their names do not authorize emergent land or a watertight barrier. |
| R11/R12: L3 contains lake surfaces, one level per body; beds belong to L8 | Keep marine bathymetry and lake-bed generation separate. Carrand, Wuran and Osul remain freshwater despite “Sea” names. The shared feature library can later serve their beds under L8 constraints. |
| R15: Titha is the authored volcanic island; detailed author work is reserved | Support full submarine volcanic edifices in the library, but demonstrate on an unplaced prototype until Titha's specific arrangement is available. Do not invent an adopted Titha flank/slide history. |
| R23: rounded authored numbers permit ±3% variance | Apply any permitted variance to reproducible feature parameters. Do not jitter individual cells, coastline positions or connectivity. Reconcile overlapping depth targets and bounds before generation. |
| R28: land tools must be reusable for bathymetry; v13 land base stands | Share infrastructure and compatible shape operators. Marine erosion, sediment and circulation require separate process rules. The declined land pilot is evidence, not an accepted marine implementation. |
| R29: rev 2 approved; derive-and-correct districts, full land A/B/C, latitude/altitude climate proxies only, underwater proofs during this phase | Proceed with the approved margin, ridge/transform/abyssal and Minith cases. Defer climate-dependent elaboration beyond those proxies to the post-climate pass. Native grids come first; finer tiles require a demonstrated feature-width need. |

Sources: [R14](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-19_R14.md>), [R15](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-19_R15.md>), [R23](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-19_R23.md>), [R28](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-20_R28.md>), [build instructions](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md>), [gazetteer](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_GAZETTEER_TABLES.md>).

**A prerequisite is an authoritative marine province registry.** The inspected tectonic documents disagree in their arc/hotspot inventories, and some old layer notes contain superseded land heights and fjord assumptions. The author-confirmed AU rift must not be silently converted into a collision belt. Reconcile the current L2 boundaries, arc segments, spreading axes, transforms, hotspot tracks and crust types before committing detailed submarine geometry. A file called `l3_bathymetry_v13.py` is not evidence that its output is the accepted current bathymetry.

The final manifest check confirms that the **top-level pointer and erosion status have been repaired**: they now identify v13 and the declined pilot/rev 2 redesign. Remaining documentation cleanup is narrower: its terrain-detail progress row still describes rev 1 as awaiting approval, its ruling-chain row stops at R25, and the historical engine row retains an unqualified validated/benchmarked label despite subsequently accepted defects. Align these rows with R29 and distinguish historical validation from the repaired engine's future results. The actual bathymetry input generation still needs an explicit pointer. I have not promoted an output or changed the manifest; source snapshots preserve the reviewed state.

## 3. A catalogue of 25 terrain families

“Core” means support in the initial marine system, not mandatory coverage everywhere. “Conditional” means generate only where the geology, material or history supports it. “Later” means useful variety that should not delay the foundational pilot. Placement, scale and compatibility matter more than the number of families present in one tile.

| ID | Family | Placement and distinguishing geometry | Priority |
|---|---|---|---|
| B01 | Continental shelves | Variable width and gradient, broad submerged shoulders and curved shelf breaks; no uniform coastal halo | Core |
| B02 | Banks, shoals and shelf basins | Irregular connected banks, saddles, local depressions and deep routes through shallow water | Core |
| B03 | Steep margins and fault scarps | Segmented escarpments, benches and structural offsets, with material-dependent degradation | Core |
| B04 | Submarine canyons and gullies | Branching heads, coherent trunks, steep walls and intervening ridges; only some connect to modern river mouths | Core |
| B05 | Deep-water channels and levees | Down-gradient trunks, bends, locally confined reaches and paired depositional levees | Core |
| B06 | Submarine fans and lobes | Channel-fed spreading deposits, distributaries, abandoned lobes and burial of older relief | Core |
| B07 | Slide scars, slumps and debris aprons | Linked source scars, displaced blocks and deposits; asymmetry follows slope and event history | Conditional |
| B08 | Sediment-draped abyssal plains | Extensive subdued floors, partly buried highs and smooth transitions to exposed relief | Core |
| B09 | Abyssal hills and fault blocks | Organized rough basement, locally subdued beneath thicker sediment; not isotropic noise everywhere | Core |
| B10 | Slow-spreading ridge systems | Rugged segmented axes, axial valleys and steep flanks | Core |
| B11 | Fast-spreading ridge systems | Broader rises, different axial profiles and smoother large-scale flanks | Core |
| B12 | Transforms and fracture zones | Ridge offsets and persistent seafloor lineaments with consistent geometry and relative history | Core |
| B13 | Trenches and outer rises | Long asymmetric depressions and adjacent bending relief at appropriate subduction margins | Core |
| B14 | Forearc basins and accretionary ridges | Along-margin structural ridges and intervening basins; vary with sediment supply and margin type | Conditional |
| B15 | Back-arc/rift basins, grabens and horsts | Extension-related faulted basins and raised blocks only where L2 supports them | Conditional |
| B16 | Oceanic plateaus, rises and submerged fragments | Broad elevated provinces with coherent margins; distinguish volcanic plateaus from continental fragments | Conditional |
| B17 | Seamounts and guyots | Isolated or chained edifices; flat-topped forms require a defensible exposure/erosion and subsidence history | Conditional |
| B18 | Whole submarine volcanic edifices | Submerged island roots, rift-zone shoulders, asymmetric flanks and aprons linked to the emerged island | Conditional |
| B19 | Glacial troughs and overdeepened basins | Cross-shelf/fjord troughs, bedrock sills and basins supported by former ice flow | Conditional |
| B20 | Glacial depositional relief | Trough-mouth fans, moraines and grounding-zone deposits where shelf geometry and sediment history permit | Conditional |
| B21 | Contourite drifts, moats and current scour | Along-slope sediment bodies and erosion guided by bottom circulation and obstacles | Conditional |
| B22 | Sand ridges, sediment waves and dunes | Directional bedforms with material and flow controls; true ripples remain unresolved on kilometre grids | Later |
| B23 | Carbonate banks and reef-associated relief | Bank edges, patch relief, rims and lagoon depressions under suitable material, light and water conditions | Conditional |
| B24 | Salt-related ridges, diapirs and minibasins | Local deformation over buried evaporites, with channels diverted between highs | Conditional |
| B25 | Pockmarks, seep/vent-associated local relief | Small depressions or constructional features with explicit mechanism uncertainty; not automatic methane fields | Later |

Scientific distinctions informing this catalogue:

- Slow- and fast-spreading ridges should not share one cross-section. NOAA describes the contrast between rugged slow-spreading systems with axial valleys and broad, gentler fast-spreading systems. Use these as separate morphological families; spreading rates and ages for Cëaroi still require an adopted model. [NOAA Ocean Exploration](https://origin.oceanexplorer.noaa.gov/ocean-fact/mid-ocean-ridge/).
- The Hawaiian example supports submerged flanks, collapse structures and debris deposits as part of the same edifice history. It does not justify placing Hawaiian-style volcanoes across a world whose authored volcanism is limited. [USGS, Bathymetry of the Hawaiian Islands](https://pubs.usgs.gov/imap/2809/).
- Bottom-current sediment drifts are distinct from gravity-driven channel/fan systems. Glacial trough-mouth fans likewise require compatible ice, shelf and sediment histories; they are not an automatic polar texture. [British Antarctic Survey, contourites](https://www.bas.ac.uk/data/our-data/publication/bottom-curents-contourites-and-deep-sea-sediment-drifts-current-state-of-the-art/), [BAS, trough-mouth fans](https://www.bas.ac.uk/data/our-data/publication/palaeo-ice-streams-trough-mouth-fans-and-high-latitude-continental-slope-sedimentation/).
- Salt deformation can create complex ridge/minibasin terrain and redirect sediment routes. It requires a buried evaporite province; visual resemblance to the Gulf reference cannot establish that history. [USGS, Gulf geology](https://pubs.usgs.gov/of/2005/1071/htmldocs/geology.htm).
- Pockmark appearance does not prove methane release. MBARI's Sur Pockmark Field research identified sediment-flow maintenance and no evidence of methane as the local explanation. Cëaroi should carry a morphology tag separately from a proposed origin. [MBARI, pockmark research](https://www.mbari.org/news/new-research-reveals-that-prehistoric-seafloor-pockmarks-off-the-california-coast-are-maintained-by-powerful-sediment-flows/).

Maintain a **coverage ledger**: dominant province, compatible secondary processes, unresolved features and intentionally quiet areas. Do not set a global target such as “every tile contains six feature types.” Physical and narrative variety is better served by a recognizable bank sea, canyoned margin, faulted ridge province and quiet deep basin than by a universal mixture.

## 4. Regional recommendations

### Libera → Minith → Kunis → Jenti

Make this the first real-world pilot corridor because it tests the hardest intersection of canon, physical exchange and author goals.

For Libera, propose broad but irregular shallow provinces, submerged banks, sheltered pockets, deeper exchange routes and locally incised margins. Keep extensive calm-looking floors between features. Use carbonate/reef-associated relief only in suitable candidate areas, and distinguish exposed resistant bedrock from sediment-covered banks. A sea intended as a nursery needs circulation and habitat checks as well as an attractive shallow map.

Across Minith, preserve the open passage and its authored dimensions, represent the eastward deepening and Libera-side deeps, and review a sequence of cross-sections. Add bends, shoulders and local bed relief only within those controls. A connected raster mask alone is insufficient: sill depth, wetted width and cross-sectional area govern how the corridor can exchange water.

For Kunis, propose a deeper floor with shelf margins, selected canyon/fan systems, topographic steering of circulation and quieter depositional areas. Productivity is a coupled circulation/light/nutrient goal, not a reason to fill the whole basin with shallow banks. Carry the corridor into the open Jenti connection so its ocean boundary is not treated as a sealed edge.

Warm shallows and productive deep-water supply can coexist, but nutrient-bearing upwelling also brings cooler water. Reef-like structures introduce an additional light/turbidity constraint; modern shallow symbiotic corals illustrate why “more nutrient-rich” and “better reef habitat” are not interchangeable. These are process analogies, not adopted Cëaroi biology. [NOAA, upwelling](https://oceanservice.noaa.gov/facts/upwelling.html), [NOAA, coral symbiosis](https://oceanservice.noaa.gov/education/tutorial_corals/coral02_zooxanthellae.html).

### Open oceans and structural provinces

In Jenti, Runiric, Goras/Endless Ocean and Cyeras/Great Southern Sea, place ridges, transforms, trenches, plateaus and seamount tracks from the reconciled L2 registry. The reference set supports contrasting provinces but does not locate them on Cëaroi. Retain broad quiet deep floors and connected deep routes. For southern circulation, examine whether major relief steers or obstructs the intended routes before adding local texture.

Do not interpret “few volcanic arcs/hotspots” as a ban on seafloor spreading or ordinary oceanic-crust construction. Conversely, do not use the family catalogue as authority to invent new arcs or hotspot tracks.

### Iridescent Sea, northern fjords and submerged barriers

Support bedrock troughs, overdeepened basins, sills and limited depositional fans where glacial history supports them. Maintain a mix of shelves, basins and separating ridges like the Arctic reference. Validate the native polar cap and its joins explicitly.

Review the Northern Sill and Sea Wall together with the surrounding passages. The goal is controlled exchange compatible with the cold, productive northern setting, not universal warming of northern waters or a visually imposing barrier that blocks the model. Any local warm-port hypothesis must remain local until the circulation supports it. Under R29, latitude/altitude proxies may support provisional cold-family morphology now; a detailed palaeo-ice history or climate-specific sediment regime is not thereby established.

BREF-09 adds a useful review format: put provisional currents and depth contours on the same plate, showing coastal, shelf-edge and offshore routes separately where the circulation model supports them. BREF-10/11 add the larger connection context around such routes. Do not paste the Earth's arrow directions onto Cëaroi or conclude that a favourable seabed alone guarantees a warm port; winds, stratification, rotation and connected water masses also matter.

### Volcanic islands, enclosed waters and lakes

Use an unplaced island prototype to demonstrate B07/B17/B18: a full edifice, structural shoulders, asymmetric flanks, one candidate collapse scar with its deposit, and neighbouring deeps. Titha's exact underwater arrangement remains reserved for the author's detail work.

Classify Palan, Holsein and other enclosed waters from canonical masks and rulings, never from the word “Sea.” For the LP freshwater bodies, share geometry tools but defer lake beds to L8, retaining fixed L3 surfaces and channel/staircase constraints. Lake-floor variety can later include deltas, shelves, submerged valleys and deep basins without introducing marine trenches or ocean connectivity.

## 5. Physical model and shared architecture

### Separate the solid bed, water and materials

Store bed elevation `z_bed` in metres, positive upward; store water-surface elevation `eta` and body identity separately. Depth is `eta − z_bed` only inside the relevant water mask. Negative land elevation does not automatically imply ocean. Keep lake surfaces, marine surfaces and ice/bed relationships explicit.

Represent the seabed as bedrock plus nonnegative sediment thickness, with material classes and provenance. Resistant illiriac bedrock can support distinctive cliffs and angular relief; loose sediment, carbonate deposits and buried evaporites cannot inherit all its properties. R24's terrestrial `K×0.75` and 45° threshold are not universal submarine sediment constants, and its 8–12% land-crest lowering requirement is not a blanket marine-relief reduction target. Water/sediment density, grain properties, viscosity and strength must be declared model inputs or explicit assumptions before quantitative transport claims.

The current [constants](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/CEAROI_V3_CONSTANTS.md>) give radius **10,509 km**, gravity **11.915 m/s²**, and a **28-hour day**. Use these in metric geometry, stress/settling formulations and circulation where relevant. Do not multiply Earth depths or all feature heights by the gravity ratio. Relative province ages and spreading styles can initially be proposed categories; inventing precise million-year histories would imply evidence the project does not yet have.

For simulated transport, conserve sediment solid mass, or clearly defined solid-equivalent volume, using local cell areas and explicit boundary exports. If sediment thickness includes pore space, record porosity and its conversion. A procedural geological reconstruction is not automatically a mass-conserving time simulation: declare its imposed tectonic uplift, volcanic construction or initial sediment reservoir rather than reporting a fictitious closed budget.

### Marine transport is not a filled terrestrial catchment

Real marine basins and overdeepened troughs may be closed in the bed elevation field while the water above them exchanges with the ocean. Do **not** priority-fill every marine depression into a terrestrial drainage surface and adopt that filled surface as bathymetry.

Use separate structures for:

1. **Geological relationships:** ridge segments, transforms, margins, plateaus and relative event order.
2. **Gravity-driven sediment routes:** canyon heads, trunks, depositional lobes and permitted sediment traps.
3. **Water exchange:** wet cells/faces, passage widths, sill depths and circulation boundaries.

Canyon/channel profiles should be consistent with their proposed transport direction at the represented scale. Genuine traps remain possible; their existence is not a routing failure. Bottom-current drifts require a different directional model and should not be forced down the steepest bed slope.

### Integrating Claude's plan with this proposal

Keep Claude's rev 2 province/district system, persistent graphs, structural fields, native-grid-first policy and bounded comparison. These already incorporate the earlier integration recommendations. Its strongest practical advantage is the economical proof sequence: three marine cases alongside the land operators, before land-only assumptions enter the APIs. The new contribution here is a broader marine catalogue and stricter treatment of materials, closed bed basins, sediment history, water exchange and world-goal consequences.

This proposal would excel at building varied, explainable marine provinces and avoiding physically inappropriate reuse of land rules. Rev 2 is superior as the immediate execution plan: smaller scope, explicit repairs, fixed comparisons and already approved decisions. Integrate by keeping its schedule and APIs while adding the marine state/acceptance contracts below; introduce extra families only when a pilot or regional need calls for them.

| Shared land operator/infrastructure | Marine extension or limit |
|---|---|
| STRUCT / RIDGE / FABRIC | Ridge axes, fracture zones, faulted margins and directed abyssal hills, constrained by L2 |
| CARVE | Canyon/gully geometry and selective marine incision; replace rainfall/land accumulation assumptions with marine source and transport rules |
| FLOOR | Sediment drape, fans, lobes and basin infill, with source/deposition accounting where a transport simulation is claimed |
| CONE | Full submarine edifices, chains and structural shoulders, with masks for authored emerged islands |
| NOISE | Low-amplitude, material- and scale-conditioned residual variation after structure exists; no universal ocean speckle |
| Masks, seeds, metrics, tiling and review | Reuse after the geometry and numerical gates pass; maintain separate marine/lake/land semantics |

The [implementation comparison](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/CEAROI_TERRAIN_DETAIL_COMPARISON_2026-09-20.md>) reproduced routing, deposition, local-metric and diffusion-scaling problems in the inspected land engine. Rev 2 reports independent integrator reproduction of the routing/deposition examples and commits the repairs under R29. Require the repaired kernels' passing fixtures before marine transport reuse; this completion review does not claim to have tested a subsequently edited engine. In particular, a conserved sediment budget does not prove that deposition preserves the intended channel profile, and coefficients stable on kilometre cells cannot simply be copied to 100–250 m cells. The original probes were focused Python function checks, not a rerun of the production compiled suite or a marine validation.

Persist each feature's ID, family, parent graph, authority, geometry, material, relative formation order, dimensional parameters, seed, input hashes and supported resolution. Tiling must be a storage/execution choice, not the origin of feature boundaries.

## 6. Proposed construction sequence

| Stage | Work | Reviewable result |
|---|---|---|
| A — Registry and constraints | Reconcile marine L2, water-body identities, actual input generations, protected coast/passage controls and material/history assumptions | One proposed province map and authority table, with unresolved choices visible |
| B — Structural bed | Broad basins, variable shelves, shelf breaks, ridge/transform systems, trenches, plateaus and island roots | Coherent global/regional bed without cosmetic fine noise |
| C — Connected relief | Canyon and channel graphs, margin gullies, structural fabric and linked fan geometries | Detail whose major paths remain coherent across tiles and scales |
| D — Events and burial | Relative-order incision, collapse, deposition, drape and reworking | Older relief appropriately exposed, cut or buried; scars paired with deposits where specified |
| E — Material detail | Limited bedforms, current-related relief and eligible carbonate or other special provinces | Local variety tied to a stated physical cause and adequate resolution |
| F — Reconciliation | Check mean/depth distributions, protected sections, water topology and material volumes; adjust only declared free parameters | Constraint report and difference plates; no blind global rescale or last-minute clipping |
| G — Delivery | Versioned outputs, provenance, native/overview plates and explicit downstream dependencies | Candidate build preserved for author review before promotion |

An additive stack alone is insufficient: a sediment fan should bury some older basement relief; a later canyon may cut that fan; a slide removes material and redistributes it. Record the relative order and expose per-process deltas so the resulting terrain can be explained and revised.

The dependency cycle needs management. L3 supplies an initial bed to L4 circulation; L4 and climate provide provisional environmental controls for later sediment/glacial/current-related refinement; L8 supplies lake beds and sediment/hydrology work within its remit. A later seabed change affecting passages or basin geometry invalidates the relevant circulation outputs. Fine drifts can initially be morphology hypotheses, but must not be labelled physically validated by a coarse circulation field that cannot resolve bottom currents.

## 7. Resolution, efficiency and map presentation

At this planet's radius, an 8,192-cell equatorial circumference has roughly **8.06 km** cells. It can represent major basins, ridges and large canyons, not every tributary, bedform or pockmark. A high-resolution export of a coarse field adds pixels, not geology.

Honor rev 2's adopted **native-grids-first** policy. The following are possible later tiers, only after an approved native candidate demonstrably cannot represent a required feature width; they are not authorization to start a multiresolution build now:

| Tier | Approximate spacing | Intended use |
|---|---:|---|
| Global backbone | Existing appropriate global grid; 8.06 km is the 8,192-column example | World continuity, broad hypsometry, tectonic systems and input to coarser solvers |
| Regional detail | 0.5–2 km | Shelves, canyon networks, large fans, ridges and island flanks |
| Selected close detail | 100–250 m | Canyon walls, narrower channels, smaller blocks and large bedforms |
| Exceptional feature study | 25–50 m or suitable finer spacing | Features only a few hundred metres wide; alternatively retain them as unresolved feature records |

Use several cells across a feature as a minimum practical geometry check; roughly 4–8 is a pilot heuristic, not proof of physical resolution. A 200 m depression cannot be faithfully represented by one 250 m cell. Do not inflate tiny ripples into kilometre-scale dunes to make them visible.

A 2,048² float32 field occupies **16 MiB**, before additional fields, halos and solver buffers. Selected tiles are therefore more sensible than a global 100 m raster. Before actual runs, follow the master prompt's compute preflight with declared tile count, arrays, peak memory, runtime estimate and output size. This review did not execute those runs.

Use spherical distances or local projected geometry with a bounded metric error; carry areas and face lengths explicitly. Preserve the native polar coverage, longitude wrap and sheet transforms. Halo blending cannot repair a canyon graph or spreading axis that was independently generated on each tile: share graphs and boundary conditions first.

At a 1,024-column equatorial solver grid, cell width is about **64.5 km**, close to Minith's roughly **64.4 km** narrowest authored width. Therefore inspect the passage after resampling. A diagonal contact or a single wet cell is not a sufficient exchange contract. Supply suitable channel/face parameterization or a refined grid, including sill elevation and effective width.

Review each candidate with the same lighting and depth scale: greyscale hillshade, coloured depth map, profiles and an overview; include R28's 1:1 native crop and a labelled enlarged crop. State any vertical exaggeration. A seafloor atlas can show submerged relief clearly without implying that the ocean itself is transparent. Keep aesthetic shading separate from the physical bed.

If quantitative Earth analogues are needed later, use actual bathymetric grids with source-quality information, not RGB image texture. GEBCO's nominal grid spacing does not imply uniform measurement density or precision; its source-type information matters when selecting sample windows. No reference DEM was downloaded or fitted in this review. [GEBCO 2026 grid](https://www.gebco.net/data-products-gridded-bathymetry-data/gebco2026-grid).

## 8. Acceptance gates

1. **Authority and geometry:** correct build inputs, coast and island masks, freshwater identities, polar joins and protected authored features. Report every exception explicitly.
2. **Depth statistics:** cell-area-weighted marine mean, depth-area distribution, regional depth ranges and approved trench targets. Include all ocean coverage and exclude lake beds and dry cells.
3. **Passages at every consuming resolution:** Minith and northern controls retain intended sections, sill depths and wet connectivity; no false diagonal shortcuts or resampling closures.
4. **Structural coherence:** ridges, transforms, trenches and volcanic forms agree with the adopted L2 registry; no decorative landform placed merely to raise variety.
5. **Sediment and bed consistency:** nonnegative sediment, correct mass/volume units, reported boundary exports, paired source/deposit events where modelled, and compatible transport profiles. Preserve genuine closed bed basins.
6. **Reference character:** connected networks, regional contrasts, asymmetric island flanks, exposed versus buried relief and quiet floors. Do not maximize high-pass RMS as a substitute for these qualities.
7. **Metric and numerical correctness:** local areas/distances, stable resolution-dependent timesteps or suitable implicit methods, and honest distinction between procedural shaping and physical simulation.
8. **Reproducibility and seams:** stable feature IDs/seeds, unchanged output outside declared influence, consistent neighbouring tiles and downsampled backbone, and complete input hashes.
9. **Physical consequences and uncertainty:** assess changes to exchange, circulation steering, sediment routes and habitat proxies; mark current- or history-dependent features as provisional until supported.
10. **Author visual review:** overview, native and enlarged crops, profiles and difference plates at the named controls. A numerical pass does not substitute for the required appearance sign-off.

If the global mean fails, diagnose which provinces contribute the error. Propose bounded changes to unconstrained basin depths or province extents, with a reported effect on water volume and circulation. Do not globally rescale all depths: that would change protected sills, shallow-sea goals and trench targets together. Enforcing a target by clipping the final raster can create precisely the artificial terraces and seams the references argue against.

## 9. Smallest useful pilot and next decisions

Follow R29's existing execution order: engine repairs, frozen comparison inputs and bounded land/marine proofs. Stage A supplies the marine constraints for those proofs; a complete 25-family atlas is not a prerequisite. Use the following six-plate menu with **only P1–P3 in the presently authorized marine proof set**; P4–P6 are proposed follow-ons:

| Plate | Demonstration | Main decision |
|---|---|---|
| P1 — R29 case | Minith profile and passage checks, with Libera/Kunis/Jenti context | Do regional goals and protected passage geometry coexist? A full regional build is not required for this profile proof. |
| P2 — R29 case | Test-grid margin from shelf through canyon/channel/fan to quiet floor | Does sediment-linked hierarchy reproduce the Monterey-style character? |
| P3 — R29 case | Test-grid ridge/transform/abyssal example | Does the architecture produce connected tectonic provinces? Paired slow/fast variants are an optional bounded extension. |
| P4 — later proposal | One approved trench/arc margin and eligible forearc relief | Are depth targets integrated with structure rather than stamped in? |
| P5 — later proposal | A polar shelf/basin/sill example with native-cap and solver views | Do the geometry and northern exchange controls survive resolution changes? |
| P6 — later proposal | An unplaced volcanic island prototype | Can the library create full edifices and asymmetric collapse/deposition without pre-empting Titha? |

P2/P3 can use explicitly synthetic test grids as R29 authorizes; they need honest units, geometry and environment contracts, not invented adopted coordinates. P1 uses the actual authored passage controls. P4/P5 require reconciled real geography; P6 remains unplaced until author detail is available. Existing required polar/shared-boundary regressions still run in the approved land plan; the optional P5 plate is a broader marine demonstration. Do not spend a full-ocean run refining disputed tectonic coordinates.

After reviewing the pilot, decide which optional histories/material provinces are wanted: buried evaporites, submerged continental fragments, exposure/subsidence sufficient for guyots, glacial histories and carbonate construction. Show specific candidate locations and physical consequences at that point. The catalogue is not permission to establish all of them as canon. Titha's detail and the desired extent of very fine map coverage remain separate author choices.

The physical readout should explain nursery area and shelter versus water renewal; likely light/turbidity tradeoffs; exchange pathways and basin ventilation; sediment trapping; and qualitative steep-slope or navigation hazards. It must distinguish a physical opportunity from an ecological guarantee, and a candidate instability from a calculated tsunami forecast. Species, cultures, settlements and resources remain outside this physical-model proposal.

## 10. What this review produced

This proposal, the updated eleven-image inventory/contact sheet, and small initial snapshots of 17 governing/current project sources are saved under `ChatGPT/`. A separate completion snapshot records rev 2, R29 and the rechecked manifest; initial eight-image evidence and intermediate verification records are preserved. Snapshots are evidence of what was reviewed, not a second canon location. The [initial inventory helper](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/scripts/inventory_bathymetry_references_20260920_v1.py>) and [completion helper](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/scripts/finalize_bathymetry_review_20260920_v3.py>) preserve reference hashes; neither infers depth from image pixels. The final verification is recorded in [proposal completion v3](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/bathymetry_reference_review_20260920_01/proposal_completion_v3.json>).

No production elevation/bathymetry arrays, root rulings, manifest, source images or production scripts were changed by this review. This document adopts no new feature locations, material properties or numerical marine model. The actionable next step remains the integrator's R29 engine-repair and proof sequence, incorporating these marine contracts and the appropriate registry checks under the existing compute and visual-review requirements.
