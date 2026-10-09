# Author rulings R116 (2026-10-01): batch 29 — the B3 band, B10's deepest point, the reef widths, LP's fjords, LP-ISL-141

Recorded by the integrator (S12, Opus). Chain: … R114 → R115 → **R116**. Source: the author's reply in session 2026-10-01, on
batch 29 (`AUTHOR_DECISION_QUEUE.md`; audit F85, F86; plate
`Review/overlays and ai output/S12_bathymetry_front/B1_b3_west_segment_proposal_v2.png`).

## R116-1 — where Kethara's "subtropical stretch" lies (ADQ-178): **(a)**
> *"1. a"*

B3's canonical deep (−12,000 m, deepest point exact) lies on Kethara's mainland WEST margin inside **12–35°N**, the northern
mirror of R47-4's −12° to −35° band for B10. On the current coast that is the west-facing margin at 18.6–34.7°N. The ordinary
trench takes the rest of the west margin north of 35°N (R115-2). `SPEC_trench_rerealization_v1` `--b3-band 12,35`.

## R116-2 — B10's deepest point (ADQ-179): **(a)**
> *"2. a"*

B10's deepest point is exactly **−11,500 m**, and its axis varies along strike around it like the other two deeps. R43-3's three
targets (−12,000 / −11,800 / −11,500 m) all stand. `--b10-deepest exact`.

## R116-3 — reef widths (ADQ-180): **the author's own answer**
> *"3. use 4/10/18km as reef widths with width varying with the warmth, depth, island size, and reef type (so the largest islands in
> shallow warm water with barrier types at the widest, and small islands in the cooler deeper waters with fringe reffs as the
> least wide)."*

The reef widths are **4 / 10 / 18 km**, replacing Agent K's 3 / 8 / 13 km envelopes, type for type:

| reef type | maximum width (reef + lagoon) |
|---|---|
| fringing | 4 km |
| fringing + barrier segments | 10 km |
| barrier | 18 km |

Within the reef system, the width varies with four factors:

- **warmth:** warmer water gives a wider reef;
- **depth:** shallower water around the island gives a wider reef;
- **island size:** a larger island gives a wider reef;
- **reef type:** barrier is widest, then mixed, then fringing.

The widest reefs are barrier reefs around the largest islands in shallow, warm water. The narrowest are fringing reefs around
small islands in cooler, deeper water.

*(impl)*
- The integrator reads 4 / 10 / 18 km as each type's **maximum** envelope width (reef plus lagoon), reached only when warmth,
  depth and island size are all at their most favourable.
- The width model is a design task. It needs:
  - its warmth input: the reef SST of rule A;
  - its depth input: the local shelf depth from the structural bed or the stitch interface;
  - its island-size input: the R108 remeasured island area;
  - each type's floor.

  The model and its floors are shown on a plate before any reef is built (ask-don't-decide on the art).
- The re-rank of the Solis barrier runs on the production pass-2 winds, part of the recommended option, is not contradicted and
  continues: the pre-flight's R-8 is measuring it. The author may say otherwise.

## R116-4 — LP's R13 fjords (ADQ-181): **(a)**
> *"4. A"*

R13's two LP fjords (62,402 and 41,218 km²; "open to the ocean") are OPENED:

- each gets a natural mouth cut through the 4.6–6.7 km R12 sill that still closes it, a narrow channel at the shortest crossing
  with the land graded down to it;
- the bathymetry stage gives each mouth a submerged sill, as Norwegian fjords have.

The stitch's LP-dependent tiles are recomputed. *(impl)*
- The mouth cut is a new producer step on LP, built like the clip-coast completion: cells turned to sea, the shore graded, the
  integrity pass windowed, a splice.
- The base stitch `20261001_b1` (running) completes as the base. A delta stitch re-runs only the LP-dependent tiles.
- The fjord sill becomes a bathymetry contract in the protection atlas.
- L8's routing treated the two bodies as enclosed; the medium update reconciles it.

## R116-5 — LP-ISL-141 (ADQ-182): **(a)**
> *"5. a"*

The inward clip-coast completion of LP-ISL-141 is accepted as built (1,494 → 951 km², −36.3%).
