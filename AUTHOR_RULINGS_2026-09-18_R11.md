# Author ruling R11 — lakes carry a surface only, and it must be level

**Given 2026-09-18.** Chain: ... R7 -> R8 -> R10 -> R11.

## R11-1 — L3 carries the lake SURFACE; L8 carves the beds

Author: "keep L3 surface". Canon depths (Carrand Sea 700 m mean / 1,500 m max; the northern
great lakes 500 m mean) are deliberately NOT cut into the L3 field. Real levels, outflows and
beds come from the L8 drainage solve, and carving them now would only be overwritten.

## R11-2 — A lake surface is level (defect found and fixed)

Derivation 11 holds lake cells at `plain - 25 m`. But `plain` is a function of distance to coast,
so across a large body that expression SLOPES. Measured in generation v8:

    Carrand Sea (LP body 3, 1,303,399 px)   surface 66.2 -> 227.4 m   tilt 161.2 m
    Ela Tarem main lake (374,523 px)        surface 66.0 -> 232.5 m   tilt 166.5 m
    Karas Guran largest (296,988 px)        surface 66.0 -> 201.7 m   tilt 135.7 m

A sheet of standing water cannot tilt 161 m. Each body now takes **one elevation**: the minimum
`plain` over that body, minus 25 m. The minimum lies at the body's lowest shore, which is where
its outlet would be, so a lake can never stand above its own shoreline. Verified: spread is
0.000 m on every body.

**The lakes were never missing from the data** — LP carried 1,538,212 lake cells (5.48% of land)
throughout. They were invisible because the review render colours purely by elevation, and a
surface 25 m below the plain is the same green as the plain. The renderer now draws them as
freshwater.

## Open: lakes reach the coast

Every LP lake body comes within roughly 9 km of the ocean coastline, which is why all seven
settle at the same 66.2 m surface. Canon puts the Carrand Sea in the Lishan-Palantine collision
basin, draining north via a waterfall staircase — an inland sea, not a coastal one. Either the
lake mask bleeds to the coast in extraction, or these lakes genuinely reach it. **Unresolved;
flagged, not silently corrected.** It matters for L8: a lake touching the ocean has no outlet
problem to solve and no independent level.

## Practical note

`kal_ushar` failed silently inside a batch loop and succeeded on retry, as `kal_torith` did
earlier. The loops pipe through `tail -1`, which swallows tracebacks. **Check the output file
count after any batch**, do not trust the log alone.
