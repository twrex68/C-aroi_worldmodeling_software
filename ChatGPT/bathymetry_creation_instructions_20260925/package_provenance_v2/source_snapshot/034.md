# Bathymetry reference and feature atlas

Companion to the [creation instructions](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/bathymetry_creation_instructions_20260925/BATHYMETRY_CREATION_INSTRUCTIONS.md>), 2026-09-25. This is a calibration and recipe specification. No new Earth DEM windows have been downloaded or measured for this handoff, and no Cëaroi feature placements are adopted here.

## A. The supplied images: what to extract

Updated 1 October 2026. Use the established T IDs in the [September reference index](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/terrain_fidelity_review_20260925/REFERENCE_INDEX.md>) as stable historical labels. That review covered 47 topography/bathymetry and nine hydrology images. The October audit reviewed **66 topography/bathymetry images**; use its [path and hash inventory](../s12v2%20audit/evidence/visual_source_inventory_v1.json) and [crop index](../s12v2%20audit/evidence/visual_review_crop_index_v1.json), then refresh the live folders before calibration. Do not renumber old T IDs or claim the September list is complete today. Monterey, the Hawaiian edifice image and the North Atlantic image were re-inspected for the September handoff; this update does not claim a new visual or quantitative audit of every image. Image dimensions are not physical resolution; some sources are rendered illustrations rather than measured DEMs.

| References | Transferable visual requirement | Avoid copying |
|---|---|---|
| T05, Monterey canyon | Nested tributaries, larger sinuous trunks, intervening ridges, unequal canyon sizes, abrupt canyon walls beside a much quieter shelf. | Every contour as a channel; text/ship symbols; uniformly deep scratches. |
| T06/T25/T26, southern/global/North Atlantic floor | Regional ridge systems, segmented structure, aligned fracture fabric, plateaus and quieter basin provinces. | Straight survey tracks, map annotations, repeated stripe spacing or a global ridge copied into unrelated geology. |
| T07/T09/T42, Arctic/Norwegian/NE Atlantic | Broad shelves, contrasting basins, connecting troughs, separating highs and detailed shelf edges. | Flattening every shelf, interpreting surface-current arrows as bottom forcing, modifying Cëaroi's protected northern controls. |
| T10, Caribbean/Gulf | Wide banks and shelves beside steep slopes and deep basins; patchy rather than universal slope complexity. | Inferring salt, reefs or sediment type from colour alone. |
| T23, Hawaiian islands and seabed | Whole volcanic edifices with asymmetric flanks, saddles, isolated highs, scar/deposit systems and surrounding deeps. | Watermarks, crisp survey-coverage edges, identical cones, extra hotspots or wholesale transplantation around Titha. |
| T38, labelled shore illustration | Distinguishable seamount, channel, ridge and bedform scales in one region. | Treating an oblique schematic as evidence for numerical dimensions; enlarging ripples to make them visible globally. |
| T34–36/T44, Scandinavian and Greenland margins | Land troughs and offshore terrain should make sense together; keep ice surface and bed distinct. | Assuming current snow/latitude proves a particular former ice-flow path. |

Inspect each reference at overview and crop scales. Keep colour/illumination fixed when comparing Cëaroi candidates; use a neutral hillshade alongside styled maps. The ocean's richness should be legible from actual geometry before strong shading is applied.

## B. Authoritative data and method sources

Use the following sources for small representative windows and morphology checks. Pin the release actually used, record access date and attribution, and retain source/quality information with every subset. Earth data calibrates morphology; it does not become the map of Cëaroi.

