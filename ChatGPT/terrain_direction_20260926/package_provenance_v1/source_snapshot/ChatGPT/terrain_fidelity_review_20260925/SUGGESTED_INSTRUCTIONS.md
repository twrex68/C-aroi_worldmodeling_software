# Suggested standing instructions for terrain and river fidelity

Proposal for the author and integrator, 2026-09-25. Based on visual review of all 47 topography/bathymetry references and all 9 hydrology references, the completed LP v17 v2 and Ela Tarëm v17 v3 plates, and the refinement work through R99. This is an instruction proposal, not an adoption of terrain or a new author ruling. The accompanying REVIEW.md records the evidence and limitations; REFERENCE_INDEX.md accounts for every image.

**Objective: produce a continuous, physically legible landscape with the references' hierarchy of ridges, valleys, tributaries and trunk rivers, while retaining Cëaroi's authored heights and illiriac sharp relief. Detail must remain convincing at continent, regional and native-pixel scales. Numerical gates and visual acceptance are both required.**

1. **Start from the latest authority and identify the exact build.**

   Read the physical master prompt, latest author rulings, current-state manifest and current terrain dossier. Reconcile stale summaries before selecting inputs. At this review, AGENTS stops at R92, while R93, R94 and the file named `AUTHOR_RULINGS_2026-09-25_R95_R97.md` carry decisions through R99. Record the partition, heights, range types, climate forcing, hydrology, code and protection-set generations actually used. Keep approved, candidate, superseded and in-development states distinct. A newer script is not evidence of a completed or accepted build.

2. **Use each reference for the thing it demonstrates.**

   Use the Alps, India/Himalayan-front, Washington/Oregon and Scandinavia images for landform organization; Pennsylvania for folded ridge-and-valley structure; Kansas, Georgia, Texas and Wisconsin for low-relief drainage and transitions; the hydrology maps for connected basin hierarchy and variation in network density. Use Monterey, the Atlantic, Greenland and island bathymetry for appropriate marine structure. Finished illustrations establish visual intent, not erosion constants or measured heights. Use the existing ETOPO anchors for quantitative comparisons, with the same ground scale, sampling, landform mask and illumination. Do not infer elevation from JPEG brightness, vegetation colour, snow colour or exaggerated shadows.

3. **Build recognizable landforms before tuning texture.**

   Every detailed region must have an intelligible large-scale framework, regional drainage and divides, and smaller tributaries, spurs and slope detail. Preserve quieter floodplains, basin floors, plateau interiors and ice surfaces where appropriate. Increasing roughness everywhere is not the objective. A ridge should separate catchments; a valley should gather them. Fine texture that does neither cannot substitute for missing regional structure.

   Keep the Stage C uplift → Stage D landscape evolution → Stage E glacial sculpture → Stage F lowland integration architecture, with the latest ruled modifications. Use seeded heterogeneity to vary coherent structure; do not use independent pixel noise as the principal terrain generator. Do not replace this architecture with a new general terrain system unless a demonstrated failure requires it.

4. **Give different terrain families different geometry.**

   | Family | Required visual character |
   |---|---|
   | Alpine | Interlocking ridges and spurs, branching valleys, passes and local glacial forms where authorized. |
   | Himalayan/collision | The ruled front and hinterland, pronounced cross-range drainage, large relief and subordinate tributaries. |
   | Andean/cordilleran | A coherent elongated belt with the ruled front, asymmetric flanks where supported, and connected outlets. |
   | Dissected upland | Broad inherited upland remnants divided by nested valleys; avoid a uniform carpet of short parallel scratches. |
   | Fold-and-thrust/trellis | Curving structural ridges, longitudinal valleys and selective transverse gaps; use only where the ruled geology supports it. |
   | Volcanic/lone peaks | Radial drainage organized around the authored summit; vary ravine spacing without duplicating the same starburst. |
   | Rift/plateau | The authored shoulders, floors and scarps; organized tributary incision and preserved plateau remnants. |
   | Fjord/glaciated | Raised upland remnants separated by branching troughs, steep walls, broader floors, cirques and hanging tributaries at resolvable scales. |

   Preserve the ruled per-range types and fronts. Do not treat all Appalachian-like terrain as trellis, all mountains as Himalayan, or all glacial terrain as dense fluvial gullies. Calibrate the families that have not yet passed; three successful mountain windows do not validate every family.

