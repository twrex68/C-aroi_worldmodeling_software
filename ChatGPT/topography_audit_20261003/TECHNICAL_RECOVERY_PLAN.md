# Technical and artistic recovery plan

Everything newly specified here is **PROPOSED** unless tied to an existing author ruling. This is a targeted evolution of the current system, not permission to rewrite the whole project or run every experiment.

## 1. Build above, then grade down: yes, with a budget

The useful version of the author's idea is analogous to designing a finished landform and allowing sacrificial material where carving will remove it. The current driver already raises then carves, but its raw surface can overshoot enormously and its final fit can flatten or lower the wrong parts. The missing ingredient is an explicit connection between the intended finished profile, the erosion allowance and the features that must survive.

Let `z*` be the intended large-scale finished form, `B(x)` the predicted net lowering allowance, `u(x)` uplift added during the process run, and `e(x)` net lowering by erosion minus deposition. Then:

`z_initial = z* + B`, and `z_after_process = z* + B + u − e`.

An appropriate allowance estimates `e − u`, not simply the erosion time or a fixed percentage of all heights. Where deposition dominates, a positive height allowance is inappropriate. Estimate B from a short, **same-resolution, same-boundary, same-forcing** pilot; represent it as a smooth field by process unit or catchment, with explicitly masked coasts, lake surfaces, fixed summits, low plains and outlets. Use a few bounded calibration runs rather than an unbounded inverse simulation.

An illustrative calculation, not a setting for Cëaroi: a desired 2,000 m interfluve expected to lose 150 m can start around 2,150 m. A nearby valley intended to finish at 900 m might need a completely different initial profile. Raising both by the same 150 m does not solve the river grade. An isolated summit can retain its authored final height while its shoulders carry sacrificial material.

**Do not prescribe “add 10% everywhere.”** Erosion varies with K, area, slope, runoff, duration, substrate and boundary conditions; a uniform offset changes base level and can cause new coastline or lake conflicts. Do not enforce a pre-carve floor that blocks the designed valleys, then force late breaches through it. Floors need semantic domains: upland interfluves, high plains, exit valleys and fjords have different obligations.

After process carving, permit a small constrained grading correction δ. One practical objective is:

`min Σ area(x) w(x) δ(x)² + λ Σedges (δ_i − δ_j)²`

subject to final crest/floor bands, exact protected cells, approved coastline/water levels, a bounded correction budget, and required channel-profile constraints. For a downstream edge `i → j`, require `z_i − z_j ≥ slope_min × length_ij` where physically appropriate; a lake water surface is level and follows its own outlet constraint. Use a common unit system. This is an engineering design objective, not a claim of geological mass conservation.

Apply a bound such as `|δ| ≤ δ_budget(process_unit)` and report infeasibility. The budget must be selected from the pilot and approved before production, not raised whenever a case fails. Soft penalties cannot silently override hard author rules. Smooth the correction field where needed, not the whole terrain; global diffusion would destroy the sharp illiriac relief the author asked to preserve.

**Accept the idea only if** it preserves the final height distribution, improves valley form, reduces corrective incision/fill, and transfers to a holdout without changing the accepted masks. If it needs kilometre-scale last-minute grading over ordinary mountains, the initial structure or forcing is wrong. A small offset cannot rescue a defective network.

## 2. Give artistic decisions an explicit representation

The artistic layer should be editable geographic intent, not an adjective attached to an erosion preset. For each pilot district create:

| Editable object | Required attributes | What it controls |
|---|---|---|
| Principal ridge / divide | ID, polyline, crest band, structural direction, protected breaks | Silhouette, unequal subranges, drainage partition |
| Valley reach | Upstream/downstream IDs, centerline, long profile, left/right widths, side slopes, process type | Curvature, asymmetry, valley hierarchy |
| Confluence | Parent reaches, common bed/water level, widening zone | Joined tributaries without seams or steps |
| Basin / lake | Bed, water level, outlet sill, receiving reach, balance class, continent ID | Storage and drainage separate from terrain lows |
| Geological unit / fault | Polygon or line, orientation, relative erodibility, caprock or scarp rules | Why adjacent terrain differs |
| Quiet area | Polygon, low-detail weight, preserved broad form | Visual rest; avoidance of uniformly busy noise |
| Focal landform | Sketch, silhouette, role, allowed deviations | A memorable peak, canyon turn, fjord head or escarpment |

