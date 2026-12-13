# Terrain code evidence, Phase A

Date: 30 November 2026. Reviewer: scoped Codex agent `audit_code_evidence`.
Status: evidence notes in progress, not a completed all-file audit, verdict,
architecture proposal or terrain qualification. No code, data or canon was
changed and no terrain or test producer was run for this review.

The controlling request is the author's full audit prompt attached on
30 November 2026. Phase C judgments must wait for completed A and B. In
particular, the words sound, salvageable and unviable are not assigned here.

## Roots and coverage

The working checkout inspected is
`C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry`.
The external production/evidence store is `F:/LP-terrain`.
Paths in the source tables are relative to this explicitly named checkout
unless they start with `F:/`. They identify retained source, not instructions
to execute it.

An initial `rg --files` count found **8,298 candidate Python, PowerShell and R
files** across `modeling`, `v3_new_world/modeling/scripts` and
`ChatGPT/world_model`, excluding tests, work directories, `source_snapshot`,
`SOURCE`, virtual environments and Python caches. This is not a unique
algorithm count or a complete terrain-only roster. Many files are full version
copies or documentary workers. Other folders and inaccessible directories
still belong in the integrator's whole-project inventory.

Direct code reading below covers named operational ranges and their callers.
It does not establish that all 8,298 files, every historical version, or every
branch of a 5,000-line producer has received semantic review. The integrator's
deduplicated file/AST catalog is needed for the all-file coverage ledger.
Filename dates and comments are historical claims, not execution evidence.
Where a run receipt was read, it is named separately.

## Source evidence by approach family

### 1. Early global feature raster and glyph-height construction

| Source | Actual operation read in code | Inputs and outputs | Status evidence and limits |
|---|---|---|---|
| `v3_new_world/modeling/scripts/l3_topography.py` | Uses pixel EDT distance to coast and range edge; base/interior ramp, thickness-normalized crest, type multiplier and Gaussian hotspot bumps; assigns a constant Riftlands floor and placeholder lake surface. Shelf/slope/abyssal depths are piecewise distance bands. Averages the hires elevation raster to a lower grid. | `modeling/intermediates/global_feature_hires.npy`, `l2_type.npy`, `l2_volcanics.json`; emits `l3_elevation_hires.npy` and `l3_elevation.npy`. Header calls 1024 by 481 hires; code downsample target is 256 by 120. | Source inspection establishes the algorithm and written filenames. No run receipt was recovered in this scoped pass. The word hires does not mean 50 m. Code uses CEIL=8,011 m, Riftlands=450 m and lake=300 m placeholders, which must not be mistaken for current rulings. |
| `modeling/cearoi_model/scripts/helpers_v11.py` | Builds global coordinate arrays, affine/polar art sampling and water-colour masks. The land-mask test keys on blue minus red, followed by optional morphological opening. | Grid constants 2,625 by 5,250 and 0.068571 degrees; registration/art masks. | This helper documents about 7.81 miles per equatorial cell, not 50 m. It is registration/mask code, not a relief generator. |
| `modeling/cearoi_model/scripts/mtn.py` | Segments grey mountain glyphs by saturation/brightness and uniform-filter density, then prints connected-cluster bounds. | Inkarnate image at a hardcoded upload path; printed cluster summaries. | An interpretation diagnostic, not physical uplift or erosion. No fresh run performed. |
| `modeling/cearoi_model/scripts/l3_elevation_v13.py` | Applies coast-distance ramp, density thresholds, random lone-peak additions, width/density power-law range heights, morphological pass masks, sinusoidal pass variation, Riftlands noise/crater patches, a polar dome and Gaussian smoothing. | Explicitly loads `g9_land_v11b.npy`, `g9_water_class_v11b.npz`, `g9_bathy_v13.npy`, `l3_glyphs_v13.npz`; emits `g9_elev_v13.npz`, `l3_elev_v13_report.json`. | Source establishes operations, not execution success. This is a pre-current base by its literal inputs. The header interprets stronger illiriac rock using shape exponents and light smoothing, rather than a calibrated constitutive law. |
| `modeling/cearoi_model/scripts/l3_bathymetry_v13.py` | Computes spherical KD-tree distance to land and builds parameterized shelves, slopes, basin depths, ridge/trench and sill features. | Same v11b masks; v13 bathymetry output. | Improved spherical-distance accounting is distinct from geomorphic origin or current-data qualification. This is not a 250 m shelf or 1 km deep-basin implementation. |

