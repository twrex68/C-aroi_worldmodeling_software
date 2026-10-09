# L10+ — The Handoff (Out of Scope for the Physical Model)

**Purpose.** Mark the boundary. The physical-model pipeline **stops at L9 + globe.** Everything above is *authored*, not derived, and belongs to sibling prompts. This doc exists so a session under the physical-model prompt recognizes when it has wandered off the track and knows where to send the work.

---

## What's above the line

**L10+ — Biomes, minerals, nations, peoples (Setting & Culture track).**
- Consumes this pipeline's **`canon_final`** (the L0–L9 outputs) as **ground truth** — it does *not* re-derive the physics.
- Biomes: built on L7 Köppen (and, if produced, the Pasta 95+9 bioclimate zones) + L8 hydrology + L3 terrain. Illiriac biology lives here (tree height 1.5× Earth, megafauna, seafaring hull limits, the two "magical" modes).
- Minerals: illiriac distribution (30% of metals, crust + mantle, normal geochemical partitioning, not the core) mapped onto L2 tectonics + L3 geology.
- Nations & peoples: settlement logic (water, trade routes, resources, defensibility — the rollforfantasy/Madeline James civilization method), cultures, history.

**The illiriac ability system (TTRPG-mechanics track).**
- Designing what a character can *do* with illiriac manipulation is a game-design problem, not a physical-model one.
- The physical model's only job re: illiriac is **§2a** — flagging where a material property changes a physical derivation (rock/ice/shell strength, metabolic limits). That stops at the flag; it does not design the ability rules.

**The novel manuscript (narrative-craft track).**
- Consumes whatever canon exists; does not re-litigate physical-model decisions.

---

## The rule for this track

If a session under the **physical-model prompt** starts drifting into biomes, minerals, nations, culture, game mechanics, or prose, **say so out loud and suggest switching prompts** rather than continuing here. The physical model is the foundation the other tracks stand on; keeping it clean means not letting downstream concerns leak upstream into the physics.

## Cross-track rules that DO carry here
Three rules from the physical-model master prompt apply to every track (update sibling prompts when a new cross-track rule is found):
1. **Data preservation** — never discard computed data (even intermediate) without asking; describe what it is, its current and possible future uses, and let the author decide.
2. **Habitability-bias interpretation** — habitable/temperate/friendly drift is the wanted direction (inform, keep); arid/hostile drift gets flagged with diagnosis + proposed fix. This framing serves the *narrative* purpose (more places for stories) as much as the physics.
3. **Preserve reasoning alongside outputs** — derivation docs, `_meta` strings, versioned helpers, decision logs. The *why* is as much the deliverable as the *what*.

## What to hand over
When L9 + globe is done, the handoff package to the Setting & Culture track is: the L0 constants, the L1–L3 geography (masks, elevation, bathymetry), the L4–L9 climate/ocean/hydrology/storm fields, the Köppen (+ Pasta) classification, and — critically — the **habitability read-outs** from every layer, since those already name where life is easy, hard, or impossible, and which of those outcomes trace to drawing decisions still open to revision.

## Sources
- `references/rollforfantasy` (species creation, city/settlement placement, civilization-building), `references/madelinejames` (cultural civilization-building method), `references/worldanvil` (Tyler's own canon wiki), `CEAROI_WORLD_REFERENCE.md` §3 (illiriac). See `REFERENCES.md` → "L10+ / setting & culture."
