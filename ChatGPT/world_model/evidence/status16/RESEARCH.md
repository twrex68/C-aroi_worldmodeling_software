# Terrain reading register

Use the original [library](../reset15/library.json) for exact query and rights records. The [December review](../reset15/review.txt) explains the evidence grades. Titles and pointers here reproduce the project’s recorded reading notes. They do not imply full-text inspection or new licensing.

## Later regional checks

| Reference | What to revisit | Implication for this project |
|---|---|---|
| [Cordonnier, Bovy and Braun, 2019](https://esurf.copernicus.org/articles/7/549/2019/) | Sections 2 and 5 distinguish changing flow receivers from changing heights. Basin links cross low passes. | Keep the minimum-pass tests. Validate the independent terrain route all the way to its receiving feature. |
| [Barnes, 2016, Parallel Priority-Flood](https://richard.science/sci/2016_barnes_ppf_published.pdf#page=7) | Section 3.2 and figure 6 combine spill information from multiple tiles before resolving region-wide levels. | Build shared downstream coverage before selecting passes. Transfer the boundary treatment only. Preserve both western paths. P2 closure was later withdrawn. |
| [Barnes, Callaghan and Wickert, 2020](https://esurf.copernicus.org/articles/8/431/2020/) | Depression containment, spill connections and geographic links identify different relationships. | Keep separate IDs for a low, its pass, the next receiving channel and the water body. Do not treat an entire pixel chain as one saddle. |
| [Hutchinson, Xu and Stein, 2011](https://www.geomorphometry.org/uploads/pdf/pdf2011/HutchinsonXu2011geomorphometry.pdf#page=3) | Stream elevations and downstream consistency between junctions during terrain interpolation. | Test continuous channel boundaries and shore contacts during elevation construction. Check every adjacent step between mapped samples. |
| [Génevaux et al., 2013](https://perso.liris.cnrs.fr/egalin/Articles/2013-river-networks.pdf) | River hierarchy, watersheds and terrain construction as successive modeling stages. | Use sparse drainage structure to guide relief. The method alone does not certify a sampled height field. |

Génevaux overlaps S01. Recheck [the regional audit](../audit102/REVIEW.md) and [current P2 ruling](../../obligations/records/lp_p2_20261216/RULING.txt) before using historic assumptions.

## Individual pointers

### S01   Génevaux et al. 2013

[Terrain generation using procedural models based on hydrology](https://perso.liris.cnrs.fr/eric.galin/Articles/2013-river-networks.pdf#page=1)  
10.1145/2461912.2461996   /   Sections · G01, reset [1]   /   Q03

River graph construction. Figs 6, 8, 14–16.

Construct a branching network, watersheds and terrain primitives together. Start from the required junctions and basin relationships.

Synthetic stream hierarchy cannot decide an ambiguous river identity or prove a valid raster descent.

Citation only. No redistribution, code or data rights assumed.

### S02   Yadav & Hatfield 2018

[Stream network conflation with topographic DEMs](https://agris.fao.org/search/en/providers/122535/records/65df1b2b0f3e94b9e5d5166f)  
10.1016/j.envsoft.2018.01.009   /   AGRIS abstract   /   Q41

DSC, pp. 241–249

Seed heads from mapped lines and follow the conditioned DEM to the outlet. Compare competing fine routes to an independent geographic guide.

Following a filled surface may move a required reach or eliminate a lake. Use only as a discrepancy detector.

Citation only. No redistribution, code or data rights assumed.

### S03   Berkaoui et al. 2026

[A raster–vector framework for multi-scale hydrological–hydraulic modeling across large domains](https://gmd.copernicus.org/articles/19/11419/2026/)  
10.5194/gmd-19-11419-2026   /   Sections   /   Q11

Abstract and SMASH coupling workflow

Link a subgrid river network with its draining raster areas. Keep the location of lateral contributions separate from the downstream connection.

Hydrological and hydraulic coupling on supplied terrain does not construct valley relief.

Citation only. No redistribution, code or data rights assumed.

### S04   Barnes 2017

[Parallel non-divergent flow accumulation for trillion cell digital elevation models on desktops or clusters](https://rbarnes.org/sci/2017_barnes_parallel_flow_accum_published.pdf#page=1)  
10.1016/j.envsoft.2017.02.022   /   Sections   /   Q35

§§3.1–3.2, 4.1. Algorithms 1–3

Reduce tiles to their boundary dependencies, solve the inter-tile graph, then propagate incoming accumulation inside. Check the result against one domain.

Requires fixed, non-divergent flow. Rebuild after edits. Handle commanded splits separately.

Citation only. No redistribution, code or data rights assumed.

### S05   Prescott et al. 2025

[An evaluation of flow-routing algorithms for calculating contributing area on regular grids](https://esurf.copernicus.org/articles/13/239/2025/)  
10.5194/esurf-13-239-2025   /   Sections   /   Q37

Abstract, idealized surfaces and FLO-2D comparisons

D-infinity can still favor cardinal and diagonal directions. Test orientation response on rotated planes and cones with known contributing areas.

Freeman MFD performed better under tested assumptions. This does not diagnose LP or establish a channel route.

Citation only. No redistribution, code or data rights assumed.

### S06   Landlab maintainers

[FlowDirectorDINF](https://landlab.csdms.io/generated/api/landlab.components.flow_director.flow_director_dinf.html)  
—   /   Official API   /   Q24

FlowDirectorDINF, output fields

A direction may split area between neighbors. Store proportions separately from a single receiver when comparing routing diagnostics.

Never convert a split into an accepted channel by picking its largest weight.

Citation only. No redistribution, code or data rights assumed.

### S07   Barnes, Callaghan & Wickert 2021

[Computing water flow through complex landscapes, part 3. Fill–Spill–Merge](https://kcallaghan.github.io/images/Barnes_Callaghan_Wickert_2021.pdf#page=2)  
10.5194/esurf-9-105-2021   /   Sections   /   Q07

§2.1–2.2, hierarchy and traversal

Nested depressions can store water, spill and merge. Classify closed, overflowing and temporary storage before conditioning.

Water volume and spill geometry are inputs. The method confers no authority to move a fixed stage.

CC BY 4.0, article. No software imported.

### S08   Lindsay 2016

[Efficient hybrid breaching-filling sink removal methods for flow path enforcement in digital elevation models](https://jblindsay.github.io/ghrg/pubs/2016_Lindsay_HP.pdf#page=4)  
10.1002/hyp.10648   /   Sections   /   Q25

Modes of breaching, abstract and algorithm

Compare complete, selective and constrained breaches. Count modified samples, cuts, fills and path lengths for accidental pits.

A low-cost breach through a protected divide is still invalid. Preserve real sinks.

Citation only. No redistribution, code or data rights assumed.

### S09   Esri

[How Topo to Raster works](https://pro.arcgis.com/en/pro-app/3.3/tool-reference/spatial-analyst/how-topo-to-raster-works.htm)  
—   /   Official guide · reset [2]   /   Q28

Drainage enforcement, stream and sink data

Fit contours, spot heights and directed channels together. Use inconsistencies in directional inputs as a preflight check.

Interpolation assumes compatible data and can alter sinks. No software dependency is proposed.

Citation only. No redistribution, code or data rights assumed.

### S10   Perron, Dietrich & Kirchner 2008

[Controls on the spacing of first-order valleys](https://seismo.berkeley.edu/~kirchner/reprints/2008_85_Perron_valley_spacing.pdf#page=1)  
10.1029/2007JF000977   /   Sections · reset [3]   /   Q05

Abstract, §2 and characteristic length

Competition between hillslope transport and channel incision can select a valley spacing even with no regular input pattern.

Regularity can be physical. Check orientation, substrate and width distributions before blaming numerical routing.

Citation only. No redistribution, code or data rights assumed.

### S11   Clubb et al. 2014

[Objective extraction of channel heads from high-resolution topographic data](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/2013WR015167)  
10.1002/2013WR015167   /   Sections · reset [7]   /   Q29

Four field sites, comparison of four predictors

Compare tangential curvature and profile transitions to the mapped head. A single slope–area break was unreliable across the sites.

LP has 50 m samples and no mapped heads for most draws. Use uncertainty and avoid mandatory channels at a universal area.

Citation only. No redistribution, code or data rights assumed.

### S12   Whipple et al. 2016 online

[Timescales of landscape response to divide migration and drainage capture](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/2016JF003973)  
10.1002/2016JF003973   /   Sections   /   Q06

Abstract and model experiments, Taiwan comparison

Cross-divide relief contrasts can reveal mobility that drainage topology alone misses. Compare both flanks and upstream membership.

Natural capture is possible in theory. Protected Cëaroi catchments may not change through model drift.

Citation only. No redistribution, code or data rights assumed.

### S13   Langston et al. 2019

[Impacts of lithologically controlled mechanisms on downstream bedrock valley widening](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2019GL085164)  
10.1029/2019GL085164   /   Sections   /   Q09

Plain language summary and field relationships

Valley widening mechanisms vary with rock properties along a river. Compare valley width with bank setting as well as drainage area.

A bedrock relationship supplies no alluvial width rule or local material map.

Citation only. No redistribution, code or data rights assumed.

### S14   Lauer & Parker 2008

[Modeling framework for sediment deposition, storage, and evacuation in the floodplain of a meandering river. Theory](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2006WR005528)  
10.1029/2006WR005528   /   Sections   /   Q33

Abstract, sediment reservoirs and migration

Distinguish channel exchange, floodplain storage and removal. Use these compartments to evaluate long smooth banks and stranded deposits.

Simple migrating channel and suspended sediment assumptions. A height-only deformation is not a mass budget.

Citation only. No redistribution, code or data rights assumed.

### S15   Ryan et al. 2020

[Amphitheatre-headed canyons of Southern Utah. Stratigraphic control of canyon morphology](https://onlinelibrary.wiley.com/doi/10.1002/esp.4987)  
10.1002/esp.4987   /   Sections   /   Q36

Abstract and field setting

A resistant layer above weaker rock can affect headwalls and knickpoints. Test coherence of cap and wall recession through a drainage system.

Head shape alone does not identify formation mechanism. Canyon hold remains in force.

Citation only. No redistribution, code or data rights assumed.

### S16   Limber et al. 2014

[Unraveling the dynamics that scale cross-shore headland relief on rocky coastlines, part 1](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/2013JF002950)  
10.1002/2013JF002950   /   Sections   /   Q26

Model development, two feedbacks

Wave focusing and sediment buffering both affect rocky headlands. Infer likely coast families from rock, exposure and sediment setting.

A qualitative coast prior supplies neither shelf depth nor surveyed harbour geometry.

Citation only. No redistribution, code or data rights assumed.

### S17   Cordonnier et al. 2023

[Forming Terrains by Glacial Erosion](https://www.cs.purdue.edu/cgvlab/www/resources/papers/Cordonnier-ToG-2023-forming.pdf#page=1)  
—   /   Indexed abstract   /   Q10

Ice-flow approximation and multiscale advection

Ice flow and terrain change act on different time scales. Look for coherent troughs and hanging valleys within glaciated ranges.

Do not run an ice model without forcing. Preserve complete F3 as the fjord control.

Citation only. No redistribution, code or data rights assumed.

### S18   Cordonnier et al. 2016

[Large Scale Terrain Generation from Tectonic Uplift and Fluvial Erosion](https://www.cs.purdue.edu/cgvlab/www/resources/papers/Cordonnier-Computer_Graphics_Forum-2016-Large_Scale_Terrain_Generation_from_Tectonic_Uplift_and_Fluvial_.pdf#page=3)  
10.1111/cgf.12820   /   Indexed text + local G02   /   Q23

Uplift field and drainage iteration

Broad uplift and fluvial incision interact. Encode range direction, major gaps and intermontane basins before refining ridges.

Uplift cannot be inferred uniquely from a sketch or assigned from planetary age.

Citation only. No redistribution, code or data rights assumed.

### S19   Hnaidi et al. 2010

[Feature based terrain generation using diffusion equation](https://perso.liris.cnrs.fr/eric.galin/Articles/2010-terrain.pdf#page=8)  
—   /   Sections   /   Q43

p. 1 and feature curve formulation

Parameterized ridge, bed and cliff curves constrain interpolated height and slope. Use sparse controls to form a common surface.

Diffusion alone may erase breaks or miss outlets. Test the pre-process surface.

Citation only. No redistribution, code or data rights assumed.

### S20   Tzathas et al. 2024

[Physically-based analytical erosion for fast terrain generation](https://onlinelibrary.wiley.com/doi/full/10.1111/cgf.15033)  
10.1111/cgf.15033   /   Publisher abstract + G14   /   Q01

Multigrid iteration, reset [4]

Alternate hydrology with analytical incision and hillslope treatment. Save each pre/post state and check for direction oscillation.

A fast approximate solution offers no guarantee of fixed-link feasibility or sediment conservation.

Citation only. No redistribution, code or data rights assumed.

### S21   Schott et al. 2024

[Terrain Amplification using Multi-Scale Erosion](https://h-schott.github.io/p/mserosion/)  
10.1145/3658200   /   Author abstract + G08   /   Q21

Abstract, reset [5]

Separate the scales of thermal erosion, incision and deposition while retaining broad shape. Restrict fine output back to the parent for comparison.

Control over scale does not guarantee stage, exact donors or resolved headwaters.

Citation only. No redistribution, code or data rights assumed.

### S22   Campforts & Govers 2015

[Keeping the edge. A numerical method that avoids knickpoint smearing when solving the stream power law](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/2014JF003376)  
10.1002/2014JF003376   /   Sections   /   Q30

Advection comparison, TVD finite volume method

Track the translation and broadening of a known profile break before blaming artistic smoothing for a loss of definition.

A longitudinal bedrock test cannot explain all lateral valley blur. Use only if the process stage loses a break.

Citation only. No redistribution, code or data rights assumed.

### S23   Landlab maintainers

[SPACE large-scale eroder user guide and examples](https://landlab.csdms.io/tutorials/landscape_evolution/space/SPACE_large_scale_eroder_user_guide_and_examples.html)  
—   /   Official guide   /   Q08

Background, model description and parameters

Separate bedrock, soil and suspended material. Use routed drainage, flux inputs and dimensional checks for a coupled test.

Installed 2.11 constraints and ph115 prevail. Last substep flux cannot stand for an entire outer interval.

Citation only. No redistribution, code or data rights assumed.

### S24   GFZ

[FastScape landscape evolution model development](https://www.gfz.de/en/section/earth-surface-process-modelling/projects/current-projects/fastscape-landscape-evolution-model-development)  
—   /   Official overview   /   Q44

Research questions and surface processes

Implicit modular evolution is a useful comparator for repeated regional solves and large-scale forcing.

A design objective for efficiency supplies no LP timing or accuracy result.

Citation only. No redistribution, code or data rights assumed.

### S25   Lague 2014

[The stream power river incision model. Evidence, theory and beyond](https://wpg.forestry.oregonstate.edu/sites/default/files/seminars/2014_Lague_ESPL.pdf#page=9)  
10.1002/esp.3462   /   Indexed text   /   Q40

Flood frequency and thresholds, p. 9 of linked PDF

Sensitivity to event distributions and thresholds limits a direct conversion of drainage area to erosion rate.

Do not infer discharge from crossing counts. Seek independent forcing for quantitative claims.

Citation only. No redistribution, code or data rights assumed.

### S26   McDonald & Cordonnier 2026

[Stochastic geomorphological transport for terrain erosion simulation](https://erosiv.studio/publications/stochastic-geomorphological-transport)  
10.1145/3811336   /   Author abstract and figure   /   Q38

Fig. 1, transport and erosion time scales

Momentum-aware transport is an alternative for channels, fans and displaced sediment when downslope-only approximations fail.

Demonstrations establish a comparator. Defer simulation until an observed shortfall warrants the cost.

Citation only. No redistribution, code or data rights assumed.

### S27   Jain et al. 2024

[FastFlow. GPU acceleration of flow and depression routing for landscape simulation](https://onlinelibrary.wiley.com/doi/full/10.1111/cgf.15243)  
10.1111/cgf.15243   /   Publisher abstract   /   Q39

Routing and depression handling

Parallel discharge calculation could accelerate repeated drainage passes after profiling identifies a bottleneck.

Iteration complexity is not end-to-end speed. A GPU run requires separate approval.

Citation only. No redistribution, code or data rights assumed.

### S28   Guérin et al. 2017

[Interactive example-based terrain authoring with conditional generative adversarial networks](https://perso.liris.cnrs.fr/apeytavi/website/publication/hal-01583706/)  
10.1145/3130800.3130804   /   Author abstract   /   Q20

Sketch pairs and task-specific synthesis

Learn from paired terrain and extracted guides. Compare the idea with simpler measured examples for shape priors.

Training provenance, holdout transfer and exact compliance remain unresolved. Defer training.

Citation only. No redistribution, code or data rights assumed.

### S29   Musgrave, Kolb & Mace 1989

[The synthesis and rendering of eroded fractal terrains](https://www.scilit.com/publications/e06357d6209f5590551fefbcc2a97a03)  
10.1145/74334.74337   /   Indexed abstract   /   Q34

Frequency control and erosion

Vary roughness bands spatially. Diagnose whether a residual is correlated with relief or simply stippled across all landforms.

No independent drainage guarantee. Resolve alternate record 10.1145/74333.74337 under this title.

Citation only. No redistribution, code or data rights assumed.

### S30   Argudo et al. 2025

[Terrain descriptors for landscape synthesis, analysis and simulation](https://onlinelibrary.wiley.com/doi/10.1111/cgf.70080)  
10.1111/cgf.70080   /   Sections   /   Q01

Table of descriptors, locality, cost and correlation

Choose a small set of complementary attributes at stated supports. Avoid counting many correlated slopes as independent evidence.

Correlations from a study set require a local check. They do not set visual acceptance limits.

Citation only. No redistribution, code or data rights assumed.

### S31   Rajasekaran et al. 2022

[PTRM. Perceived terrain realism metric](https://dcgi.fel.cvut.cz/wp-content/wpallimport-dist/publications/pdf/publications-2022-rajasekaran-tap-ptrm-paper.pdf#page=1)  
10.1145/3514244   /   Sections   /   Q18

p. 1 and §7. Equal local measures can hide different spatial arrangements.

Compare perceived realism against reference terrain by class and view. Keep the normal-light full view primary.

A learned score or aggregate impression cannot replace the author or detect a wrong outlet.

Citation only. No redistribution, code or data rights assumed.

### S32   Lim, Tan & Bhojan 2022

[Visually improved erosion algorithm for the procedural generation of tile-based terrain](https://arxiv.org/abs/2210.14496)  
arXiv 2210.14496   /   Preprint abstract   /   Q31

Graph representation of fluvial erosion

Graphics-oriented graph methods offer alternative ways to organize synthetic drainage.

A visually improved tile does not demonstrate continuous continental drainage.

Citation only. No redistribution, code or data rights assumed.

### S33   OneTrueRou, r/proceduralgeneration

[Mock erosion and dendritic rivers](https://www.reddit.com/r/proceduralgeneration/comments/1v40wyb/mock_erosion_and_dendritic_rivers/)  
—   /   Community lead   /   Q12

Original post and scale comments

Real-time procedural branching illustrates how convincing local marks may be generated without a full simulation.

No scientific weight. Ask whether branches retain scale and a valid downstream path.

Citation only. No redistribution, code or data rights assumed.

### S34   CORE repository record 521287715

[Methods for Procedural Terrain](https://fileserver-az.core.ac.uk/download/521287715.pdf#page=26)  
—   /   Indexed excerpt only   /   Q13

§2.2, generation techniques

Vocabulary for locating erosion, deformation and deposition algorithms.

Title fragment only. Author and date unresolved. Excluded from design evidence.

Citation only. No redistribution, code or data rights assumed.

### S35   Eilander et al. 2021

[A hydrography upscaling method for scale-invariant parametrization of distributed hydrological models](https://hess.copernicus.org/articles/25/5287/2021/hess-25-5287-2021.html)  
10.5194/hess-25-5287-2021   /   Sections   /   H4

Step 4-1, §6

Parallel rivers crossing the same coarse cell can lose identity under single-direction aggregation. Keep multiple possible fine correspondences.

A method for aggregation provides no unique inverse solution.

Citation only. Check rights separately before reuse.

### S36   Montgomery & Dietrich 1988

[Where do channels begin?](https://www.nature.com/articles/336232a0)  
10.1038/336232a0   /   Reviewer abstract   /   H2

Channel source areas and slopes

Source area varies with gradient in the studied sites. Distinguish convergent hollows and channel onset.

Steep western US observations set no universal LP plains threshold.

Citation only. Check rights separately before reuse.

### S37   Forte & Whipple 2018

[Criteria and tools for determining drainage divide stability](https://repository.lsu.edu/geo_pubs/1260/)  
10.1016/j.epsl.2018.04.026   /   Repository abstract   /   H5

Cross-divide comparisons

Compare relief and slope across divides as indicators of mobility.

No guarantee of exact source identity or authorization to move a divide.

Citation only. Check rights separately before reuse.

### S38   Seybold et al. 2017

[Climate’s watermark in the geometry of stream networks](https://agupubs.onlinelibrary.wiley.com/doi/10.1002/2016GL072089)  
10.1002/2016GL072089   /   Sections   /   G3

§§2.1–2.2, §3, Fig. 1

Estimate angles from reach-scale directions between junctions. Evaluate distributions by setting.

Two D8 steps cannot show a meaningful confluence angle. Never prescribe one angle or infer climate from it.

Citation only. Check rights separately before reuse.

### S39   Lindsay, Newman & Francioni 2019

[Scale-optimized surface roughness for topographic analysis](https://www.mdpi.com/2076-3263/9/7/322)  
10.3390/geosciences9070322   /   Sections   /   G4

Fig. 7 and §4

Measure variation in surface orientation at different supports. Separate fine texture from regional organization.

A 0.5 m study grid cannot prescribe a 50 m radius or threshold.

Citation only. Check rights separately before reuse.

### S40   TauDEM, Utah State University

[D8 Contributing Area](https://hydrology.usu.edu/taudem/taudem5/help53/D8ContributingArea.html)  
—   /   Official guide   /   N2

Edge contamination

Propagate unknown upstream support downstream of missing terrain. Report where counts are incomplete.

A boundary estimate cannot certify a closed basin.

Citation only. Check rights separately before reuse.

### S41   Braun et al. 2023

[Implicit algorithm for threshold stream power incision model](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2023JF007140)  
10.1029/2023JF007140   /   Publisher and indexed figure   /   N3

Equations 44–50 and convergence comparison

Compare iteration count and accuracy with threshold behavior and exponent changes.

Solver convergence cannot establish visual preservation.

Citation only. Check rights separately before reuse.

### S42   Salles 2019

[eSCAPE. Regional to global scale landscape evolution model v2.0](https://gmd.copernicus.org/articles/12/4165/2019/)  
10.5194/gmd-12-4165-2019   /   Sections   /   N4

§§2.1, 3.2.1 and Fig. 3

Compare shorter steps on the same initial terrain to detect loss of transient features despite convergence.

Mesh and erosion assumptions differ. No LP timestep inferred.

Citation only. Check rights separately before reuse.

### S43   Barnes, Lehman & Mulla 2014

[An efficient assignment of drainage direction over flat surfaces in raster digital elevation models](https://richard.science/sci/2014_flats.pdf)  
10.1016/j.cageo.2013.01.009   /   Sections   /   N5

§2.5 and appendix

A separate gradient can disambiguate flow over a draining flat without repeated small height edits.

A synthetic direction does not prove strict descent on the saved heights.

Citation only. Check rights separately before reuse.

## Vocabulary

|Question|Reusable search terms|Start with|Challenge|
|---|---|---|---|
|Authored network|DEM stream conflation, hydrography enforcement, directed vector snapping, ANUDEM, least-cost channel|S01–03, S09|Test forks, lakes and displaced channels against nearest-path methods|
|Regional joins|flow accumulation tiling, boundary graph, lateral inflow, source area decomposition, reentrant flow|S03–04|Trace repeated exits and disparate pixel areas|
|Grid bias|D8 anisotropy, D-infinity cardinal bias, Freeman MFD dispersion, rotating plane benchmark|S05–06|Compare orientation and area separately|
|Water storage|depression hierarchy, lake routing, selective breach, endorheic spill, nested reservoirs|S07–08|Check real sinks before conditioning|
|Valley form|first-order valley spacing, channel heads, tangential curvature, hillslope diffusion, divide mobility|S10–12|Check channel absence and one-sided slopes|
|River corridors|lateral migration, floodplain residence time, bank erosion, alluvial storage, bedrock width|S13–14, S26|Separate width from drainage area|
|Geology and coasts|stratigraphic control, caprock, headland relief, fjord ice, tectonic uplift, mountain front, volcanic island dissection|S15–18|Require regional support for specialty processes|
|Generation|feature curves, diffusion terrain, analytical erosion, multiscale amplification, DEM sketch synthesis, fractal roughness|S19–21, S28–29|Test structure before fine noise|
|Numerics|stream power incision, implicit solve, flux integration, knickpoint diffusion, FastScape, SPACE, GPU depression routing|S22–27|Seek stability and failures, not speed alone|
|Perception|terrain descriptor correlation, geomorphometry, perceived realism, illumination, DEM aggregation, masked LiDAR|S30–31, P14|Match physical support and visual scale|

## Reuse

|ID|Location|Disposition|Use and dependencies|Evidence limit|
|---|---|---|---|---|
|P01|Root • ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md|Reuse|D1–11 elevation and coasts, I1–7 drawing, H1–4 water, P1–7 methods.|Discovery index only. Older pending geography yields to later rulings.|
|P02|Audit • CEAROI_PHYS_REF_terrain-literature_v1.md|Reuse|49 prior records, search and access record, graphics and process annotation companions, primary paper recovery log.|Use original IDs and access grades. S01/G01, S18/G02, S21/G08, S20/G14 overlap. Check G03 for geology.|
|P03|Audit • CEAROI_LP_TERRAIN_ARCHITECTURE_AND_DELIVERY_PLAN_REVISED_2026-12-02.odt|Reuse|Sections 1, 7, 9 and decision page 20. Complete construction, native process and three-family goal.|Proposal. ph115 already tried a cover adapter. The three-family product remains open.|
|P04|approved_constructions/lp_f3_v5.json|Reuse|Preserved fv31 construction including source identities and dependencies. Use the complete input catalogue.|Exact 26 × 22 km fjord baseline only. No stretched window, isolated helper or descendant approval.|
|P05|obligations/records/*20261215 and obligations/REGISTRY.json|Reuse|District, range, R06, island and river rulings plus original ink. Cross-check lp_terrain_bindings.py and lp_district_window.py.|Partial marks and search envelopes carry different authority. R01, R04 and R11 require reconciliation if touched.|
|P06|lp_named_lake_controls.py, lp_waterway.py, lp_north_waterway.py, lp_channel_spine.py, lp_north_confluence.py|Incorporate|Bind bed, stage, network and confluence constraints before interpolation. Preserve cargo geometry.|Source contracts depend on approved placement. R06 needs the replacement outlet and both inflows.|
|P07|network_first.py, district_carver.py, lp_plain_catchment.py|Incorporate|v130/v153 producer chain, receiver checks, divide shoulder and spill handling. Retain level and rolling profiles separately.|D-115 coastal watershed logic needs explicit regional terminals here. No class transfer by name.|
|P08|terrain_inherited.py, terrain_history.py, terrain_basins.py, terrain_lateral.py, landscape_incision.py|Incorporate|Inherited relief and material state, finite storage, lateral transport, implicit multireceiver incision and slope tools.|Keep witness tests. Multiple-receiver process fields cannot substitute for final single-link checks. Exposure is a design control.|
|P09|F:/LP-terrain/ChatGPT/world_model/evidence/ph115/dependencies_r1/out/environment|Conditional|Installed Landlab 2.11 directory present. See P03 §7 and terrain_components.json for native adapter limitations.|No installation or import. Public SPACE requires single receivers. Final substep flux is insufficient to close total sediment.|
|P10|F:/LP-terrain/cold-archives/terrain-20261201-ar01e|Historical|Archive and associated verification manifests present. terrain_components.json retires lv87, qr91, cd106, ad107 and tf111 surfaces.|No restoration or seeding. Recheck manifests and dependent hashes if a specific witness is needed.|
|P11|evidence/p14river39 and production_research/channel_network.py|Reuse|C-039 accepted visual candidate for river through plains. Reuse centerline, channel controls and regression tests where applicable.|Does not qualify tributaries in a second district or an entire drainage network.|
|P12|evidence/wide49, relief50, sides51, breaks52|Reuse|C-049 wide context, C-050 exact drainage and relief, C-051 reduced stipple, C-052 local breaks. Use loop/CANDIDATES.json for VERIFY paths and hashes.|Reaching an open perimeter proves only local descent. Measurable breaks still failed visual intent.|
|P13|evidence/profiles53, joint54, reach55 and production_research/LP_E031_RESEARCH_RESET_2026-12-14.txt|Historical tests|C-053 lost 1,196 of 1,417 southeast runs after enforcement. Seven of 32 hard sections supported the full local goal in C-054. C-055 recovered none at those stations.|Keep negative witnesses. Selected difficult reaches do not estimate prevalence or prove mathematical impossibility.|
|P14|evidence/tracks15/SCALE-CHECK.txt and compare_r1/out/comparison.json|Reuse|368 Kansas and 854 Córdoba matches, same light and aggregation. Use six_stations and masked support. See inputs15.csv and reference_use.py.|compare_r1 supersedes match_r1. Nearest matches overlap. USGS 3DEP and IGN/CNIG PNOA attribution applies. Neither site is blind.|
|P15|evidence/tracks15/REGIONAL-CONTINUITY.md and network_r2/out|Reuse|8,502 C2 nodes. crossing_links and successor indices, native_yx, receiver_index, regional_count and common ocean trace.|C2 donor counts are inclusive. Do not infer discharge, exact 50 m crossing positions or an authored identity.|
|P16|evidence/through56/REPORT.md, verify_r2/out and inputs.json|Historical test|C-056 reached a modeled outlet one link beyond the junction. Wet stage exact. Two control interiors retained, external membership failed.|Keep both negative controls and original difference arrays. Changed context and water confound the apparent improvement.|
|P17|loop/README.txt, checkpoint.py, completion.py, safe_io.py, owned_process_v4.py, lp_production_store.py|Reuse|Existing launcher, obligations, input hashes, checkpoint, failure retention and independent readback.|No altered harness, range, shadow access or release. Frozen through 9 January 2027.|
|P18|production_research/valley_walls.py, valley_floors.py and VALLEY_REFINEMENT.txt|Historical test|Stamp 106 preserved roughness and shape in C-026, floor continuity in C-028. Retain broad slope and scalloping witnesses.|Suspended per author. Check prevalence at transfer only. Avoid tuning this example.|
|P19|evidence/tracks15/COAST-CHECK.txt, REPORT.txt and obligations/records/landforms_20261215|Conditional|Use original overlay discrepancy evidence, E017 as coastal study with E016 and E018 comparisons. Landform variety follows setting.|Earlier M10/M13 uncertainty superseded by mountain rulings. Study district does not require a particular cliff.|

## Decisions

|Question|Evidence|Counterevidence or gap|Proposed decision|Stop or rollback|
|---|---|---|---|---|
|Can the inherited branch carry regional flow?|P15–16, S02–04|5/58 inlets had possible paths at either radius. Wet continuation missing.|Trace the complete crossing relation before allocating elevations.|Hold unresolved links. A search miss alone is inconclusive.|
|Should every tributary have two steep sides?|P13–14, S10–11, S30–31|Earth sustained pairs are uncommon. Apparent model contrast already higher.|Check hierarchy, width variation and head fade in normal light.|Reject blanket incision. Retain C-051 comparison.|
|Can we relax drainage?|P05–06, P12, P16, S01, S12|Generated links may constrain new water. Physical mobility does not override authorship.|Keep exact baseline. Identify a minimal conflicting chain first.|Author ruling required for every changed constraint class.|
|Would D-infinity cure raking?|S05–06, P08|Multiple-flow algorithms can retain orientation bias.|Compare rotated synthetic controls before changing a process operator.|Do not replace final D8 validation.|
|Does more erosion help?|P03, P08–09, S10, S20–26|Spacing selection, cover, discretization and unknown runoff limit interpretation.|Test one retained operator only if structure alone is deficient.|Undo a change with mass, identity, appearance or transfer failures.|
|How do district types meet?|P04–07, P18–19, S13–19, S21|No calibrated mixture grain, material map or transition width.|Carry continuous divides, contacts and stages through irregular subregions.|Escalate a required landform conflict. No landmark tuning.|
|Which scaling method?|P17, S03–04, S27|Static graph reduction cannot evolve cross-tile slopes by itself.|Test one-domain equality, reversed order, replay and area propagation.|No expansion on a seam or unverified budget.|
|When to generalize?|P03, P11, P14, S30–31|Reference and review sites already informed development.|Lock a separate eligible site before tuning and repeat unchanged.|No release on one district or reference similarity alone.|

## Searches

|ID|Service|Exact search • 15 Dec 2026|Outcome / retained|Screening notes or leading titles|First result or request|
|---|---|---|---|---|---|
|Q01|Web index|terrain generation drainage erosion hydrology procedural mountains valleys rivers geology simulation review terrain synthesis authors 2025 2026|S20, S30|Applied Numerical Modelling of Landscape Evolution in Anthropogenic Landscapes: A Sys / Terrain descriptors for landscape synthesis, analysis and simulation|https://onlinelibrary.wiley.com/doi/full/10.1002/esp.70400|
|Q02|Web index|terrain river network extraction conflation DEM drainage alignment vector hydrography stream burning topology ANUDEM least cost|Discovery only|Stream network conflation with topographic DEMs / Drainage Network Analysis and Structuring of Topologically Noisy Vector Stream Data|https://www.sciencedirect.com/science/article/pii/S1364815216311124|
|Q03|Web index|procedural terrain generation hydrology river hierarchy Génevaux mountains Cordonnier uplift stream power terrain amplification multiscale erosion Schott|S01|Terrain generation using procedural models based on hydrology / Terrain Generation Using Procedural Models Based on Hydrology|https://www.cs.purdue.edu/cgvlab/www/resources/papers/Genevaux-ACM_Trans_Graph-2013-Terrain_Generation_Using_Procedural_Models_Based_on_Hydrology.pdf#page=3|
|Q04|Web index|fractal terrain procedural erosion landscape synthesis simulation terrain descriptors digital elevation model realism evaluation constraints example based ridges|Discovery only|A Review of Digital Terrain Modeling / A Review of Digital Terrain Modeling|https://www.cs.purdue.edu/cgvlab/www/resources/papers/Galin-Computer_Graphics_Forum-2019-A_Review_of_Digital_Terrain_Modeling.pdf#page=18|
|Q05|Web index|geomorphology valley spacing valley heads relief curvature drainage density channel initiation Perron Clubb hillslope soil diffusion|S10|Controls on the spacing of first-order valleys / Controls on the spacing of first-order valleys|https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2007JF000977|
|Q06|Web index|geophysics geology rock uplift lithology river capture divide migration erosion drainage alignment landscape evolution FastScape|S12|Drainage divide migration and implications for climate and biodiversity / Timescales of landscape response to divide migration and drainage capture: Implicatio|https://www.nature.com/articles/s43017-023-00511-z|
|Q07|Web index|Depression hierarchy Fill Spill Merge lakes outlets endorheic basins hydrology Barnes breaching Lindsay DEM|S07|Earth Surf. Dynam., 8, 431–445, 2020 / <visual_e|https://par.nsf.gov/servlets/purl/10173177#page=1|
|Q08|Web index|Landlab SPACE large scale eroder flow direction D8 D infinity numerical stability sediment mass conservation official docs|S23|User guide and example for the Landlab SPACE_large_Scale_eroder component - landlab / landlab.components.space.space_large_scale_eroder - landlab|https://landlab.csdms.io/tutorials/landscape_evolution/space/SPACE_large_scale_eroder_user_guide_and_examples.html|
|Q09|Web index|river valleys bedrock canyon widening lateral erosion floodplain deposition river meandering terraces model erosion lithology canyon formation|S13|Lithologic controls on valley width and strath terrace formation / Impacts of Lithologically Controlled Mechanisms on Downstream Bedrock Valley Widening|https://www.sciencedirect.com/science/article/pii/S0169555X16300150|
|Q10|Web index|terrain generation glacial erosion fjords glacial valleys mountains ice model coastal cliffs shoreline sediment evolution|S17|Forming Terrains by Glacial Erosion / Scilit / Fjord insertion into continental margins driven by topographic steering of ice|https://www.scilit.com/publications/1382fb3d1bdd7086be4ec676e8cea4d7|
|Q11|Web index|geographic reconstruction DEM hydrography alignment stream networks conflation raster vector downstream boundary coupling nested hydrology model terrain|S03|Stream network conflation with topographic DEMs / Stream network conflation with topographic DEMs|https://www.sciencedirect.com/science/article/pii/S1364815216311124|
|Q12|Web index|site:reddit.com/r/proceduralgeneration erosion drainage rivers terrain generation mountains straight lines grid artifacts|S33|Mock Erosion and Dendritic Rivers / Playing Around With Procedural Rivers|https://www.reddit.com/r/proceduralgeneration/comments/1v40wyb/mock_erosion_and_dendritic_rivers/|
|Q13|Web index|site:core.ac.uk procedural terrain generation erosion hydrology river networks|S34|Methods for Procedural Terrain / Methods for Procedural Terrain|https://fileserver-az.core.ac.uk/download/521287715.pdf#page=26|
|Q14|Web index|site:base-search.net geomorphology landscape evolution erosion hydrology|Discovery only|BASE OAI Interface 3.2 documentation / BASE OAI Interface 3.2 documentation|https://oai.base-search.net/index.html|
|Q15|Web index|site:refseek.com terrain erosion hydrology geography|Discovery only|Directorio de recursos de mapeo / Directory of Atlases and Mapping Resources|https://www.refseek.com/es/directorio/mapas|
|Q16|Web index|site:scholar.google.com procedural terrain erosion hydrology river networks|Discovery only|Google Scholar Search Help / Google Scholar Search Help|https://scholar.google.com/intl/en/scholar/help.html|
|Q17|Web index|terrain erosion drainage reconstruction site:hal.science terrain hydrology river networks geology|Discovery only|Four remarks on the growth of channel networks / The dynamics of fluvial erosion respond to soil erosion and surface runoff on hillslo|https://hal.science/hal-01500388v1/file/format_7.pdf#page=2|
|Q18|Web index|valley network DEM quantifying visual realism synthetic terrain geomorphometry topographic metrics power spectrum terrain synthesis evaluation|S31|Suren De / Terrain descriptors for landscape synthesis, analysis and simulation|https://dcgi.fel.cvut.cz/wp-content/wpallimport-dist/publications/pdf/publications-2022-rajasekaran-tap-ptrm-paper.pdf#page=1|
|Q19|Web index|coarse fine coupling drainage landscape evolution model boundary fluxes upstream catchment area nested grid landscape evolution badlands goSPL|Discovery only|Technical Guide — gospl v2026.7.14 Manual / Technical Guide — gospl v2024.09.01 Manual|https://gospl.readthedocs.io/en/stable/tech_guide/|
|Q20|Web index|river network terrain synthesis hydrological correction authored sketch ridge rivers terrain machine learning synthesis realistic terrain conditional GAN|S28|Interactive Example-Based Terrain Authoring with Conditional Generative Adversarial N / Interactive Example-Based Terrain Authoring with Conditional Generative Adversarial N|https://perso.liris.cnrs.fr/apeytavi/website/publication/hal-01583706/|
|Q21|Web index|"Terrain Amplification" multiscale erosion Schott PDF limitations flow|S21|Terrain Amplification using Multi-Scale Erosion / Terrain Amplification using Multi-scale Erosion|https://h-schott.github.io/p/mserosion/|
|Q22|Web index|"Physically-based analytical erosion" drainage oscillation PDF Benes 2024|Discovery only|Physically-based Analytical Erosion for fast Terrain Generation / Physically-based analytical erosion for fast terrain generation|https://diglib7.eg.org/items/0a412929-2e29-4bcb-a597-1a4b2cc558e2|
|Q23|Web index|terrain generation tectonic uplift fluvial erosion Cordonnier large terrains pdf drainage divides|S18|Large Scale Terrain Generation from Tectonic Uplift and Fluvial Erosion / Large Scale Terrain Generation from Tectonic Uplift and Fluvial Erosion|https://www.cs.purdue.edu/cgvlab/www/resources/papers/Cordonnier-Computer_Graphics_Forum-2016-Large_Scale_Terrain_Generation_from_Tectonic_Uplift_and_Fluvial_.pdf#page=3|
|Q24|Web index|Landlab flow director D infinity grid bias Prescott multiple flow directions D infinity bias validation 2025|S06|landlab.components.flow_director.flow_director_dinf - landlab / landlab.components.flow_director.flow_direction_dinf - landlab|https://landlab.csdms.io/generated/api/landlab.components.flow_director.flow_director_dinf.html|
|Q25|Web index|DEM breaching least cost hybrid Lindsay depressions drainage priority flood Barnes 2014|S08|Lindsay_geomorphometry_revised / richdem/include/richdem/depressions/Lindsay2016.hpp at master · r-barnes/richdem · Gi|https://jblindsay.github.io/ghrg/pubs/2021_Lindsay_geomorphometry.pdf#page=1|
|Q26|Web index|coastal cliff evolution wave action lithology shore platforms model USGS coastal sediment rocky coast|S16|USGS Professional Paper 1693 / Unraveling the dynamics that scale cross-shore headland relief on rocky coastlines: 1|https://pubs.usgs.gov/pp/pp1693/pp1693.pdf#page=94|
|Q27|Web index|USGS lidar 3dep Kansas rolling hills bare earth 1m DEM IGN Spain MDT05 PNOA bare earth elevation|Discovery only|USGS 3DEP 1m National Map  /  Earth Engine Data Catalog  /  Google for Developers / 1 meter Digital Elevation Models (DEMs) - USGS National Map 3DEP Downloadable Data Co|https://developers.google.com/earth-engine/datasets/catalog/USGS_3DEP_1m|
|Q28|Web index|Topo to raster streams drainage enforcement sinks contour esri limitations interpolation|S09|Why Does the Topo to Raster Tool Generate Inaccurate Elevation Values? / Topo to Raster (3D Analyst Tools) / ArcGIS Pro documentation|https://support.esri.com/en-us/knowledge-base/why-does-the-topo-to-raster-tool-generate-inaccurate-el-000012375|
|Q29|Web index|channel heads objective extraction high resolution Clubb morphology area slope transition|S11|Objective extraction of channel heads from high-resolution topographic data / Objective extraction of channel heads from high-resolution topographic data|https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/2013WR015167|
|Q30|Web index|FastScape implicit stream power limitations numerical diffusion knickpoint resolution Braun Willett Campforts|S22|Implicit Algorithm for Threshold Stream Power Incision Model / Keeping the edge: A numerical method that avoids knickpoint smearing when solving the|https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2023JF007140|
|Q31|Web index|site:arxiv.org terrain generation rivers erosion landscape hydrology simulation 2025 2026|S32|Visually Improved Erosion Algorithm for the Procedural Generation of Tile-based Terra / Microsoft Word - FlowsDT-Galveston_Debayan-Mandal_2025_All2|https://arxiv.org/abs/2210.14496|
|Q32|Web index|site:semanticscholar.org geomorphology procedural mountains landscape hydrology erosion|Discovery only|# Procedural Method for Fast Table Mountains Modelling in Virtual Environments / Revista Brasileira de Geomorfologia  -  v. 12, nº 3 (2011)|https://pdfs.semanticscholar.org/27c4/21ee0f91d71e066d01c353b14125489ed4ae.pdf#page=1|
|Q33|Web index|floodplain valley bottoms deposition lateral migration floodplain model sediment meander Howard erosion rivers|S14|Modeling framework for sediment deposition, storage, and evacuation in the floodplain / Sediment Transport Potential in a Hydraulically Connected River and Floodplain-Channe|https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2006WR005528|
|Q34|Web index|DEM terrain procedural fractal ridged multifractal noise terrain Musgrave synthesis erosion 1989 paper|S29|The synthesis and rendering of eroded fractal terrains / Scilit / The synthesis and rendering of eroded fractal terrains / Scilit|https://www.scilit.com/publications/e06357d6209f5590551fefbcc2a97a03|
|Q35|Web index|flow accumulation tiled DEM parallel exact boundary connections Barnes algorithm hydrology distributed flow accumulation|S04|Parallel non-divergent flow accumulation for trillion cell digital elevation models o / Environmental Modelling & Software 92 (2017) 202e212|https://www.sciencedirect.com/science/article/pii/S1364815216304984|
|Q36|Web index|lithology stratigraphy differential erosion procedural terrain cliffs canyons sandstone geology SIGGRAPH paper|S15|Physically-based analytical erosion for fast terrain generation / Dip, layer spacing, and incision rate controls on the formation of strike valleys, cu|https://onlinelibrary.wiley.com/doi/full/10.1111/cgf.15033|
|Q37|Web index|Prescott bias D infinity cardinal diagonal flow routing algorithm Earth surface dynamics 2025 multiple flow|S05|Earth Surf. Dynam., 13, 239–256, 2025 / https://doi.org/10.5194/egusphere-2024-1138|https://esurf.copernicus.org/articles/13/239/2025/esurf-13-239-2025.pdf#page=1|
|Q38|Web index|"Stochastic geomorphological transport" terrain erosion simulation deposition bedrock erosion|S26|erosiv - Home / erosiv - Stochastic Geomorphological Transport for Terrain Erosion Simulation|https://erosiv.studio/|
|Q39|Web index|"FastFlow" GPU drainage flow depression routing hydrology drainage basin|S27|FastFlow: GPU Acceleration of Flow and Depression Routing for Landscape Simulation / FastFlow|https://onlinelibrary.wiley.com/doi/full/10.1111/cgf.15243|
|Q40|Web index|"The stream power river incision model" Lague thresholds limitations sediment cover|S25|The stream power river incision model: evidence, theory and beyond / The stream power river incision model: evidence, theory and beyond / Scilit|https://wpg.forestry.oregonstate.edu/sites/default/files/seminars/2014_Lague_ESPL.pdf#page=9|
|Q41|Web index|"stream network conflation" DEM path displacement matching cells tributaries 2017|S02|Stream network conflation with topographic DEMs / Stream network conflation with topographic DEMs|https://www.sciencedirect.com/science/article/pii/S1364815216311124|
|Q42|Web index|"drainage hierarchy" Barnes depressions topology Earth Surface Dynamics depression hierarchy 2020|Discovery only|A global high-resolution hydrological model to simulate the dynamics of surface liqui / JOURNAL OF QUATERNARY SCIENCE (2020) 35(3) 422–432|https://gmd.copernicus.org/articles/19/6909/2026/|
|Q43|Web index|"terrain generation" landform geology islands volcanic island evolution erosion orographic drainage shield islands|S19|Realistic 3d Terrain Generation Through Procedural Water Bodies Using Artificial Drai / Physically-based analytical erosion for fast terrain generation|https://cgvr.cs.uni-bremen.de/theses/finishedtheses/proceduralWaterBodies/JudithBoekersMasterarbeit.pdf#page=19|
|Q44|Web index|"FastScape" landscape evolution model implicit river incision stream power numerical resolution Braun Willett 2013 official documentation|S24|Wolf, S. G., Huismans, R. S., Braun, J., Yuan, X. / fastscape/doc/source/models.rst at main · fastscape-lem/fastscape · GitHub|https://gfzpublic.gfz-potsdam.de/pubman/item/item_5011946_5/component/file_5012394/5011946.pdf#page=36|
|D1|scholar.google.com|procedural terrain generation hydrology erosion|Verification page only|Direct access check|https://scholar.google.com/scholar?q=procedural+terrain+generation+hydrology+erosion|
|D2|www.google.com|terrain generation drainage erosion|Redirect page only|Direct access check|https://www.google.com/search?q=terrain+generation+drainage+erosion|
|D3|duckduckgo.com|terrain generation drainage erosion|HTML fallback returned terrain-erosion-3-ways and Tzathas|https://html.duckduckgo.com/html/?q=terrain+generation+drainage+erosion|https://duckduckgo.com/?q=terrain+generation+drainage+erosion|
|D4|www.refseek.com|terrain generation erosion|Search shell only|Direct access check|https://www.refseek.com/search?q=terrain+generation+erosion|
|D5|core.ac.uk|terrain generation erosion|HTTP 403. Indexed excerpt via Q13.|Direct access check|https://core.ac.uk/search?q=terrain%20generation%20erosion|
|D6|www.base-search.net|terrain generation erosion|Bot challenge. No results.|Direct access check|https://www.base-search.net/Search/Results?lookfor=terrain+generation+erosion|
|D7|www.reddit.com|river erosion|Shell only. Direct thread via Q12.|Direct access check|https://www.reddit.com/r/proceduralgeneration/search/?q=river+erosion|
|D8|api.openalex.org|terrain generation hydrology|JSON results. Pivot to W4393288408.|Direct access check|https://api.openalex.org/works?search=terrain%20generation%20hydrology&per_page=5|
|D9|api.crossref.org|terrain generation hydrology|JSON metadata. DOI reference list verified.|Direct access check|https://api.crossref.org/works?query=terrain%20generation%20hydrology&rows=5|
|D10|www.semanticscholar.org|terrain generation hydrology|Empty HTTP 202. Indexed leads via Q32.|Direct access check|https://www.semanticscholar.org/search?q=terrain%20generation%20hydrology|
|D11|arxiv.org|terrain generation erosion|9 results shown. Q31 led to S32.|Direct access check|https://arxiv.org/search/?query=terrain+generation+erosion&searchtype=all|
|D12|OpenAlex|cites:W4393288408 · first 20|Forward|S26, S27 · iso-contour synthesis retained as lead|https://api.openalex.org/works?filter=cites:W4393288408&per_page=20&select=title,doi|
|D13|OpenAlex|cited_by:W4393288408 · first 20|Backward|S25, S28, S29 · duplicate Musgrave records collapsed|https://api.openalex.org/works?filter=cited_by:W4393288408&per_page=20&select=title,doi|
|D14|Crossref|10.1111/cgf.15033|References|Braun & Willett 10.1016/j.geomorph.2012.10.008|https://api.crossref.org/works/10.1111/cgf.15033|
|H1|Hydrology reviewer|DEM drainage preserving upscaling river network connectivity catchments FLOW hydrography Yamazaki|S35|Independent web search|https://hess.copernicus.org/articles/25/5287/2021/hess-25-5287-2021.html|
|H2|Hydrology reviewer|channel initiation small valleys slope area Montgomery Dietrich source areas valley heads erosion field|S36|Independent web search|https://www.nature.com/articles/336232a0|
|H3|Hydrology reviewer|drainage divide migration topographic metrics cross divide relief Forte Whipple stability|S37|Independent web search|https://repository.lsu.edu/geo_pubs/1260/|
|H4|Hydrology reviewer|site:hess.copernicus.org upscale flow directions iterative hydrography network IHU errors|S35|Independent web search|https://hess.copernicus.org/articles/25/5287/2021/hess-25-5287-2021.html|
|H5|Hydrology reviewer|Forte Whipple divide criteria "relief" erosion most reliable metrics 2018 abstract|S37|Follow-up|https://repository.lsu.edu/geo_pubs/1260/|
|G1|Graphics reviewer|terrain synthesis procedural river networks hydrology terrain modeling Strahler Cordonnier pdf|S01|Independent web search|https://perso.liris.cnrs.fr/eric.galin/Articles/2013-river-networks.pdf#page=1|
|G2|Graphics reviewer|terrain synthesis realism user study perception DEM terrain realism procedural generation pdf|S31|Independent web search|https://dcgi.fel.cvut.cz/wp-content/wpallimport-dist/publications/pdf/publications-2022-rajasekaran-tap-ptrm-paper.pdf#page=1|
|G3|Graphics reviewer|Seybold climate branching angles aridity pdf rivers|S38|Independent web search|https://agupubs.onlinelibrary.wiley.com/doi/10.1002/2016GL072089|
|G4|Graphics reviewer|site:mdpi.com multiscale topographic position deviation Lindsay landform DEM|S39|Independent web search|https://www.mdpi.com/2076-3263/9/7/322|
|G5|Graphics reviewer|multiscale geomorphometry landform diversity signature landforms geomorphons scale topographic position DEM earth research|—|Independent web search|—|
|G6|Graphics reviewer|site:science.org branching angles river networks climate Seybold aridity branching angles|—|Independent web search|—|
|G7|Graphics reviewer|multiscale topographic position landform classification Lindsay scale signature PDF terrain|—|Independent web search|—|
|N1|Numerics reviewer|Barnes parallel flow accumulation DEM arbitrary grids perimeter tiles algorithm arxiv|S04|Independent web search|https://rbarnes.org/sci/2017_barnes_parallel_flow_accum_published.pdf#page=1|
|N2|Numerics reviewer|flow accumulation DEM tile edge contamination uncertainty D8 flats numerical precision Barnes algorithm|S40|Independent web search|https://hydrology.usu.edu/taudem/taudem5/help53/D8ContributingArea.html|
|N3|Numerics reviewer|stream power incision model implicit numerical diffusion Fastscape Courant Braun erosion time steps primary paper|S41|Independent web search|https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2023JF007140|
|N4|Numerics reviewer|site:gmd.copernicus.org stream power model numerical diffusion implicit accuracy time step erosion|S42|Independent web search|https://gmd.copernicus.org/articles/12/4165/2019/|
|N5|Numerics reviewer|Barnes DEM flats resolution Garbrecht Martz floating precision drainage gradient pdf|S43|Independent web search|https://richard.science/sci/2014_flats.pdf|

