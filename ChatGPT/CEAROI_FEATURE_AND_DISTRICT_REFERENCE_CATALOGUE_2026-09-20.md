# Cëaroi feature and district reference catalogue

**Reviewed 20 September 2026. Reference library and integration proposal; no new district locations or production terrain.**

The folder contains **41 images** at the inventory cutoff. This catalogue organizes them into **63 feature types** (38 land/coast/ice and the 25 adopted marine families), **36 district templates**, **12 regional combinations**, and **18 robustness/review cases**. It is intended to help the physical model produce recognizable variety while retaining coherent geography. It is not a demand to include every type on Cëaroi.

The strongest general lesson is that variety occurs both **within a landform family** and **between neighbouring districts**. The Alps, Appalachians, Andes, Madagascar highlands and Greenland bed are not interchangeable “mountain noise.” Kansas and a river lowland can both look quiet while having different drainage organization. Iceland and Hawaii both involve volcanic construction but require different combinations of structure, ice, erosion and surrounding seafloor.

Use the catalogue with [R29](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-20_R29.md>) and [R30](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-20_R30.md>). R29 already approves deriving district candidates and letting the author correct them; R30 adopts the marine families and northern current-steering requirements. The [current manifest](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_CURRENT_STATE_MANIFEST.md>) reports engine v3 repairs and 15 passing fixture groups. This catalogue does not rerun or independently certify those engine results. Its task is to improve reference coverage and district design, not restart the old repair audit.

## How the classification works

| Level | Meaning | Example |
|---|---|---|
| Feature | An identifiable shape or connected geometric system | A water gap, volcanic edifice, canyon network or shelf bank |
| District template | Compatible features, structure, materials and water relationships that produce a recognizable region | Folded trellis country, a lake-rich lowland or a canyoned margin |
| Regional combination | Neighbouring districts and their relationships | Madagascar's off-centre highlands and unequal coastal lowlands |
| Modifier/overlay | A separate influence or physical surface that may cross district boundaries | Ice cover, sediment drape, volcanic event, marine-current corridor |
| District instance | A specifically located, versioned Cëaroi region with author status | A future named/masked district derived from the approved terrain and corrected by ID |