**Authority-sensitive source fact:** `l3_elevation_v13.py` sets
`CEILING_FT=28733.0`, deriving it from 25,128 ft multiplied by 1.263/1.215 and
1.10. Its header calls that a closure of an open item. The new audit prompt
instead names a 27,641 ft ceiling and explicitly reserves physics/illirium
inferences to the author. This source is evidence of a historical inference,
not authority to choose either current number. The integrator must resolve the
applicable ruling chain at the A+B checkpoint.

### 2. Native authored-height and early refinement line

`v3_new_world/modeling/scripts/l3_heights_v13_v1.py` consumes the native
partition, range tables, registration and authored drainage records under
`v3_new_world/modeling/intermediates/rf1`. The read constants include
`ranges_20260918_v3`, `partition_20260920_v3`, `heights_v13_20260920_v3`,
`authored_drainage_v1.json`, CEIL=8,424 m and LONE_CAP=6,740 m. Actual code
interpolates range envelopes, uses deterministic random generators and Gaussian
noise for hills and other relief, interprets stamp widths/density, builds
passes and water courses, and writes an elevation NPY plus auxiliary controls.
The docstring says pre-erosion by design. It should not be described as a
process-based final relief solver.

The 9 October audit records historical author approval of v12 through v14 on
eleven sheets, followed by rejection of their blob-like fidelity as the goal
rose. That history is a report claim until matched to the original rulings and
run receipts. A guessed `l3_heights_v14.py` filename was absent, but a literal
output-name search recovered the actual producers: `l3_lp_repilot_v1.py` and
`l3_detail_sheets_v1.py`. Their bodies were read after that search.

The LP repilot loads the v13 native heights/auxiliary protection, v3 partition,
districts through the terrain gate, native registration and authored drainage
graph. It adds `OPS.op_fabric` at 0.6 times the class amplitude and calls
`cearoi_erosion_v4.erode` with ten 20,000-year steps, D=0.002 and drain-mode
conditioning. It then clamps the output against per-range envelopes and the
original lone-mountain heights. Hard publication failures are protected-height
change and authored-course monotonicity failure. Texture/network/ridge/pit
statistics are recorded, but their existence does not mean every statistic is
a hard morphology gate.

The rollout producer uses the same fabric-plus-engine recipe for other sheets,
with explicit native metric frames including a polar azimuthal frame. Its
operative code verifies every realized `chan_mask` cell was protected and that
the final channel heights are bit-exact to v13, then carries over earlier
connectivity proofs. It writes `<slug>_elev_v14.npy` plus a JSON report or a
REFUSED report. That is a protected inherited channel construction, not freely
emergent drainage. Execution/author-acceptance records still need primary
receipt binding; source output instructions are not proof those outputs ran.

### 3. September/October erosion kernels and Stage D mountain LEM

Directly read numerical kernels include
`v3_new_world/modeling/scripts/cearoi_erosion_v4.py` functions
`geom_from_rows`, `geom_from_affine`, `steepest_receivers`,
`accumulate_area`, `incise_implicit`, `route_sediment`, `diffuse_volume`,
`walk_steepest` and `masked_gaussian_denudation`.

Observed mechanics:

- Per-cell metric vectors determine D8 lengths and cell areas. The native
  rotated frame is more than a fixed latitude/longitude pixel size.
- A priority-flood/epsilon surface supplies routing order; incision changes
  the actual height field only when the represented receiver is lower.
- The n=1 implicit stream-power update is
  `z_new=(z_old+a*z_receiver)/(1+a)`, with `a=K*A^m*dt/distance`.
- Sediment routing accumulates finite eroded volume, constrains deposition by
  transport capacity and donor/receiver clearances, and reports deposited,
  exported, trapped and blocked stock. It does not retain a separate bedrock
  and mobile-cover state in these functions.
- Nonlinear diffusion exchanges volume across grid faces using harmonic-mean
  diffusivity and derived substeps. The local slope in its flux law is clipped
  at 0.9 times the critical gradient.
- `walk_steepest` tests final raw-bed descent separately from conditioned
  routing. `masked_gaussian_denudation` is also present as a height filter and
  must not be conflated with the diffusion kernel.

`cearoi_erosion_v6.py` imports the v4 kernels, adds per-cell or scalar channel
initiation area and optional uplift, ceiling and stopping callbacks. Each step
adds `U*dt`, recomputes filled routing/area, applies implicit incision, dispatches
sediment, diffuses and applies a ceiling. The code multiplies K by
`illiriac_K_mult` and a jitter factor. Its units use areas in square kilometres,
not the square-metre convention of the new November engine.

`cearoi_erosion_v7.py` adds D-infinity receivers, dual-receiver accumulation,
incision and sediment dispatch. `v8` contains another implementation of these
functions. This pass indexed their definitions but has not reviewed every
v7/v8 branch or independently established their equivalence or correctness.

