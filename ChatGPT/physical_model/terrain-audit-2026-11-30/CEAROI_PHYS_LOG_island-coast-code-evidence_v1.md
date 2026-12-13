# Island and coastal source evidence

Date: 30 November 2026. Root reviewer, Phase A, direct source reading.
No target producer imported, terrain cells loaded, or terrain generated.
The gated source reader `au122/coastcode_r1` exited zero. Exact file identities,
function spans, executable baselines and adjacent-version deltas are retained
under `F:/LP-terrain/ChatGPT/world_model/evidence/au122/coastcode_r1/out/`.
AST extraction supplies reading material, not the semantic findings below.

## Shoreline feathering

The full `cearoi_shore_feather_v1` baseline and v2-v4 deltas were read.
Octave-filtered Gaussian noise displaces a signed water-distance field with
tanh bounds. Per-owner offsets use forty bisections to approximate pixel-area
preservation. Thin features, gaps and caller-held cells are protected; at most
six rounds add collars around four/eight-connectivity violations. This is
controlled mask perturbation, with no waves, sediment budget or process time.
V2 changes minimum wavelength from two to four cells and shrinks added holds;
v3 shortens taper and records attenuation; v4 uses neck/contact counting.

The full `l3_shoreline_feather_v1` baseline and v2-v4 deltas were read. The
wrapper loads historical partition, heights, graph and optional v13 controls;
protects fjords, channels, passes, riftland, ports, courses, craters, cliffs
and the Minith throat. New land copies nearest old land heights/classes;
removed land copies water heights/identity. Gates check topology, pixel-count
areas, lake islands, ring closure and fixed values. It writes candidate
arrays even with red gates, then exits 2. Directory existence cannot prove
success. V2 scales wavelength/amplitude and changes seeds; v3 uses helper v3;
wrapper v4 adds perched-lake holds but **still imports helper v3**. Helper v4
presence is not evidence that wrapper v4 uses it. These are source/caller
facts, not attribution of a failed historical run or current shoreline.

## Sea-cliff construction

Operative ceiling, candidate, cut, report and gate bodies of
`l3_sea_cliff_collapse_v1/v2`, plus their delta, were read. Rendering-helper
internals remain display-only reading debt. The algorithm evaluates
`min_c(level(c)+limit+tan(talus)*distance(p,c))`, with default limit 1,100 m
and talus 35 degrees. It lowers connected over-envelope zones containing a
flagged shore cell, or every such zone under a separate scope. Water clearance,
native metric distances and downward float32 rounding are explicit. Removed
volume and changed summits/passes are reported; transported rock and talus
stocks are not modeled. Basin comparisons use bounded before/after floods,
not proof of a globally drained final surface.

V2 adds native minimum heights, wet cells and held pass metadata. Its final
import rebinds `_evaluate`, `_frame` and `_step_lengths` from v1, making v1
an execution dependency. Generic gate booleans are written/printed without a
final refusal on false; exceptions/native checks can still fail separately.
Zero exit alone therefore cannot certify all reported checks. Actual caller
behavior and receipts remain necessary.

## Moat diagnostic

The complete `lib_moat_v1` baseline and v2 delta were read. It measures stamp
collars, near/far statistics, radial profiles and eight sectors within the
same land component. A profile minimum needs 30 m subsequent recovery for
its moat label; outer-edge minima are explicitly unmeasurable as recovery.
V2 replaces a hardcoded root and accepts validated component slices. This
is a measurement helper, not a carver or universal physical criterion.

## World-island field

The complete `l3_world_island_field_v3` body and earlier deltas were read.
Layout partition, plan heights and spec become a Stage C-compatible type-4
field with held summits/trunks/water/plains. Age scales erodibility and
diffusivity. Initial relief explicitly adds 12/6/3 km height noise by zone,
while 16/8/4 km noise varies erodibility. Mon Alar inverts a five-step strata
height remapping before the driver reapplies it. This is geometric
precompensation, not simulated deposition or volcanism.

V2 adds Titha shield/rift zones and extends upland labels over held cells to
avoid internal seam ramps. V3 changes configured radial-island contrasts,
smooth course weaknesses and anisotropic erodibility. Driver constants are
checked by source-text match. A linear incision clock rationale does not
establish age equivalence for the complete coupled nonlinear pipeline.
The outputs are starts, uplift, limits, coefficients, family, holds, outlets,
trunks and strata fields, not current 50 m volcanic morphology.

## Complete interface bodies read

| Source | Actual operation and limitation |
|---|---|
| `c1_world_island_frames_v1` | Explicit envelopes, 30% completion allowance, one-kilometre lat/lon frames, 100 km margins, dimensions rounded to 16, east/west pitch variation. Older resolution authority is explicit, not proof of quiet retreat from today's goal. |
| `c1_world_island_transform_v1` | Writes transform, compares affine/latlon geometry, area, kernels and corners, refuses failed equivalence. No relief. |
| `l3_world_island_standins_v1` | Copies plan into both v13/v14 filenames and writes zero auxiliaries. Report explicitly calls them stand-ins. Higher filename is not another refinement. |
| `l3_world_island_districts_v1` | Zone-to-D mapping, majority class per 96-cell block, connected instances and coverage checks. No terrain; majority blocks do not prove every fine boundary. |
| `c1_l8_world_islands_v1` | Routes older stitched owner-254 islands on filled topography with sampled water balance; annual summaries, explicit old inputs. |
| `c1_world_island_l8_v1` | Frozen climate sampling, elevation-band lapse/bucket model, annual routing and river ordering. Refuses lakes; seasonal river sample arrays empty. Final refusal checks acyclicity/reachability, mass closure is separately reported. |

