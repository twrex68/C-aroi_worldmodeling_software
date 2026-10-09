# Cëaroi v3 — L1 Map Analysis (world base masks)

**2026-09-16.** First layer of the v3 rebuild: land / ocean / ice masks from the
world map, land fraction, and land-by-latitude distribution. Method follows the
`handdrawn-map-extraction` skill.

## Source

`Cëaroi New World Map no grid.png` — 8192 × 3848 px, RGBA. Equirectangular,
360° × 168.75° (±84.375° latitude). Model grid: 256 × 120 cells.

## Segmentation

Measured palette (not assumed):
- Ocean: blue-grey, median RGB ≈ (142, 171, 180) — B ≥ G.
- Land: olive, median RGB ≈ (151, 167, 77) — B ≪ G.
- Ice: none drawn. The south polar strip (Polnaria) is painted in the land olive,
  not white, so ice-vs-land is a **climate outcome** (L7/L9), not a map input.

Discriminator: `ocean = (B − G) > −20`, else land; near-white low-saturation → ice
(found 0.01%, effectively none). Verified visually against the source (see
`renders/l1_combo` check): mountain glyphs are correctly retained as land — the
grey-mountain-hue-matches-sea trap the skill warns about did **not** bite on the
world sheet (only 1.4% of pixels are ambiguous grey ocean, none bleeding mountains
into sea). For the high-res continent close-ups, switch to the skill's
colour-distance-from-ground method, where mountains are the whole signal.

## Results

**Area-weighted land fraction: 27.67%** (Earth ≈ 29%).

Land distribution by latitude (cos-weighted, % of all land):

| \|lat\| band | % of land | cumulative |
|---|---|---|
| 0–10° | 9.3 | 9.3 |
| 10–20° | 8.3 | 17.5 |
| 20–25° | 6.7 | 24.2 |
| 25–30° | 6.3 | 30.5 |
| 30–40° | 20.7 | 51.2 |
| 40–50° | 25.1 | 76.3 |
| 50–60° | 12.8 | 89.1 |
| 60–70° | 6.8 | 95.9 |
| 70–90° | 4.1 | 100.0 |

Key metrics:
- Land within 25° of equator: **24.2%** (Earth ~28%; the old v2 world was ~50%).
- Land within 40°: **51.2%**.
- Land poleward of 40°: **48.8%** (Earth ~50%).

## Interpretation (vs the desertification goal)

This is **not** the "subtropical planet" the old goals doc described — the redraw
turned it into a temperate-heavy, near-Earth-like distribution. Crucially, the
land-fraction-vs-latitude curve has a **minimum at 20–30°** (the desert-forming
subtropical-high band) and a **peak at 40–50°**. So:
- Little land sits directly under the subtropical subsidence → less surface to
  desertify.
- The largest land mass is in the 40–60° comfortable-temperate band → the
  substrate for the "maximize comfortable habitable land" goal.

The geography itself does much of the anti-desert work before climate modeling.

## Artifacts

- `intermediates/l1_land_grid.npy` — 256×120 boolean land mask.
- `intermediates/l1_ice_grid.npy` — 256×120 ice mask (empty; kept for pipeline).
- `intermediates/l1_landfrac_grid.npy` — 256×120 continuous land fraction per cell.
- `renders/l1_world_grid.png` — model-grid land/ocean with ±25°/±40° guides.
- `renders/l1_land_latitude.png` — land-by-latitude charts.
- `scripts/l1_world_masks.py`, `l1_verify_render.py`, `l1_deliverable.py`.

## Open / next

- Riftlands: the grey disc on the NW continent is canon (flat cracked plain + four
  Sil crater-canyons). Hold for L3 topography.
- Polnaria (south strip): treat as land; ice cap is a climate outcome.
- Next: register each 8K continental close-up to this world grid; extract
  mountains (stamp density → ranges, scattered → foothills, gaps → passes),
  freshwater lakes, and drainage.
