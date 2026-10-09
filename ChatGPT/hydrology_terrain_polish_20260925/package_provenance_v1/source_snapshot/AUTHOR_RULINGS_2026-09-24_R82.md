# Author rulings R82 (2026-09-24): the S11 carve batch 2 (ADQ-60…66)

Recorded by the integrator (S11). Authority: the author's session reply of 2026-09-24 to the carve dossier
(`CEAROI_S11_CARVE_DOSSIER_2026-09-24.md`) and ADQ batch 2. The author's words are quoted verbatim; **(impl)**
marks integrator implementation reading. Chain: … R80 → R81 → **R82**.

## R82-1 — ADQ-60: the carve is PHYSICAL for L3 and L8; the climate loop is not re-run for it

> *"The carve will resolve for L3 and L8 hydrology, it shouldnt change L8 enough to impact the climate feed back
> loop we ran or need re running of winds. We are looking for high level of detail similar to the continent level
> maps I've provided as examples."*

**(impl)** Option (a): a physical detail generation (`heights_v17_carve_*`) at native resolution on all eleven
sheets is the surface of record for L3 rendering and for L8 stage-B routing (re-run). L4–L7 and the winds are
**held**; the carve must conserve the climate-cell mean elevation and this is measured and reported, not assumed
(dossier §3). "Cosmetic" is reserved for sub-native-pixel render fabric that is never persisted into heights.
**The visual target is the continent-level reference maps** (the Africa / Europe / South America / US relief
sheets in `Review/3rd party Reference images/topography and bathymetry/`): nested relief readable at continent
scale, branching drainage, clear freshwater — judged on the continent images and on 1:1 plates.

## R82-2 — ADQ-61: detail target PER DISTRICT, integrator-proposed from geology + Köppen + precipitation

> *"Per district assignment, with your suggestions based on the geology we've discussed and the results of the
> koppen and precipitation layers (ask if no concrete reference informs district choice)."*

**(impl)** Each district (districts v10 + OP-STRUCT + the L2/R35 geology) gets a reference family (S1–S8) chosen
from its structure and from the L7 Köppen class and L6 precipitation of its cells (aridity-dependent drainage
density, glacial families in cold classes, trellis where folded). The assignment table is delivered as a plate +
table for correction (the R22/R29-1 pattern). **Where no concrete reference informs a district, it is an ADQ, not a
guess.**

## R82-3 — ADQ-62: seeded mean-zero pre-relief on the plains; dendritic, looping, meandering rivers

> *"Add seeded mean-zero pre-relief so rivers can branch and let the carve break the facet seams. rivers should
> have dendritic branching forms and looping and meandering."*

**(impl)** Option (a). Pre-relief on quiet classes only, off protected cells and lake/coast margins, amplitude and
wavelengths as implementation values judged on the pilot plates. The river form requirement is measured: branching
(Strahler bifurcation ratios in the natural range), sinuosity (R25-4/R26 band, raised where the author asked),
and **looping** — meander loops, cutoffs/oxbows and anabranches on the low-gradient reaches — realised in the
carved bed, not only in the routing copy.

## R82-4 — ADQ-63 / ADQ-64: lake beds as a separate render field; deltas and fans ARE created

> *"lake beds as separate render field, deltas and fans should be created."*

**(impl)** `lake_bed_*` is a separate render-only field (max depth ∝ √area, shelving shores, valley lakes shallow,
terminal lakes/salt flats flat at their L8 levels); routing keeps level lake surfaces. Deltas at the large mouths
and alluvial fans at steep mountain-front exits are carved as geometry (declared heuristics; no sediment budget is
claimed, audit TH-12), with the R32-3 ledger for anything dramatic.

## R82-5 — ADQ-65: REPAIR FIRST, then carve; audit the wind model for other missing interactions

> *"repair first then carve. make sure their are not other atmosphereic misses, eg missing interactions of air over
> dry land, wet/vegetated land, over interior lakes, over seas, over coasts, over large mountain ranges, the thermal
> mixing, etc. do not over engineer, but include aspects needed for a proper wind model that supports the later
> models that use it."*

**(impl)** Option (b). Order: (1) verify G01–G04 at source (G01 verified, G03 confirmed, G02 fixture, G04 L8);
(2) a source audit of `c1_l5_winds_v7.py` against the listed interactions — surface thermal response over dry vs
wet/vegetated land, over interior lakes, over the sea, at coasts, over large ranges (elevation pressure, blocking
and deflection), and the boundary-layer/thermal mixing that sets the turning and friction — reported as a table of
present / absent / wrong with the minimum repair for each; (3) winds v8 with the repairs, a null regression that
reproduces v7 bit-exactly with the repairs off, and synthetic proofs (a land–sea contrast that reverses with season,
a pressure gradient turned toward low pressure in both hemispheres, a range that blocks and deflects); (4) the
L4–L8 chain re-run on v8 (pass 3), measured; (5) the author's sign-off; (6) then the carve. Scope is minimal: only
what the later layers (L4 ocean stress, L6 moisture transport, L8 runoff, L9 storms) consume.
**By implication this also settles ADQ-53 as (b): the repair/tuning pass precedes the release.** Adoption of the
repaired state as freeze v17 remains the author's sign-off at the end of pass 3.

## R82-6 — ADQ-66: thematic style contract CONFIRMED; the globe switches its base map between the three styles

> *"confirmed, for the globe I would like the ability to switch the base map between the three."*

**(impl)** Dossier §6 (the per-layer thematic style table) is adopted. Base styles: Living Atlas for the
world/continent atlas, Sculpted Copper & Teal for relief/geology plates, Prismatic Survey for elevation/drainage
inspection, plus the standalone Strahler-width hydrology sheet. **The globe carries all three base-map renders as
switchable layers** (three base tile sets; budget planned in the artifact design, ADQ-59).

## Consequences recorded

- ADQ-54 is closed by R82-1; ADQ-55 (amplitude candidates on the pilot plates) stays open and is delivered at the
  carve pilot; ADQ-53 closes as (b) by R82-5; ADQ-57a (32,768 × 15,360) still awaits a word.
- The S11 order becomes: **§0′ wind audit + repairs + pass 3 (this ruling) → §1 carve pilot → rollout → stitch v2 →
  L8 re-route → §2 preserve → §3 L9 → §4 maps → §5 globe.**
