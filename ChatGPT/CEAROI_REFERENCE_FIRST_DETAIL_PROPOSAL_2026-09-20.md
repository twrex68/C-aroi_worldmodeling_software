# Reference-first proposal: detailed relief, lakes, coasts and bathymetry

Status: Codex proposal, not an adopted ruling or implementation. Prepared 2026-09-20 from all 15 reference images then present, before reading the detailed Claude terrain-detail proposal or erosion implementation. The current manifest and R25–R28 had already been read, so this is an independent design, not a blind experiment. The subsequent comparison is in `CEAROI_TERRAIN_DETAIL_COMPARISON_2026-09-20.md` alongside this file.

## What the references actually ask for

The common ingredient is organized relief across several scales: large landforms, secondary ridges and valleys, branching tributaries, and quiet surfaces between them. Increasing image dimensions, noise amplitude, or the number of erosion iterations is not by itself a solution. Most references are finished shaded-relief maps or illustrations. Their lighting, colour bands and exaggeration are part of their appearance; their RGB pixels are not measurements of elevation, slope or depth.

The numbered inventory and preserved inspection proxies are in `physical_model/outputs/reference_detail_review_20260920_01/reference_inventory_v1.json`. IDs below refer to that inventory, not a ranking.

| References | Visible lesson | Design consequence |
|---|---|---|
| 01 Reno raised relief | Separated ridges, broad basins, strong oblique shadows | Retain basin/range contrast; do not interpret paper or cast shadows as terrain |
| 02 Alps | Nested tributaries, interlocking spurs, irregular crest lines, rugged-to-plain transition | Explicit connected valleys and intervening divides; avoid a collection of smooth cones |
| 03 Alabama-named illustration | Dissected edges, long channels, comparatively flat interiors | Let incision penetrate scarps and leave coherent plateau remnants |
| 04 island illustration | Legible cones, shore silhouettes and offshore bands | Useful graphic hierarchy; repeated cones and concentric underwater rings are not a sufficient geological model |
| 05 Georgia | Folded ridges, rough uplands, quieter coastal plain | Spatially varying structural fabric and drainage density |
| 06 Kansas | Subtle but extensive branching on low-relief plains | Low vertical amplitude can still contain organized detail; elevation and ruggedness are different |
| 07 Minnesota | Many irregular lakes, connected and enclosed water, contrasting lowland textures | A lake-rich province cannot be made by filling every depression or sprinkling random blue spots |
| 08 coastal peninsula | Coastal mountains, incised valleys, headlands, offshore islands and depth shading | Join terrain and shelf structure across a fixed approved shoreline; preserve island identity |
| 09 Wisconsin | Deeply branching river country beside smoother lake-rich surfaces and a large lake margin | Separate dissected and lake-rich provinces; preserve large lake shores and drainage connections |
| 10 Oregon | Volcanic cones, plateaus, canyons, rugged coast, quiet valley | Several landform recipes within one sheet |
| 11 Pennsylvania | Curved parallel ridges and selective cross-cutting valleys | Coherent structural direction field and constrained water gaps |
| 12 Texas | Escarpment dissection, uplands, basins and broad quiet plains | Concentrate detail around process-relevant features; preserve smooth areas |
| 13 ridge/valley illustration | Long continuous crests, side spurs, broad longitudinal valleys | Hierarchical ridges rather than unrelated bumps; oblique rendering exaggeration is not a height target |
| 14 United States overview | Different provinces remain recognizable at small scale | Separate overview cartography from detailed terrain generation |
| 15 Washington | Rugged branching mountains, distinct cones, broad quieter basins | Strong spatial variation; glacial-looking forms are candidates only where Cëaroi history permits |

The small coastal and lake images support qualitative morphology, not numeric widths, depths, drainage densities or geological histories. The folder remains much stronger on land relief than on deep-ocean structure.

## Proposed architecture

Retain the approved v13 base and authored feature identities. Store new detail as versioned elevation residuals with its generation recipe and dependency hashes. Distinguish three products: physical surface/bed elevation, hydrologic networks, and cartographic rendering. They must agree but should not be conflated.

### 1. Constraint and province layer