This resembles a physiographic approach: landform character is related to structure and process, rather than defined by political borders or colour bands. [NPS, Physiographic Provinces](https://www.nps.gov/subjects/geology/physiographic-provinces.htm).

The classes deliberately do not form one universal mutually exclusive list. A substrate district can be overlain by sediment or ice. An exchange corridor is a functional overlay, not a substitute for the shelf, slope and sill beneath it. If implementation requires a raster partition, partition the **primary substrate class in a specified domain**, and retain modifiers, water identities and additional vertical fields separately. R7 terrain membership and authored ranges/hills remain authoritative; these templates do not reclassify approved stamps.

**Evidence codes:** `direct` means the form is visible at the supplied scale; `interpreted` means the form supports a plausible but unconfirmed landform/process reading; `contextual` means the region or scientific context supports a candidate whose diagnostic detail is not resolved; `adopted_library` retains an R30 family despite a local reference gap. None of these is a measured relief amplitude or a licence to place a new feature.

## Especially useful distinctions in this set

- **Alps versus folded Appalachians:** both are mountainous, but connected alpine crest/spur systems differ from long structural ridges, longitudinal valleys and selective water gaps. Folded/tilted structure is a documented control on Appalachian trellis drainage. Use L01/D01 and L03/L14/D04 as different families. [NPS, Valley and Ridge Province](https://home.nps.gov/articles/valleyandridgeprovince.htm).
- **Himalaya/India versus a simple range:** the mountain front, high hinterland, foreland plain, peninsular plateau and coast form a larger composition. The neutral India relief is the stronger geometric reference; the highly exaggerated Himalaya illustration is useful for visual emphasis only.
- **Madagascar:** REF-028 clearly supports an off-centre highland spine and unequal coastal lowlands. D18 therefore varies divide position and approach geometry, not just height. A wet eastern side or dry western side must await Cëaroi's climate. NASA provides context for highland sediment delivery and lavaka gullies; those fine gullies are not resolved in the supplied overview, so L38 remains a later conditional ingredient. [NASA, Madagascar's Muddy Rivers](https://science.nasa.gov/earth/earth-observatory/madagascars-muddy-rivers/).
- **Iceland:** the island is represented within Europe/Atlantic views, especially REF-015, rather than by a dedicated fine-detail map. D20/C04 combine rift/volcanic construction with separately gated ice and coastal overprints. Icelandic volcanic systems can comprise a central volcano and/or fissure swarms, and subglacial construction is documented. These are contextual additions, not features measured from a small Iceland inset or permission to make Titha Iceland-like. [Icelandic Meteorological Office](https://en.vedur.is/volcanoes/about-volcanoes/), [USGS, subglacial volcanoes](https://www.usgs.gov/publications/degassing-and-differentiation-subglacial-volcanoes-iceland).
- **Greenland:** REF-019 labels its panels as **bed elevation** and **ice thickness**. REF-018 shows the smooth ice surface; REF-017 shows rugged bed beneath it. Preserve D21 ice-surface and D22 bed-domain records independently. Over grounded ice, consistent fields satisfy surface elevation = bed elevation + thickness; floating ice needs its own ice-base/water-column relationship. A negative bed elevation does not imply open ocean, and removing the ice in a render is not a prediction of an equilibrated ice-free coastline. This field separation is also explicit in BedMachine documentation. [NSIDC, BedMachine v3](https://nsidc.org/data/idbmg4/versions/3).
- **Africa, South America, Europe and the US:** use these to test regional adjacency and whole-continent composition. Major rivers should connect uplands, plains and receiving waters across district boundaries. Large quiet regions are essential members of the composition. Country/state outlines and displaced map insets have no geomorphic authority.
- **Northern ocean geography:** REF-009/025/037 tie shelf routes, plateaus, deep basins and exchange gates together. D32 is the explicit current-steering overlay required by R30. Its success is demonstrated later by L4 circulation, not by drawing arrows over a suitable-looking bed.

## How to use this in the current physical-model plan

1. **Derive candidates from approved inputs.** Use existing terrain membership, L2 structure, water identities and authored notes. Attach a D ID and supporting REF IDs to each candidate; leave unresolved classes or origins explicit. Do not infer geology solely from elevation.
2. **Specify what is being borrowed.** For example: “D18 off-centre divide and unequal coastal lowlands from REF-028,” not simply “make it like Madagascar.” State whether the desired property is crest shape, valley organization, relative relief, coastline articulation, quietness or regional adjacency.
3. **Create the R29 correction plate.** Give each geographic district a stable instance ID separate from its class ID. Show candidate class, uncertain boundaries and reference thumbnails. Author corrections may change the class or boundary without renumbering the instance.
4. **Give each instance a recipe with gates.** Record primary class, optional ingredients, structural direction, graph connections, material assumptions, seeds, protected cores and transitions. R29 permits latitude/altitude climate proxies now; detailed aridity, monsoon, storm, ice-history and weathering choices remain reserved for the appropriate later pass.
5. **Use the existing comparison cases first.** T01–T06 describe the approved six land cases and T07–T09 the three marine proofs. The additional classes broaden future coverage; they do not enlarge the authorized candidate count or silently launch extra compute.
6. **Review both individual districts and their joins.** A scarp can be a real sharp boundary; a recipe border cannot invent one. Drainage graphs, ridge continuity and marine passages cross tiles and district edges. Smooth interpolation alone is not a valid boundary model.
7. **Record coverage and deferred work.** Track intended, demonstrated, deferred and inapplicable families by district, with reasons. Do not count reference frequency as a desired area fraction: the folder contains multiple similar maps and unequal detail across regions.

The machine-readable catalogue includes a proposed **district-instance contract** with stable ID, class, domain, geometry hash, author status, evidence, physical parameters, structure, water/material contracts, neighbour boundaries, reproducibility and validation. All dimensional feature parameters remain `null` until supported by measured terrain or an approved candidate. No image colours, apparent relief or stock-map shadows have been converted into numerical amplitudes.

## Controls that should vary within a class

Vary a small number of meaningful controls together: local relief and absolute elevation separately; dominant orientation and directional spread; ridge/valley spacing in physical units; trunk/tributary hierarchy; incision relative to the broad surface; divide position; basin and outlet topology; sediment cover; relative event order; and boundary sharpness. An alpine district can have wider main valleys and sparser tributaries without changing its identity. A quiet plain can be well drained without becoming rough country.

These controls are a parameter vocabulary, not calibrated values or an authorized sweep. Preserve existing height envelopes and material rulings. In particular, illiriac bedrock, loose sediment, ice and carbonate material cannot share one inherited strength or erosion rate. Keep actual ice-surface semantics explicit before changing Polnaria; this reference classification does not reinterpret its existing approved flattening rule.

Native-resolution candidates come first under the adopted plan. A feature narrower than a few available cells is unresolved; retain a feature record or request a justified finer study when it becomes necessary. Do not enlarge ripples, gullies or lake necks until they fit the grid. Use overview, native and enlarged fixed-light views to judge identity at the relevant scale.

## Reference limitations and coverage gaps

Several supplied images are stylized or heavily exaggerated, and their production method has not been authenticated. Keep them as **morphology/style references**, not measured Earth geography. REF-011's Alabama filename and REF-027's unidentified peninsula are examples where a literal place-based reading would be unsafe. REF-012/013/014/020/038 also need strong render-artifact caution. No claim that an image is AI-generated is needed to recognize these limits.

The strongest present coverage is mountain/ridge organization, dissected plateaus, veined plains, large-lake margins, canyoned shelves, ridge/fracture systems and whole volcanic island edifices. Weaker coverage should be logged rather than fabricated:

- Dedicated Iceland close-ups of fissure/lava terrain, ice margins and outwash.
- Measured or clearly scaled examples of cirques, moraines, braid plains, alluvial fans and small weathered gullies.
- Detailed deltas, estuaries, barrier/lagoon coasts, dunes/aeolian terrain and karst; broad continental images do not establish their diagnostic fine structure.
- Close, well-attributed trench/forearc, fast-spreading ridge, contourite, glacial fan, salt-minibasin, guyot and pockmark examples. B25 remains in the adopted catalogue but lacks a strong supplied visual exemplar.

Karst, dunes, barrier coasts and other missing close-detail families are **coverage debt**, not unannounced additions to Cëaroi. The listed conditional district templates identify useful possibilities without implying their occurrence or a new material/history ruling.

For later habitability reports, districts should supply physical consequences rather than predetermined settlements or biomes: valley-floor space and flooding, pass accessibility, cliff and slope hazards, freshwater connectivity, sediment/turbidity, sheltered coast and marine exchange. R30's northern warm-water routing is an authored physical intent requiring L4 verification. No new habitability reduction or ecological conclusion is adopted by this catalogue.

## Feature classification list

These are reusable ingredients. The reference IDs link to the image register below. Direct evidence means visible form, not proof of its cause. Interpreted and contextual entries retain their stated gates. No physical dimensions were calibrated from the pictures.

### Land, water margins and ice: L01–L38

| ID / feature | Recognizable form | Evidence / references | Physical controls and model check |
|---|---|---|---|
| **L01 — Branching mountain crests and spurs** | Connected sharp crests separating nested valleys; secondary spurs diverge from main spines | direct: REF-004, REF-021, REF-031, REF-040 | Uplift structure, relief envelope, incision, rock resistance. **Check:** Crests remain connected while tributary density changes; no beads of isolated peaks. **Gate:** L3 within approved envelopes. |
| **L02 — Broad rounded uplands** | Wide convex divides and dissected hills without a sharp alpine skyline | direct: REF-016, REF-028, REF-029, REF-034 | Structure, material, weathering and denudation history. **Check:** Low local relief remains distinct from low absolute elevation. **Gate:** L3 shape; climate-specific weathering later. |
| **L03 — Folded parallel ridge belts** | Long curved ridges and intervening longitudinal valleys | direct: REF-015, REF-032, REF-038 | Structural orientation and alternating resistance. **Check:** Ridges curve together; valleys and crossings agree with the structural field. **Gate:** L2 structure then L3. |
| **L04 — Asymmetric structural ridges and cuestas** | A steeper scarp face opposite a gentler dip-like slope | interpreted: REF-032, REF-035, REF-038 | Layer attitude and resistance; profile confirmation needed. **Check:** Profiles show directional asymmetry rather than identical sine-wave ridges. **Gate:** L3 only with structure support. |
| **L05 — Fault-front scarps and tilted blocks** | Elongated steep fronts beside relatively low basin floors | interpreted: REF-003, REF-031, REF-041 | Fault geometry, relative displacement, degradation. **Check:** Front continuity, basin placement and drainage crossings stay compatible. **Gate:** Reconciled L2 plus L3. |
| **L06 — Plateau/tableland interiors** | Elevated comparatively quiet interiors, sometimes divided into remnants | direct: REF-011, REF-021, REF-031, REF-036 | Broad uplift, substrate and later incision. **Check:** Preserve quiet elevated ground rather than filling it with mountain texture. **Gate:** L3. |
| **L07 — Dissected escarpments and feathered edges** | Branching notches cut a steep edge and leave projecting remnants | direct: REF-011, REF-031, REF-036, REF-040 | Edge geometry, outlets and local incision. **Check:** Dissection connects to downstream routes without erasing the plateau. **Gate:** L3. |
| **L08 — Isolated massifs and residual uplands** | Large local highland groups separated by broad lower country | direct: REF-001, REF-030, REF-035 | Inherited structure and differential erosion; origin not inferred from silhouette. **Check:** Keep isolation and approach terrain; do not join all highs into one range. **Gate:** Authored membership and L3. |
| **L09 — Steep volcanic cones** | Dominant edifice with broadly radial but irregular flank drainage | interpreted: REF-031, REF-040 | Approved volcanic setting, construction and erosion. **Check:** Retain edifice identity with irregular radial valleys and no perfect spoke wheel. **Gate:** L2 authorization then L3. |
| **L10 — Broad shield-like volcanic edifices** | Wide flanks and multiple structural shoulders continuing offshore where relevant | interpreted: REF-022 | Volcanic history, substrate and flank stability. **Check:** Whole edifice is continuous across the shoreline; no generic narrow cone substitution. **Gate:** Approved volcanic setting; Titha detail reserved. |
| **L11 — Rift corridors and fissure-aligned relief** | Elongated depressions or aligned constructional relief within a wider upland | contextual: REF-001, REF-002, REF-015, REF-030 | Extension, faults and volcanism where independently supported. **Check:** Extension is not replaced with collision texture; fissures are not compulsory everywhere. **Gate:** L2 controls required. |
| **L12 — Lava surfaces and constructional benches** | Younger constructional surfaces interrupt an older erosional pattern | contextual: REF-015, REF-022 | Volcanic chronology and material; detailed forms weakly represented here. **Check:** Keep event order and avoid confusing a shading band with a lava front. **Gate:** Optional later detail with approved volcanic history. |
| **L13 — Dendritic valley networks** | Nested branching tributaries converge on coherent trunk valleys | direct: REF-002, REF-004, REF-011, REF-016, REF-023, REF-034 | Drainage graph, gradient, material and climate-dependent density. **Check:** Paths connect through districts and legal water ports; no arbitrary dead ends. **Gate:** L3 neutral form; climate refinement later. |
| **L14 — Trellis valleys and water gaps** | Longitudinal valleys with selected cross-ridge drainage connections | direct: REF-015, REF-032, REF-038 | Folded/tilted structure, drainage history and approved gaps. **Check:** Crossings are selective and connected; do not cut every ridge at regular intervals. **Gate:** L2/L3. |
| **L15 — Bedrock gorges and narrow passes** | Confined deep routes through otherwise continuous high ground | direct: REF-004, REF-021, REF-031, REF-040 | River/ice incision, structure and author pass constraints. **Check:** Pass floors connect to both approaches without opening unauthorized gaps. **Gate:** L3 protection and routing contracts. |
| **L16 — Broad valley and intermontane floors** | Quiet elongated floors bounded by more dissected slopes | direct: REF-003, REF-004, REF-015, REF-031 | Basin geometry, sediment and receiving level. **Check:** Floors follow valid gradients and widen naturally at confluences. **Gate:** L3; sediment/hydrology refinement L8. |
| **L17 — Mountain-front fans and aprons** | Depositional wedges spreading from confined outlets onto lower ground | interpreted: REF-003, REF-021, REF-036 | Sediment supply, slope break, accommodation and event history. **Check:** Source outlet and fan agree; aprons do not become uniform collars. **Gate:** L3 shape candidate; sediment budget L8. |
| **L18 — Quiet but veined plains** | Broad low-relief surfaces with subtle drainage and varied divides | direct: REF-016, REF-023, REF-036, REF-041 | Base gradient, substrate and drainage density. **Check:** Retain low amplitude while maintaining connected visible drainage. **Gate:** L3. |
| **L19 — Floodplains and meander belts** | Broad river corridors, bends and locally multiple channels | interpreted: REF-002, REF-023, REF-034, REF-041 | Discharge, sediment, gradient and flood regime. **Check:** Channel and floodplain widths are distinct; depicted river strokes are not bankfull widths. **Gate:** L3 corridors; quantitative L8. |
| **L20 — Delta and distributary-mouth complexes** | A river-fed depositional mouth with branching routes and lobes | contextual: REF-034, REF-035, REF-041 | Sediment delivery, receiving water, tides/waves and history. **Check:** Do not impose a delta on every river mouth or close a protected sea passage. **Gate:** L8/L4/L9; no new coastal land without authority. |
| **L21 — Estuaries and drowned river mouths** | Embayed lower river reaches connected to marine water | interpreted: REF-015, REF-027, REF-034, REF-041 | Relative sea level, valley geometry, tidal exchange and sediment. **Check:** Differentiate estuary, freshwater lake and fjord instead of using one blue mask. **Gate:** Marine identity first; L4/L8/L9 refinement. |
| **L22 — Elongated rift/lake basins** | Long basins organized within highland or fault corridors | interpreted: REF-001, REF-002, REF-030, REF-035 | Extension, basin thresholds and lake water balance. **Check:** Keep lake level, bed and outlet threshold separate. **Gate:** L2/L3 lake surface; L8 bed. |
| **L23 — Closed interior basins** | A real low region surrounded by higher divides, with or without standing water | interpreted: REF-003, REF-021, REF-031 | Structure, inherited topography and later water balance. **Check:** Do not automatically fill every depression or label it a desert playa. **Gate:** L3 depression identity; L8 water balance. |
| **L24 — Lake-rich low-relief/hummock terrain** | Many distinct water bodies, irregular divides and local relief contrasts | direct: REF-015, REF-026, REF-029 | Inherited bed, glacial/depositional history where supported. **Check:** Preserve individual body IDs; not every hollow is a lake or a kettle. **Gate:** L3 identities; origin and fine detail conditional. |
| **L25 — Large-lake shelves, embayments and connecting necks** | Articulated shore, peninsulas, bays and narrow links around large freshwater bodies | direct: REF-026, REF-029, REF-041 | Author water identities, basin geometry and levels. **Check:** No lake-to-sea leaks; narrow freshwater connections survive downsampling. **Gate:** L3 surfaces; beds L8. |
| **L26 — Fjords and drowned glacial troughs** | Long branching steep-sided marine inlets connected to inland troughs | interpreted: REF-015, REF-018, REF-034, REF-039 | Ice history, bed sills, relative sea level and marine exchange. **Check:** Marine inlet stays open; submerged sill does not become a dam or land bridge. **Gate:** Authored coast plus cold proxy; detailed history conditional. |
| **L27 — Rocky headlands and embayments** | Alternating promontories, bays and offshore rocks linked to inland structure | direct: REF-014, REF-015, REF-027, REF-040 | Rock resistance, structure, sea level and coastal erosion. **Check:** Sub-map elaboration preserves authored coast and landmass identity. **Gate:** L3 authored coast; storm detail later. |
| **L28 — Coastal cliffs and benches** | Localized steep coastal drops with occasional lower shelves | interpreted: REF-027, REF-028, REF-039 | Material strength, structure, erosion and relative sea level. **Check:** Use localized cliffs instead of a continuous seawall or uniform coastal step. **Gate:** Existing cliff rulings; new material rates unresolved. |
| **L29 — Islands, archipelagos and strait throats** | Separated land units, channels and submerged saddles | direct: REF-014, REF-015, REF-022, REF-027, REF-040 | Author coast geometry, origin and water connectivity. **Check:** Preserve small islands and effective passage widths at every consuming resolution. **Gate:** L3 protected topology; L4 exchange. |
| **L30 — Off-centre island divide and asymmetric lowlands** | Long highland spine nearer one coast and unequal lowland widths | direct: REF-028, REF-027 | Structural inheritance and drainage divide position. **Check:** Short and long drainage sides coexist without imposing their eventual climate. **Gate:** L3 within authored geometry. |
| **L31 — Glacial trough/cirque relief** | Broad trough networks and steep enclosing terrain; cirques need closer evidence | interpreted: REF-004, REF-015, REF-018, REF-039 | Former ice flow, bedrock and glacial history. **Check:** Do not use latitude alone to carve every valley into an identical U. **Gate:** R29 cold proxies only now; full history later. |
| **L32 — Ice-cap/ice-sheet dome** | Broad smooth upper surface with distinct margins and outlets | direct: REF-018, REF-019, REF-039 | Ice thickness, mass balance, flow and material behavior. **Check:** Ice surface never overwrites rugged bed topography. **Gate:** Separate field; retain existing polar rulings. |
| **L33 — Buried bed basin and overdeepening** | Lower interior or trough beneath a differently shaped ice surface | direct: REF-017, REF-019 | Bed geology, glacial modification and load history. **Check:** Below-sea-level bed under grounded ice is not automatically open ocean. **Gate:** Separate bed field; no automatic deglaciation scenario. |
| **L34 — Outlet glaciers and coastal ice troughs** | Convergent ice routes from a broad interior toward confined margins | interpreted: REF-018, REF-019, REF-039 | Bed controls, ice flow and grounding state. **Check:** Distinguish grounded bed contact from floating ice and open water. **Gate:** Ice process/material decisions required. |
| **L35 — Proglacial outwash and braided plains** | Low-gradient sediment spread beyond an ice margin | contextual: REF-015, REF-018 | Meltwater, sediment and event history; fine evidence missing in folder. **Check:** Do not infer braid density from ice presence or create it with universal noise. **Gate:** Post-climate/hydrology candidate. |
| **L36 — Moraines and inherited glacial lineations** | Hummocky or directed residual relief crossing modern drainage | contextual: REF-026, REF-029, REF-015 | Ice extent, retreat chronology and sediment. **Check:** Keep inherited relief distinct from modern active channels. **Gate:** Proxy-limited candidate; later history check. |
| **L37 — Relict oversized channels and scoured corridors** | Channels or benches poorly matched to the apparent small modern route | interpreted: REF-031, REF-040 | Past floods, ice or drainage reorganization require independent evidence. **Check:** Do not force all inherited terrain into the modern drainage solution. **Gate:** Preserve as candidate morphology; origin deferred. |
| **L38 — Weathered gullies and lavaka-like hollows** | Localized amphitheatre/tear-like erosion in weathered uplands; unresolved in local overview | contextual: REF-028 | Weathering profile, water infiltration and material failure. **Check:** Separate localized weathered failures from universal dendritic incision. **Gate:** Later climate/material stage, not an image-derived default. |

### Marine features: B01–B25, IDs retained from R30

| ID / feature | Recognizable form | Evidence / references | Physical controls and model check |
|---|---|---|---|
| **B01 — Continental shelves**; Core | Variable width and gradient, broad submerged shoulders and curved shelf breaks; no uniform coastal halo | direct: REF-005, REF-010, REF-015, REF-025, REF-037 | Margin structure and author water geometry. **Check:** Variable shelf width; no uniform flat terrace or pale coastal halo. **Gate:** R30 core; apply process-specific eligibility. |
| **B02 — Banks, shoals and shelf basins**; Core | Irregular connected banks, saddles, local depressions and deep routes through shallow water | direct: REF-010, REF-037, REF-009 | Shallow province geometry and protected exchange routes. **Check:** Banks do not choke required deep routes. **Gate:** R30 core; apply process-specific eligibility. |
| **B03 — Steep margins and fault scarps**; Core | Segmented escarpments, benches and structural offsets, with material-dependent degradation | direct: REF-005, REF-010, REF-025 | Structure and material strength. **Check:** Scarp continuity with local gullies rather than global step edges. **Gate:** R30 core; apply process-specific eligibility. |
| **B04 — Submarine canyons and gullies**; Core | Branching heads, coherent trunks, steep walls and intervening ridges; only some connect to modern river mouths | direct: REF-005, REF-010 | Marine sediment sources and canyon graph. **Check:** Connected heads and trunks without underwater rainfall assumptions. **Gate:** R30 core; apply process-specific eligibility. |
| **B05 — Deep-water channels and levees**; Core | Down-gradient trunks, bends, locally confined reaches and paired depositional levees | interpreted: REF-005, REF-010 | Sediment transport and receiving gradient. **Check:** Levees and channel agree; avoid upstream blockage by deposition. **Gate:** R30 core; apply process-specific eligibility. |
| **B06 — Submarine fans and lobes**; Core | Channel-fed spreading deposits, distributaries, abandoned lobes and burial of older relief | interpreted: REF-005, REF-010 | Sediment supply, accommodation and relative event order. **Check:** Depositional lobes relate to feeders and bury older relief selectively. **Gate:** R30 core; apply process-specific eligibility. |
| **B07 — Slide scars, slumps and debris aprons**; Conditional | Linked source scars, displaced blocks and deposits; asymmetry follows slope and event history | direct: REF-022 | Flank stability and collapse/deposit history. **Check:** Pair scars with plausible deposits and preserve asymmetry. **Gate:** R30 conditional; apply process-specific eligibility. |
| **B08 — Sediment-draped abyssal plains**; Core | Extensive subdued floors, partly buried highs and smooth transitions to exposed relief | direct: REF-006, REF-008, REF-010, REF-024, REF-025 | Sediment drape and basin accommodation. **Check:** Quiet floors remain intentionally quiet. **Gate:** R30 core; apply process-specific eligibility. |
| **B09 — Abyssal hills and fault blocks**; Core | Organized rough basement, locally subdued beneath thicker sediment; not isotropic noise everywhere | direct: REF-006, REF-024, REF-025 | Basement structure, crust history and sediment cover. **Check:** Directed fabric changes with burial instead of isotropic speckle. **Gate:** R30 core; apply process-specific eligibility. |
| **B10 — Slow-spreading ridge systems**; Core | Rugged segmented axes, axial valleys and steep flanks | interpreted: REF-006, REF-024, REF-025 | Adopted spreading style and structure. **Check:** Rugged axial-valley morphology is distinct from a broad fast ridge. **Gate:** R30 core; apply process-specific eligibility. |
| **B11 — Fast-spreading ridge systems**; Core | Broader rises, different axial profiles and smoother large-scale flanks | contextual: REF-008, REF-024 | Adopted spreading style; no strong close-up in folder. **Check:** Broad axial rise is not copied from the slow-ridge profile. **Gate:** R30 core; apply process-specific eligibility. |
| **B12 — Transforms and fracture zones**; Core | Ridge offsets and persistent seafloor lineaments with consistent geometry and relative history | direct: REF-006, REF-024, REF-025 | Ridge segmentation, transforms and relative history. **Check:** Offsets link coherently across the basin and tile joins. **Gate:** R30 core; apply process-specific eligibility. |
| **B13 — Trenches and outer rises**; Core | Long asymmetric depressions and adjacent bending relief at appropriate subduction margins | contextual: REF-008, REF-024, REF-034 | Reconciled subduction boundaries and depth targets. **Check:** Asymmetric trough lies at the correct structural margin. **Gate:** R30 core; apply process-specific eligibility. |
| **B14 — Forearc basins and accretionary ridges**; Conditional | Along-margin structural ridges and intervening basins; vary with sediment supply and margin type | contextual: REF-008, REF-024 | Margin type, deformation and sediment supply. **Check:** Do not add an accretionary wedge to every trench. **Gate:** R30 conditional; apply process-specific eligibility. |
| **B15 — Back-arc/rift basins, grabens and horsts**; Conditional | Extension-related faulted basins and raised blocks only where L2 supports them | contextual: REF-006, REF-008 | Extension/back-arc setting must be independently established. **Check:** Do not derive tectonic origin from a depression alone. **Gate:** R30 conditional; apply process-specific eligibility. |
| **B16 — Oceanic plateaus, rises and submerged fragments**; Conditional | Broad elevated provinces with coherent margins; distinguish volcanic plateaus from continental fragments | direct: REF-006, REF-009, REF-025 | Crustal province, construction/subsidence and inherited structure. **Check:** Broad rises differ from cones and from continental shelves. **Gate:** R30 conditional; apply process-specific eligibility. |
| **B17 — Seamounts and guyots**; Conditional | Isolated or chained edifices; flat-topped forms require a defensible exposure/erosion and subsidence history | direct: REF-006, REF-022, REF-033 | Volcanic/erosional/subsidence history. **Check:** Seamount shape supported; guyot origin needs separate history. **Gate:** R30 conditional; apply process-specific eligibility. |
| **B18 — Whole submarine volcanic edifices**; Conditional | Submerged island roots, rift-zone shoulders, asymmetric flanks and aprons linked to the emerged island | direct: REF-022 | Whole volcanic edifice and approved island geometry. **Check:** Bed continuity across sea level with no concentric coastline rings. **Gate:** R30 conditional; apply process-specific eligibility. |
| **B19 — Glacial troughs and overdeepened basins**; Conditional | Cross-shelf/fjord troughs, bedrock sills and basins supported by former ice flow | interpreted: REF-007, REF-037, REF-039 | Former ice flow, shelf structure and sills. **Check:** Overdeepened basins remain real and marine passages remain connected. **Gate:** R30 conditional; apply process-specific eligibility. |
| **B20 — Glacial depositional relief**; Conditional | Trough-mouth fans, moraines and grounding-zone deposits where shelf geometry and sediment history permit | contextual: REF-007, REF-039 | Ice history, shelf width and sediment supply. **Check:** Fans not mandatory at every cold coast. **Gate:** R30 conditional; apply process-specific eligibility. |
| **B21 — Contourite drifts, moats and current scour**; Conditional | Along-slope sediment bodies and erosion guided by bottom circulation and obstacles | contextual: REF-009, REF-037 | Bottom-current direction, sediment and flow obstacles. **Check:** A current arrow does not establish an existing drift or its volume. **Gate:** R30 conditional; apply process-specific eligibility. |
| **B22 — Sand ridges, sediment waves and dunes**; Later | Directional bedforms with material and flow controls; true ripples remain unresolved on kilometre grids | direct: REF-033 | Material and bed stress with adequate spatial resolution. **Check:** Do not inflate labelled ripples to the model grid size. **Gate:** R30 later; apply process-specific eligibility. |
| **B23 — Carbonate banks and reef-associated relief**; Conditional | Bank edges, patch relief, rims and lagoon depressions under suitable material, light and water conditions | interpreted: REF-010 | Carbonate material/chemistry, light and water conditions. **Check:** Bank geometry can be visible without proving reef biology. **Gate:** R30 conditional; apply process-specific eligibility. |
| **B24 — Salt-related ridges, diapirs and minibasins**; Conditional | Local deformation over buried evaporites, with channels diverted between highs | contextual: REF-010 | Independent buried-evaporite province and deformation history. **Check:** Patchy slope relief alone does not authorize salt tectonics. **Gate:** R30 conditional; apply process-specific eligibility. |
| **B25 — Pockmarks, seep/vent-associated local relief**; Later | Small depressions or constructional features with explicit mechanism uncertainty; not automatic methane fields | adopted_library: No strong local example | Mechanism, resolution and material still need an analogue. **Check:** Record as a reference gap; depressions do not automatically imply methane. **Gate:** R30 later; apply process-specific eligibility. |

## District classification list

A district is a compatible arrangement of features, not a fixed-size tile, biome or political region. Ingredients are eligible options; conditional ingredients do not become mandatory because a district lists them. D21/D22 describe different vertical domains, and D32/D33 are functional/process overlays rather than mutually exclusive substrate classes.

### D01 — Alpine branching massif

Interlocking ridge/valley hierarchy with quiet trunk floors and locally glacial overprints.

**Ingredients:** L01, L13, L15, L16, L31. **References:** REF-004, REF-015, REF-031, REF-040.
**Controls:** Crest envelope, outlets, structure and resistant rock. **Stage:** L3 core; glacial overprint proxy-limited.
**Failure to catch:** A single roughness texture replaces ridge connectivity and valley hierarchy.

### D02 — Collision front with high hinterland and foreland

A strong mountain front separates elevated hinterland from a broad lower receiving plain.

**Ingredients:** L01, L06, L07, L13, L16, L17. **References:** REF-020, REF-021, REF-015, REF-013.
**Controls:** Collision geometry, author elevation envelopes and through-going drainage. **Stage:** L2/L3.
**Failure to catch:** A ring of identical mountains surrounds a flat plateau or blocks every outlet.

### D03 — Long marginal cordillera

Long segmented mountain belt near a continental edge with changing width and adjacent basins.

**Ingredients:** L01, L06, L08, L13, L15, L27. **References:** REF-034, REF-041, REF-035.
**Controls:** Plate setting, segment history and coast/divide position. **Stage:** L2/L3.
**Failure to catch:** Repeating the same mountain tile along an entire continent.

### D04 — Folded trellis ridge-and-valley country

Curved parallel ridges, long valleys and selective water gaps.

**Ingredients:** L03, L04, L14, L15, L16. **References:** REF-032, REF-015, REF-038, REF-016.
**Controls:** Structural direction and resistance contrasts. **Stage:** L3 with L2 support.
**Failure to catch:** Dendrites cut indiscriminately across every ridge or fabric changes at tile boundaries.

### D05 — Rounded dissected uplands

Branching valleys and broad divides with less angular crest character.

**Ingredients:** L02, L08, L13, L16, L38. **References:** REF-016, REF-029, REF-028, REF-034, REF-035.
**Controls:** Base relief and structure; weathering/material overprints separately gated. **Stage:** L3 neutral; L38 later.
**Failure to catch:** Every upland becomes alpine, or all lower country is made flat.

### D06 — Fault-block ranges and intervening basins

Elongated range fronts alternate with broader quieter basin floors.

**Ingredients:** L05, L16, L17, L23. **References:** REF-003, REF-031, REF-036, REF-041.
**Controls:** Extension/fault setting, floor gradients and basin identities. **Stage:** L2/L3; water balance L8.
**Failure to catch:** Basins filled into artificial drainage or every basin declared an arid playa.

### D07 — Rift highlands and elongated lake corridor

Linked fault/highland segments and long water basins embedded in a wider plateau.

**Ingredients:** L05, L08, L11, L22, L13. **References:** REF-001, REF-002, REF-030, REF-035.
**Controls:** Rift structure, lake surfaces, thresholds and source sediment. **Stage:** L2/L3 surfaces; beds L8.
**Failure to catch:** Rift gets collision relief or all linked lakes share one unearned level.

### D08 — Dissected plateau and escarpment country

Quiet raised remnants bordered by branching incision and steep edges.

**Ingredients:** L06, L07, L13, L15, L37. **References:** REF-011, REF-021, REF-031, REF-036, REF-040.
**Controls:** Plateau envelope, base level and inherited drainage. **Stage:** L3.
**Failure to catch:** Raising high-frequency energy destroys the plateau interior.

### D09 — Quiet veined plain

Low local relief with extensive subtle drainage and varied divides.

**Ingredients:** L18, L13, L19. **References:** REF-023, REF-016, REF-036, REF-041, REF-015.
**Controls:** Broad gradient and conservative drainage density. **Stage:** L3; climate density later.
**Failure to catch:** Either a blank flat plane or lowland covered in mountain-amplitude noise.

### D10 — Continental river lowland

A connected hierarchy of large trunks and smaller tributaries links broad lowlands to multiple upland sources.

**Ingredients:** L18, L19, L13, L20. **References:** REF-002, REF-030, REF-034, REF-041, REF-021.
**Controls:** Catchment graph, base level, sediment and receiving water. **Stage:** L3 framework; L8 flows/deltas.
**Failure to catch:** Each district routes independently and major rivers fail to connect.

### D11 — Mountain-front piedmont and apron

Relief decays from range fronts into dissected slopes and locally depositional lowland.

**Ingredients:** L02, L13, L17, L18. **References:** REF-004, REF-016, REF-021, REF-036.
**Controls:** Authored foothill membership, material and sediment supply. **Stage:** L3 core; transport detail L8.
**Failure to catch:** A uniform collar overrides authored hill extent or blocks valley exits.

### D12 — Intermontane valley/foreland basin

Comparatively quiet connected floor framed by larger relief.

**Ingredients:** L16, L13, L19, L17. **References:** REF-003, REF-004, REF-015, REF-031.
**Controls:** Floor outlet, sediment thickness and bounding structure. **Stage:** L3/L8.
**Failure to catch:** Floor deposition reverses the intended gradient or fills protected passes.

### D13 — Lake-rich glacial lowland mosaic

Many separate basins and gently varying surfaces alongside incised river corridors.

**Ingredients:** L24, L25, L36, L19. **References:** REF-026, REF-029, REF-041.
**Controls:** Water identities and inherited relief; exact ice history provisional. **Stage:** L3 identities; cold proxy only; L8 beds.
**Failure to catch:** Priority filling removes every lake, or random pits create unapproved water bodies.

### D14 — Rocky lake-studded shield/upland analogue

Exposed irregular upland relief, lakes and narrow connections distinct from a smooth depositional plain.

**Ingredients:** L02, L08, L24, L25. **References:** REF-015, REF-026, REF-029.
**Controls:** Bedrock structure and past glacial modification where supported. **Stage:** L3 morphology; geological label conditional.
**Failure to catch:** Treat all lake country as identical hummock noise or infer crust age from appearance.

### D15 — Mountain fjord coast

High dissected land continues into branching marine troughs with thresholds.

**Ingredients:** L01, L26, L27, L31, B19. **References:** REF-015, REF-018, REF-034, REF-039.
**Controls:** Authored inlets, cold history, bedrock and marine connectivity. **Stage:** L3/R29 proxies; L4 exchange.
**Failure to catch:** Fjords become sealed lakes, or their sills become watertight barriers.

### D16 — Rocky coastal-range/headland mosaic

Headlands, bays, coastal slopes, offshore land and local lowlands align with inland structure.

**Ingredients:** L01, L27, L28, L29, L21. **References:** REF-014, REF-015, REF-027, REF-031, REF-040, REF-012.
**Controls:** Coast authority, material and relative sea level. **Stage:** L3; wave/storm reworking later.
**Failure to catch:** Every coastal pixel gets the same cliff or shelf band.

### D17 — Lowland river-mouth and lake-margin district

Quiet receiving terrain interrupted by water bodies, estuaries or eligible deltas.

**Ingredients:** L18, L19, L20, L21, L25. **References:** REF-016, REF-029, REF-034, REF-036, REF-041.
**Controls:** Body identity, sediment, tides/waves and levels. **Stage:** L3 identity; L4/L8/L9 form selection.
**Failure to catch:** Marine and freshwater processes mixed, or every mouth rendered as a delta.

### D18 — Asymmetric continental-island highlands

A long off-centre divide produces narrow steep-side and broad gentle-side approaches.

**Ingredients:** L30, L02, L06, L07, L13, L27. **References:** REF-028, REF-027.
**Controls:** Approved island outline and structural spine. **Stage:** L3; climate contrasts deferred.
**Failure to catch:** A centred cone or symmetric mountain strip replaces the observed asymmetry.

### D19 — Volcanic-edifice district

One or several constructional edifices with radial/structural flanks, erosion and optional submarine continuation.

**Ingredients:** L09, L10, L12, L13, B18, B07. **References:** REF-022, REF-031, REF-040, REF-014.
**Controls:** Approved volcanism, event order and material stability. **Stage:** L2/L3; detailed Titha geometry reserved.
**Failure to catch:** Every volcano gets identical spokes, or marine flanks are disconnected from the island.

### D20 — Rift-volcanic plateau with ice/coast overprints

Iceland-style combination of constructional upland, rift structure, ice areas and dissected coast.

**Ingredients:** L06, L11, L12, L31, L32, L35. **References:** REF-015, REF-025, REF-039.
**Controls:** Approved ridge/plume setting plus separate climate/ice conditions. **Stage:** Conditional compound template; fine details need stronger reference.
**Failure to catch:** Treating Iceland as one volcano, or inferring fissure/ice history from its small map symbol.

### D21 — Ice-sheet surface and outlet system

Smooth broad upper surface funnels into more confined outlet zones.

**Ingredients:** L32, L34, L31. **References:** REF-018, REF-019, REF-039.
**Controls:** Ice/bed separation, grounding state, material and mass balance. **Stage:** Separate ice field; no alteration of standing polar rulings.
**Failure to catch:** Smoothing the bed until it looks like the ice surface.

### D22 — Buried basin with rugged marginal bed

Low bed interior or troughs lie behind rugged bed margins beneath an independent ice cover.

**Ingredients:** L33, L01, L15, B19. **References:** REF-017, REF-019.
**Controls:** Bed structure, ice loading and possible overdeepening. **Stage:** Bed-domain template; current model field semantics require explicit integration.
**Failure to catch:** Turning blue below-sea-level bed into open ocean or assuming instantaneous deglaciation.

### D23 — Broad shelf and bank sea

Variable-width shallows, banks, shelf basins and deeper through-routes.

**Ingredients:** B01, B02, B03, B19, B23. **References:** REF-005, REF-009, REF-010, REF-015, REF-025, REF-037.
**Controls:** Coast, shelf geometry, sill controls and material. **Stage:** R30 core geometry; special processes conditional.
**Failure to catch:** Flat shelf terrace closes the deep route or creates a uniform coastal halo.

### D24 — Canyoned continental margin

Branching heads and gullies feed a few larger slope canyons between persistent divides.

**Ingredients:** B01, B03, B04, B05, B07. **References:** REF-005, REF-010, REF-022.
**Controls:** Margin structure and marine sediment sources/routes. **Stage:** R29/R30 margin proof.
**Failure to catch:** Terrestrial fill/rainfall assumptions erase basins or produce arbitrary scratches.

### D25 — Channel-fan depositional apron

Confined channels grade into levees, lobes, aprons and quieter receiving floor.

**Ingredients:** B05, B06, B07, B08. **References:** REF-005, REF-010, REF-022.
**Controls:** Solid sediment budget, accommodation and event order. **Stage:** R29/R30 margin proof; physical transport separately validated.
**Failure to catch:** Budget balances but deposits block the channel or fail to bury older relief.

### D26 — Quiet abyssal sediment plain

Broad subdued floor with sparse exposed highs and transitions to rough basement.

**Ingredients:** B08, B09, B17. **References:** REF-006, REF-008, REF-010, REF-024, REF-025.
**Controls:** Sediment cover and basin structure. **Stage:** R30 core.
**Failure to catch:** Texture goals eliminate the quietest province.

### D27 — Spreading ridge and fracture-zone province

Coherent segmented axis, offsets and flank fabric extend across multiple tiles.

**Ingredients:** B09, B10, B11, B12. **References:** REF-006, REF-008, REF-024, REF-025.
**Controls:** Adopted spreading style, structure and sediment history. **Stage:** R29/R30 ridge proof.
**Failure to catch:** Independent tiles, literal sine waves or one profile for every spreading regime.

### D28 — Trench and forearc margin

Long asymmetric trough and eligible adjacent ridges/basins.

**Ingredients:** B13, B14, B15, B03. **References:** REF-008, REF-024, REF-034.
**Controls:** Reconciled subduction setting and depth targets. **Stage:** Conditional geography; close reference gap.
**Failure to catch:** Trench is placed for numerical depth extrema instead of tectonic consistency.

### D29 — Submerged plateau/rise and bounding basins

Broad elevated submarine province with coherent margins and adjacent deep routes.

**Ingredients:** B16, B03, B08. **References:** REF-006, REF-009, REF-025, REF-037.
**Controls:** Crust type, construction/subsidence and exchange context. **Stage:** L2 registry then L3.
**Failure to catch:** Every high becomes a cone or a shelf glued to the nearest coast.

### D30 — Seamount chain and whole island foundations

Unequal edifices, gaps, asymmetrical flanks and debris aprons on a deeper background.

**Ingredients:** B17, B18, B07, B08. **References:** REF-006, REF-022, REF-033.
**Controls:** Approved track/edifice history and authored islands. **Stage:** R30 conditional; Titha detail reserved.
**Failure to catch:** Chain drawn as evenly spaced identical cones or new islands emerge unintentionally.

### D31 — Polar ridge-basin-sill complex

Shelves and separated deep basins join through sills and ridge-controlled pathways.

**Ingredients:** B01, B16, B19, B20, B08. **References:** REF-007, REF-009, REF-025, REF-037, REF-039.
**Controls:** Polar metric, complete cap coverage and exchange controls. **Stage:** R30 core geometry; glacial additions conditional.
**Failure to catch:** Last-row stretching, omitted cap area or isolated basins in the circulation grid.

### D32 — Topographically steered exchange corridor

A coastal/shelf-edge deep route and gates organize desired flow beside basins and plateaus.

**Ingredients:** B01, B02, B03, B16, B19. **References:** REF-009, REF-025, REF-037.
**Controls:** Wetted width, sill, cross-section, rotation and actual L4 circulation. **Stage:** R30 northern intent; validate at L4.
**Failure to catch:** Bed appearance is called proof of warm inflow, or the gate becomes a wall.

### D33 — Bottom-current drift/bedform province

Directional depositional or scoured relief organized along bottom-flow pathways.

**Ingredients:** B21, B22. **References:** REF-009, REF-033, REF-037.
**Controls:** Flow stress/direction, grain properties and sediment supply. **Stage:** Conditional later; arrow maps are context only.
**Failure to catch:** Slope-down transport is used for every current-driven feature.

### D34 — Deforming sediment/salt minibasin slope

Local highs and basins redirect channels within an otherwise different margin.

**Ingredients:** B24, B03, B04, B07. **References:** REF-010.
**Controls:** Buried evaporites/deformation must be independently authorized. **Stage:** Conditional; causal interpretation not measured from image.
**Failure to catch:** Gulf-like roughness is copied globally without its substrate.

### D35 — Glacial trough-mouth depositional margin

An ice-carved shelf route connects to eligible offshore sediment accumulations.

**Ingredients:** B19, B20, B05, B06. **References:** REF-007, REF-039.
**Controls:** Ice history, shelf form and sediment source. **Stage:** Conditional later; detailed fan evidence weak.
**Failure to catch:** Every polar trough gets a fan regardless of sediment or shelf geometry.

### D36 — Carbonate bank and reef-associated complex

Broad banks and localized rims/patches/lagoon-like depressions where supported.

**Ingredients:** B02, B23, L29. **References:** REF-010.
**Controls:** Chemistry, material, light, turbidity and water conditions. **Stage:** Conditional; no species/ecology commitments.
**Failure to catch:** Warm shallow water alone is treated as sufficient for reef construction.

## Regional combinations: variety across neighbouring districts

| Example | District combination | What to borrow | Limit |
|---|---|---|---|
| **C01 — Alps and foreland** (REF-004, REF-015) | D01, D11, D12, D10 | A curved range, foothills and quiet receiving floor form one connected drainage system | Not every steep valley is glacial; amplitudes still come from Cearoi's approved anchors |
| **C02 — Himalaya–plateau–foreland** (REF-020, REF-021) | D02, D08, D10, D11 | Contrast a high hinterland with a strong mountain front and a lower receiving basin | Use the exaggerated illustration for composition and the neutral relief for corroboration |
| **C03 — Madagascar-style asymmetric island** (REF-028) | D18, D05, D08, D09, D16 | Keep an off-centre spine, unequal coastal lowlands and unequal drainage-side lengths | The map supports asymmetry; wet/dry sides and fine weathering await climate/material evidence |
| **C04 — Iceland-style compound island** (REF-015, REF-025, REF-039) | D20, D21, D15, D23, D27 | Treat rift/volcanic construction, ice, carved margins and the surrounding ridge as compatible layers | Folder coverage is overview-only; fissures, lava fronts and outwash details need dedicated references before calibration |
| **C05 — Greenland bed–ice–fjord system** (REF-017, REF-018, REF-019, REF-039) | D22, D21, D15, D23, D31 | One place has different valid bed, ice-surface and marine-margin district descriptions | Never sum or substitute these fields indiscriminately; exposed-bed rendering is not future coastline |
| **C06 — Andean continental mosaic** (REF-034) | D03, D08, D10, D05, D15, D17 | A long edge cordillera coexists with plateau segments, giant lowland drainage, older-looking uplands and a dissected southern coast | Climate and geology are not uniquely diagnosed from the green/brown palette |
| **C07 — African plateau–basin–rift mosaic** (REF-001, REF-002, REF-030, REF-035) | D05, D07, D08, D10, D03 | Large uplands and basin drainage are interrupted by isolated massifs and a rift/lake corridor | No blanket desert texture; exact tectonic origin and surface material require separate inputs |
| **C08 — European multi-basin/peninsula mosaic** (REF-012, REF-013, REF-015) | D01, D04, D08, D09, D12, D14, D15, D16, D23 | Many different mountain styles coexist with extensive lowlands, lake country, peninsulas and enclosed seas | Use the labelled physical map to check illustrative maps; political borders do not define districts |
| **C09 — Washington/Oregon district contrast** (REF-031, REF-040) | D01, D08, D09, D12, D16, D19 | Alpine ranges, volcanic peaks, quiet valleys, plateaus and a complex coast fit within one regional sheet | Districts are not synonymous with whole states or generic elevation bands |
| **C10 — Norwegian/northern Atlantic exchange setting** (REF-009, REF-025, REF-037) | D23, D29, D31, D32 | Depth routes, shelves, plateaus, basins and gates should be assessed together with currents | Earth arrows illustrate the mechanism; Cearoi L4 must demonstrate its own intended warm route |
| **C11 — Hawaiian edifice-to-abyss system** (REF-022) | D19, D24, D25, D26, D30 | Each island is the top of a larger asymmetric submarine mountain with sediment/collapse history | Do not assign that exact history to Titha or proliferate hotspots |
| **C12 — United States continental contrast** (REF-041) | D01, D03, D04, D06, D08, D09, D10, D13, D17, D19 | Continental variety includes quiet expanses and systematic transitions, not only high-detail patches | Separate inset geography and do not derive district quotas from how often a reference is repeated |

## Robustness and variety checks

T01–T09 map to the existing six land cases and three marine proofs; they are not additional runs. T10–T18 are proposed focused checks or later review cases. No numerical model test was run for this catalogue.

| ID / check | Districts | Relation to current plan | Success criterion |
|---|---|---|---|
| T01 — Alpine network hierarchy | D01 | R29 alpine case | Connected main crests, branching tributaries, quiet trunk floors and preserved named crest controls |
| T02 — Folded structure and drainage | D04 | R29 folded-trellis case | Parallel curved ridges and selective connected water gaps; no grid-aligned replacement fabric |
| T03 — Plateau dissection | D08 | R29 plateau-edge case | Incision articulates the edge while leaving recognizable quiet interior remnants |
| T04 — Subtle plains detail | D09 | R29 quiet-plain case | Continuous low-amplitude drainage without mountain texture or complete flattening |
| T05 — Volcanic identity | D19 | R29 volcanic-cone case | Irregular radial/structural flanks retain edifice identity and authorized magnitude |
| T06 — Large-water-body margins | D13, D16, D17 | R29 lake/coastal case | Correct marine/freshwater identity, protected shore, legal ports and stable small connections |
| T07 — Minith and exchange gates | D23, D32 | R29/R30 real-control marine P1 | Effective width, sill and cross-section survive every consuming grid; no false diagonal connection |
| T08 — Shelf–canyon–fan continuity | D24, D25, D26 | R29/R30 synthetic marine P2 | Connected sediment route and eligible deposits coexist with genuine basins and quiet floors |
| T09 — Ridge–transform–abyss continuity | D27, D26 | R29/R30 synthetic marine P3 | Ridge segmentation, offsets, flank fabric and burial remain coherent across seams |
| T10 — Off-centre island asymmetry | D18 | Optional catalogue regression | Unequal slopes, coastal-lowland widths and drainage-side lengths survive smoothing/refinement |
| T11 — Compound volcanic/glacial island | D20, D21, D15 | Optional later geology/ice case | Independent construction, ice and erosion histories combine without one overwriting all others |
| T12 — Bed/ice/water semantic separation | D21, D22, D31 | Proposed contract fixture | Bed, thickness, ice surface, grounding and marine mask stay distinct; grounded relation checked only where valid |
| T13 — Continental district continuity | D03, D05, D09, D10 | Later mosaic review | Large trunks cross district boundaries correctly and quiet regions retain their role at overview scale |
| T14 — Sharp and gradual district boundaries | D04, D08, D11, D16 | Proposed seam fixture | Real scarps may remain sharp; arbitrary recipe borders do not create steps or stop streams |
| T15 — Metric and scale robustness | D15, D23, D27, D31 | Use existing polar/shared-boundary gates | Physical dimensions survive latitude, rotation, wrap and downsampling; unresolved features are declared |
| T16 — Material/process eligibility | D20, D33, D34, D35, D36 | Optional conditional-family check | No salt, reef, ice-history or current-driven process is silently enabled from visual resemblance alone |
| T17 — Reference-artifact rejection | D01, D09, D26, D27 | Review gate across existing cases | Watermarks, labels, DEM survey seams, contour bands and political borders do not become terrain |
| T18 — Within-class diversity and quiet controls | D01, D05, D08, D09, D26 | Review gate; bounded variants only | Candidates differ through structure and parameters while retaining class identity; roughness is not maximized |

## Image-by-image reference register

All 41 images were visually inspected in labelled contact sheets; selected originals were inspected more closely, with earlier reviews retained. The source images are unchanged. The inventory records native sizes and hashes; IDs are fixed for this catalogue and future additions should append. REF-041 was recovered by the long-path-safe inventory check, preventing a Windows filename-length omission.

### REF-001 — Africa overview with adjacent oceans

[1000_F_908216026_53eA2E1Y9M8KmbGAFIB4kY1kbmQAVUUj-583346153.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/1000_F_908216026_53eA2E1Y9M8KmbGAFIB4kY1kbmQAVUUj-583346153.jpg>)
**Kind:** stylized relief; 1000×1000 px.
**Use:** Plateau interiors, isolated uplands, rift/lake belt, broad basins and continental-margin contrast. **Districts:** D05, D07, D08, D10, D29.
**Caution:** Stock illustration; colour and dramatic relief are not measurements.

### REF-002 — Central/eastern Africa drainage relief

[4634cbb5eec42e88fe616a261ffa4d83-127144317.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/4634cbb5eec42e88fe616a261ffa4d83-127144317.jpg>)
**Kind:** regional relief; 600×315 px.
**Use:** Dense branching basin drainage beside a much rougher eastern highland/lake belt. **Districts:** D05, D07, D10.
**Caution:** White river strokes are cartographic lines; do not carve their display width.

### REF-003 — Reno raised-relief map

[8c3e0d89a36ab0bfa83b591aa92e8195-3906124036.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/8c3e0d89a36ab0bfa83b591aa92e8195-3906124036.jpg>)
**Kind:** photographed physical map; 735×512 px.
**Use:** Elongated ranges, quieter intervening basins, mountain fronts and a large lake. **Districts:** D06, D11, D12.
**Caution:** Perspective, lighting and physical-model exaggeration obscure actual gradients.

### REF-004 — Alps and Po foreland

[alps-mountain-range-3d-render-topographic-map-neutral-frank-ramspott-1471623316.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/alps-mountain-range-3d-render-topographic-map-neutral-frank-ramspott-1471623316.jpg>)
**Kind:** regional relief; 900×599 px.
**Use:** Interlocking crests and tributaries contrast with a broad quiet foreland; curved range continuity. **Districts:** D01, D11, D12.
**Caution:** Rendered shading amplifies slopes; alpine appearance alone does not prove every valley is glacial.

### REF-005 — Monterey Bay canyons

[Bathymetric 1.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/Bathymetric 1.jpg>)
**Kind:** bathymetric map; 474×406 px; earlier ID BREF-01.
**Use:** Shelf-connected canyon heads, tributary junctions, a main trunk and intercanyon divides. **Districts:** D23, D24, D25.
**Caution:** Small map supports network form better than cross-section dimensions.

### REF-006 — Southwest Indian/Southern Ocean

[bathymetry 2.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/bathymetry 2.jpg>)
**Kind:** bathymetric map; 474×453 px; earlier ID BREF-02.
**Use:** Segmented ridges, fracture trends, plateaus/rises, isolated highs and broad basins. **Districts:** D26, D27, D29, D30.
**Caution:** Annotation lines are not relief; spreading rate and crustal age need independent evidence.

### REF-007 — Arctic ocean floor

[bathymetry 3.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/bathymetry 3.jpg>)
**Kind:** bathymetric map; 474×355 px; earlier ID BREF-03.
**Use:** Large shelves and deep basins separated by coherent ridges in polar geometry. **Districts:** D23, D29, D31.
**Caution:** Polar view is not a rectangular distance grid; glacial history is not implied everywhere.

### REF-008 — Global topography and bathymetry

[bathymetry and topo global.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/bathymetry and topo global.jpg>)
**Kind:** global relief; 640×422 px; earlier ID BREF-04.
**Use:** Continuity of ocean ridges, continents, deep basins and major mountain belts. **Districts:** D03, D09, D26, D27.
**Caution:** Small overview cannot supply local roughness amplitudes; ETOPO attribution is visible but no DEM was extracted.

### REF-009 — Norwegian Sea depth and currents

[Bathymetry-and-main-currents-in-the-northern-Norwegian-Sea-Red-arrows-represent-the-420597630.png](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/Bathymetry-and-main-currents-in-the-northern-Norwegian-Sea-Red-arrows-represent-the-420597630.png>)
**Kind:** scientific schematic; 850×759 px; earlier ID BREF-09.
**Use:** Coastal and shelf-edge routes, offshore branches, basin recirculation and plateau edges shown together. **Districts:** D23, D29, D31, D32.
**Caution:** Arrows are an interpreted flow overlay; do not transfer their directions to Cearoi.

### REF-010 — Gulf of Mexico/Florida/Bahamas/Cuba

[carribean bathy and topo.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/carribean bathy and topo.jpg>)
**Kind:** bathymetric relief; 474×315 px; earlier ID BREF-05.
**Use:** Broad banks, steep margins, a quiet deep floor and localized rough slope provinces. **Districts:** D23, D24, D25, D26, D34, D36.
**Caution:** Salt deformation and carbonate construction are contextual interpretations, not derivable from colour.

### REF-011 — Alabama-named terrain illustration

[comprehensive-alabama-rivers-shaded-relief-indepth-exploration-explore-370982632-2775876907.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/comprehensive-alabama-rivers-shaded-relief-indepth-exploration-explore-370982632-2775876907.jpg>)
**Kind:** stylized relief; 992×661 px.
**Use:** Feathered plateau margins, connected branching incision and quiet upland remnants. **Districts:** D08, D10.
**Caution:** Filename is not geographic proof; use illustrated morphology rather than literal Alabama placement.

### REF-012 — Oblique Europe illustration

[d-topographical-map-europe-highlighting-its-diverse-geography-terrain-356404206-1879215003.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/d-topographical-map-europe-highlighting-its-diverse-geography-terrain-356404206-1879215003.jpg>)
**Kind:** stylized relief; 1600×987 px.
**Use:** Continental mosaic, narrow mountain belts, peninsulas, islands and marginal seas. **Districts:** D01, D09, D16, D23.
**Caution:** Perspective and apparently generalized terrain make fine structure and positions unreliable.

### REF-013 — Europe illustrated physical map

[detailed-topographic-map-europe-showing-mountains-rivers-land-elevation-explore-diverse-geography-vibrant-401741295-3891589721.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/detailed-topographic-map-europe-showing-mountains-rivers-land-elevation-explore-diverse-geography-vibrant-401741295-3891589721.jpg>)
**Kind:** stylized relief; 800×560 px.
**Use:** Broad lowlands, curved southern mountain belts, peninsulas and separated basins. **Districts:** D01, D02, D09, D12, D16.
**Caution:** Illustrative geography and colours need corroboration from the more detailed Europe map.

### REF-014 — Unidentified island/relief illustration

[detailed-topographic-map-showing-elevation-terrain-island-with-shaded-relief-contour_1143726-267-2990905650.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/detailed-topographic-map-showing-elevation-terrain-island-with-shaded-relief-contour_1143726-267-2990905650.jpg>)
**Kind:** stylized relief; 626×626 px.
**Use:** Ridge spines, fluted slopes, saddles, narrow water passages and offshore shoulders. **Districts:** D01, D16, D19.
**Caution:** Terraced-looking contour bands and repeated peak shapes may be drawing artifacts.

### REF-015 — Detailed Europe physical map

[europe-physical-115690505.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/europe-physical-115690505.jpg>)
**Kind:** labelled physical map; 3584×2360 px.
**Use:** Alpine arcs, Iberian plateaus, eastern plains, Scandinavian mountain/lake contrast, Mediterranean islands and Iceland. **Districts:** D01, D04, D08, D09, D12, D14, D15, D16, D20, D23.
**Caution:** Labels and tint complicate texture analysis; Iceland is a small regional view rather than a dedicated detail map.

### REF-016 — Georgia relief

[georgia-topographic-map-5079627.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/georgia-topographic-map-5079627.jpg>)
**Kind:** regional relief; 1330×1575 px.
**Use:** Ridge-and-valley terrain grades into dissected uplands and a gently veined coastal plain. **Districts:** D04, D05, D09, D11, D17.
**Caution:** Tinted lowlands are not evidence of absent drainage or a particular soil/biome.

### REF-017 — Greenland bed beneath ice, oblique

[Greenland topo below icesheet.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/Greenland topo below icesheet.jpg>)
**Kind:** bed relief; 2560×1358 px.
**Use:** Rugged marginal bed surrounds a broad lower interior; bed routes continue toward the coast. **Districts:** D22, D15.
**Caution:** Removing the ice in a visualization is not an equilibrated future ice-free coastline.

### REF-018 — Greenland ice-surface contour map

[greenland with ice sheet.png](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/greenland with ice sheet.png>)
**Kind:** ice-surface map; 510×625 px.
**Use:** A smooth broad ice dome contrasts with exposed jagged margins and coastal inlets. **Districts:** D21, D15.
**Caution:** Ice-surface contours must not replace bed topography.

### REF-019 — Greenland bed and ice-thickness panels

[Greenland-maps-showing-a-land-topography-and-b-ice-bed-thickness-Morlighem-2017-2875920933.png](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/Greenland-maps-showing-a-land-topography-and-b-ice-bed-thickness-Morlighem-2017-2875920933.png>)
**Kind:** scientific map; 850×731 px.
**Use:** Panel a is bed elevation; panel b is ice thickness; their patterns are clearly different. **Districts:** D21, D22, D15.
**Caution:** Despite ambiguous filename wording, panel b is not surface elevation or bed elevation.

### REF-020 — Himalayas oblique illustration

[Himalayas.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/Himalayas.jpg>)
**Kind:** stylized relief; 1000×667 px.
**Use:** A major arcuate mountain front, higher hinterland and a broad lowland foreground. **Districts:** D02, D08, D10.
**Caution:** Strong artistic exaggeration; use the India relief map to corroborate broad structure.

### REF-021 — India/Himalaya/Tibetan region relief

[india-topographic-map-horizontal-3d-render-neutral-1031554666.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/india-topographic-map-horizontal-3d-render-neutral-1031554666.jpg>)
**Kind:** regional relief; 1024×681 px.
**Use:** Collision front, dissected high hinterland, quiet foreland, peninsular plateau and coastal escarpments. **Districts:** D02, D08, D10, D11, D16.
**Caution:** Render supports relative relief and adjacency, not direct height calibration.

### REF-022 — Hawaiian islands and submarine flanks

[island topo and bathy.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/island topo and bathy.jpg>)
**Kind:** bathymetric relief; 1300×1093 px; earlier ID BREF-06.
**Use:** Complete island edifices, offshore highs, asymmetric flanks and labelled slide/slump/debris forms. **Districts:** D19, D24, D25, D30.
**Caution:** Survey blocks, tracks and watermarks are not geomorphology; Titha layout stays reserved.

### REF-023 — Kansas relief

[kansas-topographic-map-476027560.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/kansas-topographic-map-476027560.jpg>)
**Kind:** regional relief; 1820×1155 px.
**Use:** Low-relief plains still contain drainage veining, broad divides and district-scale contrast. **Districts:** D09, D10.
**Caution:** Colour span does not mean Alpine relief; retain quiet controls.

### REF-024 — Global ocean-floor overview

[nathymetry global.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/nathymetry global.jpg>)
**Kind:** global relief; 474×267 px; earlier ID BREF-07.
**Use:** Long spreading systems and basin-scale contrasts remain visible without close detail. **Districts:** D26, D27, D29.
**Caution:** Local channels, bedforms and exact depths unresolved.

### REF-025 — North Atlantic globe relief

[North-Atlantic-Bathymetry-Topography-map-Etopo2-NOOA-with-location-of-the-Grand-611351650.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/North-Atlantic-Bathymetry-Topography-map-Etopo2-NOOA-with-location-of-the-Grand-611351650.jpg>)
**Kind:** regional ocean relief; 850×555 px; earlier ID BREF-10.
**Use:** Basin-wide ridge/fracture fabric, continental shelves, margins and northern connecting highs. **Districts:** D23, D26, D27, D29, D31.
**Caution:** Globe perspective distorts lengths; relief exaggeration/source artifacts need filtering.

### REF-026 — Minnesota relief

[OIP-1308040132.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/OIP-1308040132.jpg>)
**Kind:** regional relief; 474×485 px.
**Use:** Large and small lakes, comparatively gentle surfaces, regional uplands and incised river corridors. **Districts:** D13, D14, D10.
**Caution:** Lake fields do not identify each hollow as a kettle; ice history remains a separate inference.

### REF-027 — Unidentified coastal peninsula

[OIP-1839963570.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/OIP-1839963570.jpg>)
**Kind:** stylized relief; 474×266 px.
**Use:** A curved coastal range, headlands, an embayment, offshore islands and asymmetric lowland widths. **Districts:** D16, D18, D23.
**Caution:** No reliable place label; do not identify it as Florida or copy its literal geometry.

### REF-028 — Madagascar elevation map

[OIP-22976488.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/OIP-22976488.jpg>)
**Kind:** labelled physical map; 474×754 px.
**Use:** Long off-centre highlands, a narrower eastern coastal strip and broader western lowlands. **Districts:** D18, D05, D08, D09.
**Caution:** Green is an elevation class here, not automatically rainforest; fine lavaka gullies are not resolved.

### REF-029 — Wisconsin relief

[OIP-66869478.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/OIP-66869478.jpg>)
**Kind:** regional relief; 474×485 px.
**Use:** Strong contrast between deeply dissected southwestern country, gentler lake country and Great Lakes margins. **Districts:** D05, D13, D14, D17.
**Caution:** Specific glacial landforms need independent geology; state boundaries are not district boundaries.

### REF-030 — Africa labelled physical overview

[OIP-940221528.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/OIP-940221528.jpg>)
**Kind:** labelled physical map; 474×504 px.
**Use:** Continental river/lake networks, elevated regions, isolated massifs and coastal lowlands. **Districts:** D05, D07, D08, D10.
**Caution:** Small scale supports province adjacency, not detailed surface texture.

### REF-031 — Oregon relief

[oregon-topographic-map-2125286703.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/oregon-topographic-map-2125286703.jpg>)
**Kind:** regional relief; 1680×1260 px.
**Use:** Coastal mountains, a quieter longitudinal valley, volcanic peaks, plateaus and dissected interior basins. **Districts:** D01, D06, D08, D12, D19, D16.
**Caution:** Do not give the whole state one mountainous or arid recipe.

### REF-032 — Pennsylvania relief

[pennsylvania-topographic-map-1035363651.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/pennsylvania-topographic-map-1035363651.jpg>)
**Kind:** regional relief; 1750×1190 px.
**Use:** Long curved parallel ridges, longitudinal valleys, selective cross-ridge gaps and dissected plateau country. **Districts:** D04, D05, D08.
**Caution:** A direction field is needed; generic dendritic noise cannot reproduce trellis organization.

### REF-033 — Labelled oblique shore bathymetry

[shore bathymetry with labels.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/shore bathymetry with labels.jpg>)
**Kind:** bathymetric illustration; 474×190 px; earlier ID BREF-08.
**Use:** Seamount-like highs, a channel, linear ridge and labelled ripple field. **Districts:** D23, D24, D30, D33.
**Caution:** Features have different mechanisms and scales; tiny ripples cannot be enlarged into kilometre waves.

### REF-034 — South America relief with rivers

[south_america_satellite_map-22278725.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/south_america_satellite_map-22278725.jpg>)
**Kind:** continental relief; 3000×4012 px.
**Use:** Long western cordillera, plateau segments, huge branching lowland basins, eastern uplands and dissected southern coasts. **Districts:** D03, D05, D08, D10, D15, D17.
**Caution:** Vegetation colour and snow tint do not quantify relief or establish Cearoi climate.

### REF-035 — Northern Africa printed physical map

[srvr-2165942589.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/srvr-2165942589.jpg>)
**Kind:** labelled physical map; 1536×1015 px.
**Use:** Atlas belt, Saharan massifs/plateaus, basin lowlands, Nile corridor and eastern rift/highland structure. **Districts:** D03, D05, D07, D08, D10.
**Caution:** Map can support broad desert-region relief but not dune spacing, rock type or current erosion rate.

### REF-036 — Texas relief

[texas-topographic-map-3162884346.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/texas-topographic-map-3162884346.jpg>)
**Kind:** regional relief; 1470×1435 px.
**Use:** Western mountains, plateau/scarp transitions, veined interior plains and coastal lowlands. **Districts:** D06, D08, D09, D11, D17.
**Caution:** Aridity-dependent textures remain a later climate-stage choice in Cearoi.

### REF-037 — NE Atlantic and North Sea relief

[The-general-bathymetry-of-the-North-East-Atlantic-Ocean-including-the-North-Sea-Seep-4230935988.png](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/The-general-bathymetry-of-the-North-East-Atlantic-Ocean-including-the-North-Sea-Seep-4230935988.png>)
**Kind:** bathymetric relief; 566×407 px; earlier ID BREF-11.
**Use:** Broad shallow shelf with deeper routes, a pronounced shelf edge and adjacent oceanic relief. **Districts:** D23, D29, D31, D32.
**Caution:** Small labelled sites/abbreviations lack their source caption; do not invent their meaning.

### REF-038 — Unidentified ridge/valley illustration

[topographic-map-highlighting-mountain-ranges-valleys-elevation-contours_1314467-218888.avif](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/topographic-map-highlighting-mountain-ranges-valleys-elevation-contours_1314467-218888.avif>)
**Kind:** stylized relief; 2000×1999 px.
**Use:** Long aligned ridges, fluted sides, longitudinal troughs and cross-cutting gaps. **Districts:** D04, D01.
**Caution:** Text and geometries are illustrative; use Pennsylvania as the stronger structural analogue.

### REF-039 — Greenland surface topography and surrounding bathymetry

[Topographic-map-of-Greenland-and-the-bathymetry-of-the-surrounding-ocean-The-dashed-box-1397794201.png](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/Topographic-map-of-Greenland-and-the-bathymetry-of-the-surrounding-ocean-The-dashed-box-1397794201.png>)
**Kind:** scientific map; 850×577 px.
**Use:** Smooth ice-covered interior, rugged fjord margins, shelf routes and adjacent deep ocean. **Districts:** D21, D15, D23, D31.
**Caution:** Mixed surface/bed domains require an explicit mask; coloured profiles/boxes are annotations.

### REF-040 — Washington relief

[washington-topographic-map-1302098401.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/washington-topographic-map-1302098401.jpg>)
**Kind:** regional relief; 1750×1190 px.
**Use:** Alpine ranges, volcanic edifices, dissected plateau edges, broad quiet interiors and a complex coastal sound. **Districts:** D01, D08, D09, D13, D16, D19.
**Caution:** Relict channels are visible candidates, but their flood history is not encoded by relief alone.

### REF-041 — United States national relief

[united-states-of-america-detailed-3d-rendering-of-a-shaded-relief-map-with-rivers-and-lakes-colored-by-elevation-created-with-satellite-data-2PMPNYK-4090093884.jpg](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/united-states-of-america-detailed-3d-rendering-of-a-shaded-relief-map-with-rivers-and-lakes-colored-by-elevation-created-with-satellite-data-2PMPNYK-4090093884.jpg>)
**Kind:** continental relief; 1300×845 px.
**Use:** Cordilleras, basin/range terrain, interior plains, Appalachians, Great Lakes and coastal plains form one mosaic. **Districts:** D01, D03, D04, D06, D08, D09, D10, D13, D17, D19.
**Caution:** Alaska/Hawaii are displaced insets, not neighbouring model tiles; watermarks are not relief.

## Reusable data and provenance

- [Machine-readable feature/district catalogue](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/reference_classification_20260920_01/feature_district_catalogue_v1.json>)
- [Complete image inventory with hashes](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/reference_classification_20260920_01/reference_inventory_v2.json>)
- [Catalogue generator and curated records](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/scripts/build_feature_district_catalogue_20260920_v1.py>)
- [Verification record](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/reference_classification_20260920_01/catalogue_validation_v1.json>)
- Contact sheets: [1](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/reference_classification_20260920_01/contact_01.jpg>), [2](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/reference_classification_20260920_01/contact_02.jpg>), [3](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/reference_classification_20260920_01/contact_03.jpg>), [4](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/reference_classification_20260920_01/contact_04.jpg>), [5](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/reference_classification_20260920_01/contact_05.jpg>), [6](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/reference_classification_20260920_01/contact_06.jpg>), [7](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/reference_classification_20260920_01/contact_07.jpg>), [long-filename supplement](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/reference_classification_20260920_01/contact_supplement_v2.jpg>)

The JSON contains full controls, evidence levels, stage gates, composition examples, check IDs and a district-instance contract. It is a reference library with unplaced templates, not an adopted district mask. Root authority files and production model arrays were not edited.

## Primary scientific context

Most entries derive from the local images. The following sources support process distinctions that cannot safely be inferred from rendered colour and shading. They supplement rather than authenticate the provenance of the supplied images. Marine process sources remain linked beside the relevant explanations in the R30-adopted marine annex.

- **S01** [NPS: Physiographic Provinces](https://www.nps.gov/subjects/geology/physiographic-provinces.htm): District concept based on landform/process/structure relationships rather than political boundaries.
- **S02** [NPS: Valley and Ridge Province](https://home.nps.gov/articles/valleyandridgeprovince.htm): Folded/tilted structural terrain and trellis drainage; L03/L14/D04.
- **S03** [NSIDC: BedMachine Greenland v3 documentation](https://nsidc.org/data/idbmg4/versions/3): Separate bed, surface, ice thickness and masks; cited for the 2017-era fields, not as the current dataset recommendation.
- **S04** [Icelandic Meteorological Office: volcanic systems](https://en.vedur.is/volcanoes/about-volcanoes/): Central volcano and/or fissure-swarm architecture; contextual Iceland template, not a local-image observation.
- **S05** [USGS: subglacial volcanoes in Iceland](https://www.usgs.gov/publications/degassing-and-differentiation-subglacial-volcanoes-iceland): Interaction of volcanic construction with ice; does not establish a Cearoi ice history.
- **S06** [NASA: Madagascar’s Muddy Rivers](https://science.nasa.gov/earth/earth-observatory/madagascars-muddy-rivers/): Highland sediment sources, rivers and lavaka weathering/gully context; fine gullies are not resolved in REF-028.
- **S07** [NPS: Basin and Range versus Colorado Plateau](https://www.nps.gov/para/learn/nature/parashant-a-boundary-between-geologic-provinces.htm): Distinguishes faulted basins/ranges from comparatively coherent uplifted plateau structure.
- **S08** [Icelandic Meteorological Office: rift and volcanic zones](https://www.vedur.is/skjol/01001.pdf): Ridge/extension and plume context for Iceland compound template; not an adopted Cearoi placement.