`l3_mountain_lem_v64.py` is a roughly 5,000-line versioned Stage D producer.
Operational ranges read in this audit include `_grow` (chunked calls into the
erosion engine and restart), native field/partition loads, plateau/upland and
family roughness initialization, source fitting, lone-cone reconstruction,
pit filling, pass ramps and durable final output. Literal operations include:

- Inputs `<slug>_uplift_field.npz`, `<slug>_partition.npz` and
  `<slug>_elev_feathered.npy` from selected RF1 generations.
- Coordinate-stable multiscale noise used as initial relief, uplift or
  erodibility variation under different flags.
- Optional isotropic resampling/coarsening and inverse sampling for anisotropic
  frames. This is not evidence of a 50 m retained-land implementation.
- Post-model reconstruction of some lone-mountain cones, transfer of negative
  high-pass incisions, and spill filling of closed depressions in the rebuilt
  cone and its ring.
- Optional restoration of raw high-pass texture to a fitted surface.
- Durable writes of `lem`, `lem_domain`, `lem_start` and `lem_raw` arrays.

These are combined simulation and geometric-fitting operations. A report that
the erosion engine executed does not prove the final shape came only from
that engine. The exact selected flags and source manifest matter.

`l3_uplift_field_v35.py` is the corresponding Stage C family. The source
history and operative loads retain native partitions/registered Carry data,
author heights, seeds, support tapers and stamp-base-rise logic. Its documented
v25 behavior raises original cores/ridges with raised bases rather than
compressing relief under a frozen ceiling. Full v1 through v35 semantic/delta
review remains open.

Execution evidence read: the 24 October LP readiness/history document and its
25 October updates distinguish successful source/bank preservation, a repaired
empty-domain report failure, 300-step group-53 output and a completed P5 window
from a still-held whole-sheet release. They also record that later source
review invalidated a scalar-grid interpretation of relief ratios. These are
specific bounded results, not whole-world qualification. The original primary
reports named there remain to be matched in the global evidence ledger.

The 3 October primary audit
`ChatGPT/topography_audit_20261003/AUDIT_REPORT.md` was read for its early
findings and source references. It records an ET grown-versus-fitted height
conflict and a stage sequence in which later repairs change earlier terrain.
Its numerical surface comparisons were not repeated in this review. One
source-specific mechanism was checked directly:
`l3_mountain_lem_v41.py::texture_preserving_fit` (lines 1091-1103) takes the
fitted Gaussian low-pass, restores raw high-pass and multiplies that residual
by the fitted/raw local RMS ratio. It does not re-evolve sediment or drainage.
The mode and subsequent clamps matter before assigning its effects to a run.

### 4. Glacial, seam, plains and interior post-process families

| Source family | Actual implementation evidence | Boundaries and status |
|---|---|---|
| `v3_new_world/modeling/scripts/l3_glacial_v12.py` | Loads Stage C and D fields, native classes, snow-water-equivalent fields and optional author feature controls. Builds trunk candidates, depth/width laws, U-shaped troughs and cirque bowls; combines cuts with elementwise minima, imposes monotone controlled floors and infills created basins. Writes `glacial` and `glacial_touched` NPY arrays and trough-lake candidates. | This is a reduced geometric glacier-landform construction informed by drainage, relief and snow, not an ice-dynamics/thermal sliding solver. Its per-feature-key repair is a separate numerical/data-contract fact from shape fidelity. |
| `l3_seam_grade_v15.py` | Source reads show seam-dependent ramps and adaptive inward/outward placement, river/water room checks, plateau guards and optional stamp-upland grading. Later versions add native ownership/floor and raw-descent checks. | It explicitly changes existing terrain at contacts. Whether it generates a natural transition or repairs one after separate construction depends on the selected controls and run. Full v1-v15 delta review is pending. |
| `l3_plains_stage_v153.py` | The long family includes legacy noise/dissection, optional directional destriping, QP source/receiver fitting and later network-first component routes imported by district adapters. | The current filename carries much historical machinery. The actual selected operation must be read from its profile/caller; a file-wide erosion label is inaccurate. |
| `l3_mountain_interiors_v14.py` | Handles interior floors, notch/outlet paths, basin fills, optional 4-20 km band-limited hill texture, thalweg defading and exemptions. Source writes `elev_interiors` and an auxiliary lift field. | Earlier fill was explicitly a near-flat graded floor. Later texture is additive band-limited noise with per-basin seeds. Source comments themselves identify a flat plateau about 300 km long from that fill. Current validity depends on later rules and the exact flags, not the historical header. |
| `c1_bathymetry_stageb_v7.py` | Loads `world_stitch_v1.npz`; uses margin distance, variable shelf width, enclosure, basin-scale noise, shelf/slope/rise functions and local authored features. It reports missing ridge/transform geometry rather than simulating crustal age. Writes `bathymetry_v7.npz` at 481 by 1,024. | Broad structural/climate support, not current fine marine bathymetry. Historical sea-floor rejection and current no-ETOPO rules must be resolved from author records, not inferred from this file's presence. |