Store these in versioned vector/JSON controls with physical units, coordinate convention, source ruling/reference and confidence. Raster masks are derived products. An SVG drawing alone does not carry all the needed river-network or elevation semantics: round-trip IDs, vertex attributes and junctions explicitly.

Use the artist's composition to select **which relationships are important**: a dominant trunk, unequal valley spacing, a broad quiet plateau beside a dissected edge, a strongly asymmetric basin, or a lone volcano whose flanks are not all equally old. The procedural system fills in subordinate detail without erasing those choices.

For the first district, present three cheap 2D options on the same base/scale:

1. A few dominant branching trunks with broad, quiet interfluves.
2. Several unequal glacial systems with hanging tributaries and interrupted ridge continuity.
3. A structural valley system with bends following a few fault/joint orientations and a less organized secondary network.

These are compositional alternatives within R125's existing district and base profile. Do not redraw its axis or extent. Each preview includes a plain outline of ridges, valleys, water and quiet areas, then a coarse shaded terrain view. The author chooses the intended character before expensive erosion. Avoid asking them to approve dozens of numerical knobs.

### Artistic operations that are feasible in code

- **Draw and fit:** sample a sketched river or ridge with a spline, while preserving named junctions and endpoints. Fit curvature and widths independently from elevation. Limit overshoot and self-intersection.
- **Structured asymmetry:** separate left/right bank steepness, valley-floor width and tributary spacing; vary them smoothly by reach. Do not mirror both sides by construction.
- **Controlled simplification:** keep broad gestures visible at region scale; suppress fine noise in valleys, lake surfaces and quiet uplands. Inspect thumbnails as well as native cells.
- **Feature primitives:** compose a massif, scarp, broad saddle, canyon bend, fan, cirque or caldera with a local support region and exact seam constraints. They must join the shared terrain and drainage graph.
- **Reference-guided patches:** transfer statistical structure or selected geometrical motifs from a DEM, with explicit horizontal/vertical scaling, rotation and a tapered fit. Recompute drainage after blending. Avoid repeated recognizable stamps or direct copying of an entire real drainage geography.
- **Artistic cleanup:** allow a human to adjust a few principal lines or masks after seeing the candidate. Save the edit as controls and a small diff, then regenerate deterministically. Do not trap the author in repeated global seeds.

Hydrology-guided procedural terrain and feature primitives are established terrain-authoring research directions. Génevaux and colleagues demonstrate optional mouth placement and sketched principal rivers followed by generated networks/terrain; this supports the proposed design architecture, not a claim that their algorithm directly satisfies Cëaroi's contracts. [2013 paper and author materials](https://perso.liris.cnrs.fr/apeytavi/website/publication/hal-01339224/), [feature-primitive publication record](https://perso.liris.cnrs.fr/eric.galin/articles.html).

## 3. Use fractals and mathematics at the right level

Fractal noise efficiently supplies correlated irregularity, but a height field with a plausible spectrum is not necessarily a plausible landscape. It can match roughness while having the wrong watersheds, repeated radial drainage or impossible rivers.

Use a hierarchy:

`authored regional form → ridge/valley graph → process landforms → correlated residual detail → presentation`.

Proposed residual detail can be expressed as `h(x) = Σ a_k(x) N_k(T_k(x))`, with spatially varying amplitudes, physical correlation lengths and a constrained coordinate warp T. Keep the warp smooth and locally nonfolding; a bounded Jacobian is a useful test. Use stable world-coordinate seeds so a shifted processing tile does not generate a new landscape. Geological bands can be directional; faults can be locally straight. Organic does not mean every line meanders.

Do not use stationary fBm everywhere, uniform sinusoidal meanders, identical radial spokes or a single global “naturalness” parameter. Damp relief in alluvial flats; use harder, correlated breaks where caprock or faulting explains them; keep directional structure local rather than globally aligned. Use branching algorithms or constrained network growth for topology, not a pure height-noise field.

At each octave enforce a resolvable minimum wavelength. Nyquist's two samples is a sampling limit, not enough for a convincing U-shaped cross-section; propose at least four to eight cells across a feature that needs a shaped floor and walls, and test sensitivity. Preserve smaller rivers as vector/hydrologic objects until a detailed local product is requested. Uniformly refining the world is unnecessary.

## 4. Separate river planform, bed profile and valley cross-section

