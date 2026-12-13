# Process literature evidence for the terrain audit

Date: 30 November 2026. Track: Physical Model, L0-L8. Status: Phase B support, written before the Phase C comparison or Phase D architecture. This file does not approve a generator, change a ruling, select physical parameters, or certify the existing terrain.

## Scope and access accounting

This scoped review covers physical landscape evolution, its numerical implementations, drainage and depression handling, landform metrics, and representative nonfluvial mechanisms. The parallel graphics review covers procedural generation, terrain amplification, machine learning and example transfer. The parent audit owns the starting Scholar query, the STAR2019 field map, project evidence, and integration. Adjacent searches used stream-power incision, landscape evolution models, sediment deposition, D-infinity, depression hierarchies, valley spacing, glacier erosion, aeolian sediment availability, coastal instability, frost cracking, landslides and karst development.

Access grades mean: **F**, primary full text accessed and relevant methods/results/limitations inspected; **D**, official documentation or source inspected; **A**, primary abstract or primary bibliographic record only. F does not mean every supplementary dataset or supplementary method was retrieved. An A entry is a documented ingestion gap, not a claim that the complete work was read. Bibliographic dates are publication dates, not the date a repository copy was deposited. All web access was on 30 November 2026. No terrain computation, generation, installation, source admission or canon change occurred in this review.

Layer applicability below describes relationships, not a newly authorized layer schema: planetary mechanics and geology enter L0-L4, terrain affects climate in L5-L7, and terrain, water storage and drainage interact with L8. The parent evidence inventory must establish exact current field names and resolve the attachment's v2 and authored-river conflicts before any implementation uses them.

## Fluvial mechanics and numerical solvers

### P01. Braun and Willett, 2013, FastScape implicit stream power

