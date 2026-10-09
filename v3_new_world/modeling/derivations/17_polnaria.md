# 17 — Polnaria: extraction, elevation, projection fit, world overlay

Scripts: `l3_polnaria_extract_v1.py`, `l3_polnaria_elev_v1.py`, `c1_polnaria_fit_v1.py`,
`c1_polnaria_to_world_v1.py`. Authority: `AUTHOR_RULINGS_2026-09-18_R6.md`, R3 extraction rules.
Written 2026-09-18 with the scripts.

## Extraction — four defects that had to be fixed first

Polnaria's sheet is the eleventh and differs from the ten: pale khaki land fill rather than
green, a drawn graticule with title and labels, white page outside the polar disc, and a black
coastline stroke. Reusing the R3 script verbatim fails on all four.

1. **White page counted as land.** The borrowed threshold reported 45.8% land against a true
   10.9%; the ocean test keys on b−r and white passes it.
2. **Filling the disc returned the ocean as land.** `binary_fill_holes(disc & ~water)` floods the
   whole disc, because the antialiased rim where blue meets white page forms a closed ring. Land
   and ocean summed to more than the image. Land is now `fill_holes(water) & ~water` — what the
   ocean encloses — which also leaves interior water as water.
3. **The coastline stroke became a mountain range ringing the continent.** Where the black stroke
   antialiases against pale blue ocean it yields bright bluish pixels the snow-cap seed test
   accepts, and the stroke is one unbroken component. Removed before components form, as a
   neutral dark stroke within 14 px of water. Mountain fell 17.2% to 12.7% of land.
4. **Lone mountain stamps were swallowed by the hill fields they sit on.** The 2 px closing merges
   stamp and mound; the merged group carries 1–2 snow pixels against ~100,000 px of hill.
   Measured on the full ink mask: 211 groups with zero snow, 28 with 9 or more, exactly 2 between
   — both ~100k px hill fields that had absorbed a stamp. Lowering the seed count would flip
   whole fields to mountain.

**[SUPERSEDED BY R7-1 — DO NOT REINTRODUCE THIS METHOD.]** The paragraph below records a fix
this derivation originally advocated: classifying mountains on NON-WARM ink. **R7-1 explicitly
rejected it** — a mountain stamp is mountain IN FULL; the warm lower-slope colour is artistic.
The production script was reverted to whole-stamp classification on the full ink mask (R3's
original, restored by R7-1) with the R3 seed count of 9. The text is kept only as the defect
record; the correction note of 2026-09-19 fixed the script's stale `method` metadata string,
which still described the rejected method.

*(Historical, rejected)* **Fix for (4): classify mountains on NON-WARM ink.** The drawing already separates the classes by
colour — hills are warm brown mounds, mountain bodies are grey-green with blue-grey shading and
snow. Labelling non-warm ink keeps a range contiguous while refusing to bridge through hill ink.
Seed threshold then set at 5, inside a measured empty band: 1 gives 44 groups (admitting the two
contaminated 198k-px groups), 2/3/5 give 42, 9 gives 40 and loses the lone stamps.

**Annotation is rejected by chromaticity, not geometry** — an ink group with zero warm and zero
cool pixels carries no drawn terrain colour and is graticule, title or the pole marker. This
avoids differencing the older base sheet, which R3 forbids.

*(Historical, rejected)* **Consequence to keep in view:** a mountain stamp's warm lower slopes now classify as hill, not
mountain. That is why mountain reads 5.9% of land rather than 12.7%. **[R7-1 reversed this
judgement: the whole stamp is mountain. The 5.9% figure belongs to the rejected method.]**

Result: land 7,326,073 px; 42 mountain groups (5.92% of land), 349 hill groups (10.50%),
annotation 0.14%. For scale, LP runs 8.15% ranges plus 2.82% lone.

## Elevation

Derivation 11's core relations, reused so Polnaria is not a fresh invention: plains
`90 + 240(1 − exp(−D/450 km))`; crest `plain + (CEIL−plain)·dens^0.9·min(1.25·shape^0.55, 1)`;
lone peaks `plain + (1680 + 2960√(area/A_ref) − plain)·(d/dmax)^0.8`; hills as derivation 11's
foothill band `plain + (1680 − plain)·hilldens`; ceiling 8,424 m. Gaussian sigmas are rescaled
from derivation 11's 2.146 km/px to Polnaria's 1.1196 km/px. The range/lone split uses the
sheet's own median group area (2,749 px), giving 21 ranges and 21 lone peaks.