Represent a river network as a directed graph. Nodes are headwaters, confluences, lake inlets/outlets and mouths. Reaches carry planform, contributing area/discharge, bed profile, valley width and process class. Braids/distributaries are explicit special reaches with conserved split flows, not accidental cycles in an ordinary drainage tree.

For an ordinary river, solve bed elevations along the graph with fixed downstream base levels and smoothly varying grade. Tributaries meet their receiving bed consistently. The planform can be artistically flexible inside a valley corridor, but its geometry must not cross divides or climb an uncut ridge. Check both graph connectivity and the actual raster/vector intersection at junctions.

Build a cross-section around each centerline using signed physical distance d and along-channel coordinate s:

`z_valley(s,d) = z_bed(s) + profile(d; width_left(s), width_right(s), slope_left(s), slope_right(s), type)`.

Blend adjacent reaches through junction patches with continuity constraints. A simple min of overlapping troughs can create saddles, gutters or sharp joins; inspect confluences independently. Use separate V-shaped fluvial, U-shaped glacial, box-like caprock and broad alluvial profiles. A graded exit valley should widen and join its receiving lowland, not end in a single-cell slot.

For unconstrained lowland reaches, choose curvature and wavelength from local valley width, slope and available corridor. Permit irregular bend sequences, straight reaches and asymmetric migration space. Meander curvature should change continuously; no repeated sine template across whole continents. The existing river producer reports subcell channel widths in places; retain those as semantic/vector widths rather than pretending every width is resolved in the DEM.

## 5. Treat drainage as design plus conserved routing

Use three separate fields:

- `bed_elevation`: the physical solid surface, including lake/fjord floors where represented.
- `water_surface`: lake/reservoir/sea levels and selected river surface profiles; absent where dry.
- `routing_potential`: a computational surface or graph used for flow direction. Every difference from physical bed is recorded and justified.

A lake can have a deep closed bed and a functioning surface outlet. Conversely, a filled routing surface can show throughflow over a physical barrier. Test the right object. Glacier beds may overdeepen behind sills; ordinary fluvial bed monotonicity must not be imposed on every glacial/fjord floor.

At final validation, enumerate all depression components and their associated catchments, then distinguish:

1. Authored water bodies and named topographic exceptions.
2. Explicitly approved, balanced endorheic systems by continent.
3. Unwanted closed mountain basins requiring a designed outlet or basin adjustment.
4. Small numerical pits eligible for a tightly bounded conditioning repair.

Do not automatically sanction a complete connected depression because it touches an old L8 terminal pixel. Save the full polygon/ID, containment or overlap fraction, authority and water-balance result. Keep the full inventory, with a top-N subset only for presentation.

For a lake, a minimal balance is `dV/dt = Qin + P_lake A − E_lake A − Qout − G`, with declared treatment of groundwater G and consistent time/length units. Open lakes have a stage–storage relation and an outlet rule; endorheic lakes have an equilibrium or a stated transient storage change. Frozen pass-2 runoff is provisional for the ruled first rerouting; final climate-dependent discharge waits for the ordered combined climate pass.

