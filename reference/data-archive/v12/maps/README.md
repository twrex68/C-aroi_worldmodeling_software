# Cëaroi v12 Maps

Generated 2026-09-11 from `reference/data-archive/v12/` binaries by `/tmp/render_maps.py` (session render pipeline). All PNGs at 2× native grid resolution (upscaled 5250×10500 for globals; continent maps at 2× their bbox crop).

## Style

- **Option A** (all layers except L3): ocean neutral gray `#B4C8D7`, coastline `#1E1E1E`, land layer-colored, lakes ocean-gray.
- **Option B** (L3 topo only): hypsometric colored land (green→tan→brown→white), colored ocean bathymetry (deep blue→light blue).

## Layers (98 files)

- **L3 topo — ANNUAL only.** Hypsometric land + bathymetric ocean, showing v3fix9 relief. 14 files (1 global + 13 continents).
- **L6 precipitation — ANNUAL + SEASONAL.** Annual: 0–3000 mm/yr palette (tan→green→blue). Seasonal: 2×2 grid of DJF / MAM / JJA / SON, each scaled 0–1500 mm/season. 28 files.
- **L7 Köppen zones — ANNUAL only.** Categorical, standard Köppen palette (tropical greens, arid tans, temperate oranges, continental purples, polar whites). 14 files.
- **L8 hydrology — ANNUAL only.** Rivers by class (thin light blue → thick dark blue), endorheic basins tinted salmon, playa lakes pale yellow, deltas dark blue. 14 files.
- **L9 storm cells — ANNUAL + SEASONAL.** Convective intensity as land fill (yellow→red), monsoon-domain outline purple, TC-genesis strong cells over ocean pink. 28 files.

## Filename convention

`L{layer}_{name}_{continent}_{ANNUAL|SEASONAL}.png`

## Continents (13)

Lishan, Palantine, Ulthwain, Arisca, Alturëasia, Kal_Ushar, Kethara, Karas_Guran, Ela_Tarëm, Sironia, Maris, Kal_Torith, Polnaria.

## Skipped for this pass

- L4 currents and L5 winds — will render once we decide which saved fields are v12-authoritative (see `MANIFEST_v12_data.md`).
- L3 seasonal — elevation itself doesn't vary seasonally; if snowline / seasonal glacier extent is wanted, needs L5 data first.

## Regeneration

`/tmp/render_maps.py` (session pipeline); consumes only files in this folder's parent. Save the script alongside these PNGs if you want a reproducible re-render (per master-prompt §1 reproducibility rule).