Collect the approved coast, islands, lakes, channels, passes, summit anchors, terrain classes and exceptions in one constraint package. Maintain separate bed elevation, water-surface level, water-body ID and land/water coverage. A lake surface remains one level per body; constructing lake beds belongs to L8 under R11. The physical detail design can prepare that interface now without prematurely replacing L3 lake surfaces.

Describe candidate landform families using the existing source art and tectonic context: dissected mountain, folded ridge, plateau/escarpment, quiet plain, rough country, volcanic cone, lake-rich basin, and coastal margin. Do not automatically assign every Earth-looking family to Cëaroi. New geological interpretation and unresolved coast refinement are author decisions. Freeze the approved shoreline until there is a separately reviewed finer shoreline source or refinement envelope; adding noise to a binary shore is not coastal detail.

### 2. Build connected structure before final surface texture

Extract the existing coarse catchments and valid outlets. Represent each lake as a node with its approved outlet behaviour, and each authored course as a constrained chain. Distinguish open lake outlets, true closed basins and accidental sinks. Route around preserved lake interiors, rather than flattening all depressions into one generic drainage solution.

Inside those catchments, construct a nested tributary network and its intervening ridges. Starting points, branch spacing and directional tendencies depend on province and physical distance. Trunks inherit approved endpoints; headwaters fill intervening territory without crossing protected divides. Join tributaries at consistent bed elevations. Enforce downstream profiles and floor widths before converting the graph into cuts, shoulders and interfluves. In folded terrain, preferential longitudinal valleys and a limited set of transverse gaps replace unrestricted cross-ridge drainage. At plateau margins, tributaries extend inward from the escarpment. At cones, drainage radiates from the existing summit neighbourhood with irregular spacing.

