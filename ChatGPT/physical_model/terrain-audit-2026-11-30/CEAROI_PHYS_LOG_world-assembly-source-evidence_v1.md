# Historical world assembly source evidence

30 November 2026. The four direct-v3 assembly families reserved to root were
read completely in all six source packets, including every module-level
statement, helper and entry point. All four are complete literal first bodies,
83,538 source bytes. This is a disjoint part of the frozen 212-source direct
complement, not a new transitive scope. No source was imported/executed and
no terrain array, manifest payload or historical receipt was opened.

## Detailed master and map reduction

`c1_world_master_v1` samples existing source terrain into the historical
43,766-by-93,368 master, about 707 m nominal spacing, with 2,048-pixel tile
cores. It does not construct 50 m detail or ocean bed and explicitly delegates
marine realization to another stage. An optional K-by-K subdivision changes
execution blocks while retaining global pixel queries; its equivalence is a
testable claim, not a test rerun here. It binds a code manifest, per-tile
dependencies, exact file/decoded hashes and durable per-tile writes. Failures
are logged and the loop continues, so process exit zero without finalization
does not mean every requested tile completed.

The tile-gate dictionary calculates a dry-height validity diagnostic that the
actual refusal condition does not require. Infinity, shape, fraction range and
closure checks are required there; missing water levels are not independently
required finite. These are source predicate limits, not observed bad outputs.
Finalization requires every committed master tile and its dependency digest,
then moves tiles one by one into a newly created output. Per-tile atomic
commit does not make that entire finalization one atomic, restart-tested
transaction. No historical interrupted-finalization result is inferred.

`c1_world_raster_2km_v1` reduces the master to a 15,360-by-32,768 map. Sparse
longitude overlap and sine-latitude strip weights compute spherical area means;
dry heights are weighted only by dry fractions. Overlapping maxima/minima
preserve recorded extreme layers, while land owner, water class and lake
identity use dominant support. The result is an aggregate representation, not
the source terrain at finer effective resolution. A one-cell halo supplies
coast adjacency; wrapping uses global column indices. Keeping a summit layer
does not make the corresponding coarse mean a physical summit or preserve
subcell channel topology.

The map cache verifies decoded master hashes against the supplied index. Its
replay skips uncommitted tiles and can report all_equal on an empty comparison
set. Its normal resume checks a current dependency digest, but the finalization
loop verifies retained file/decoded hashes without freshly comparing all tile
dependency digests; selecting a subset then finalizing therefore has a narrower
source-level gate than the master finalizer. This is not proof such a stale
finalization historically happened. Neither method checks cargo hydraulics,
50 m landform fidelity or accepted district shape.

## Coarse physics stitch

`c1_world_stitch_v2` forwards every native cell center, its spherical area,
class and height into a historical 481-by-1,024 physics grid. Native foreign
cells do not vote. It records off-frame cap contributions separately, estimates
source-normalized fractions, scales overflow fractions and preserves separate
mean/dry/extreme layers. World-art comparison, coarse overlap, summit/floor,
area and coarse any-water connectivity checks can refuse the run before output
creation. Native class-area and hypsometry reports include lakes as land by
the stated convention; height histograms use one-metre bins and finite limits.
The class-to-canon summary is explicitly a proposal and writes no canon file.

The `open_at_native` pocket flag is derived from one connected component in
the coarse any-water mask, rather than a native connectivity trace in this
body. Coarse fractional connectivity alone cannot establish that different
wet subcell routes join physically. Its polar-rule statement says upstream
verification rather than reapplying the reduction; that printed statement
does not itself recheck upstream raw controls. These distinctions preserve
the historical scope without converting aggregation diagnostics into native
waterway or whole-world terrain acceptance.

## Shared source sampling and custody

`cearoi_world_stitch_lib_v1` defines all three grids, exact spherical row area,
global integer tile schedules, field types, source readers and decoded hashes.
Sources check manifest height/partition hashes by default and validate selected
array shapes. A test flag can disable source rehashing. Geometry is selected
by slug through the imported geometry provider, not read directly from each
entry's transform path in this Source body. That provider's behavior and the
manifest builder have separate source evidence and runtime obligations.

Sampling uses footprint-matched Gaussian filtering in native coordinates,
bilinear evaluation, dry-only height ratios and extrema filters. Affine
footprints are constant per source/grid; polar footprints are selected by
fixed global 256-cell blocks. This removes execution-tile origins from that
footprint selection, but is not an audit rerun proving every boundary invariant.
Fractions from multiple sources are combined and normalized; output water
identity is a dominant category and lake IDs use a native maximum filter,
not a full separate geometric reconstruction of every lake within a footprint.
Missing selected lake levels can remain NaN. Valid-water bits identify wet
fractions, not independently verified finite/hydraulically consistent stages.

The source cache keys slug plus height/partition hashes, omitting level values,
paths, geometry and the verify flag. It is suitable only within the consuming
callers' actual immutable-input assumptions, not proof against every changed
manifest in one process. Tile dependency digests include transform hashes,
code and policy, but do not explicitly enumerate lake-level entries in this
function. Actual manifest/policy construction could add relevant binding;
no historical omitted-input failure is asserted without that evidence.

Tile I/O writes a unique attempt, fsyncs, checks decoded readback, preserves
failed/superseded files and atomically renames one tile, with fsynced ledger
append separate. The ledger keeps committed records, removes refused or
superseded ones, and does not erase an older commitment merely for a later
failed attempt. Verification checks bytes/decoded arrays, not physical
meaning. The source-selection helper samples a 33-by-33 tile grid and widens
its margin by a p90 coordinate-spacing estimate, explicitly avoiding wrap
outliers. This is conservative heuristic selection, not an exact global proof
of every possible narrow/nonlinear source intersection.

## Exact scope and limits

Frozen root roster: `au120/directsplit_r1/out/CEAROI_PHYS_LOG_direct-root-roster_v1.json`,
SHA-256 `a9fe3a8419d64bdf433dfb3ba291a02f3e6004ea10dcd7ef761822e5a1c30109`.
Packets 000-005 are fully read. The coverage finalizer freshly checks the four
original identities and records manually established roles. Approximate grain,
default-ocean policy, old source selection and reported historical authorities
remain separate from current v2/50 m requirements. These sources were explicit
base/aggregation products, so the audit does not invent a claim that they
purported to simulate complete global landforms. Present reuse, runtime,
whole-system consistency and author acceptance remain unestablished here.

The source-only `au122/assembly_r1` finalizer exited0 with four fresh hash matches and zero active processes. Its obligations precheck emitted a world-data keyword warning because source names include world_stitch. The declaration remains no_world_region: the worker read only source/roster text and hashes, with no world arrays or cells. The warning is retained rather than treated as a terrain run or silently omitted.