5. **Keep sharp relief and height targets while correcting the cause of artifacts.**

   Retain the current envelopes, lone-summit identities, polar rules, protected features and ruled illiriac treatment. R93 specifically forbids solving the current fix round by increasing family diffusion. Diagnose combing through initiation scale, metric geometry, routing, uplift ramps and boundary conditions. Diagnose rings through the gap-fill membership and transition fields. Do not conceal defects with broad smoothing, clipped summits, stronger shadows or extra noise. After every rescale, ceiling operation or protection restore, recheck drainage and seams: those operations can alter a previously valid landscape.

6. **Treat resolution as a physical constraint.**

   Express channel-initiation area, valley width, feathering, diffusion length and transition width in physical units using the project's metric helpers. Report effective cell dimensions and feature widths in cells. Honour R93's finer-axis isotropic solve, but verify what survives the return to the native grid: an upsampled intermediate is not proof of independently resolved detail. Mark under-resolved metric bands as such. Arêtes, minor channels and oxbows smaller than the physical grid need an explicit display representation or a justified regional detail product, not falsely precise physical claims.

   For grid-bias checks, distinguish legitimate geological alignment from unexplained alignment with raster axes. Use rotated or differently oriented fixtures and high-latitude windows to show that the same landform does not change character with grid orientation.

7. **Make the whole sheet continuous.**

   Inspect range-to-foothill, foothill-to-plain, lone-cluster, plateau-rim, lake-margin and coast transitions. Apply R91 and R95 so authorized intervening ground participates in the landscape. Do not leave detailed mountain cut-outs on an otherwise featureless base. Preserve real abrupt scarps and authored cliffs; remove accidental height steps, rectangular patches, rings and tile seams.

   Recheck the independence of tiled mountain groups when R94/R95/R98 uplands connect formerly separate areas. Full-sheet flow must cross solver tiles and terrain-class boundaries correctly. A claim of exact independent tiling must be supported by the current domain and boundary conditions.

