# Applying the author's terrain/worldbuilding source index

Recorded 10 October 2026 UTC. The supplied [source index](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md>) supplements the [reuse comparison](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/REUSE_AND_SOURCES.md>) and agreed implementation plan. Its references guide experiments; they do not authorize new installations, data adoption or edits to approved features.

The index's opening R138-pending statement is superseded by [R139](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-10-06_R139.md>). The source index is preserved unchanged. The current plan already records R139 and the later R145/R147 qualifications.

## Where the references enter the work

| Index entries | Planned application | Proof needed before reuse |
|---|---|---|
| D1–D8, D11; H3/H4 | Small surveyed terrain/coast/fjord reference windows for the detail and outlet pilots; prefer measured coverage over gap-filled morphology when available | Dataset/version, access terms, survey versus modeled coverage, native spacing, horizontal and vertical reference, crop and resampling recorded. Match physical scale; enlarged pixels are not new terrain detail. |
| D9/D10 | Independent drainage graph, lake/outlet and reach-order analogues | Preserve product-specific license and inferred-discharge limitations. Earth topology/statistics are comparison data, not author rulings or a climate forcing. |
| D12; M6 | Optional geological/lithological context | Author-approved geological interpretation before deriving erodibility. Do not restore the withdrawn erodibility bands by implication. |
| I3/I4; P3 | Authored feature curves and drainage graph before terrain synthesis | Fixed controls survive the entire integrated chain, including glaciation, seam treatment, plains and conditioning. Detect contradictory constraints explicitly; evaluate slopes, receiving datums and outlet topology independently. |
| I2/I5/I6 | Candidate fast visual previews or reconstruction tools | Separate suggested geometry from accepted controls. Learned output requires topology, scale and provenance checks. A photograph reconstruction method does not decode a flat colored map's elevation. No model weights or code adopted. |
| I7; M1/M2 | Explicit interpolation, terrain derivatives and GIS QA adapters | Coordinate/unit fixtures, mask/NoData semantics, pixel-center convention, datum and physical-slope tests. Interpolation is not a drainage guarantee. |
| P1/P2; H2; W1 | Author-facing preview/edit interaction and drainage-first alternatives | Reproducible feature identities and edit diffs; preview/final comparison at physical scale. Noise is detail generation with declared limits, not evidence of physical conservation. |
| P4 | Bounded detail operator on selected regional tiles | Parent structure and locked features survive; halo/seam, resolution and tile-order independence; local drainage unchanged where required. Compare a 5×5 km global window and a 2×2 km priority window, with actual features distinguishable. |
| P5/P7/P10; H1 | Independent routing/erosion baselines and performance alternatives | Known analytic/synthetic cases, water/sediment budgets where applicable, common masks, lakes and fixed outlets. Measure Windows installation, memory and time before choosing a dependency or replacing a working operator. |
| P6 | River-bed/width/flow portrayal after graph acceptance | Bed versus water-surface distinction, falls/reach continuity and stated hydraulic approximation. Do not infer real daily flow from seasonal means. |
| P8/P9 | Optional commercial artist-tool comparisons | Surface exact needed feature, edition/license cost, export constraints, reproducibility and free alternatives before requesting installation. No paid dependency selected. |
| M3–M5; I1 | Optional scene/export adapters after numeric atlas acceptance | Physical scale, quantization, supported dimensions, explicit heights and round-trip tests. Height fields need separate geometry for caves/overhangs. |
| C1–C5/C8 | Seasonal analogue references, climate-scale and uncertainty explanations | Record provenance, period and variable meanings; distinguish Earth observations/reanalysis from Cëaroi forcing. Do not claim that kilometer-scale Earth downscaling transfers unchanged to this world. |
| C6 | Optional dynamical planetary climate benchmark after surface/forcing freeze | Installation/toolchain/license review, measured per-year cost, convergence, budgets and parameter sensitivity. Separate comparison of the visual atlas and physical branch before selecting one. |
| C7; W2–W9 | Worldbuilding explanations and story constraints alongside numerical layers | Keep narrative requirements explicit and queryable. Essays/community advice are not independent scientific validation. Use primary technical sources for numerical decisions. |

These are proposed uses and exit tests, not claims that every indexed publication has been read in full or that its code is available under a reusable license. All index sections were incorporated into this crosswalk. Detailed implementation review remains necessary for the operator actually chosen. No external dataset or third-party terrain code was installed, downloaded into the project or adopted in this step.

## Three immediately relevant technical references

[Hnaidi et al. (2010)](https://perso.liris.cnrs.fr/egalin/Articles/2010-terrain.pdf) attaches height, slope and roughness controls to curves and synthesizes a raster through diffusion and detail generation. It supports a portable control representation. Its treatment of intersecting constraints does not supply author-priority rules; our adapter must report conflicts rather than silently average incompatible approved heights. The original indexed host timed out; the alternate author-hosted PDF was accessible.

[Génevaux et al. (2013)](https://www.cs.purdue.edu/cgvlab/www/resources/papers/Genevaux-ACM_Trans_Graph-2013-Terrain_Generation_Using_Procedural_Models_Based_on_Hydrology.pdf) constructs terrain around drainage and river-mouth constraints. This is a relevant comparison for fixed receiving-water outlets. A procedural plausible network is not proof of conserved runoff or a validated seasonal water model. Our proposed pilot compares it with the current terrain-first approach on the same authored controls and measured costs.

[Grenier et al. (2024)](https://onlinelibrary.wiley.com/doi/full/10.1111/cgf.14992) controls detail through orientation, frequency and amplitude, using terrain/drainage cues. It offers a local refinement comparison, not permission to manufacture unsupported climate resolution. The indexed Eurographics PDF returned 403; the publisher's full text was accessible. No reported paper timing is treated as a benchmark for this machine.

The [GRASS watershed manual](https://grass.osgeo.org/grass85/manuals/r.watershed.html) is a useful independent QA candidate and explicitly discusses internal NoData sinks. It reinforces the requirement to type outside-domain, open water and missing data separately. GRASS has not been installed; use of its algorithm is an evaluation proposal.

## How this changes the implementation sequence

P0 binds exact data, axes, units, masks and explicit geometry; P1 establishes trustworthy bounded execution on a diagnosed host. P2/stage 3 then implements documented portable controls and model operators behind world-specific profiles, with a Cëaroi pilot and an independent second world. The I3/P3 comparisons belong in that pilot, and P4 belongs in the fine-window prototype. Scene exports and a dynamical climate experiment follow their own acceptance and cost comparisons.

The user's chosen outputs remain regional maps, seasons and location/route queries for land, sailing and airship travel. Both visual and physical approaches must be presented with costs before choosing. The source index strengthens that comparison; it does not change these requirements or close any outstanding scientific gate.
