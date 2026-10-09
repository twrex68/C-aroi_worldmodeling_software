# Author ruling R130 (2026-10-04): the last two basin routes; the ET district composition is L2 WITH the author's fjord sketch

Recorded by the integrator (S13, session ce718594). Chain: … R128 → R129 → **R130**. Source: the author's reply to the
R128-updated routing plates and the W2 composition packet (`Review/overlays and ai output/S13_compositions/`).

## The author, verbatim

> *"KG c17 routes to the west to the shore. Ulthwain u7 routes west to the hooked bay. for ET fjord district use L2
> however I updated fjords on the right side of PLATE_L2_overlay_carve fjord update.png. red are the main fjords,
> orange are branches. Use this as a guide and vary along this as makes sense."*

## R130-1 — the routing ledger closes

- **Karas Guran C17 → west to the shore** (the last KG open row).
- **Ulthwain "u7" → west into the hooked bay.** *(impl reading, flagged for an easy veto: U7 already routes to the
  hooked bay via U12 under R127, and the question asked was about U8 — the one remaining OPEN basin. The directive is
  therefore applied to **U8** (west into the hooked bay, the same terminal as U3/U4/U12) and shown on the updated
  plate; if the author truly meant a change to U7's path, one word corrects it.)*
- With these, **every basin on every continent is routed or ruled endorheic** (Polnaria moot; Palantine's five
  Riftlands rows exempt). The ledger goes to generation v2.

## R130-2 — the ET fjord-district composition: **L2**, governed on the east side by the author's sketch

- The composition is **L2** ("several unequal glacial systems").
- The author's own strokes on `Review/Cearoi reference images/PLATE_L2_overlay_carve fjord update.png` update the
  fjords on the RIGHT (east) side of the district: **red = main fjords, orange = branches**.
- The strokes are **a guide**: the system follows them and **varies along them as makes sense** (snapping to terrain,
  natural sinuosity and spacing variation, subordinate detail) — the author's words.

*(impl)*
- The sketch is registered against the exact staged plate it was drawn on (`PLATE_L2_overlay_carve.png`, sha
  41f5342f…), the ALTB/R126 registration precedent; red and orange strokes are extracted and inverted through the
  plate's AFTER-panel transform to native cells (the panel the strokes sit on).
- The strokes sit on the plate's RIGHT-HAND (AFTER) panel and cover the WHOLE district, both lobes: the author's red
  strokes become the main-fjord trunks and the orange their branches, replacing L2's generated network wherever the
  author drew; L2's generated systems remain only where no stroke exists. "Vary as makes sense" is implemented
  as bounded elaboration within corridors around the strokes (centreline smoothing/sinuosity, width/depth stations
  from the local upland, extra minor tributaries), all [PROPOSED] and shown back on a confirmation plate with the
  author's own strokes overlaid.
- The result is saved as control version **L2-a1** (the persistent design input, plan §4.2/§0.0); the carve preview
  re-runs through the real pipeline; the confirmation plate returns to the author before L2-a1 becomes the W5 pilot's
  composition input.