This is constrained procedural geography, not a claim to reconstruct geological history. A graph-based terrain precedent combines drainage, uplift and erosion with controlled surface reconstruction; that supports testing this architecture, not assuming our implementation will succeed. [Cordonnier et al., 2016](https://onlinelibrary.wiley.com/doi/10.1111/cgf.12820).

Use directional, band-limited perturbations to break regularity after the connected structure exists. Noise may seed variation; it must not be the only reason a valley exists. A purely automatic extracted network is a useful cheap first candidate; explicitly construct missing hierarchy only where it fails visual and connectivity checks.

### 3. Let local physical refinement repair and integrate the construction

Apply limited incision, hillslope transport and deposition to reconcile profiles, blend valley walls and produce plausible shoulders. Keep eroded material, exported sediment and deliberately authored height changes in separate accounting categories. An artistic crest adjustment is not automatically sediment-conserving erosion.

The 8–12% moderate crest target remains a separate required diagnostic under R28. It must be met alongside branching and silhouette preservation, not by accepting a blurred result. Fixed feature windows and summit identity are necessary: a drop in a relocated maximum can otherwise masquerade as the intended change. Proposed gates should jointly measure crest change, local relief, valley organization and protected geometry.

Landlab's SPACE model explicitly distinguishes bedrock and sediment and models erosion, transport and deposition. It is a useful process reference, not a recommendation to replace the installed project stack or import Earth rainfall parameters. [SPACE documentation](https://landlab.csdms.io/tutorials/landscape_evolution/space/SPACE_user_guide_and_examples.html).

### 4. Match actual feature size to elevation resolution

Choose intended ground spacing before promising fine ravines. As a proposed production heuristic, a recognizable valley cross-section needs roughly 4–8 samples across its characteristic width; this is an engineering target to test, not a universal geomorphic law. Upscaling a 2 km DEM does not create a 250 m ravine.

Use the current native grids for the first dissection comparison. If the desired smallest features cannot fit, add deterministic finer residual tiles: initially 500–1,000 m for selected regional atlas work, and 100–250 m only for chosen close-up areas if needed. These are candidate tiers, not approved world-wide resolution requirements. Features smaller than a tile can represent should either be generalized or appear as explicitly cartographic symbols, not invented subpixel physical relief.

At radius 10,509 km, `4*pi*R^2` gives about 1.388 billion km². An ideal equal-area full-sphere 100 m grid would contain about 139 billion cells, or 555 GB for one float32 height field alone; 250 m is about 89 GB. Real working memory includes several arrays and projection overhead. Generate selected regions and a multiresolution pyramid, not the entire planet at maximum resolution. These are derived storage estimates, not runtime forecasts.

Solve catchment topology across tile boundaries before local raster work. Each tile receives common outlet levels, channel IDs, inflows and shared boundary conditions. A halo fixes neighbourhood filters; it does not fix a river assigned contradictory outlets in adjacent tiles. Stable world-coordinate seeds must survive crop, tile order and level-of-detail changes. Coarser levels should preserve approved macro relief within a stated tolerance, while retaining connectivity through a separate network representation; simple averaging can erase a narrow pass or island.

### 5. Treat lakes and coastlines as coupled boundary geometry

The Minnesota/Wisconsin references add a requirement to preserve true depressions and water-body identity. Lake-rich detail needs a plausible basin setting and an explicit water budget later, not random pits converted to lakes now. Major lake shores, islands, connecting channels and outlet sills should remain fixed. Fine tributaries approach those boundaries continuously. Bed depth and bottom relief are separate from a flat water surface.

For coasts, couple inland catchments, estuaries or river mouths where supported, headlands, continental shelf and offshore islands. A cliff coast, low coastal plain and deeply indented mountain coast require different cross-shore profiles. Do not automatically give every stream a delta, every coast a shelf of equal width, or every mountain inlet a glacial fjord. Preserve Minith and other authored openings at every export resolution. Shoreline geometry is constrained input; terrestrial and underwater detail approach that same boundary from opposite sides.

### 6. Reuse the architecture for bathymetry, with different process recipes

Reuse physical coordinates, multiscale residuals, direction fields, graph carving, boundary protection, provenance and rendering. Do not reuse terrestrial rainfall erosion unchanged or turn mountains upside down.

Use approved L2 structure to guide ridge axes, transforms, trenches, volcanic chains and basin provinces. Candidate ocean recipes include an axial ridge with segmented spreading fabric, sediment-muted abyssal hills, relatively quiet abyssal plains, structurally controlled seamounts, and continental margins with variable shelf/slope geometry. Submarine canyon networks and their depositional fans need their own connectivity and sediment assumptions; they are not all extensions of present-day rivers. Broad tectonic depths must be approved before high-frequency detail.

Public bathymetry could later provide small, provenance-aware morphological comparison crops. GEBCO's nominal grid spacing does not equal uniform measured seabed detail: its grid combines measurements and estimates and supplies a source-type grid. Therefore do not use its interpolated areas as an unquestioned texture target. No data download is required for this proposal. [GEBCO 2026](https://www.gebco.net/data-products-gridded-bathymetry-data/gebco2026-grid).

### 7. Render and validate the elevation, not a cosmetic substitute

Produce physically scaled hillshade, a fixed alternative light direction, subdued hypsometric tint, and optional actual elevation contours. Keep any display exaggeration in render metadata. Deliver an overview, a native 1:1 crop and an enlarged inspection view from the same saved DEM. Quiet plains may need a separate local-relief panel to reveal subtle drainage without making the main map look mountainous.

Compare candidate networks, physical-scale relief bands, ridge continuity, province-specific directionality, drainage density and protected topology. Increased high-frequency RMS alone can reward random grit; a connected but over-incised network can also be wrong. Retain quiet control patches. If quantitative Earth analogues are needed, derive them from measured DEMs with known scale, not these RGB images. USGS makes suitable DEMs and associated metadata available. [USGS 3DEP products](https://www.usgs.gov/3d-elevation-program/about-3dep-products-services).

## Proposed first experiment

Use the same frozen v13 inputs for a small set of paired examples: mountain/spurs, folded ridges, plateau edge, quiet branching plain, volcanic cone, and large-lake/coastal margin. First compare the existing terrain method, the least invasive structured-detail extension, and a graph-constrained alternative where the simpler extension fails. Compare the same geographic footprints and render settings. Benchmark warm time, peak memory and changed-cell coverage before authorizing wider computation.

Select the cheapest method that passes both form and protection gates. Keep graph refinement optional by province; avoid building a new whole-world simulator to solve a few visibly weak terrain classes. Add two separate underwater demonstrations only after the base-depth inputs and bathymetric acceptance targets are clear: margin/canyon/fan and ridge/transform/abyssal terrain. This document authorizes no new pilot run or production promotion.