Jean Braun and Sean D. Willett. *A very efficient O(n), implicit and parallel method to solve the stream power equation governing fluvial incision and landscape evolution*. Geomorphology 180-181, 170-179. DOI [10.1016/j.geomorph.2012.10.008](https://doi.org/10.1016/j.geomorph.2012.10.008). **A for the original**: publisher PDF and web-tool ETH route returned 403. A CLI recheck obtained the ETH application shell, not paper text; [GFZ's primary record](https://gfzpublic.gfz.de/pubman/item/item_1945954) and its REST metadata contain no attached full text. OpenAlex reports closed access without a PDF URL, and the HAL DOI query returned zero records. Exact checks are retained under `F:/LP-terrain/ChatGPT/world_model/evidence/au121/literature_r1/out/` and `literature_r2/out/`; P02/P08 independently document the algorithm.

The method solves stream-power incision, schematically `dz/dt = U - K A^m S^n`, in downstream-to-upstream order rather than repeatedly solving a global dense system. Its O(N) work concerns one landscape step with a known drainage ordering, not a whole geological history or globe. Required inputs include elevations, receivers, contributing area, uplift/base levels and erodibility exponents. It is directly relevant to mountain channel profiles and L8 feedback, but the original abstract does not establish sediment budgets, channel widths, glacial morphology or 50 m effective detail. The original full-text access gap remains explicit.

### P02. Braun and Deal, 2023, threshold stream power and accuracy

Jean Braun and Eric Deal. *Implicit Algorithm for Threshold Stream Power Incision Model*. JGR Earth Surface 128, e2023JF007140. DOI [10.1029/2023JF007140](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2023JF007140). **F**, especially sections 5-8.

This extends the implicit algorithm to variable discharge and erosion thresholds, solving local nonlinear equations with Newton-Raphson iteration. For fixed receivers and linear slope exponent, backward stepping gives `z_i' = (z_i + U_i dt + c_i z_r')/(1+c_i)`, where `c_i = K_i A_i^m dt/L_ir`; area is evaluated from the previous surface. Its accuracy example uses 100 points over 100 km and 2,000 steps over 1 Myr, rather than demonstrating 50 m terrain fidelity. First-order differencing smooths knickpoints, and large-step stability does not imply accurate transient evolution. Cëaroi applicability is conditional on forcing, drainage updates and error checks; threshold behavior and illiriac erodibility cannot be chosen from numerical convenience.

### P03. Whipple and Tucker, 1999, physical meaning of stream power

Kelin X. Whipple and Gregory E. Tucker. *Dynamics of the stream-power river incision model: Implications for height limits of mountain ranges, landscape response timescales, and research needs*. JGR 104(B8), 17661-17674. DOI [10.1029/1999JB900120](https://doi.org/10.1029/1999JB900120). [University full-text reprint](https://sseh.uchicago.edu/doc/Whipple_and_Tucker_1999.pdf). **F**, 14 pages.

Rivers transmit climatic and tectonic changes through mountain landscapes and set the boundary elevations to which hillslopes respond. The detachment-limited law yields `S = (U/K)^(1/n) A^(-m/n)` at steady state under uniform assumptions, so relief is a coupled outcome of uplift, discharge, erodibility and exponents. The work treats bedrock-incising mountain systems and response over geological time, not individual vessel hydraulics or an alluvial transport model. Inputs include tectonic/base-level history, discharge scaling and rock-process parameters. It supports district-dependent mountain behavior, while warning against universal constants or inferring the authored peak ceiling directly from this one law.

### P04. Tucker and Hancock, 2010, landscape-evolution review

Gregory E. Tucker and Gregory R. Hancock. *Modelling landscape evolution*. Earth Surface Processes and Landforms 35(1), 28-50. DOI [10.1002/esp.1952](https://onlinelibrary.wiley.com/doi/10.1002/esp.1952). **A**: abstract and references accessed; the PDF route redirected to the abstract. [CU's primary publication record](https://experts.colorado.edu/display/pubid_83785) and [CSDMS](https://csdms.colorado.edu/wiki/Reference:Reference-000064) identify closed access, while a CLI author-site check redirected to the current profile without a manuscript. OpenAlex returned only the closed publisher location, and a HAL DOI query found no record; checks are retained in au121 literature_r1/r2.

The accessible abstract frames landscape models as explicit hypotheses about transport processes that need field, laboratory and natural-experiment tests. It identifies incomplete process knowledge and computational limitations rather than offering one universally sufficient model. Inputs, numerical extent and equations cannot responsibly be reconstructed from an inaccessible full review. Its direct relevance is evidence discipline across L0-L8, but the complete review remains an ingestion gap and is not used here to justify a particular solver or architecture.

### P05. Shobe, Tucker and Barnhart, 2017, SPACE 1.0

Charles M. Shobe, Gregory E. Tucker and Katherine R. Barnhart. *The SPACE 1.0 model: a Landlab component for 2-D calculation of sediment transport, bedrock erosion, and landscape evolution*. GMD 10, 4577-4604. DOI [10.5194/gmd-10-4577-2017](https://gmd.copernicus.org/articles/10/4577/2017/gmd-10-4577-2017.pdf). **F**, particularly equations, verification and section 9.2.

SPACE separates bedrock `B` and sediment cover `H`, with `z=B+H`, bedrock lowering by erosion, and sediment change from entrainment and deposition. Bedrock erosion is shielded approximately by `exp(-H/H*)`, while deposition depends on sediment discharge and settling. Verification uses 20 by 20 cells at 100 m; a coupled example uses 50 by 50 cells at 100 m over 300 kyr. Inputs include routing/discharge, substrate and sediment erodibility, cover, porosity, settling and uplift. This is relevant to canyon floors, alluvial plains and L8 sediment storage, but original SPACE parameterizes channel width, omits the tools effect, and places a channel in one grid cell regardless of physical width. It cannot by itself certify cargo passage or realistic broad channel banks.

### P06. Yuan and colleagues, 2019, implicit erosion-deposition

X. P. Yuan, Jean Braun, Laure Guerit, Delphine Rouby and Guillaume Cordonnier. *A New Efficient Method to Solve the Stream Power Law Model Taking Into Account Sediment Deposition*. JGR Earth Surface 124, 1346-1365. DOI [10.1029/2018JF004867](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2018JF004867). **F**.

The method adds sediment deposition to stream-power erosion through an iterative implicit solution with O(N) scaling under its tested convergence regime. It couples erosion to incoming sediment and deposition rather than assuming every eroded grain disappears, allowing source-to-sink aggradation and channel relocation. Alongside kilometre-spacing experiments, 15 by 10 km experiments use 100 and 20 m spacing to examine shorter landforms. Inputs include the initial surface, drainage, uplift, rainfall, erodibility and deposition parameters. This is relevant to raised plains, forelands and valley-floor material accounting; convergence, receiver changes and the applicability of averaged sediment laws still require independent assessment. The paper's efficient deposition scheme does not authorize unbudgeted dry-hollow filling.

## Community frameworks and exact component limits

### P07. Hobley and colleagues, 2017, Landlab framework

Daniel E. J. Hobley, Jordan M. Adams, Sai Siddhartha Nudurupati, Eric W. H. Hutton, Nicole M. Gasparini, Erkan Istanbulluoglu and Gregory E. Tucker. *Creative computing with Landlab: an open-source toolkit for building, coupling, and exploring two-dimensional numerical models of Earth-surface dynamics*. Earth Surface Dynamics 5, 21-46. DOI [10.5194/esurf-5-21-2017](https://esurf.copernicus.org/articles/5/21/2017/esurf-5-21-2017.html). [Full-text repository copy](https://repository.library.noaa.gov/view/noaa/51518/noaa_51518_DS1.pdf). **F**.

Landlab supplies regular and irregular grids, fields, reusable numerical operators and components that exchange named data. Its algorithmic contribution is component/grid separation and explicit coupling, not one equation that produces every landform. Examples span landscape evolution, ecohydrology and flood routing on two-dimensional grids, not a validated 50 m globe. Required inputs and units belong to each component, and coupled components must agree about grid, boundaries, sequencing and state. It is relevant throughout L0-L8 as reusable infrastructure; installing Landlab alone establishes neither a calibrated physical model nor morphology acceptance.

### P08. fastscapelib, official eroder documentation

[Official C++ eroder documentation](https://fastscapelib.readthedocs.io/en/latest/api_cpp/eroder.html), [official repository](https://github.com/fastscape-lem/fastscapelib). **D**, documentation accessed, no package installed or benchmark executed.

The stream-power eroder uses implicit first-order finite differences, direct updates for `n=1` and nonlinear iteration otherwise. The documentation explicitly limits multiple-flow-direction support to the linear case and says contributing area is not implicit, so long steps can change transient results despite stability. Existing depression behavior depends on the flow graph; limiting incision avoids creating new depressions but is not a finite-water lake model. Linear hillslope diffusion uses an alternating-direction implicit method on raster grids with its specified boundary treatment. Inputs include a grid, flow graph, elevations, area and coefficients; applicability includes relief and L8 coupling, while sediment, lithology and other process families are separate concerns.

### P09. Installed Landlab 2.11.0 and current component documentation

**D**, read-only local inspection: `F:/LP-terrain/ChatGPT/world_model/evidence/ph115/dependencies_r1/out/environment/Lib/site-packages/landlab-2.11.0.dist-info/METADATA` reports Landlab 2.11.0 and MIT licensing. The installed `landlab/components/space/space_large_scale_eroder.py` was inspected alongside the [official user guide](https://landlab.csdms.io/tutorials/landscape_evolution/space/SPACE_large_scale_eroder_user_guide_and_examples.html).

The installed `SpaceLargeScaleEroder` distinguishes bedrock, cover and sediment flux and states that it does not erode depressions or adverse slopes. Deposition behavior differs between mapped flooded depressions and isolated pits, and the class states that it has no adaptive time stepper. The current tutorial describes a forward-time stepping limitation, but that statement must not be generalized to every Landlab eroder or substituted for exact installed implementation analysis. Routing and discharge are supplied separately. This matters to Cëaroi because a component invocation with stale receivers or incorrectly mapped depressions can preserve numerical drainage while misrepresenting landform evolution; no installed-component runtime or full conservation test was performed in this audit.

### P10. Salles, 2016, Badlands publications

Tristan Salles. *Badlands: A parallel basin and landscape dynamics model*. SoftwareX 5, 195-202, DOI [10.1016/j.softx.2016.08.005](https://doi.org/10.1016/j.softx.2016.08.005). Tristan Salles and Luke Hardiman. *Badlands: An open-source, flexible and parallel framework to study landscape dynamics*. Computers & Geosciences 91, 77-89, DOI [10.1016/j.cageo.2016.03.011](https://doi.org/10.1016/j.cageo.2016.03.011). These are separate papers, verified through publisher records and the [official citation list](https://badlands.readthedocs.io/en/latest/cite.html); Hardiman's given name is confirmed by the [author group's publication record](https://www.earthbyte.org/computers-geosciences-an-open-source-flexible-and-parallel-framework-to-study-landscape-dynamics-2/).

**SoftwareX: F, indexed author-uploaded text recovered on 30 November.** The [author's public manuscript](https://www.researchgate.net/publication/308929677_Badlands_A_parallel_basin_and_landscape_dynamics_model) was read from title through references, sections 1-5, eight manuscript pages. No local PDF custody or visual figure inspection is claimed. It uses TIN finite volumes for `dz/dt = U - divergence(q_s)`, stream-power incision, creep and sediment redistribution, with explicit CFL-limited stepping. Ordered sub-basins exchange sediment through ghost junctions and are balanced with METIS; ordering and some elevation updates remain serial, and several arrays are globally replicated. Inputs include initial topography, rainfall, sea level, uplift and process coefficients. Its 75 by 78 km demonstration uses about 90-130 m spacing over 200 kyr, not a 50 m world. Uniform material properties, no bedrock/regolith distinction, no entrainment threshold, and omitted aeolian/dissolution processes limit transfer. It provides relevant drainage/parallelization evidence for L8 and basin evolution, not automatic satisfaction of authored geography or illiriac material calibration.

**Computers & Geosciences: A remains.** Its original full text was not recovered. The later open primary article P11 and official documentation remain separately inspected evidence rather than substitutes for reading that original. The earlier both-originals-unavailable statement is superseded only for SoftwareX.

### P11. Salles, Ding and Brocard, 2018, pyBadlands

Tristan Salles, Xuesong Ding and Gilles Brocard. *pyBadlands: A framework to simulate sediment transport, landscape dynamics and basin stratigraphic evolution through space and time*. PLOS ONE 13(4), e0195557. DOI [10.1371/journal.pone.0195557](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0195557). **F**; [official process documentation](https://badlands.readthedocs.io/en/latest/proc.html) also inspected.

pyBadlands uses a triangular network and finite-volume continuity, with single-steepest-direction drainage and selectable detachment, transport and mixed erosion laws. It links land sediment transfer, marine redistribution and carbonate production, driven by tectonic, precipitation, sea-level and wave histories. The authors explicitly target regional to continental evolution over roughly 10^3 to 10^7 years and disclaim accurate individual-channel and engineering prediction. Example algorithms include `E = K P^l(PA)^m S^n` and sediment-capacity comparisons, not just a roughness filter. This is relevant to large-scale L0-L8 source-to-sink consistency and coast/shelf history, but its reduced-complexity process assumptions cannot automatically satisfy 50 m effective morphology, cargo hydraulics, or every district.

## Routing, depressions and finite water

### P12. Tarboton, 1997, D-infinity

David G. Tarboton. *A new method for the determination of flow directions and upslope areas in grid digital elevation models*. Water Resources Research 33(2), 309-319. DOI [10.1029/96WR03137](https://doi.org/10.1029/96WR03137). **F**, [26-page author web version](https://hydrology.usu.edu/dtarb/dinf.pdf) accessed after the university repository PDF returned 403.

The method chooses the steepest downslope direction among eight triangular facets and splits contributing flow between its two bounding neighbours. This reduces D8 direction bias and some multiple-flow dispersion, although the paper explicitly acknowledges residual dispersion and cell mixing. Tests include analytical cones/planes, a 30 m Walnut Gulch DEM and a 2 m Tennessee Valley DEM. Inputs are gridded elevations and boundaries; the original implementation preprocesses pits and flats using filling/D8 procedures. It is relevant to L8 accumulation and resolution-dependent hillslope flow, but partitioning upslope area is not finite-water lake storage, physical divergence at two lake outlets, or an erosion law.

### P13. Barnes, Lehman and Mulla, 2014, Priority-Flood

Richard Barnes, Clarence Lehman and David Mulla. *Priority-flood: An optimal depression-filling and watershed-labeling algorithm for digital elevation models*. Computers & Geosciences 62, 117-127. DOI [10.1016/j.cageo.2013.04.024](https://doi.org/10.1016/j.cageo.2013.04.024). [Full author manuscript](https://richard.science/sci/2014_depressions.pdf). **F**.

Priority-Flood propagates inward from outlets with a priority queue, using a simpler queue inside discovered depressions to reduce work. Its bounds depend on value type and queue, including O(N) integer and O(N log N) general floating-point cases. It accepts regular or irregular connectivity and topography; its output is a drainage/filling construction, not geological deposition or a real-water budget. Its relevance to L8 is identifying drainage obstacles and watershed labels. Applying its filled elevations as actual dry terrain requires a separate physical justification, particularly for sanctioned closed basins, lakes and rift depressions.

### P14. Barnes, Callaghan and Wickert, 2021, Fill-Spill-Merge

Richard Barnes, Kerry L. Callaghan and Andrew D. Wickert. *Computing water flow through complex landscapes, Part 3: Fill-Spill-Merge: flow routing in depression hierarchies*. Earth Surface Dynamics 9, 105-121. DOI [10.5194/esurf-9-105-2021](https://esurf.copernicus.org/articles/9/105/2021/index.html). **F**.

This method represents nested depressions, fills them with finite water, routes overflow through geographic connections, and merges water bodies only when they fill to shared spill levels. Storage obeys the basin relationship `V(eta) = sum a_i max(eta-z_i,0)` rather than raising the land to the water surface. Demonstrations use DEM study areas and compare algorithm performance, not geological erosion or a full-world hydraulic forecast. Inputs are bed topography, depression hierarchy, runoff volumes and outlets; actual water balance additionally depends on forcing and losses. It directly informs L8 lakes, dry basins and spillways while preserving the distinction between bed, water and sediment.

### P15. Jain and colleagues, 2024, FastFlow

Aryamaan Jain, Bernhard Kerbl, James Gain, Brandon Finley and Guillaume Cordonnier. *FastFlow: GPU Acceleration of Flow and Depression Routing for Landscape Simulation*. Computer Graphics Forum 43(7), e15243. DOI [10.1111/cgf.15243](https://doi.org/10.1111/cgf.15243). [Full author PDF](https://aryamaanjain.github.io/pdf/2024/fastflow.pdf). **F**, 13 pages.

FastFlow computes tree accumulation by rake-compress pointer jumping and handles depression connections through a minimum-spanning-tree formulation related to Boruvka's algorithm. Its parallel iteration counts are O(log N) for flow and O(log squared N) for depression routing under the stated processor assumptions. Benchmarks include 512 squared through 4096 squared grids and scaling to 8192 squared; tested hardware speedups are not full-world estimates. Inputs include topography, initial discharge, recipients/donors and outflow masks. It is relevant to L8 computational cost, but the published implementation is single-recipient, MFD is future work, and fast routing alone does not validate terrain shape or finite-water states.

## Soil, hillslopes, mass wasting and weathering

### P16. Roering, Kirchner and Dietrich, 1999, nonlinear soil transport

Joshua J. Roering, James W. Kirchner and William E. Dietrich. *Evidence for nonlinear, diffusive sediment transport on hillslopes and implications for landscape morphology*. Water Resources Research 35(3), 853-870. DOI [10.1029/1998WR900090](https://doi.org/10.1029/1998WR900090). [Full author reprint](https://seismo.berkeley.edu/~kirchner/reprints/1999_29_Roering_nonlinear.pdf). **F**.

The field comparison uses approximately 2 m laser topography in five soil-mantled Oregon basins. Its nonlinear flux is `q_s = -D grad(z)/(1-(abs(grad(z))/S_c)^2)`, producing convex crests and steep planar lower slopes in its applicable regime. Site calibrations give `D=0.0031-0.0045 m^2/yr` and `S_c=1.20-1.35`, with sensitivity to the assumed erosion rate. Inputs include mobile soil, terrain, coefficients and boundary fluxes. It informs Cëaroi soil-covered hills, but does not govern intact cliffs or replace explicit failure; its near-critical singularity needs appropriate numerics. Those Earth calibrations are context, not chosen Cëaroi constants.

### P17. Heimsath and colleagues, 1997, soil production

Arjun M. Heimsath, William E. Dietrich, Kunihiko Nishiizumi and Robert C. Finkel. *The soil production function and landscape equilibrium*. Nature 388, 358-361. DOI [10.1038/41056](https://www.nature.com/articles/41056). **F, indexed author-uploaded primary text**: root recovered the [author upload](https://www.researchgate.net/publication/32032413_The_Soil_Production_Function_and_Landscape_Equilibrium) after the publisher route failed. The upload identifies Heimsath as contributor; methods, results and limitations on pages 358-361 were read. The indexed scan includes unrelated preceding-article text, which is excluded, and imperfect equation/table OCR. No publisher PDF or supplementary dataset is claimed.

Two independent methods compare soil depth with production: curvature under a steady-depth transport balance, and cosmogenic nuclides in underlying bedrock. Four small greywacke ridges in Tennessee Valley were surveyed at 1-3 m spacing. Inputs include depth, density, material, topography and exposure assumptions; this is hillslope evidence, not a global simulation. Production decreases approximately exponentially with depth, but the data do not reject a near-zero-peaked alternative. Local steady soil thickness can coexist with changing whole-landscape form. Cëaroi relevance is separating substrate conversion, transported cover and lithological response; no numerical weathering coefficient or illiriac response is adopted. P18 separately documents the software's exponential parameterization.

### P18. Landlab ExponentialWeatherer, official source

[Official component source](https://landlab.csdms.io/_modules/landlab/components/weathering/exponential_weathering.html). **D**.

The component computes `P = P0 exp(-H/Hp)` from soil depth and two supplied coefficients. Its source says it calculates production at core nodes; it does not itself transport that sediment or move every coupled field. An integrated variant exists, so names and time integration must be distinguished. The code is grid-scale agnostic and its tiny example is a software demonstration, not geological calibration. Applicability is material accounting at terrain/L8 interfaces, with `P0` and `Hp` requiring local evidence or an author-approved fictional-material hypothesis rather than the software defaults.

### P19. Campforts and colleagues, 2020, HyLands

Benjamin Campforts, Charles M. Shobe, Philippe Steer, Matthias Vanmaercke, Dimitri Lague and Jean Braun. *HyLands 1.0: a hybrid landscape evolution model to simulate the impact of landslides and landslide-derived sediment on landscape evolution*. GMD 13, 3863-3886. DOI [10.5194/gmd-13-3863-2020](https://gmd.copernicus.org/articles/13/3863/2020/gmd-13-3863-2020.html). **F**.

HyLands couples deep-seated landslide initiation, nonlocal downslope sediment redistribution and SPACE-like fluvial erosion/deposition with explicit mass accounting. Its sediment transport distance increases as slopes approach a critical gradient, while failed material can block channels. The Namche Barwa experiment uses 1918 by 1149 cells, 20 m spacing resampled from 30 m SRTM, about 960 square km and 500 years; interpolation did not add measured detail. Inputs include topography, cohesion/friction, failure statistics, erosion and sediment parameters. It informs steep district scars, deposits and L8 blockage, but the paper does not claim exact regional reconstruction; shallow slides and in-scar deposition are omitted, and small noisy cells can create false failures.

### P20. Hales and Roering, 2007, frost cracking

T. C. Hales and Joshua J. Roering. *Climatic controls on frost cracking and implications for the evolution of bedrock landscapes*. JGR Earth Surface 112, F02033. DOI [10.1029/2006JF000616](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2006JF000616). **F**.

The study combines one-dimensional conductive heat flow with a segregation-ice proxy depending on temperature gradients and unfrozen water. It integrates cracking potential in an Earth-calibrated -3 to -8 degrees C window with water access, rather than treating every zero crossing equally; cited ordinary-rock thermal diffusivity is about 1-2 square mm/s. Annual calculations extend to a 20 m lower boundary and are compared with rockfall/scree observations, not a continental erosion simulation. Inputs include seasonal temperature, diffusivity, water access and rock properties. It informs cold-weather sediment supply, but those temperature/material responses are not adopted for illiriac substrate.

## Landform measurements and interpretation

### P21. Hack, 1957, longitudinal profiles and length-area scaling

John T. Hack. *Studies of longitudinal stream profiles in Virginia and Maryland*. USGS Professional Paper 294-B. DOI [10.3133/pp294B](https://pubs.usgs.gov/publication/pp294B). **F**, [official report](https://pubs.usgs.gov/pp/0294b/report.pdf) recovered through bounded CLI retrieval after web-tool failures, 59 PDF pages and 8,952,771 bytes; exact PDF/text hashes are in au121/literature_r1/out/CEAROI_PHYS_LOG_process-paper-access_v1.json. Relevant reading includes methods, the length-area section (report pages 63-67) and material/profile limitations (86-89).

Hack measured over 100 locations in seven Virginia/Maryland areas, with basin sizes 0.12-375 square miles and field/topographic measurements rather than a simulation grid. He found `L=1.4 A^0.6` with miles and square miles locally, but explicitly reported approximately 0.7 exponents in western areas and limited the 0.6 equation to the studied region. Profiles also depend on sediment size, lithology, jointing, weathering, relief and channel geometry. Inputs for comparison therefore include extracted channel length/area and geological/material context. It informs L8 and district variation, but neither a universal 0.6 gate nor one fixed branching pattern follows from this evidence.

### P22. Horton, 1945, network descriptors

Robert E. Horton. *Erosional development of streams and their drainage basins; hydrophysical approach to quantitative morphology*. GSA Bulletin 56(3), 275-370. DOI [10.1130/0016-7606(1945)56[275:EDOSAT]2.0.CO;2](https://doi.org/10.1130/0016-7606(1945)56%5B275:EDOSAT%5D2.0.CO;2). **F**, [university reprint](https://pdodds.w3.uvm.edu/research/papers/others/1945/horton1945a.pdf), 50 spread-pages, 24,914,415 bytes, retrieved by bounded CLI after the web tool's size rejection. OCR has rotated/poor regions; inspected readable text includes network laws/qualifications (journal pages 281-303), process summary and development/vegetation discussion (353-355); see au121/literature_r1 hashes.

Horton links network descriptors to runoff, soil resistance and competing erosion rather than drawing one immutable drainage tree. Drainage density is `Dd=sum(L)/A`, and stream number/length laws describe approximate geometric progressions by order. Examples range from small to several-hundred-square-mile mapped basins, not a fixed-resolution terrain simulator. He explicitly notes missing low-order mapped streams, lake interruptions, incomplete basins and heterogeneity as qualifications. Inputs are consistent maps, basin definitions and hydrophysical/geological context. Cëaroi relevance is L8/district comparison and history-dependent dissection, with no universal ratio adopted as a sufficient terrain-quality test.

### P23. Strahler, 1957, watershed geomorphology

Arthur N. Strahler. *Quantitative analysis of watershed geomorphology*. Transactions AGU 38(6), 913-920. DOI [10.1029/TR038i006p00913](https://doi.org/10.1029/TR038i006p00913). [Full university reprint](https://pdodds.w3.uvm.edu/files/papers/others/1957/strahler1957a.pdf). **F**, scan/OCR limitations noted.

Strahler distinguishes dimensional basin measures from dimensionless comparisons and describes network, relief, slope and hypsometric descriptors. Stream ordering compares hierarchy rather than treating every tributary as equal, and order-based length/number relationships summarize networks. Inputs are delineated basins, elevations and consistently extracted streams; the paper is observational/methodological, not a raster generator with one fixed cell size. It informs L8 and district comparison, with basin scale and geological setting matched. Its own caution about incompletely established general laws argues against adopting one worldwide stream-order ratio as sufficient proof of realistic terrain.

### P24. Strahler, 1952, hypsometry

Arthur N. Strahler. *Hypsometric (area-altitude) analysis of erosional topography*. GSA Bulletin 63(11), 1117-1142. DOI [10.1130/0016-7606(1952)63[1117:HAAOET]2.0.CO;2](https://doi.org/10.1130/0016-7606(1952)63%5B1117:HAAOET%5D2.0.CO;2). **A**, primary metadata/abstract and [NTIS government reprint record ADA297778](https://ntrl.ntis.gov/NTRL/dashboard/searchResults/titleDetail/ADA297778.xhtml). Publisher full text and two official DTIC PDF routes were inaccessible/403; a cited UNC course copy is now 404. A speculative Internet Archive identifier yielded no metadata and no readable paper, not a verified archival copy; au121/literature_r1-r3 retains those outcomes.

Hypsometry describes basin area above relative elevation after normalizing area and relief. A height-distribution integral is a compact descriptor, not a unique explanation of the terrain's origin. It requires meaningful basin boundaries and a topographic surface, with no fixed simulation resolution implied by the method. Cëaroi relevance is checking relief distributions by class and drainage unit alongside spatial and geological evidence. The original full paper was not ingested, so age-stage interpretations or numerical bands are not adopted from it.

### P25. Perron, Kirchner and Dietrich, 2009, valley spacing

J. Taylor Perron, James W. Kirchner and William E. Dietrich. *Formation of evenly spaced ridges and valleys*. Nature 460, 502-505. DOI [10.1038/nature08174](https://doi.org/10.1038/nature08174). [Full university reprint](https://sseh.uchicago.edu/doc/Perron_et_al_2009.pdf). **F**.

Competition between soil creep and stream incision selects valley spacing, with characteristic length `Lc = (D/K)^(1/(2m+1))` in this model. Regular parallel valleys are therefore not automatically artificial. The five homogeneous-substrate field sites have wavelengths approximately 30-321 m, some below what 50 m cells can represent. Inputs are terrain and process parameters; applicability is context-matched hillslope/network comparison, not a global spacing rule or approval of an unchanged seed. Soil, lithology and climate limits must remain attached to the inference.

### P26. Rodriguez-Iturbe and colleagues, 1992, optimal channel networks

Ignacio Rodriguez-Iturbe, Andrea Rinaldo, Riccardo Rigon, Rafael L. Bras, A. Marani and E. Ijjász-Vásquez. *Energy dissipation, runoff production, and the three-dimensional structure of river basins*. Water Resources Research 28(4), 1095-1103. DOI [10.1029/91WR03034](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/91WR03034). **A**, primary abstract/metadata and [EPFL record](https://infoscience.epfl.ch/entities/publication/d315909f-0ad4-499b-8451-09b3559cea64); its linked accepted manuscript returned 403. Related 1992 *Minimum energy and fractal structures of drainage networks*, DOI [10.1029/92WR00801](https://doi.org/10.1029/92WR00801), was catalogued but not fully ingested.

Optimal-channel-network work relates drainage structure to an energy-minimization principle under specified runoff and basin constraints. Its algorithmic premise is searching admissible networks under a physical cost, not asserting that any fractal tree explains actual geology. The accessible abstracts do not justify an exact cost exponent, numerical scale or universal metric band here. Potential Cëaroi relevance is L8 network statistics and alternative physical interpretations, with uplift, structure and multiple outlets still outside what an optimized abstract tree alone establishes. Complete primary full-text ingestion remains open.

## Glacial, aeolian, coastal and karst processes

### P27. Egholm and colleagues, 2009, glacial erosion and relief

David L. Egholm, Søren B. Nielsen, Vivi K. Pedersen and J. E. Lesemann. *Glacial effects limiting mountain height*. Nature 460, 884-887. DOI [10.1038/nature08263](https://doi.org/10.1038/nature08263). [Full university reprint](https://glaciers.pdx.edu/fountain/readings/TopicsInGeomorphology/EgholmEtAl2009_GlacialEffectsMountainHeight.pdf). **F**, methods summary; complete online supplementary methods not retrieved.

The study links climate-controlled glacial erosion, ice dynamics and isostatic response to mountain elevation distributions. A regional Sierra Nevada experiment begins with 90 m SRTM terrain over approximately 90 by 45 km and evolves for 100 kyr; the broader hypsometry analysis uses 3-arcsecond tiles. Ice-flow and sliding-related erosion create distinct cirques, hanging valleys, arêtes and deep troughs rather than a generic fluvial dendrite. Inputs include snowline/ice forcing, terrain, rock response and uplift/isostatic assumptions. It informs glacial mountains and fjords across terrain/climate/L8, but neither a universal peak ceiling nor a specific illiriac glacial erosion constant follows from it.

### P28. Liebl and colleagues, 2023, glacial model comparison

Moritz Liebl, Jörg Robl, Stefan Hergarten, David Lundbek Egholm and Kurt Stüwe. *Modeling large-scale landform evolution with a stream power law for glacial erosion (OpenLEM v37): benchmarking experiments against a more process-based description of ice flow (iSOSIA v3.4.3)*. GMD 16, 1315-1343. DOI [10.5194/gmd-16-1315-2023](https://gmd.copernicus.org/articles/16/1315/2023/gmd-16-1315-2023.html). **F**.

The paper compares a reduced glacial stream-power model with a more process-rich ice-flow model under matched settings. Tests include 20 by 40 km at 100 m cells and a larger 3000 by 2000-cell, 100 m case with repeated glacial cycles. Similar aggregate erosion or valley widths can coexist with different cross sections: laterally extended centerline ice thickness produces flatter floors and steeper walls than the comparator. Inputs include terrain, ice forcing, erosion/sliding laws and boundaries. It directly informs fjord and alpine evaluation, showing why a plausible total erosion statistic does not establish realistic walls and floors; neither comparator is declared universal ground truth.

### P29. Hoonhout and de Vries, 2016, aeolian availability

Bas M. Hoonhout and Sierd de Vries. *A process-based model for aeolian sediment transport and spatiotemporal varying sediment availability*. JGR Earth Surface 121(8), 1555-1575. DOI [10.1002/2015JF003692](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/2015JF003692). **F**. [Official AeoLiS model description](https://aeolis.readthedocs.io/en/update_documentation/user/model_description.html) also inspected, **D**.

The model separates wind carrying capacity from the quantity of grains actually available, with multiple fractions and controls such as moisture and surface armouring. An advection-relaxation balance moves airborne sediment toward capacity only as available material permits. The paper tests prototype cases and two wind-tunnel experiments, not planetary dune fields at 50 m. Inputs include wind histories, bed grains/layers, moisture, vegetation and relevant water forcing. It informs dunes and exposed coastal sediment, but cannot justify wind roughening every dry district; Earth grain thresholds and water/material interactions require an illirium checkpoint before transfer.

### P30. Ashton, Murray and Arnoult, 2001, coastal instability

Andrew Ashton, A. Brad Murray and Olivier Arnoult. *Formation of coastline features by large-scale instabilities induced by high-angle waves*. Nature 414, 296-300. DOI [10.1038/35104541](https://doi.org/10.1038/35104541). [Full university reprint](https://glaciers.pdx.edu/fountain/readings/TopicsInGeomorphology/AshtonEtAl2001_Large-scaleInstabilitiesShoreline.pdf). **F**. The author's surname is corrected from the original misspelling by [the published erratum](https://www.nature.com/articles/415666a), DOI 10.1038/415666a.

Alongshore sediment-flux convergence can amplify coastline features when wave angles lie in an unstable regime, rather than always smoothing the shore. The model transfers sediment between fractional shoreline cells using wave-angle-dependent flux and mass conservation. Figure 3 uses 100 m cells except a 1 km-cell experiment, with examples spanning roughly 5-200 km and years to 11 kyr; the authors explicitly disclaim detailed reproduction of every natural system. Inputs include wave climate, sediment, shoreface geometry and supply. It informs coastal source-to-sink interpretation, while authored shores remain constraints and a rough rectangular strip is not evidence of a modeled coast.

### P31. Dreybrodt, 1996, early karst conduits

Wolfgang Dreybrodt. *Principles of Early Development of Karst Conduits Under Natural and Man-Made Conditions Revealed by Mathematical Analysis of Numerical Models*. Water Resources Research 32(9), 2923-2935. DOI [10.1029/96WR01332](https://agupubs.onlinelibrary.wiley.com/doi/abs/10.1029/96wr01332). **A**, primary abstract/metadata only.

The accessible abstract describes coupled dissolution and flow through primary fissures, where changing aperture alters discharge and therefore subsequent dissolution. Behavior depends on hydraulic head, path length and chemical conditions, including long incubation before rapid conduit growth. The physical regime is fracture/conduit evolution, not a direct surface-height generator at one raster spacing. It informs karst terrain and subsurface drainage only where soluble lithology is established; illiriac chemistry, fracture connectivity and water chemistry are unresolved inputs. No karst occurrence or dissolution coefficient is selected here, and original full-text ingestion remains open.

### P32. Temme, Schoorl, Claessens and Veldkamp, quantitative landscape evolution review

*Quantitative Modeling of Landscape Evolution*, Treatise on Geomorphology. DOI [10.1016/B978-0-12-818234-5.00140-1](https://doi.org/10.1016/B978-0-12-818234-5.00140-1). [University-hosted chapter](https://ris.utwente.nl/ws/portalfiles/portal/276880233/3_s2.0_B9780128182345001401_main.pdf), PDF copyright 2021. **F, main text**: sections 1-5.4, printed pages 1-17, read completely through indexed text; figure captions read, attempted figure screenshots failed. No local PDF custody or visual-figure inspection claimed. This is an additional review, not the recovered original of the author's expired ScienceDirect link.

The chapter distinguishes algorithm studies, mechanism experiments, historical reconstruction and prediction, each requiring different evidence. It explains why fitting present morphology cannot uniquely identify its formation history. Its algorithm sketch is an explicit chain from objectives and process selection to equations, discretization, routing, calibration and independent evaluation. It warns that overlapping process definitions can double-count transport, while matching results can conceal wrong interactions. Scale spans hillslopes to landscapes and decadal to geological time; representation and parameter validity must be reassessed across resolutions. Required inputs include initial terrain, material and climate histories, boundaries and independent observations. It informs L0-L8 audit interpretation, especially separating solver checks from morphology and prediction, without selecting a Cëaroi method or transferring material constants.

## Constants, units and sensitivity evidence

These are relationships to preserve in the audit, not accepted Cëaroi parameter values. Values in tutorial examples or one Earth field site are not planetary constants. No numerical Earth calibration is adopted by this file.

| Quantity or law | Basis and interpretation | Sensitivity or limitation relevant to the author checkpoint |
|---|---|---|
| Stream-power `K,m,n`, thresholds | P02-P03: effective coefficients combine material, runoff/discharge representation, channel geometry and incision process. For `A` in square metres and dimensionless slope, `K` has units `L^(1-2m)/T`. | Changing area/discharge units changes numerical `K`; changing `n` changes dynamics and the meaning of a calibration. Stronger rock alone does not determine a unique multiplier. |
| Uplift and base-level history | P03, P11: imposed forcing competes with erosion and deposition. | A present elevation field is not by itself a tectonic history. Current authored elevations remain constraints, not quantities to reset to a solver's equilibrium. |
| Soil transport `D,S_c` | P16: material transport increases nonlinearly near a critical gradient in soil-mantled settings. | `D` and material availability alter rounding and dissection. `S_c` describes that transport law, not a universal maximum angle for intact cliffs. |
| Soil production `P0,Hp` | P18: maximum production and characteristic shielding depth in an exponential parameterization. | Choosing a larger `P0` supplies more sediment, not merely more detail. Illiriac production and decay depth are unruled here. |
| Sediment cover, porosity, settling | P05-P06: bedrock, stored cover and transported load are different states. | Settling/cover choices change alluviation and shielding. A dry valley filled numerically has not acquired a justified sediment budget. |
| Valley scale `D/K` and `m` | P25: model-specific characteristic length follows competing transport processes. | Differentiating its formula gives `d ln Lc/d ln(D/K)=1/(2m+1)` at fixed `m`. This is algebraic sensitivity, not an author-approved spacing target. |
| Ice flow, sliding and snowline | P27-P28: bed shape depends on ice geometry and erosion response, not just drainage area. | Earth ice rheology and erosion calibration may be separable from fictional rock response. Neither a universal glacial ceiling nor arbitrary wall shape follows. |
| Grain transport thresholds | P11, P29: density, gravity, grain size, moisture, cohesion and available supply affect motion. | The pyBadlands Shields representation includes `tau_c = theta_c g d50 (rho_s-rho_w)`. Gravity change alone cannot determine cohesive or mixed-grain behavior. |
| Thermal diffusivity and frost criteria | P20: conductive temperature penetration and water access set a cracking proxy. | Thermal/chemical properties and the material's fracture response must be distinguished from ordinary erosion resistance. No Earth temperature window is adopted for illiriac rock. |
| Dissolution and fractures | P31: water chemistry, solubility, aperture and head control conduit development. | The existence of ordinary soluble lithology and its response must be established before transferring a karst process. |

### P33. Badlands v1.0 documentation and examples, historical manual

*Badlands: Basin & Landscape Dynamics, Documentation & Examples*, v1.0, undated in the inspected title page, [CSDMS-hosted primary manual](https://csdms.colorado.edu/w/images/Badlands.pdf). **D**, complete42-page text reading with eight selected rendered pages inspected. This is not either P10 journal original or documentation of the installed contemporary framework.

The manual describes finite-volume fluxes on a Delaunay/Voronoi mesh, steepest-neighbor routing, explicit evolution and optional flexure/compaction. Mesh partitioning and ordered sub-basin partitioning exchange state through ghost cells, with timestep and local flux restrictions. Examples range from a2km crater below10m sampling to100m mountain-belt sampling and a256km tectonic domain at1km. Inputs include initial heights, rainfall, cumulative displacement, base-level history, material coefficients and boundary conditions. This informs evaluation of terrain/L8 coupling and scalability, without proving fixed authored outlines, divergent lake outlets or F3 fidelity.

Algorithm sketch: update cell-average material from edge flux divergence and sources, synchronize network transfers, remesh for displacement, constrain explicit steps. Example coefficients are scenario choices, not Cëaroi or illiriac calibrations. The printed nonlinear timestep expression and some flux/incision notation require independent derivation; they are not copied as validated formulas. No installation, example execution or framework adoption occurred.

Exact PDF SHA-256 `2771f7b37921dbc6f3d16b63739563b5f6f6310abb6ea1c719e1241e2eda570f`,26,028,517bytes. Custody and page-reading boundaries are in [the recovery record](CEAROI_PHYS_LOG_badlands-manual-recovery_v1.md).

## Interpretation boundaries carried forward to Phase C

The following are evidence boundaries rather than architecture recommendations:

1. Numerical stability, conservation, drainage connectivity and visually natural terrain are separate claims. P02, P05, P15 and P28 demonstrate why passing one does not establish the others.
2. Grid spacing is not automatically effective resolution. P19 explicitly uses interpolation from 30 m measurements to 20 m cells, while P25 includes natural morphology smaller than a 50 m cell. Neither proves that 50 m output is impossible; both require honesty about measured and generated structure.
3. Random initial perturbations and regular valleys occur in established mechanistic work. The causal question is whether forces and evolving competition reorganize the topography appropriately, rather than whether any randomness or parallelism exists.
4. A filled routing surface, a water surface and actual sediment deposition are different physical objects. P05, P13 and P14 keep those distinctions explicit.
5. Stream-power surface models do not directly solve cargo passage. Width, depth, stage, current and barriers need their own evidence; a single-cell channel representation cannot certify the author's wide multi-ship corridor.
6. There is no defensible universal numerical acceptance band supplied by this review for Hack exponent, drainage density, stream-order ratio, hypsometric integral or valley spacing. Terrain setting, extraction method, scale, substrate and climate condition their interpretation.

## Questions gathered for the author, not decisions entered

- **Illiriac physical response:** Is its distinctive resistance meant to change intact-rock detachment, fracture/failure behavior, conversion to soil, dissolved weathering, or the properties of sediment after detachment? Those alternatives affect different terms, and choosing a single global erosion-rate multiplier would silently conflate them.
- **Peak ceiling:** The authored 27,641 ft limit and the attachment's 1.10 times gravity/spin wording need reconciliation with the authoritative ruling before a mechanical ceiling is derived. The reviewed erosion papers do not settle that fictional-material intersection.
- **Substrate-specific processes:** Where districts imply karst, frost-sensitive fracture, soil mantles, dunes or glacial history, is the underlying material/history already ruled? Phase A must locate existing rulings before asking for new ones.
- **Hydrology authority:** The audit attachment says removed hand-drawn rivers are not inputs, while the conversation contains later mandatory authored yellow river systems. The parent audit must surface that authority conflict with candidate physical implications; this file does not select a reading.

## Full-text debt and remaining bounds

The following original full texts were not ingested: Braun and Willett 2013; Tucker and Hancock 2010; Salles and Hardiman 2016; Strahler 1952; the catalogued optimal-channel-network papers; Dreybrodt 1996. They retain A entries. The SoftwareX Badlands original was subsequently recovered and read as recorded in P10. Tarboton was recovered from its university author version, Hack/Horton through bounded public PDF retrieval, and Heimsath through indexed author-uploaded primary text. Access paths and OCR limits remain explicit. Braun/Tucker rechecks include publisher, author/university/community repositories and DOI discovery; remaining absence is access debt, not evidence the papers lack methods.

This review is representative rather than an exhaustive account of chemical weathering, subsurface hydrology, tidal channels, debris flows, lithologic structural mechanics or every glacier regime. Exact versioned implementation tests, conservation checks and licensing/build compatibility remain Phase C/D evidence needs, not work executed here. Supplementary methods and software behavior beyond inspected sections are not certified. No architecture, cost estimate, new numerical gate, material choice or production release follows from this support file alone.