These sources do not establish successful execution or accepted morphology.
Each still needs exact source/input/flag/output receipt binding. Classification
for later integration is bounded geometry, preparation or measurement,
not unchanged complete-world terrain generation.

## Island outline construction

The `l3_world_island_outline_v1` numerical baseline and all v2 executable
deltas were read. Authored blue-channel landness is affine-resampled to the
one-kilometre island frame, with seeded component selection and a Titha seam
repair. Completion envelopes add lobes, bulges and fractal edges, round
corners, avoid foreign land, retain the largest component and fill holes.
Enclosed ponds below 150 square kilometres are filled when owned by one
island; larger ambiguous ponds remain an author question. Lobes, reef masks,
neck widths and pre/post-feather masks are retained separately.

V2 adds configured inward bays and an optional shortest-link inlet, three
kilometres wide, from Titha's enclosed bay to sea. That channel is held
through feathering. The helper selector offers feather v3 or v4, with v3
the default. Exact run flags are therefore necessary. These operations
translate constrained artwork into geometry. They do not model coastal
erosion, sediment transport or volcanic emergence.

Exact v1 and v2 SHA256 identities are
`372c52bc5d15a38f4902bf15ac01082ddc316eb98f1a7bffa01f7e753f695a1d`
and `b3fee42000196c3e48573d69c802364db6607ca9fc59826873cb4b51dd18e423`.

## Island landform layouts

The `l3_world_island_layout_v1` numerical baseline and all v2/v3 executable
deltas were read. Native frame distance helpers, deterministic noise, line
rasterization, coast-profile construction and both dispatch branches were
read alongside the landform bodies. The plan is an explicit geometric
construction, not an eruption, ice or sediment-history simulation.

Titha combines an authored plateau/ramp/plain, an analytic radial shield,
randomly spaced bump cones, noise relief, sine-curved radial gullies and a
caldera depression, then pins one summit exactly. Older shields choose
interior high centres, march radial courses using direction memory,
coast-distance gradients and random turning, and place elliptical cirques.
Canyon widths are fitted by bisection to a requested planeze area share.
Analytic domes, distance-graded planezes and Gaussian course cuts supply
the starting heights. Cliff arcs are selected against length budgets,
including graded interruptions. Mon Alar adds stepped benches, analytic
massifs, random directed gorges snapped to configured coastal mouths and
monotonically descending power profiles. The `strata_f` height remapping
is a geometric staircase, not lithology-dependent erosion by itself.

V2 adds R111's second shield and rift ridges: quadratic radial profiles,
textured gullies, smooth maximum blending, wandering Gaussian ridge
axes, cones and closed held pits. It measures the inter-shield col,
ridge relief and pit closure. These measurements do not establish
geological history or author acceptance of the realized shapes.

V3 adds optional soft clipping and cone-edge fading. Its optional
`plan_drain` identifies priority-flood depressions, filters them by area,
depth, zones and held cells, then fills selected basins to spill plus a
bounded tilt away from the pour point. It is selective conditioning,
not tracked deposition. The optional `radial_v3` branch replaces evenly
spaced starts with separated random dominant/minor azimuths, introduces
curvature and preferred trends, joins nearby existing courses, varies
widths and adds amphitheatres. It remains procedural course construction.
Without the corresponding spec keys, the older branch still runs.

Layout v2 SHA256 is
`a5a3fcd671f36f94cddcf61aec608b594e710144c182b8c8a8120ce39378b23f`;
v3 is `35663c46218020d3e9a30bb974feb75e25148d1da3a499c85aba9cad9e980587`.
Partition/elevation output and the preview are written together. Reported
cliff-cap booleans are not a separate final refusal; exact receipts and
author review must establish historical success.

## Farhold track diagnostic

The `c1_farhold_track_v1` baseline and every v2/v3 numerical delta were read.
It classifies and measures existing island positions; it does not create
relief. V1 excludes Titha before assigning the ledgered sequence, producing
a faulty W-ISL-01 association. V2 corrects that join with an assertion,
keeps source coordinate labels, fits an uncentred great circle and rejects
cross-track outliers at 750 km. V3 chooses the more populated along-track
side as principal and flips signs accordingly. None derives eruption age
or plate motion. The source makes its interpretation conditional and says
an author-supplied table takes precedence. It does not silently relocate
the chain. V3 SHA256 is
`d60f3a3ddbd7110e0536a57fd634eb96871d016fdec6e2ddb9fff19a67d545e1`.

## Coverage boundary

All fourteen assigned families now have their operative numerical and
interface baseline/deltas read. Large historical reporting dictionary
lines and cliff rendering helpers are not a claim of fully read display
code. No historical run is accepted solely because its source exists,
writes a report, or exits zero. The wider inventory and exact run/lineage
records remain necessary to assign individual execution status.
