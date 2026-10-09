# Derivation 26 — Sil craters, final rechecks, the world stitch

**2026-09-21 (S8 continuation). Scripts: `l3_sil_craters_v1.py`,
`c1_final_rechecks_v1.py`, `c1_world_stitch_v1.py`. Authority: R40 (v14
approved; the R8-3 chain ordered) on the standing canon.**

## Sil craters → heights v15 (LP)

The four canon craters cut into the approved v14 bed at the drawn glyph
centroids (resolved_fields `sil`, 4 components), canon depths/widths from
derivation 11 (R-B1-3/R-B1-3b: glyphs oversized, widths from canon),
assigned by descending drawn size: **Sil Eterna** −3630 m / 8 km (6,077 px
glyph), **Sil Noxa** −2500 / 6 (4,277), **Sil Inferma** −2260 / 5 (2,640),
**Sil Arctinis** −2180 / 4 (2,636 — the 4 px tie with Inferma resolved by
pixel count, recorded). Formula = the previously-applied canonical
Gaussian pit z←z+(floor−z)·exp(−d²/2σ²), σ = width/2, metric-true
per-axis km distances, centers snapped on-pixel so floors hit EXACTLY.
Gates: all four floors exact; change confined to the four windows;
outside byte-identical to v14. `heights_v15_20260921_v1/lp_*` + confirm
plate (crater crop + Eterna cross-section) published.

## Final rechecks (handoff §4.5)

`final_rechecks_20260921_v1.json` — all eleven FINAL sheets (LP v15, ET
v14-corrected, nine v14): C1 protected classes bit-exact (crater windows
exempt per R8-3: 609 protected px inside them, counted), C2 lakes one
level per body with final levels recorded, C3 realized channel beds
bit-exact with ZERO channel/crater overlap, C4 authored passes/corridors
untouched. **ALL HARD GREEN.** C5 diagnostic: 121–7,334 px/sheet of land
incised slightly below sea level at river mouths (estuary-scale, land
mask authoritative; flagged, not failed).

## The stitch → `world_stitch_20260921_v1`

Eleven final sheets + the R5-4 world-only islands + the polar handoff on
the canonical 481×1024 world frame. Method: per world cell, exact
inverse-affine (ten sheets) / azeq inverse (Polnaria, the
c1_polnaria_to_world pattern) sampling of the mean native LAND elevation
in the metrically matched window. World-only standalone islands get the
plains formula on great-circle nearest-ocean distance (the established
polar-handoff pattern); **Titha carries its canon 6,500 m peak datum**
(R15-5) at its high cell — hotspot LAYOUT stays author-dictated (ADQ-7).
Ocean cells 0 pending bathymetry (R30 annex). The lake/marine
CONNECTIVITY LEDGER rides in the report: per-sheet final lake levels,
seal + port lists, the Minith Strait passage contract (R15-3), the
Riftlands below-sea canon. Gates: **159,547 land cells, 0 ownership
conflicts, 0 coverage holes**; 6 standalone islands. Plates: tinted world
sheet + front/back hemispheres, published.

## Open forward

Bathymetry (marine proofs P1–P3 under the annex; stage-A L2 registry
reconciliation pending the author), the hotspot layouts (ADQ-7 + the
island gazetteer CSV round), L4+ climate consumes the stitched world.
