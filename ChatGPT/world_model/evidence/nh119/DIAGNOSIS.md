# Native history construction, implementation diagnosis

The task is actual three-family terrain at the approved F3 appearance. Numerical
and conservation checks alone do not qualify those forms. The complete frozen
F3 recipe remains unchanged and replayable. All 442 earlier registry rows are
preserved; the author's implementation instruction is appended verbatim as 443.

## First full-domain failure

`canyon_r1` was stopped after live readback showed one-cell sediment piles above
60 km. The original eight small engine witnesses passed but missed this coupling
failure. The sediment dispatcher deposited every unresolved terminal's entire
inflow in that cell. Subsequent failure and material bulking amplified the
geometry while the total solid budget still balanced. This is not acceptable
terrain or a reason to alter a shape threshold.

The independent source review also found that pre-step soil softness was used
for all of a long incision step, including rock exposed after the soil was
exhausted. This bypassed resistant caprock.

Corrections: solve cover and actual rock-contact intervals separately; retain
unsettled material; distribute lake deposition only over actual finite-water
accommodation; persist water and its overflow separately from ground. Add
current-channel undercut with material resistance and conserved bank release.
Undercut work survives restart and never counts as already-created sediment.

## Full-domain performance diagnosis

`canyon_r2` was stopped after the first update stalled in the basin path. The
partial-water hierarchy searched the complete edge list separately for every
basin, including empty basins. Replace that repeated scan with per-basin incident
edge heaps, retire internal edges on merge, and queue only supplied basins.
Zero supplied/stored water returns a dry state without unnecessary spill events.
Sediment deposition also groups wet cells once rather than scanning the whole
landscape for each small lake. The same finite-volume tests pass after these
changes. This is an algorithm correction, not a terrain parameter search.

`canyon_r3` progressed past 100,000 effective years, then ended with native
access violation 0xC0000005 exactly when its second repeating stack-dump timer
fired. The stack itself was truncated during writing. Static review found no
evident buffer overrun in the basin kernels. This implicates the observer but
does not establish its cause. `canyon_r4` removed that timer, enabled native
bounds checks and completed the same first 100,000 years with matching saved
metrics and balanced stocks. Its actual complete surface was then inspected.

## Whole-landform diagnosis and inherited construction

The completed canyon surface is not F3 quality. A smooth pristine monocline
developed many parallel grooves while much of its plateau stayed blank. The
new machinery accounts for materials, but the supplied starting landscape did
not carry F3's complete connected valley/upland construction. More iterations
on that initial surface are not the next quality fix.

The next constructor restores principal valley geography and builds an
inherited mature body around it before transient history. Each development
family has its own few principal corridors representing mapped river controls.
They are not a repeated generated tributary tree. Canyon walls follow deformed
cap/bed contacts; mountain walls follow rock-strength slopes and coherent
uplifted bodies; hills inherit the gentler weathered/diffusive regime. Native
material-weighted distances couple floors, walls, spurs and divides. The
initialization records its removed rock and is explicitly a reduced inherited
landform construction, not a claim that the preceding geological ages were
numerically simulated. Subsequent routing and incidental tributaries remain
free to evolve. Natural context is required around the visible crop.

## Scope of the resulting implementation

Native raster rock, cover, displacement, material contacts, current drainage,
bank work, solid custody and finite water persist across ordered episodes.
Geological bodies and resistance differ across the three families. No supplied
river tree, Earth height seed, final height-noise pass or unsupported dry fill
is used. The geologic initializer is crop-independent and is tested on
overlapping extents and rotated physical coordinates.

Finite-water routing currently uses D8 basin custody, while dry incision uses
MFD. Overflow routes are retained, but their discharge is not yet fed through
wet basins into downstream incision. These development cases do not qualify
authored lake, divergent-outlet or cargo-waterway dispatch. Ice and wind are
not claimed in these explicitly fluvial histories. No real LP cells are
dispatched and no authored geometry, stages or geography are modified.

Only inspection of complete actual landforms against F3 and Boulder can support
the requested comparison. Tests and successful completion of a run do not
declare it visually qualified or author-accepted. No production expansion or
final sea polygons are released here.