Compare a small repair window with an independent routing/conditioning tool. [GRASS r.watershed](https://grass.osgeo.org/grass85/manuals/r.watershed.html) offers multiple-flow and single-flow choices and explicit depression handling. [Whitebox's hydrology tools](https://www.whiteboxgeo.com/manuals/api/python/spatial-hydrology.html) include least-cost breaching. They are useful independent controls, not permission to breach every lake or generate the artistic terrain automatically.

## 6. Distinct processes require distinct construction rules

| Family | Build/design focus | Process refinement | Failure to avoid |
|---|---|---|---|
| Fjords / glacial mountains | A few unequal trunks, tributary hierarchy, broad upland remnants, stepped/overdeepened floors where intended | U valleys, hanging tributaries, cirques and selective steepening | Parallel equal-width cuts on a smooth coastal dome |
| Fold/thrust mountains | Curved structural belts, drainage gaps, varying ridge continuity | Fluvial incision plus spatial rock resistance | Identical sawtooth ridges and a uniform fringe |
| Rifts | Segmented faults, asymmetric escarpments, linked basins, selected volcanic centers | Fans, local incision and basin fill | A single long symmetric trench or indiscriminate sink removal |
| Volcanoes | Distinct shields/cones, vents/rift zones, age/erosion sectors | Radial drainage varied by substrate and history; climate-qualified glaciation | Perfect cone plus evenly spaced spokes |
| Canyons | Plateau apron, trunk capture/route, layered caprock, tributary hierarchy | Differential retreat, terraces, inner gorge and talus | A crack cut across a raised rectangular pad |
| Plains / savannas | Broad gradients, drainage hierarchy, low relief, localized rocky features | Floodplains, fans and sparse residual roughness | Uniformly rough “mountain noise” everywhere |
| Large lakes | Basin geometry, water plane, sill/outlet, island/shore structure | Sediment and connected drainage | Treating a flat water surface as the bed or as a filled terrain error |
| Ice-sheet margins | Separate ice surface, bed, outlet troughs and exposed land | Region-specific glacial treatment | Calibrating bedrock mountains against an ice-surface DEM |

These are modeling choices to compare against references, not universal geological laws. Preserve the authored illiriac sharpness and fictional scale; Earth is a source of morphology and relationships, not a requirement to copy exact elevations or climate.

## 7. Repair module boundaries before broad refactoring

The production integration target should have explicit products: `authored_constraints`, `structural_controls`, `drainage_graph`, `macro_terrain`, `process_residual`, `graded_terrain`, `hydrology_state`, `final_acceptance`. Each product declares which inputs determine it and which constraints it can change.

Initially wrap the existing producers in those contracts and add final checks. Avoid a simultaneous engine rewrite, new renderer, new DEM ingest and all-sheet rollout. After one accepted pilot, consolidate tested paths into stable modules and keep the legacy path callable for exact regression comparisons. A null-path identity test is valuable, but not proof that a newly enabled path produces the right landscape.

Replace fixed processing edges with catchment-aware boundaries or appropriate halos and imported upstream fluxes. Measure halo convergence: a larger halo should stop changing the core beyond a frozen tolerance. If a process is nonlocal, no arbitrary fixed halo guarantees correctness. A two-level scheme can derive catchments/base levels on a coarse whole-region grid and refine local relief while preserving boundary profiles and integrated flux. Overlapping blend alone does not conserve water or sediment.

## 8. Bounded experiment set

Run this sequentially and stop at each failed prerequisite. Do not launch all permutations.

| ID | Question and controlled change | Evidence that decides it |
|---|---|---|
| E0 | Can existing saved outputs be judged honestly? Re-render and run final checks only | Same final hash, correct masks/scales, known failures detected |
| E1 | Reconcile the completed F124 band-off/on/normalized experiment; do not duplicate it | Recorded height and visual failure supports withdrawal. Inspect new m3 when available; reopen geological variation only for a specific unmet need. |
| E2 | Does a designed valley/ridge scaffold improve the combed fjord district? Hold forcing/height rules fixed | Branch hierarchy, spacing/angle distributions, author comparison, lower downstream repair burden |
| E3 | Does a bounded sacrificial height field improve end-state fidelity? Compare zero allowance and pilot-estimated allowance on the selected scaffold | Final height constraints, fewer large fit corrections, no new basin failures |
| E4 | Which outlet treatment satisfies the basin contract with least collateral change? Compare graded corridor and bounded fill/spill adjustment | Final full-basin proof, long/cross profiles, cumulative volume/height changes, visual fit |
| E5 | Does the selected method transfer? One untouched same-family holdout and one smaller-cell/different-geometry case | No retuned parameters; frozen tolerances and author visual check |

Primary sites: ET fjord `(7386,3891)`, mountain/basin `(2201,4241)`, canyon `(1535,2326)`. Use full contributing context for hydrology even if only a smaller core is scored. Choose LP or Kethara as the fjord holdout; use Kal Torith or Maris for small-cell transfer. Do not use approved comb-exception patches as training examples of the default target.

For each mechanism choose at most two or three purposeful alternatives. Log the hypothesis, expected outcome and stop condition before running. Do not combine normalization, new routing, a different noise seed and a new height fit in a single attribution experiment. No unsupported universal runtime estimate: measure a small representative task, then project cells × steps and peak memory with a stated uncertainty.

If two bounded attempts improve scores but leave the same obvious comb structure, stop tuning that mechanism and return to the scaffold. If the scaffold is good but tiny channels look blocky, stop distorting the terrain and address representation/resolution. If all hard gates pass but the author finds the composition unsatisfactory, preserve the data and revise the explicit artistic controls rather than silently changing physical limits.
