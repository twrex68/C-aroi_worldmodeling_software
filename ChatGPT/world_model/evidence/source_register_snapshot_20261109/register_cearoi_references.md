# Snapshot: "Cearoi references" (the living register), fetched 2026-11-09

Source: https://docs.google.com/document/d/1O8O5Lqu1HDhhRYF4iR6n4nOtc8lP4601ff8SH-ZaBGg
Fetched through the session Google Drive connector (plain web fetch returns HTTP 401; this closes the 9 Nov audit's TA-018 access gap). The text below is the connector's content rendering at fetch time; the document is living and this snapshot is dated evidence, not a replacement. Note: its "6-12-reference contract" phrasing predates the author's 9 Nov law of 7-15 globally distributed examples per district category, which governs.

---

The project needs three complementary reference sets: **measured Earth data, physical-process research, and software/graphics engineering**. Earth data establishes the required morphology and detail; process research explains how features connect and evolve; engineering references explain how to preserve and deliver the results reliably.

Below is a comprehensive working catalog, rather than a claim to exhaust the literature. The suggested uses are my assessment for Cëaroi. Listing a tool does not mean adopting it or replacing the existing pipeline.

**The practical target remains retained 25 m land terrain.** Atmospheric and ocean circulation models should use grids appropriate to those processes, with selected outputs downscaled to the terrain. A 25 m elevation map alone cannot determine climate, rainfall, wind or ocean currents.

For **national terrain datasets, geological context and scientific imagery** (reference, appropriate project use):

- USGS 3DEP products and services: detailed US terrain, including plains, mountains, canyons, floodplains and coastal landscapes. Prefer classified ground returns and bare-earth DEMs.
- USGS 3D Hydrography Program: elevation-derived streams, drainage relationships and standards for connecting hydrography to terrain.
- Natural Resources Canada national elevation products: Canadian mountain, glacial, fjord and boreal terrain. Distinguish LiDAR-derived DTM from imagery-derived DSM.
- Canada HRDEM project footprints and products: select actual surveyed coverage and inspect product metadata before choosing reference windows.
- England Environment Agency National LiDAR Programme: low-relief terrain, dissected plains, river valleys, floodplains and coastal landforms.
- France IGN LiDAR HD: classified point clouds for varied mountain, plateau, valley and coastal references.
- Spain IGN PNOA LiDAR: plains, dissected basins, mountain fronts, Mediterranean terrain and the existing Spanish reference lineage.
- Norway Kartverket terrain and environmental variables from LiDAR: fjord walls, glacial valleys, upland remnants and detailed terrain measurements.
- Switzerland swissALTI3D: alpine ridges, cirques, connected valley systems and forelands. Product documentation explicitly distinguishes sampling from supported accuracy.
- Netherlands AHN: very low-relief terrain, drainage organization, dunes and floodplain structure. Human modifications must be identified.
- New Zealand LINZ LiDAR coverage: active mountains, glacial landscapes, volcanic districts, braided rivers and coastal terrain.
- Geoscience Australia ELVIS: LiDAR, elevation and selected imagery/bathymetry datasets for Australian terrain diversity.
- Japan GSI elevation products and acquisition methods: mountain, volcanic and island terrain. Product codes distinguish laser surveying, photogrammetry and contour-derived elevation.
- Uruguay IDE national orthophotography and terrain model: rolling plains and connected valleys, including the established Uruguay reference lineage.
- Brazil Geological Survey GeoSGB: geological and structural context for plateaus, escarpments, basins and tropical landscapes. Not a substitute for qualifying a fine DEM.
- South Africa NGI technical standards: official specifications for elevation, topography and orthophotography; useful when qualifying southern African reference material.
- OpenTopography dataset catalog: discover research LiDAR and regional/global elevation datasets beyond the national programs. Access conditions vary by collection.
- Copernicus DEM: broad coverage and regional context where better data are absent. It is a SURFACE model, including vegetation and structures, not uniformly bare-earth terrain.
- USGS Landsat: geological context, drainage patterns, land cover, seasonal water and visual interpretation.
- Copernicus Sentinel-2: scientific imagery for landform interpretation, vegetation, exposed substrate and water exclusions.
- ISRIC SoilGrids: Earth analogues for soil properties and their spatial variation, supporting runoff, infiltration and erodibility assumptions.

For our banks, six places from one global DSM are not equivalent to six independently qualified examples. Retain source lineage, effective resolution, surface type, datum, land cover, water masks and acquisition artifacts. An interpolated 25 m output from coarser observations does not establish 25 m measured detail.

For **geomorphology, geology, terrain classification and topology**:

- Anderson & Anderson, Geomorphology: The Mechanics and Chemistry of Landscapes: main process reference for weathering, hillslopes, rivers, glaciers and landscape evolution.
- Hengl & Reuter, Geomorphometry: Concepts, Software, Applications: terrain derivatives, scale, DEM quality and quantitative landform analysis.
- Geomorphometry, second edition: updated methods and applications; consult alongside the first edition.
- British Society for Geomorphology: its Geomorphological Techniques resource and disciplinary references provide methods for studying particular landform families.
- Ford & Williams, Karst Hydrogeology and Geomorphology: karst, sinkholes, underground drainage and landscapes where surface-only downhill routing is insufficient.
- GPlates and EarthByte documentation: plate relationships, geological-time reconstructions and structural context for orogens, rifts and margins.
- GemPy scientific model description: explicit geological surfaces, stratigraphy, faults and uncertainty. Useful when substrate structure actually controls a district.
- GRASS geomorphons: terrain-form classification and spatial organization checks, supplementing slope and roughness statistics.
- Topology ToolKit: scalar-field topology, critical points and persistent structures. Relevant to connected peaks, saddles, valleys and unwanted topological changes.

For Cëaroi, topology should mean more than "every cell has a receiver": preserve the relationships among valleys, ridges, saddles, basins, outlets and identified features. The topology references help design those checks; they do not supply automatic artistic acceptance.

For **terrain generation, erosion, sediment and reference adaptation**:

- Landlab 2.0 model paper: modular process models, grid geometry, field contracts and reusable numerical components.
- CSDMS community modeling platform: find established process implementations and understand component coupling before building another capability.
- Fastscape: efficient landscape-evolution methods and existing implementations of erosion and related processes.
- SPACE (sediment transport and bedrock erosion): distinguish bedrock incision, mobile sediment, deposition and sediment conservation.
- Terrainbento: compare alternative process formulations and boundary conditions systematically; bounded diagnosis rather than repeated arbitrary tuning.
- HyLands: landslides and their sediment contribution where those processes matter to the selected terrain subclass.
- Genevaux et al., terrain generation based on hydrology: organize terrain around connected drainage systems rather than independently generated patches.
- Cordonnier et al., tectonic uplift and fluvial erosion: large-scale terrain generation combining structural forcing and erosion.
- Guerin et al., interactive example-based terrain authoring (cGANs): research on adapting reference terrain under author controls. Inspiration, not evidence of preserved drainage or no-copy.
- LIRIS review of digital terrain modeling: comparative entry point to procedural, erosion-based, example-based and feature-based methods.
- LIRIS terrain research bibliography: feature primitives, orometry, landscape specification and related graphics research. Select papers against a concrete production defect.
- PISM: ice dynamics and climate forcing for glacial interpretation; not by itself a complete glacial-bed erosion recipe.

For **hydrology, drainage, rivers, lakes and groundwater**:

- TauDEM: flow directions, contributing area, drainage networks and independent routing comparisons, including D-infinity.
- GRASS r.watershed: independent basin and flow-accumulation checks with documented routing choices.
- Barnes et al., Priority-Flood: efficient depression analysis and conditioning. Filling is an algorithmic option, not a universal instruction to erase lakes or flatten valleys.
- RichDEM algorithm bibliography: depression filling, flat routing and scalable DEM processing references.
- Schwanghart & Scherler, river-profile uncertainty and quantile regression: distinguish uncertain DEM bumps from meaningful longitudinal structure.
- HydroATLAS / HydroBASINS / HydroRIVERS / HydroLAKES: Earth reference distributions for basin organization, river networks, lakes and environmental attributes.
- HEC-HMS: rainfall-runoff transformation, catchment response and hydrologic process documentation.
- HEC-RAS: water-surface profiles, channels, floodplains and hydraulic behavior; most useful for selected difficult reaches.
- MODFLOW 6: groundwater and surface-groundwater interactions where springs, aquifers, wetlands or losing streams matter.
- CUAHSI HydroShare: research datasets, reproducible hydrological studies and shared model resources.
- FAO Irrigation and Drainage Paper 56: reference evapotranspiration and meteorological water-balance inputs; crop coefficients are not universal natural-ecosystem parameters.
- Clawpack: conservation-law solvers and finite-volume examples for numerical references and selected shallow-water applications.

For **climate and wind** (hierarchy: energy balance, seasonal circulation, terrain-aware downscaling):

- Pierrehumbert, Principles of Planetary Climate; Vallis, Atmospheric and Oceanic Fluid Dynamics; climlab; Isca; ExoPlaSim (paper and documentation); NASA ROCKE-3D and its 2.0 description; WRF; CHELSA methodology; WindNinja; ERA5; CHIRPS. ERA5, CHELSA and CHIRPS are Earth references, not climate maps to paste onto Cëaroi: the model inputs need Cëaroi's radius, gravity, rotation, orbit, obliquity, stellar forcing, atmospheric properties and land/ocean configuration, with circulation supplying the larger-scale forcing for local downscaling.

For **bathymetry, marine landforms and ice-covered terrain**:

- NOAA NCEI bathymetric data viewer; IHO Data Centre for Digital Bathymetry; GMRT (and its known-issues page); EMODnet Bathymetry; GEBCO grid and Type Identifier Grid; NOAA Digital Coast; NOAA Great Lakes bathymetry; NSIDC BedMachine Greenland. ETOPO retains no required seed or acceptance role; GEBCO is not a replacement universal fidelity target: detailed marine references come from qualified surveys wherever the feature requires them.

For **ocean currents, waves, tides and coastal change**:

- MITgcm; MOM6; ROMS; Delft3D Flexible Mesh and technical manuals; SWAN; XBeach; NOAA World Ocean Atlas; Argo; Copernicus Marine Data Store. Meaningful currents require wind stress, rotation, basin geometry and thermal/freshwater forcing; bathymetric slopes alone do not define current direction; tides need astronomical forcing and basin response.

For **scientific software design, GIS interoperability and numerical reliability**:

- Wilson et al. Best Practices and Good Enough Practices; NASA verification-results and validation-planning guidance; CSDMS Basic Model Interface; CF Metadata Conventions; GDAL; PROJ; OGC GeoTIFF; STAC; Xarray; xESMF; Dask best practices; Zarr; Pangeo. The most valuable lessons: explicit physical units and geometry, conservative transfer where appropriate, bounded memory, deterministic execution, saved-output verification and recoverable publication.

For **video games, film, animation and large-terrain visualization**:

- Houdini HeightFields; Unreal Engine Landscape Technical Guide; GPU Gems geometry clipmaps; OpenUSD; OpenVDB; Physically Based Rendering; the LIRIS review. A convincing shaded render is not a substitute for retained elevation detail, correct topology or drainage checks.

The **existing project references** remain the starting point: the LP production integration plan, LP alignment review, production manifest, testing contract, reference and software atlas (its older ETOPO/resolution recommendations superseded), bathymetry reference and feature atlas, and the terrain audit response. Previously supplied Wikipedia articles remain vocabulary and bibliography indexes; implementation choices follow their references to primary research and official dataset documentation.

The author's recommended **modeling sequence**: (1) complete the retained 25 m terrain chain; (2) produce derived regional model grids preserving barriers, basins, coastlines, straits, lake outlets and bathymetric sills; (3) establish planetary and seasonal climate consistency (energy balance, then an appropriately scoped atmospheric model); (4) downscale useful fields (terrain-aware temperature, precipitation, radiation, humidity, near-surface wind); (5) close the land water budget; (6) generate marine circulation at suitable scale; (7) validate at each scale (conservation, connectivity, seasonality, sensitivity, Earth-analogue distributions) separately from visual acceptance; (8) build display and export products from those masters without silently replacing the retained scientific terrain.

Immediate reading priority: qualified national DEM metadata, geomorphometry, the existing fitter/routing research, CSDMS interfaces and the project's regression evidence. Climate and ocean references prepare later coupled layers and should not delay repairing the LP terrain-producing chain.