The 9 October audit records a per-feature KT glacial recompute taking about
63 hours across 9,406 launches and loss of its merged artifact, followed by a
single batched v10 reconstruction in 17.3 seconds. This source review confirms
v10-v12's feature-key handling and batched control interface exist, but did not
rerun or independently measure that historical timing. Hardware attribution
in the old audit is also a historical claim, not new hardware diagnosis.

Additional direct body reading distinguishes three operations that broad
stage names hide:

- `l3_seam_grade_v15.py::grade_cluster` (lines 967-1145) builds smoothstep
  ramps from nearest-seam fields, retains median-residual texture, varies the
  ramp foot with seeded noise and preserves sufficiently large inherited
  rivers by attenuating the raise around them. With its `valley_fill` option,
  it labels connected feature-side valley cells and gives the full ramp to
  components that lack a threshold-sized input river. It explicitly raises
  `ceil_out` where the new ramp exceeds the previous cap. This is conditional
  implementation evidence; the selected run flags are still required before
  attributing it to a particular output.
- `l3_plains_stage_v153.py` (lines 543-731) adds seeded value-noise prerelief,
  cuts EDT profiles around accumulation-selected channels, adds circular
  quadratic fan bumps, cuts procedural looping courses and oxbows, then
  offers iterative block-mean correction. Lake beds are connected-component
  bowls with class-specific depth rules. These operators do not become
  sediment transport merely because they sit within Stage F.
- `l3_mountain_interiors_v14.py::add_interior_hill_texture` (lines 911-975)
  adds a difference-of-Gaussians random height field to raised interior cells
  whose 5 km variability was too low. It normalizes the field locally, clips
  it at twice the requested amplitude and clamps against 0.97 times the
  enforced floor. This is texture on a fill, not a simulated sequence of
  uplift and denudation.

The separately retained rift variants illustrate both historical procedural
and author-controlled edits. Directly read bodies in
`l3_rift_organic_v6.py` (lines 101-191) make a seeded multiscale angular
displacement of a roughly radial rim, retreat it from mountain stamps,
constrain the remap to avoid folds and use bisection to preserve floor area.
`l3_rift_authored_v6.py` (lines 146-250) instead remaps old floor radii toward
the extracted authored outline, fills vacated strips/slivers from nearby land
and smooths the fill. Both write `lp_elev_v16.npy`, new partitions and canyon
masks in their own configured output locations. A common output basename does
not make the two algorithms or their authority identical. Original execution
receipts and author selection between them remain to be bound in the global
ledger.

Direct checks also confirmed a narrowly stated historical reporting concern.
`l3_drainage_integrity_v5.py` (lines 324-388) derives sanctioned basin classes
from terminal/type masks, applies a bounded hybrid cut/fill, then reports a
residual component as sanctioned when **any** of its cells overlap the
earlier sanctioned mask. Its detailed `worst` list is the forty largest by
volume. The inherited residual-report branch still appears in v17 lines
553-567. A full-component sanction is stronger than the tested any-overlap
condition, and a top-forty list is not a complete residual inventory. These
source facts do not establish that a current native history run or v17's
separate selected-postfit diagnostic mode consumes that branch; selected
callers and flags still need tracing. The new nh119 finite-water solver is a
different implementation.

`l3_source_support_v27.py` (lines 1-105 read directly) checks the hash and
registration of an optional native source-window pack and separates regional
base height from carried feature relief when rebasing Stage C. It treats
feature ownership separately from protected plain controls and preserves
minimum-land constraints. It is an interface for changed input datums, not a
new landform process. Later functions and every prior source-support version
have not yet received semantic review here.

### 5. November source descriptors, constrained fits and network-first plains

`ChatGPT/world_model/network_first.py` is explicit that it is heuristic
geometry, with no erosion rates or calibrated physics. Actual code constructs
least-cost forests from fixed roots, converts accumulated area to channel rise,
uses slope-weighted eikonal hillslopes, applies taper/height limits and restores
strict descent with lifts and breaches. Noise initially enters routing costs;
the `texture_share` opt-in explicitly adds bounded height texture afterwards.
Therefore the statement noise is never used as height is true only for the
null option, not for every named form.

