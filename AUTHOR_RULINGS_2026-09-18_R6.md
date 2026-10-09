# Author rulings R6 — Polnaria, the poles, and polar overlay precedence

**Given 2026-09-18.** Extends `AUTHOR_RULINGS_2026-09-18_R5.md`; supersedes nothing in R3, R4 or
R5. Chain: R2 → R3 → R4 (inner foothills) → R5 (registration, coastline precedence) → R6.

---

## R6-1 — Polnaria gets real mountains, then a 20% reduction

Polnaria is the **eleventh sheet**, not an excluded polar blank. Its terrain is extracted under
the R3 rules — stamp size and density drive height, no uniform heights — against the
author-locked 8,424 m ceiling.

**Then reduce elevation by 20%, Polnaria only**, for ice-cap erosion.

The 2026-09-16 cap of 3,000 m (+200 m tolerance) is **superseded**.

**The ice cap itself must emerge from the later layers.** It is not to be baked into the terrain
field. This ruling affects rock height only.

Achieved: pre-reduction mean 391.5 m, max 8,424 m (ceiling held); post-reduction mean 313.2 m,
max 6,739 m. Bands: 85.1% below 500 m, 11.3% 500–1500, 2.1% 1500–3000, 1.5% above 3000.

## R6-2 — The world map does not capture the full poles; Polnaria's detail map is data

The world map truncates at ±84.375°. Polnaria spans **70.4°S to the pole**, so **35% of it — and
its highest peak — lie off the world grid entirely**, along with 38% of its mountains and 50% of
its hills.

> **[Measurement correction, 2026-09-19, S6 — the ruling itself is unchanged.]** The 35% was
> computed with the pre-R10-4 projection, which R10-4 proved wrong. Re-measured per the S5
> audit: **35.03% under the old rim, 29.26% under the fitted rim** (the adopted projection).
> The polar omission remains serious and R6-2's instruction to preserve the detail map as data
> stands; only the number was stale.

Polnaria's detail map is to be **accounted for in the data generated for future runs**. The full
native polar field is therefore preserved whole at `polnaria_elev_native.npy` with a per-pixel
lat/lon sidecar, and the reprojection step decides only what can be carried onto the 481×1024
grid. Nothing beyond 84.375°S is discarded; it is off-grid, not absent.

## R6-3 — Polar overlay precedence: the world map wins on land

Where **Polnaria's map shows water and the world map shows land, the world map wins.** Those
cells are land.

This is a Polnaria-specific override of R5-4's detail-sheet precedence, in that one direction.

**Not ruled on:** Polnaria land where the world map shows water. Resolved to land under R5-4's
standing detail-precedence rule and reported for confirmation. Combined with R6-3 this makes the
overlap zone a **union** of the two land masks.

### Collisions, at the fitted projection

    both land                                        11,105 cells
    world wins (Polnaria water, world land)           2,625 cells   <- no elevation from any sheet
    detail only (Polnaria land, world water)          1,440 cells   <- not ruled; R5-4 applied
    both sea                                         48,285 cells

**The 2,625 world-wins cells are land with no elevation from any sheet** and need a fill rule
before the stitch. This is the substantive open item from R6-3.

## R6-4 — North pole: unpictured terrain is ocean

Everything poleward of +84.375° is **ocean, for now**.

No array changes. Recorded so the area, albedo and energy budgets at L4 and the EBM apply it
explicitly rather than by omission — a truncated grid that silently drops polar area is how a
polar energy balance goes wrong without anyone noticing.

---

## Finding that came out of applying R6: the inherited polar projection was wrong

`intermediates/polnaria_polar.json` records rim = 25° colatitude (65°S) at the disc edge. Under
that convention Polnaria reprojects to **0.622 land IoU** against the world map, where the ten
equirectangular sheets reach 0.91–0.97.

Fitting the projection to the world map's own polar coastline — centre, radial scale, longitude
rotation and handedness, mapping kept azimuthal equidistant — gives **149.0 px per degree of
colatitude**, rotation −3°, no mirror, and an implied rim of **27.5° colatitude (62.5°S)**, not
25°/65°S.

**Independently confirmed from the drawing itself:** the three dashed parallels sit at radii
1387.5 / 2134.5 / 2882.5 px, equally spaced by 747.5 px — 149.5 px per degree at 5° spacing,
matching the fit to 0.06%.

The inherited constant was never validated. IoU rises 0.622 → 0.752. The residual is genuine
coastline disagreement between the Polnaria V2 sheet and the world map, which is exactly what
R6-3 exists to resolve.

Details and limitations: `v3_new_world/modeling/derivations/17_polnaria.md`.