| Source | Intended use and limitation |
|---|---|
| [GEBCO gridded bathymetry](https://www.gebco.net/data-products/gridded-bathymetry-data) and [TID](https://www.gebco.net/gebco-tid-grid) | The page inspected for this handoff lists GEBCO_2026 at 15 arc-second intervals, with regional downloads and OPeNDAP access. Pair depth with source-type information. TID distinguishes measured, predicted and interpolated support; it is not itself a complete uncertainty model. Check datum and errata, especially in shallow water. |
| [NOAA ETOPO](https://www.ncei.noaa.gov/products/etopo-global-relief-model) | Consistent broad land–sea relief and regional context. Use the correct bed/ice-surface variant and source metadata. A global grid's sampling interval does not guarantee that every canyon tributary is measured. |
| [GMRT](https://www.gmrt.org/about/) | Multiresolution bathymetric context and available multibeam-supported areas; inspect contribution coverage and source metadata before using local texture statistics. |
| [NOAA NCEI bathymetry](https://www.ncei.noaa.gov/products/bathymetry) | Discover original multibeam/singlebeam/lidar and other survey data. Prefer suitable processed grids for a bounded calibration exercise; retain survey IDs and processing information. |
| [EMODnet Bathymetry](https://emodnet.ec.europa.eu/en/bathymetry) | European/adjacent-sea shelf, slope and regional DTM examples, with source and quality layers. Distinguish LAT and MSL products before comparing shallow depths. Some original survey access is restricted; use available products under their stated terms. |
| [MBARI Monterey Canyon](https://www.mbari.org/know-your-ocean/monterey-canyon/) | Canyon/channel process and morphology: sediment gravity flows, erosion/deposition and downstream connection. Does not justify underwater rainfall routing or deriving sediment flux directly from river discharge. |
| [USGS: Hawaii's volcanoes revealed](https://pubs.usgs.gov/publication/i2809) | Submarine volcanic form, relative development and drowned terrace examples. Use as an analogy for eligible volcanic terrain; do not impose its age/history on Cëaroi. |
| [NOAA: mid-ocean ridges](https://oceanexplorer.noaa.gov/ocean-fact/mid-ocean-ridge/) | Contrasting slow-spreading axial-valley and faster-spreading rise forms. Cëaroi's rates and axes still require their own authority. |
| [BAS: Falkland Trough contourites](https://www.bas.ac.uk/data/our-data/publication/contourite-sedimentation-in-the-falkland-trough-western-south-atlantic/) | Bottom-current-related sediment bodies, distinct from downslope fans. An analogue for eligible recipes, not evidence of local Cëaroi bottom flow. |
| [BAS: Disko trough-mouth fan](https://www.bas.ac.uk/data/our-data/publication/the-role-of-meltwater-in-high-latitude-trough-mouth-fan-development-the-disko-trough-mouth-fan-west-greenland/) | Linked former ice-stream/cross-shelf trough and fan morphology. Requires a supported glacial interpretation in Cëaroi. |

### Calibration-window plan

Choose bounded, well-supported windows containing complete features plus their surrounding quiet terrain. This is a selection plan, not a claim that data coverage has already been inspected at every site.

| Candidate Earth setting | Measure for the recipe |
|---|---|
| Monterey margin and receiving channel/fan | Branch hierarchy, trunk/tributary dimensions, wall profiles, spacing and transitions to uncut slope. |
| Sediment-rich Gulf/large-fan margin | Channel–levee–lobe geometry, confinement and burial; use salt features only where geology supports that interpretation. |
| Bahamas/Caribbean shelf-bank setting | Bank-edge slopes, basin/saddle geometry and depth-area distribution; separate substrate from living reef coverage. |
| Mid-Atlantic ridge segment and offset | Axial-valley form, segment/transform relationships and directionally organized flank relief. |
| East Pacific Rise segment | Contrasting broader axial rise and flanks; do not apply one universal ridge template. |
| Hawaiian submerged edifice/flank | Edifice width/relief, shoulder asymmetry, saddles, scar-to-deposit geometry and surrounding basement. |
| Suitable subduction-margin window | Asymmetric trench/outer-rise and forearc relief, used for eligible details or unplaced prototypes while authored trenches remain locked. |
| Norwegian/NE Atlantic slope and shelf | Trough/basin transitions and, where documented, current-related deposits. |
| Greenland or another documented glacial shelf | Trough sections, sills, overdeepenings and connected trough-mouth deposits. |
| Exposed and sedimented abyssal controls | Directional hills versus buried/subdued relief, comparing multiple wavelengths and genuine quiet-floor fractions. |

For each window record: horizontal/vertical datum; crop and actual supported resolution; valid measurement mask; physical area; wavelength-dependent relief; slope distribution; feature width/spacing/orientation distributions; connected graph measurements where relevant; source quality exclusions; and an unedited review plate. Compare Cëaroi at matched sampling and ground scale. Do not train on survey-boundary texture or judge a 2 km output against unfiltered metre-scale data.

## C. Creation recipes and compatibility rules

M IDs below belong to this handoff. B IDs refer to the existing marine annex's 25-family catalogue. Every recipe inherits the locked/guard exclusions and coarse-interface tests. “Allowed” means eligible under the province contract, not permission to modify a protected example.

| Recipe / families | How to construct it | Conditions and rejection examples |
|---|---|---|
| **M01 Shelves, banks and shelf basins — B01/B02** | Follow an accepted margin; vary shelf width and break curvature smoothly along geological segments. Add irregular banks, saddles and depressions with compatible substrate and inherited channels. | Preserve designed shelf/reef zones. Reject constant-width halos, flat terraces, accidental emergence and closed passages. |
| **M02 Scarps and extensional blocks — B03/B15** | Use eligible structural traces to place linked benches, scarps, grabens and horsts; vary offset and degradation along strike. | Requires a fault/extension context. Reject grid-aligned staircases or a new active rift inferred only from blank space. |
| **M03 Canyon/channel systems — B04/B05** | Build a hierarchy graph, grade complete reaches, connect junctions and vary asymmetric sections. Continue into a permitted receiver; add compatible levees on depositional reaches. | Gravity-driven sediment route, not a wet-water river graph. Reject isolated scratches, constant-width trenches, uphill junctions without a stated trap/process, or universal modern-river alignment. |
| **M04 Fans and lobes — B06** | Connect a feeding channel to spreading depositional bodies. Use relative lobe switching, partial overlap, burial and optional later incision. Declare source or inherited sediment. | Cannot bury a protected sill/reef or invent sediment supply. Reject radial starbursts detached from a source and identical lobes pasted into every slope. |
| **M05 Slumps, slides and debris aprons — B07** | Define a source scar, displaced material and credible runout footprint together; blend deposit margins into the receiving bed according to material. | Eligible slope/material and relative event only. Reject unpaired craters, debris uphill of source or disturbance of authored flanks/approaches. |
| **M06 Abyssal plains and hills — B08/B09** | Create coherent exposed basement fabric where appropriate, then attenuate/bury it with spatially varying sediment. Retain subdued regional gradients and some partly buried relief. | Quiet plains remain extensive where supply/history supports them. Reject global speckle, perfectly flat unexamined filler and copying interpolated Earth ship tracks. |
| **M07 Ridge/transform systems — B10/B11/B12** | Start from adopted segments and offsets; apply the correct axial family, aligned flank fabric and consistent off-axis fracture traces. Respect relative spreading orientation. | No new adopted global axis or unapproved Jenti–Sironia promotion. Reject a continuous arbitrary sine ridge and transforms disconnected from segment geometry. |
| **M08 Subduction assemblages — B13/B14** | Around eligible unconstrained areas, use same-margin structure for subordinate forearc basins/ridges and outer relief; authored trench bodies remain unchanged. | Preserve polarity and relict/active status. Reject trenches around all islands, extra canonical deeps, or new active volcanism at CB-01. |
| **M09 Plateaus, seamounts and edifices — B16/B17/B18** | Build broad coherent rises or irregular volcanic edifices with shoulders, saddles and aprons at permitted tectonic sites. Use a declared relative exposure/subsidence interpretation for flat-topped forms. | Plateau origin and volcanic class must be supported. Preserve the one-hotspot rule. Reject identical cones, automatic coral caps and a new history imposed on Titha. |
| **M10 Glacial shelves — B19/B20** | Continue supported ice-flow troughs into marine basins, with bedrock sills and eligible depositional forms tied to their mouths. Preserve genuine overdeepenings. | Former ice pathways required; protect current fjord/coast geometry. Reject random U-shaped grooves everywhere poleward of a latitude threshold. |
| **M11 Current-shaped relief — B21/B22** | Where bottom direction/energy and sediment support it, form along-slope drifts/moats or directional sediment waves. Use varied envelopes rather than endless parallel ripples. | Surface currents are insufficient validation. Tiny dunes/ripples need adequate grid support. Reject kilometre-scale cosmetic waves substituted for unresolved bedforms. |
| **M12 Carbonate-associated terrain — B23** | Realize R109's authorized fringing/barrier reefs, lagoons, substrate and passes in named footprints under rule A; elsewhere use only eligible supported carbonate settings. Keep substrate suitability separate from ecology. | Preserve existing authored reefs and exchange controls outside authorized creation. No atolls on drawn land, uniform rings or blocked Titha inlet. Record river exclusions as dependencies for the later medium update; unsupported carbonate origin remains a hypothesis. |
| **M13 Salt deformation — B24** | Only in an explicitly supported evaporite province, reconstruct irregular highs/minibasins and channels that respond to their geometry. | No invented evaporite province based on a visually similar Gulf image. Keep unplaced prototypes separate from adopted geography. |
| **M14 Small seep/vent/depression features — B25** | Attribute eligible local features to a stated mechanism and resolve them only on suitable regional grids. | Not a global texture. No inferred methane/mineral/ecosystem inventory. Under-resolved examples remain records, not enlarged holes. |

**Coexistence and order matter.** Ridge basement can be faulted and later buried; a fan can bury older relief and be cut by a younger channel; a volcanic flank can have a localized permitted failure. Do not independently maximize every family in the same area. Record the event order and whether a form is exposed, buried, active, relict or a hypothesis.

**Richness assessment:** for every eligible province report its chosen recipe mix, the resolved scales, feature density/spacing, quiet-floor coverage, supporting references and any unsupported families deliberately omitted. Judge the combined ocean by regional contrast and connected morphology. The number of feature names or a high roughness score is not the completion criterion.