`district_carver.py` validates profile identities, source-use contracts,
controls and ranges, and dispatches several explicit world component schemas.
The generic component path calls the selected plains/network constructor,
measures saved morphology and publishes checkpoint state. Its returned
`scientific_acceptance=False` and `novelty_qualified=False` are important scope
limits. `assess_generated_morphology` reports registered-range compliance; it
does not grant author shape acceptance.

`lp_district_window.py` binds real native controls but **refuses
`operation='carve'`** for unqualified regional map groups. This is direct
fail-closed source evidence, not evidence that the whole LP has been built.
The current binding code also consumes named lake controls, drawn-channel
stages and `lp_mega_rivers` guides. The new audit prompt's statement that
hand-drawn rivers are not inputs conflicts with this current code and later
recorded author instructions. The agent has not resolved that conflict.

`collision_front_v2.py` builds a smoothstep uplift front minus a Gaussian
valley-distance cut and optionally limits increments along a supplied parent
D8 forest. It preserves that forest rather than deriving new physical
deformation or valley erosion. The 21 November attempt-26 report records
3,422,250 saved cells reaching sanctioned sinks and all fixed heights passing,
but a wide/shallow D02 section and unqualified D02 morphology. Its 25 November
annotation limits coarse parent heights/sinks to the pilot. The later
single-station bank-fit report records 182.68 m width/65.30 m incision at one
location; it explicitly does not establish class-wide morphology or qualify
the site's later-identified hinterland as a frontal-thrust operator.

`coupled_landform.py` assembles positive-weight harmonic systems and optional
sparse inequality/QP relationships in monotone material coordinates. Its
actual solve enforces explicit relationships, not a weathering, uplift or
transport history. It is opt-in and explicitly does not dispatch world terrain.

`raised_support_mesh.py::StageMesh` uses linear Delaunay interpolation over
supplied physical stage vertices and exact ports, rejects unintended vertex
minima and extrapolates uphill outside the convex hull. It is support geometry,
not a final terrain generator. These facts distinguish its useful numerical
role from a claim that interpolation provides realistic landscape detail.

The separate retained `network_first_v2.py` was read through line 210. Its
least-cost and height-growing numerical bodies resemble the same constructor
family, but only that prefix has been compared semantically. It must not be
declared an identical full-file snapshot without the hash/delta inventory or
assumed to be the module selected by a current caller.

The 15 November primary session record
`NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md` explicitly reports a one-seed first
pass followed by one failed p90 seed among four, a rejected alternate threshold
that improved slopes while failing Hurst on three seeds, and exact controls,
drainage and height limits on all cases. It records earlier projection rounds
as correcting a requested seeded height field under a drainability constraint,
which could flatten closed basins. Its title and first-pass wording alone are
not evidence of robust class acceptance. The later registered forms have
separate records and identities; this historical failure cannot simply be
assigned to all descendants.

That historical diagnosis was checked against actual older code rather than
accepted solely from its report. `l3_plains_stage_v147.py` lines 6186-6305
construct class-Hurst value noise, scale it to requested 1 km relief, taper it
near fixed controls, then call `drainage_contracts.project_requested` for an
initial request. It cuts two area-threshold dissection levels, caps the cut
budget and calls the projector again for the carved request. The no-explicit-
construction branch instead offers a final filled network if fixed controls
survive. These are materially different branches that need their call flags.

`drainage_contracts.py::project_requested` lines 390-609 actually computes a
feasible interval flood, bisects a uniform request-error bracket for up to 32
rounds, optionally solves a least-squares fit on the selected forest and
considers request-floor/ceiling-guided alternative forests. It validates exact
controls, intervals and per-edge drop. This is constrained construction around
a requested height surface, not a weathering/sediment process. The older
14-15 November audit's error-bound conflict is specific to its retained
fixture and gates. Its receipt counts, PR counts and timing are historical
audit claims, not newly re-derived here.

`ChatGPT/world_model/landscape_incision.py` was read in full through its final
`breach_forest` function. It supplies shared-tile MFD runoff with weights
proportional to positive gradient raised to 1.1 and n=1 implicit stream-power
incision. Runoff supply in this implementation is physical cell area, with an
explicit declaration that a later climate pass may change it. Its `transport`
operator is separable mask-normalized Gaussian relaxation with a requested
radius and fraction, not a finite mobile-sediment ledger. `relax_banks` lowers
cells against material-dependent gradient caps over 8 or 32 directions;
`erode_curvature` lowers convex cells toward cardinal-neighbor means under a
minimum floor. `breach_forest` fits heights to an already supplied outlet
forest and can cut intervening barriers. These are distinct numerical
operations. Exact fixed-cell and terminal-area checks do not demonstrate
realistic valley layout or constitutive calibration. The specific F3/tf111
callers described below determine which operators actually entered each run.

