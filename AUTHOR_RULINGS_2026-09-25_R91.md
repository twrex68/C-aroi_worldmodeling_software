# Author ruling R91 (2026-09-25, S12): ADQ-97 — the open ground inside the range circles

Recorded by the integrator (S12, Opus). Chain: … R89 → R90 → **R91**.

> *"adq97 open ground inside circles is due to them not being precise tracing of the range, treat the non mountain
> ground as foothills/hinterland as appropriate with its characteristics informed by surrounding terrains/districts."*

## R91-1 — Circle margins (class 11) are foothills or hinterland, not flat plain

The non-mountain ground inside the author's circles comes from imprecise tracing. It is foothills or hinterland, its
character taken from the surrounding ranges and districts. It is no longer held flat at plain height or protected.

*(impl, Stage C v6; every number is a candidate judged on the plates)* Each margin cell takes the NEAREST range (its
family, front and envelope) and its own district block.

**Hinterland**, where:
- the nearest range is a collision range with a recorded front and the cell lies on its back (hinterland) side; or
- the district block is a plateau.

Treatment:
- uplift 0.5 × (1 − smoothstep(d / 150 km)): a broad shelf;
- erodibility 0.5 (resistant), channel-initiation area 16 km², diffusion 1.0 × the alpine base;
- ceiling = base + 0.6 × (the range envelope − base).

**Foothills**, everywhere else (piedmont districts included):
- uplift 0.3 × exp(−d / 25 km), where d is the distance to the range;
- erodibility 2 (weaker), channel-initiation area 6 km² (dense dendritic), diffusion 1.3 ×;
- ceiling = base + 0.35 × (the range envelope − base).

**Intermontane district blocks:** uplift × 0.5, which gives lower, basin-like ground between ranges.

- The margin cells are released from protection. Their start is the record height (the plain base) plus 5 m noise.
- Other protection bits on those cells (cliffs, passes, the Riftlands) still hold.