8. **Require agreement between physical terrain, routed water and displayed rivers.**

   Re-derive final routing after all terrain-changing operations, including uplift fitting, glacial work, plain variety, conservation, canyon/super-river grading, cliffs and protection restoration. Carry stable basin, reach, lake and outlet identities. Existing authored courses and ports retain their ruled authority; preserve exact protected geometry where required and resolve natural courses within the licensed corridors elsewhere.

   Save and compare the raw physical terrain, the routing-conditioned surface and their difference. Report the locations, depth, area and affected reach length of conditioning; inspect the worst cases. Show both surfaces on long profiles with lake surfaces, authorized falls and terminal basins marked. A network connected only after depression filling does not establish that the displayed terrain contains its river valley. Correct artificial barriers or explicitly account for the sanctioned basin; do not silently render water across a divide.

   All drainage must terminate in a valid ocean/lake outlet, authorized terminal basin or declared exceptional system. Do not force endorheic or Riftlands systems to the sea. Distinguish potential drainage lines from perennial and seasonal rivers using L8 water supply. USGS explicitly cautions that DEM-derived accumulation lines do not necessarily represent actual streams: [StreamStats explanation](https://www.usgs.gov/streamstats/what-are-blue-pixelated-lines-are-they-real-streams-why-are-there-so-manyfew-them).

9. **Build meanders, tributaries and distributaries as connected reaches.**

   Anchor tributary junctions, reach endpoints and outlets. Grade a proposed meander in its valley, then reroute to prove the active river follows it without shortcuts, broken connections or competing abandoned channels. Vary bend scale and channel width with the current discharge estimate, confinement, slope and family; avoid a repeated wave count, uniform width or a single target sinuosity across unrelated rivers. A confined river need not meander like an alluvial floodplain river.

   Place oxbow scars in plausible former bend locations and distinguish dry scars from adopted water bodies. Retain the project's approval rules for new water. Fans must meet their supplying valleys; delta branches must connect to a trunk and appropriate receiving water. If multiple branches are labelled active, model their flow split and avoid counting the full upstream discharge in every branch. A single-receiver routing graph cannot alone certify simultaneous distributary flow. Until supported, label those features as geomorphic candidates rather than validated active waterways.

10. **Apply the raised-fjord requirement as a regional landscape.**

   Follow R94 and its extension in R95–R99: the high centre and along-coast taper, each region's own axis, the ruled means/high points, and the Scandinavian texture across the upland. Carve branching valleys into that continuous relief and connect them to the existing drawn fjords. Validate valley cross-sections and upland remnants as well as band roughness. Glacial valleys have a different geometry from fluvial V-valleys; the distinction is described by the [National Park Service](https://www.nps.gov/articles/ushapedvalleysfjordshangingvalleys.htm).

   Show mean/high-point profiles before and after Stage E, so compliance is not inferred solely from Stage D's height fit. Make any ambiguity about pre-carve versus final targets visible on the review plate. Keep R93 trough-lake candidates infilled pending the specified climate/glaciation review. Preserve the ruled shoreline; do not silently turn a new land trough into a sea inlet. Retain the outstanding confirmation of Sironia and any additional Maris fjord-region extents.

11. **Integrate the latest plains, island, canyon and super-river instructions.**

   Apply R98's varied plains and island interiors before their drainage/detail pass. Variation should remain coherent with the island's structure and authored peaks, or the plain's district and receiving rivers. Even relatively flat islands retain appropriate drainage and coastal detail. Existing specific authored islands, including Titha, take precedence over generic recipes. Apply R96's cliff shares with a physical coastline-length measure and separate mainland/island reporting; protect existing arcs and shoreline positions.

   Deliver R97's minimum super-river set: one on Ela Tarëm, two on Karas Guran and one on LP. Show distinct qualifying river systems, candidates, catchments, discharge lineage and full headwater-to-mouth profiles. A broad excavated valley or thick blue line alone is insufficient. Integrate downstream widening, tributaries, floodplain bends, lower-course branches and the mouth into one system. Keep estimates from pass-2 hydrology provisional until rerouting and pass 3 confirm them.

   For R99's two northern Ela Tarëm canyon systems, retain the seeded site proposal and author review. Show each plateau's organic perimeter, trunk outlet, branching side canyons, benches and remnants, and its connection to the surrounding drainage. Avoid a circular raised pedestal crossed by a decorative groove. Apply the new uplift exceptions to conservation exactly where ruled; do not erase them by restoring old means, or exempt unrelated terrain from conservation.

12. **Keep bathymetry and water surfaces coherent with the land.**

   Preserve the accepted marine generation and tectonic authority unless a marine revision is authorized. Where detailed marine work is in scope, use variable shelves, connected submarine canyons, coherent ridge/transform systems and full island edifices, with quieter abyssal regions. Do not extend terrestrial stream-power erosion indiscriminately across the seabed, add a uniform coastal halo or cover the abyss with noise. Show land-to-seabed cross-sections where a fjord, delta, island or canyon reaches the coast.

   Keep solid bed, lake water level, marine water level, ice surface and ice thickness distinct. The Greenland references depict different fields; NOAA likewise supplies separate [ETOPO ice-surface and bedrock products](https://www.ncei.noaa.gov/products/etopo-global-relief-model). Render-only lake beds must not become the drainage surface.

13. **Use a review set that can expose failure.**

   For each revised family and each whole-sheet candidate, provide: a continent overview; regional catchment views; native 1:1 crops; neutral hillshade; the production tint; and the actual routed river network over that same terrain. Include fixed regression sites, transition sites, seeded samples and worst-performing sites. Put corresponding Earth DEMs beside them at equal ground scale and light; separately label illustrative posters that cannot support a scale-matched comparison. Select examples by landform, not merely by geographic proximity or a convenient available poster.

   Retain established hard invariants and relief-relative bands. Add final-surface checks for drainage conditioning, divide/channel agreement, tributary connectivity, tile/class seams and unexplained grid alignment. Measure drainage density as physical channel length per dry-land area at a declared initiation threshold; cell counts per whole raster are not interchangeable with that quantity. Report reach-length/order, spacing and sinuosity distributions, with family and resolution context, rather than one sheet average. Freeze proposed new tolerances from reference/pilot evidence before using them to declare success; do not invent universal target numbers or tune them after seeing a failure.

14. **Make completion mean demonstrated fidelity.**

   A candidate is ready only when invariants pass, its intended landforms are visually recognizable, its rivers agree with the terrain, and the author has the required sign-off plates. “All gates green,” a feature count or a successful three-window calibration must not stand in for this combined result. Known combing, angular channel grids, filled-gap rings, disconnected river geometry or unexplained conditioning remain named defects until resolved or explicitly accepted.

   Use bounded family/transition proofs before another broad rollout, then verify the complete sheet after stages interact. Keep every generation, checkpoint, source/parameter hash, stable seed, regression plate and failed attempt under the existing tracked-run and registry discipline. Record each fix as symptom → cause → change → evidence → remaining limits. Once the detailed topo is signed off, follow the ruled downstream order for assembly, L8 rerouting, deferred decisions and climate pass 3; report the consequences of authorized height changes without claiming the previous climate still describes them.