### 6. Current local LP components

| Source | Actual role | What this source alone does not prove |
|---|---|---|
| `lp_ruled_terrain.py` | Reads sparse D-111 masks and emits exact local form codes, rejecting water/geology conflicts. | It binds hill/lone/rift/plains roles but generates no relief. |
| `lp_basin_routes.py` | Resolves authored logical basin chains, split outlets, endorheic and exempt cases from registry rows; retains schematic witness limitations. | A logical terminal graph is not an actual continuous surface valley. |
| `lake_divergence.py` | Reads marked lake-outlet courses and registered wet ports, rasterizes routes, and constructs two coastal valleys and their divide. | Does not establish a general unconstrained lake-distribution or planetary runoff model. |
| `lp_waterway.py` | Builds spherical cross-sections at 50 m stations, interpolates signed widths/depths/mean-depth shape, fits lake endpoint stages and checks two opposing loaded hull spans at an illustrative 5 m water depth. | The returned fields explicitly say `resolved_current=False` and `powered_round_trip_proven=False`. Width/depth success is not an engine/current navigation proof. |
| `lp_inland_bank.py` | Calls the registered level-plain constructor against a signed local river and regional land with checked recipients. | One bounded bank is not an integrated inland terrain/water build. |
| `lp_reviewed_coast.py`, `lp_coastal_ground.py` | Generate independently owned native shore strips using accepted plain masks, registered scalar targets, a seaward grade and the named network-first level form. Geometry code corrects maximum cell pitch by latitude. | A strip and its roughness/grade are not, by themselves, a complete natural coast or multi-district join. |
| `lp_coast_relief.py` | Applies a strictly increasing 0.94 compression above the highest protected margin on seven inventoried strips. | This is an explicit target/relief fit, not erosion or coastal-process simulation. |
| `lp_fjord_terrain.py` | Spatially indexes signed directed width/floor/stage profiles and evaluates per-feature wet cuts on a 50 m maximum-pitch Lambert chart, retaining competing owners/datums. | Rasterizing a channel profile is not a complete rock upland/fjord landscape. The full F3 recipe adds major construction absent from this primitive. |

Primary per-component run receipt coverage, exact installed scopes and all
versions of the additional LP modules remain open in the all-file ledger.

### 7. The accepted F3 construction and preservation

Directly read `evidence/fv31/form.py` and `evidence/fv32/relief.py` show a
coupled procedural construction:

- `fabric` generates coordinate-anchored, warped multiscale lattice fields.
- `network_surface` uses those fields for bank displacements/recesses and
  variable widths around connected feature paths.
- `carve` uses the same fields for the shore, wet floor thresholds, wall grades,
  explicit land relief, spurs and area-based incision. Its land-relief term
  includes `139*belt + 53*ribs + 25*slabs + 9*edges`.
- `recut` reconstructs the known v4 pre-incision surface, recomputes flow and
  convergence, corrects subcell distance/grade/raking terms and bounds its
  incremental correction with a 24 m tanh.
- `fv32/build.py` retains fixed samples/wet stages and the crop collar, then
  calls `drain_new_depressions` to lift new hollows.

The primary original build receipt records actual 50 m pitch, an 8 km halo,
197 repaired hollow cells and a maximum repair of 18.35009765625 m. Its exact
accepted GeoTIFF SHA-256 is
`14a4da0f00781d08a03dc7971e70aba73b7f3358ba2dc44663f14784854b7d34`.

`F:/LP-terrain/ChatGPT/world_model/evidence/rp118/replay_r1/out/REPLAY.json`
records a fresh bit-exact reconstruction of every terrain/stage value and the
whole file, maximum difference 0 m, unchanged source and inputs.
`approved_construction.py` checks the complete source/input/output catalog,
requires the exact F3 acceptance identifier and explicitly refuses descendant
acceptance inheritance. This is strong reproducibility and one-geometry
acceptance evidence. It is not a demonstration of a generally valid physical
erosion model or of the other two terrain families.

### 8. Rejected three-family construction and recent process prototypes

