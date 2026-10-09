# Cëaroi v3 — Map Inventory

**Created 2026-09-16.** Complete inventory of source maps for the v3 overhaul.

Source directory: `C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\Review\`

---

## World map

| File | Dimensions | Notes |
|---|---|---|
| `Cëaroi New World Map Grid.png` | 8192 × 3848 | Grid overlay; 32 px period → 256 × 120 cells |
| `Cëaroi New World Map no grid.png` | 8192 × 3848 | Clean version for extraction |

Grid analysis: autocorrelation confirms 32-pixel period in both axes across
multiple latitude strips (y = 0.2–0.65). Map is equirectangular, 360° × 168.75°
(±84.375° latitude). The bottom strip is the south polar region (Polnaria).

**Map scale:** 1.40625° per cell; 160.3 mi (257.9 km) per cell at the equator,
N-S constant. See `CEAROI_V3_CONSTANTS.md` for the full cell-size-vs-latitude table.

## Continental close-ups (8K pairs)

Each continent has a grid and no-grid version at ~8K resolution. These will be
registered to the world-map grid for high-resolution extraction.

| Continent | Grid file | No-grid file | Dimensions | Notes |
|---|---|---|---|---|
| Lishan & Palantine | `Lishan and Palantine V2 grid.png` | `Lishan and Palantine V2 no grid.png` | 8192 × 7572 | Colliding heartland |
| Lishan & Palantine (annotated) | — | `Lishan and Palantine V2 no grid - freshwater lakes, drainage.png` | 8192 × 7572 | Red circles = Carrand Sea + great lakes; yellow = drainage; black = falls |
| Kethara | `Kethara Detail grid.png` | `Kethara Detail no grid.png` | 8156 × 8192 | Dense west coast mountains, vast eastern lowlands |
| Arisca & Ulthwain | `Arisca and ulthwain Grid.png` | `Arisca and ulthwain no Grid.png` | 8192 × 4722 | Southern continent, three ridgelines |
| Kal Ushar | `Kal Ushar lake and mountain change grid.png.png` | `Kal Ushar lake and mountain change no grid.png` | 8192 × 5462 | Scattered mountains, bay/inlet; note double .png in grid filename |
| Karas Guran | `Karas Guran Grid.png` | `Karas Guran no grid.png` | 6768 × 8192 | Dense northern mountains, N-S extent |
| Alturëasia | `Altruëasia v2 grid.png` | `Altruëasia v2 no grid.png` | 8088 × 8192 | Margin mountains, interior highlands; note spelling variant in grid filename |
| Maris | `Maris grid.png` | `Maris no grid.png` | 8192 × 8192 | Northern shield; heavy mountain coverage |
| Sironia | `Sironia grid.png` | `Sironia No grid.png` | 8192 × 8192 | Northern shield; central N-S mountain spine |
| Kal Torith | `Kal Torith grid.png` | `Kal Torith no grid.png` | 8192 × 6790 | Northern shield; three mountain clusters |
| Ela Tarëm | `Ela Tarëm 1.png` | `Ela Tarëm 2.png` | 10496 × 16384 | Grid = file 1, no-grid = file 2; very tall; mountains on east coast |

## Coverage notes

- **11 landmasses** have dedicated close-ups (Lishan+Palantine share one sheet).
- **Polnaria** (south polar ice dome) appears on the world map only — no close-up.
  Its detailed shape "is not important" per Tyler; reconstruct as needed for modeling.
- The annotated Lishan-Palantine sheet (freshwater lakes/drainage) is a reference
  overlay, not a separate geography — same base map as the standard pair.

## Filename anomalies (for scripting)

- `Kal Ushar lake and mountain change grid.png.png` — double `.png` extension
- `Altruëasia v2 grid.png` — spelling differs from canon "Alturëasia"
- `Sironia No grid.png` — capitalized "No"
- `Ela Tarëm 1.png` / `Ela Tarëm 2.png` — numbered, not named grid/no-grid
- Unicode ë (U+00EB, diaeresis) in Cëaroi, Alturëasia/Altruëasia, Ela Tarëm

## Registration status

| Continent | Registered to world grid? | Cell bounds (col, row) | Notes |
|---|---|---|---|
| All | **Not yet** | — | Pending L1 work |

---

*This document is scaffolding. Update as maps are registered and extracted.*
