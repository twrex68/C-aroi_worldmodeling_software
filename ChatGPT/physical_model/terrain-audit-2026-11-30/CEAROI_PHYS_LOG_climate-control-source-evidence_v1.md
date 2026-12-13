# Historical climate and physical-control source evidence

30 November 2026. Twelve exact identities, seven complete first bodies and
five complete literal forward deltas, read without truncated displays. This
finite complement concerns terrain's climate/mask interfaces and historical
input custody. No target was imported, no field or original receipt opened,
and no climate or terrain run performed. Historical approval strings and
parameter quotations remain source assertions requiring their own authority.

## Frozen input graphs, six versions

`c1_climate_stage_freeze_v1` through v6 write an immutable-named JSON graph,
refusing an existing output or missing input. Actual file bytes are hashed;
NPZ field shapes/types are loaded and recorded. This is more than a filename
inventory, but it does not validate the physical meaning of recorded units,
schemas or approval strings or enforce every downstream consumer's behavior.
The existing-file check is not itself a demonstrated atomic concurrent writer.

The initial graph names September world stitch, bathymetry, winds, passage,
polar, fraction-mask and ocean products plus selected libraries. Its explicit
contested values include B_SEA 15 versus 3.1, a forbidden old L4SRC fallback
and tunable friction terms. CLI experiment overrides require `_exp_` in the
output stem, relabel entries and hash the selected files. Later versions add
coupled climate/air fields, change winds and the ocean generation, add
precipitation/Koppen, then add omitted thermal-core and historical lag-seed
inputs. Script version and output freeze version are distinct, v1 writes a
v5-named default and v6 a v16-named default.

Versions 3-5 introduce environment-selected air/coupled generations while
retaining historical approved metadata and producer selection by path substring.
Hashing those chosen bytes records selection; it is not independent proof that
an arbitrary selected generation was approved. Version 6 reads the R71 dossier's
code-closure filenames, resolves their basenames into the scripts directory and
hashes the files found there. It does not compare those current bytes against
each dossier member's recorded hash in that loop. These are observed source
boundaries, not proof of a historically used bypass or a present coherent freeze.

## Fraction mask

`c1_physics_mask_v1` reads September native masks, transforms and stitched
geography. It separates land minus lakes, land-and-lakes and ocean, refuses
lake pixels outside land, then estimates each world-cell footprint with native
rectangular windows using mean native steps and latitude-dependent world width.
Pixel counts apportion the coarse cell's area and contributions accumulate
across sheets; normalized fractions and accumulated areas are both emitted.
This is an approximate fraction-aware adapter, not exact spherical intersection
integration of every native pixel despite its broad area-weighted description.
It does not mutate the input coastline.

Polnaria on-frame and world-only islands use declared binary contributions.
Untouched cells become ocean; an off-grid southern land fraction is calculated
from the polar report, while the north cap is assigned ocean. The output
explicitly leaves polar relief unconsumed. Closure of fraction totals, overlap
effects and historical area measurements have not been rerun here. These
September inputs do not become the current v2 baseline by being preserved.

## Early temperature models and screening

`l45_ebm` solves a 181-point equal-sine-latitude annual linear energy-balance
system with zero-gradient pole rows, a relaxed tanh ice-albedo update and
bisection of outgoing-radiation intercept to an imposed 13.9 C mean. It stops
the albedo iteration on a tolerance or after 400 iterations, without a separate
failure on exhaustion. A stable unique equilibrium is asserted in its text,
not established by a multi-initial-state or convergence proof in this body.
Its top level solves, writes arrays/JSON and plots, so it is not safe passive
metadata. The similarly named figure script actually solves its own fixed-
albedo parameter comparisons with different settings, not just a saved result.

`l45b_temp2d` and `l45c_temp2d` read early 120-by-256 land/elevation/polar
arrays and apply a fixed 6.5 C/km lapse plus exponential maritime warming.
Distance is a raster EDT multiplied by one 257.9 km scale, without spherical
east/west variation or periodic longitude in these bodies. Polnaria is
explicitly excluded from the warming term. The latter adds latitude-dependent
diffusivity with positional defaults, and writes the earlier l45b array paths
while using a different JSON name. Neither computes seasonal circulation or
uses current v2 controls here. Their imposed zonal mean is not a demonstrated
global mean of the final lapse-adjusted two-dimensional field.

`c1_warming_screen_v1` instead reads a retained September coupled/air result,
perturbs stellar/orbital forcing or a matched radiation intercept, re-solves
annual and seasonal columns, then transfers latitude-wise deltas onto that
old two-dimensional field. It reports area-weighted thermal class shares,
explicitly excluding a precipitation-based full Koppen calculation. Its
`lp_north_annual` variable selects all eligible land north of 55 degrees in
this body, without a separate LP ownership mask. The own header/output calls
this screening and requires a full-chain rerun before adoption. It changes
the imported EBM's diffusivity/cache if invoked and returns after a fixed
600-iteration maximum without a separate convergence refusal. None of these
model constants, terrestrial calibrations or old proposed options is adopted.

## Exact custody and limits

Source roster/captures are in `au122/climatecontrol_r1/out` below the F-store
evidence root. The coverage finalizer freshly checks every original SHA/length
and records manually read roles, not an AST-derived semantic guess. Exact
per-source identities, aliases and body/delta paths are in its separate JSON.
The shared source ledger is not changed by this note. No source-reading result
certifies original execution, present input authority, terrain feedback,
seasonal location accuracy or physical/illirium parameter suitability.
