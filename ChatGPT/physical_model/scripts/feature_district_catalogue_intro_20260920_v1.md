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