Then **×0.80, Polnaria only** (R6-1).

    pre-reduction    mean 391.5 m   p99.9 7,732 m   max 8,424 m (ceiling held)
    post-reduction   mean 313.2 m   p99.9 6,186 m   max 6,739 m
    bands            85.12% <500   11.28% 500-1500   2.07% 1.5-3k   1.53% >3k

Land mean 313 m is the lowest of any sheet (next: Kal Torith 382, Sironia 395), which is what a
reduced polar shield should look like.

**NOT APPLIED — Polnaria is not at parity with the ten.** No fluvial stream-power pass, ridged
dissection, hillslope diffusion, droplet texture, cliffs, apron grassfire or pass saddles. Those
live in `l3_continent_rf1` / `l3_fluvial_rf1`, which require mask classes Polnaria has no
equivalent for and an OpenCV not installed on this host. Polnaria's field is therefore smoother
than the ten at the same stage and **its relief statistics are not directly comparable to their
post-erosion numbers.** Tracked debt.

## The projection was wrong, and the drawing proves it

`polnaria_polar.json` records rim = 25° colatitude at the disc edge. That reprojects to **0.622
land IoU** against the world map; the ten reach 0.91–0.97.

Fitting centre, radial scale, longitude rotation and handedness — mapping held azimuthal
equidistant, nothing deformed — gives **149.0 px per degree of colatitude**, rotation −3°, no
mirror, implied rim **27.5° colatitude (62.5°S)**. IoU rises 0.622 to 0.752.

**Independent confirmation from the sheet's own graticule:** the three dashed parallels lie at
radii 1387.5 / 2134.5 / 2882.5 px, spaced 747.5 px — 149.5 px per degree at 5° spacing.
**[CORRECTED 2026-09-19 per the S5 audit: the 0.06% figure compared an intermediate fit value
(149.404) against 149.5. The adopted value is 149.0, so fit and drawn parallels agree to
0.34%. The fit is still good; the previously asserted precision was overstated.]** The
inherited 25° was never validated.

Reading the parallels alone did not settle it: measured from the unfitted centre they sat 107.5
px short of where labels of 80/75/70 S would put them, an offset no valid equidistant mapping
allows, since r must vanish at the pole. That mismatch was the centre error, and the fit
resolves it.

## Overlay and collisions (R6-3)

    both land                                  11,105 cells
    world wins (Polnaria water, world land)     2,625
    detail only (Polnaria land, world water)    1,440
    both sea                                   48,285

**Open item: the 2,625 world-wins cells are land with no elevation from any sheet** and need a
fill rule before the stitch. The 1,440 detail-only cells were not ruled on and are resolved to
land under R5-4, pending confirmation.

## Limitations

- Residual IoU 0.752 after fitting is **genuine coastline disagreement** between Polnaria V2 and
  the world map, not remaining misregistration. R6-3 is what resolves it.
- The fit optimises land overlap only; it does not validate the drawn latitude labels. If the
  author intends the rim to be exactly 65°S, then the sheet's export scale is what is wrong, and
  that should be settled at source rather than absorbed into a fitted constant.
- **29.26%** of Polnaria, including its highest peak, is off-grid under the fitted rim
  (**[CORRECTED 2026-09-19 per the S5 audit: the previous 35% figure was computed with the
  projection R10-4 proved wrong; re-measured 35.03% under the old rim, 29.26% under the fitted
  one. The polar omission remains serious; the number was stale.]**). Preserved natively (R6-2)
  but absent from every world-grid field, so any polar area, albedo or energy budget computed
  on the grid alone is computed on a truncated continent.
- Sampling is nearest-neighbour. At 62–84°S a world cell spans many native pixels, so the
  reprojection is a point sample, not an area average, and will alias thin coastal features.

## Reproducibility

    python .../l3_polnaria_extract_v1.py --output DIR
    python .../l3_polnaria_elev_v1.py --masks DIR/polnaria_rf1_masks.npz --output DIR/elev
    python .../c1_polnaria_fit_v1.py  --masks DIR/polnaria_rf1_masks.npz --output DIR/fit2
    python .../c1_polnaria_to_world_v1.py --elev-dir DIR/elev \
        --masks DIR/polnaria_rf1_masks.npz --fit DIR/fit2/polnaria_fit.json --output DIR/world_fitted

Extraction ~9 s, elevation ~80 s, fit ~26 s. Every report carries input SHA-256s. Earlier runs
(`polnaria_20260918`, `_v2`, `_v3`, `world/`, `fit/`) are preserved as the defect record.

## Not established

No placement or field is adopted. Polnaria's terrain is a proposal pending visual review, and the
erosion passes it has not received are tracked debt, not an accepted state.
