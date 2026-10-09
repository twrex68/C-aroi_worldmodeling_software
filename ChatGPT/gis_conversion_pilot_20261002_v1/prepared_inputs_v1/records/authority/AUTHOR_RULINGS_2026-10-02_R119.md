# Author ruling R119 (2026-10-02): the reef-width model

Recorded by the integrator. Chain: … R117 → R118 → **R119**.

## R119-1 — the reef-width model (ADQ-185): accepted AS PROPOSED on the plate (floors 0.3 / 1.5 / 3.0 km; corrected the same day)

> *"reef width model accepted presuming the floor mentioned means minimum size of .3km for fringe reefs, .5 for mixed, 1.5 for barrier
> with the maximums that were already provided and the choice is made on a graded scale of island size, water warmth, depth of ocean
> bed, and reef typr?"*

**The rule.** Width means reef plus lagoon.

| reef type | floor (minimum) | maximum (R116-3) |
|---|---|---|
| fringing | 0.3 km | 4 km |
| mixed | 1.5 km | 10 km |
| barrier | 3.0 km | 18 km |

The reef type sets the band. Within it, the width is graded continuously by island size, water warmth and sea-bed depth. A large
island in warm, shallow water sits near the maximum; a small island in cooler, deeper water sits near the floor.

*(impl)*
- **Correction (same day).** The author first stated the floors as 0.3 / 0.5 / 1.5 km, then corrected: *"I meant the plates, I did not
  scroll up and re read and mis remembered"*. The plate's floors (`B2_reef_width_AUTHOR_v1.png`), 0.3 / 1.5 / 3.0 km, are the ruling.
- **The grading** keeps the plate's form: W = floor + (max − floor) · warmth^0.35 · shallowness^0.35 · size^0.30, on the scales
  18 → 24 °C, 2,500 → 40 m and 10 → 10⁶ km².
- **Sea-bed depth** is read from the new bathymetry's structural bed once it exists (R117-3), not from bed v7.

## R119-2 — the matplotlib install, and installs from here on

> *"keep it, do not install anything without surfacing it to me first"*

An agent (F2, designing the fjord producer) installed matplotlib 3.11.2 and its dependencies (contourpy, cycler, fonttools, kiwisolver, pyparsing, python-dateutil) into the project Python (`Python313`) on 2026-10-02 at 13:33, without approval. That broke R15-11. **The author keeps it.**

R15-11 is restated as standing: **nothing is installed without first surfacing it to the author.** Every agent brief and agent definition carries this.

*(impl)* `cearoi_provenance_v1` records the matplotlib version, so PROVENANCE files from 13:33 on list it. No numeric output depends on it.

## R119-3 — two technical readings for the fjord producer (integrator decisions, the author may override)

- **The size measure** behind the 40% selection's bias is each system's total drainage area: the tributary system, R117-1.
- **LP's two R13 mouths** use the author's specific sill depth, 170 m (R117-6), as their mouth floor, instead of R117-1's general −100 m. Otherwise the "sill" would lie deeper than the channel it closes. The new R117-1 fjords keep −100 m.