`evidence/tf111/terrain.py` builds warped multiscale ridged-noise bodies,
three broad through-valley zones and class amplitude/profile differences,
then calls implicit incision, curvature erosion, bank relaxation and forest
breaching. `evidence/tf111/continuous.py` is a later alternative, not the same
algorithm: its `drainage_network()` explicitly creates three trunks, six arms
per trunk and two twigs per arm, totalling **57 reaches**. All three families
use that generated hierarchy. It applies continuous bank union, distance-based
walls, explicit multiscale height relief, class-dependent canyon remapping,
curvature/raking correction and `grade_hollows`, which raises cells along a
priority-flood forest to achieve descent.

The 29 November `tf111/REPORT.md` calls its comparison diagnostic and says F3
quality is not met. It reports maximum final dry raises of 177.16 m, 441.16 m
and 56.89 m, and repeated trunks/alternating bays. Software tests and exact
raster reopening passed, but the report does not claim author acceptance.
This is a direct example of conservation/routing/export correctness coexisting
with explicitly failed morphology.

`evidence/ph115/process.py` adopts Landlab `HexModelGrid`, `FlowAccumulator`
and SPACE rates, but supplies custom stepping, soil/weathering, bank and
failure bookkeeping. It calls the private
`Space._calc_qs_in_and_depo_rate` method for one path. `rivers_integrated`
uses a custom local cover/transport update and explicit incision-wave step
limits. `families.py` supplies analytic smooth geologic blocks and a tiny
default 0.625-year step over 8,000 years. The same source records those as
manufactured process terrain, not F3 acceptance. Neither use of Landlab nor
its mass ledger establishes whole-landform realism.

The 30 November modules add another distinct implementation:

| Source | Actual operation read | Scope/status at pause |
|---|---|---|
| `terrain_structure.py` | Analytic finite fold culminations/fault throws, class-specific topography/cover/uplift and warped stochastic material fields. Canyon starts as an uplifted block; mountains as linked finite folds; hills as a lower rotated older body. | Manufactured local metre coordinates, no actual LP binding. Its tectonic label denotes a reduced geometric body, not a solved crustal stress history. |
| `terrain_inherited.py` | Two explicit smooth principal corridors per family; 32-direction material-weighted graph distance; canyon inverse wall-run integral over layers/cap, mountain stress-limited height and a hill profile, each bounded below the original rock ceiling. | Records removed initial rock as an inherited construction outside the transient ledger. No tributary tree is fixed after initialization. This is an analytic geometric initialization, not a demonstrated simulation of its claimed earlier history. |
| `terrain_history.py` | Separate native raster bedrock/cover/displacement/material coordinate, current MFD, receiver-ordered implicit n=1 incision with cover/contact intervals, finite supplied sediment, weathering, stock-limited soil movement, reduced slope failure and restart. | A dry-process development core. D8 basin-water custody and MFD incision are not fully coupled through lake-overflow discharge. No ice/wind operator or world dispatch is claimed. |
| `terrain_basins.py` | Priority hydraulic potential, finite water-volume certificates, partial saddle fill/spill/merge, actual wet-floor sediment accommodation and pending excess. | It never raises dry bed merely to route water. The algorithm is distinct from sediment deposition itself. One datum-cancellation bug was recovered and corrected on its exact saved input. |
| `terrain_lateral.py` | Derives current dominant channel bends, accumulates undercut credit, releases eligible bank columns to sediment custody and persists that work. | Reduced bank mechanism, not a 3D geotechnical support or full hydraulic flow model. |
| `terrain_channelization.py` | Computes cross-slope convergence and contributing-area modulation of an erosion coefficient. It does not alter height itself. | Present as code and test source at pause; the read `nh119/build.py` does not import or use it. No successful executed check of this new module was found in the read receipts. |

## Recent execution chronology, primary receipts

All following paths start at
`F:/LP-terrain/ChatGPT/world_model/evidence/nh119/` and are dated
30 November 2026. These are retained owner/build records, not a fresh run.

