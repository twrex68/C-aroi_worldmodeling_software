# Author rulings — 2026-09-22 (R61)

Recorded by the integrator (S10). Chain: R51 → … → R60 → **R61**.
Author: *"proceed"* — D03/D04.

---

## R61-1 — D03 CLOSED: the fraction-aware physics mask

`c1_physics_mask_v1.py` → `rf1/physics_mask_20260922_v1/`.

**Where the 31.5% came from.** `c1_world_stitch_v1.py` samples a window of
native pixels around each world cell and marks the cell fully LAND if **any**
pixel in it is land. That is *correct for the visual product* — it preserves
narrow features a majority rule would delete — but it dilates the coastline,
and the physics then sees a whole 64-km cell of land where the sheet has a
sliver.

**The fix is not erosion**, which F10 explicitly forbids. The adapter computes,
per world cell, the FRACTION of its area that is dry land, freshwater and
ocean, by area-weighted aggregation of the **native 7572×8192 masks**. A
coastal cell that is one-fifth land stays in the mask at f_dry = 0.2 —
present, at its true weight. **24,703 cells carry a partial fraction.** The
approved visual geometry is untouched; this is a separate consumer-side field.

| measure | M sq mi | % of globe |
|---|---:|---:|
| binary stitch mask (dilated) | 167.77 | 31.29 |
| **fraction-aware dry land** | **151.47** | **28.25** |
| **fraction-aware freshwater** | **3.34** | **0.62** |
| **dry + freshwater** | **154.81** | — |
| accepted (R44-4) | 155.13 | 28.90 |

**Agreement to 0.21%** — and it is reached by *removing a dilation artifact*,
not by tuning to the target.

**Freshwater identity, which L6/L8 need and the world NPZ lacked.** The native
masks satisfy `lakes ⊂ land` exactly (verified: zero lake pixels outside land)
and `land + ocean` covers every pixel, so `dry = land & ~lakes` and
`freshwater = land & lakes`. L3's convention that a lake surface belongs to the
landmass is undisturbed. **Freshwater measures 3.34 M sq mi against canon's
2.62** — a §3b item, not yet proposed as a canon edit.

## R61-2 — D04 CLOSED (the land fraction): the polar cap is not all land

The port fills the south cap with flat land at 500 m. The polar report's own
numbers:

| | km² |
|---|---:|
| south cap below −84.375° (land + ocean) | 3,341,363 |
| Polnaria's off-grid LAND | 3,308,689 |
| **excess if the cap is all land** | **32,674** |

**That reproduces the audit's "about 32,674 km²" exactly.** The cap takes its
measured land fraction **0.99022**, not 1.0. The north cap stays ocean (R6-2).

**Still open, and stated rather than glossed:** this fixes the cap's land
FRACTION, not its RELIEF. The off-grid elevation and coast pattern would need
the native azimuthal Polnaria data, which is not consumed here.

## R61-3 — A per-sheet disagreement the totals were hiding

The ten-sheet total agrees with R44-4's mainland figure to **0.7%**
(142.479 measured against 141.48). **Per sheet it does not:**

| sheet | R44-4 mainland | native measured | diff |
|---|---:|---:|---:|
| **kal_ushar** | **7.31** | **2.568** | **−4.74 (−65%)** |
| kethara | 13.01 | 15.588 | +2.58 |
| lp | 35.05 | 37.170 | +2.12 |
| ela_tarem | 19.14 | 17.812 | −1.33 |
| *(others within ±1)* | | | |

**Kal Ushar disagrees by a factor of 2.8**, and the errors elsewhere happen to
cancel in the total. A world figure that reconciles while a continent is out by
65% is exactly the kind of agreement that should not be trusted as
confirmation. **Flagged, not resolved** — it needs the R44 measurement's own
method re-run on that sheet, and it is not on the critical path to Gate A.

## R61-4 — Declared approximations

- **Polnaria and the world-only islands are added as BINARY cells**, not
  fraction-resolved: Polnaria has its own projection and its world-frame
  product is already binary at 481×1024. Its coastal cells therefore carry the
  dilation the ten sheets no longer do.
- Two integrator errors, both caught by checking rather than assuming: an
  E-W window radius taken from the N-S cell size (fixed; it turned out
  **not** to be the cause of the shortfall, because the estimator is
  window-size invariant — my diagnosis was wrong and is recorded as such), and
  an initial run that omitted Polnaria and the world-only islands entirely,
  giving 143.10 and an apparent 7.8% shortfall that was my incompleteness, not
  a defect in the data.

---

**Gate A is now reached.** F03, F10, D13, F01, F01-ORIENT, F02, F08, D01, D03
and D04 are closed; F09 was promoted and delivered. The package goes to the
author for release of the R47 ocean-solve hold.