| Job | Observed result | What it establishes |
|---|---|---|
| `proof_r1` | Exit 0; original small checks. | Those witnesses missed the later coupled pile/cover bugs. |
| `canyon_r1` | Stopped after 62.10 seconds, exit 4294967295. | Live records show single-cell sediment piles above 60 km despite a balanced global solid stock. Stop was deliberate, not an unexplained native crash. |
| `canyon_r2` | Stopped after 117.72 seconds, exit 4294967295. | Partial basin processing stalled; source inspection identified repeated global edge scans. |
| `canyon_r3` | Native access violation 3221225477 at 120.59 seconds. | Coincided with the second 60-second faulthandler dump; observer failure is a hypothesis, not a proven hardware or numerical cause. |
| `canyon_r4` | Exit 0 after 93.54 seconds. | Bounds-checked, no repeated timer, 100,000-year manufactured history completed. The actual inspected surface was still visually inadequate. |
| `canyon_r5` | Exit 0 after 132.11 seconds. | Inherited corridor body plus 50,000-year transient completed. Its inspected canyon remained too pipe-like/uniform and raked. No morphology acceptance. |
| `mountain_r1` | Exit 1 after 73.73 seconds. | Failed a finite-water balance check; no final terrain completion should be inferred. |
| `basinrepro_r1` | Exit 0 after 37.56 seconds; captured exact failed basin. | Reproduced -0.0031124281231313944 m³ residual for 1,993,604.1290408492 m³ supplied water. |
| `precision_r1` | Exit 0 after 5.06 seconds. | Same captured fixture passes with -1.6298145055770874e-9 m³ residual after local-depth storage solve; tolerance unchanged. Ground unchanged. |
| `proof_r5` | Exit 0 after 7.90 seconds. | Focused software regressions pass, not terrain fidelity. |
| `hill_r1` | Stopped after 100.09 seconds, exit 4294967295. | The author's pause interrupted it. This is cancellation, not evidence of an algorithmic terrain failure. |

Every inspected owner result above reports zero active processes after exit.
The scope here does not prove the absence of unrelated jobs elsewhere.
`mountain_r2` was configured but no successful owner or completed build was
found in this scoped read; configuration is not execution.

## Evidence questions for integration, not proposals

1. Resolve the current datum/geography authority, including the audit prompt's
   v2 base statement, later geography-only September/October candidates, and
   the current required drawn-river controls. A newer filename is not authority.
2. Compare the historical LEM's implicit solver, native-frame repairs and
   diffusion against the newer independently implemented solver. Repeated
   implementation does not itself demonstrate either equivalence or progress.
3. Separate visual acceptance of F3's hybrid empirical recipe from claims of
   physical origin, generality or certification of another family.
4. Trace every selected Stage D and downstream fitting flag to actual run
   receipts. Report post-model cone replacement, filling or texture as such.
5. Distinguish explicit held debt from silently dropped obligations. Several
   current adapters correctly refuse unqualified world dispatch; that is
   counterevidence to a universal success-by-declaration claim.
6. Complete the per-file/delta/version ledger and primary historical execution
   receipt matching. The present family review cannot be relabelled a complete
   all-code audit.

## Explicit semantic-coverage boundary

A filename-family count in the active checkout, using the name prefix before
`_vN`, found 153 plains-stage files, 63 mountain-LEM files, 35 uplift-field,
27 source-support, 17 drainage-integrity, 15 seam-grade, 13 mountain-interior,
11 glacial, 8 erosion-kernel, 7 Stage-B bathymetry, 6 authored-rift and 6
organic-rift files. This includes patch-era naming differences and is neither
a unique-algorithm count nor a complete version chronology. It is evidence of
the amount of source whose identity and semantic delta still need tracking.

The following coverage labels apply to this evidence note:

- **Numerical bodies read:** early global topography and legacy v13 elevation;
  the selected v4/v6 erosion functions described above; selected Stage-D
  construction and post-processing bodies in v64; selected glacial v12
  construction; seam v15 `grade_cluster`; plains v153 lines 543-731 and its
  selected current constructor/caller paths; mountain-interior v14 hill
  texture; both v6 rift remap bodies; network-first's selected operative
  numerical paths; full landscape-incision body; the named local LP
  component construction ranges; F3 form/recut/build ranges; tf111's body and
  explicit later network; ph115's custom process body and family initializer;
  and nh119's native history/basin/inherited/lateral/structure paths inspected
  during the immediately preceding implementation and rechecked for this
  audit against retained source and receipts.
- **Partial, helper, signature or caller reading:** helpers_v11; legacy v13
  bathymetry; native heights v13's initializer/operative searches; uplift v35;
  erosion v7/v8; additional seam/interior functions; source-support v27;
  network_first_v2; terrain-quality/approval guards and district dispatch
  paths; other modules listed only to establish dependencies. Source comments
  in these ranges are treated as claims until backed by the body or receipt.
- **Not semantically completed:** every omitted historical version and
  patcher, every stored source snapshot, the full source-support/routing-
  integrity families, uninspected test files, all local component run
  manifests and all older attempt receipts. The root audit's comprehensive
  hash/AST metadata inventory can locate and deduplicate these files but does
  not, by itself, turn them into semantically reviewed source.

No fresh terrain, erosion, hydrology, GIS conversion, benchmark, package
installation or software-test run was performed for this scoped Phase A
review. Existing receipt numbers are evidence quotes/paraphrases, not new
measurements. No independent Opus review was available or claimed.
