# Cëaroi v3 — L7 Köppen-Geiger Classification

**2026-09-16.** Formal Köppen-Geiger climate classification on the 256×120 grid,
the culmination of the climate chain (L4 currents → L5 winds → L4.5 temperature →
L6 precipitation → L7 climate).

## Inputs and seasonal derivation

- **Annual temperature:** L4.5b 2-D field (EBM D=0.80 + elevation lapse 6.5°C/km +
  maritime high-latitude warming; global mean 13.9°C).
- **Seasonal temperature:** warmest/coldest month from a seasonal half-amplitude
  `Ah = (1.5 + 0.14·|lat|) · continentality · 1.2`, where continentality runs 0.25
  (ocean) → 2.0 (deep interior) and the 1.2 factor reflects the 620-day year's longer,
  more extreme seasons. `Twarm = Tann + Ah`, `Tcold = Tann − Ah`.
- **Seasonal precipitation:** L6 two-solstice fields; summer/winter assigned per
  hemisphere, driving the Köppen aridity-threshold seasonality offset (280 summer-wet /
  140 even / 0 winter-wet) and the s/w/f subtypes.

## Refinement (Tyler, 2026-09-16): more jungle, two principled changes

After the first pass ran cool with little rainforest, two physics-based corrections were
made — **not** brute warming — to add tropical forest while preserving everything else:

1. **Latitude-dependent heat transport D(x):** weaker in the deep tropics (D≈0.42, keeps
   tropical heat in → equator warms ~22→23.4°C → rainforest) and strong at mid-latitudes
   (D≈0.88, preserves the warm interiors and comfortable band). Physically, ocean+atmosphere
   heat-export efficiency really is lower across the deep tropics and higher in the
   mid-latitude eddy belt. Mean held at 13.9°C.
2. **Corrected tropical seasonality:** the first amplitude formula was unphysically large in
   the tropics (it made 15° interiors swing ~17°C and demoted them out of the tropical
   class). Real tropical seasonality is small (the sun stays high year-round). Fixed so
   amplitude is small equatorward of ~12° and ramps up only at mid-latitudes.

Desert was left low: the ceiling of ~3% was permission, not a target, so the subtropical
moisture levers were kept at their low-desert values.

## Result — climate groups (% of land)

| Group | % | Meaning |
|---|---|---|
| A tropical | 5.5 | equatorial rainforest (Af 5.4%) + a little Aw — real jungle now |
| B arid | 8.1 | **true desert (BW) just 0.1%**; the rest is steppe (BS 8.0%) |
| C temperate | 29.0 | oceanic (Cfb), monsoon (Cwb/Cwa), humid-subtropical (Cfa) |
| D continental | 43.3 | humid continental (Dfb/Dfa) — the comfortable N-Euro / N-American band |
| E polar | 14.0 | Polnaria ice (EF) + tundra (ET) on high peaks and subpolar coasts |

Dominant types: Dfb (warm-summer humid continental, 3271 cells), Cwb (monsoon, 1805),
Cfb (oceanic, 750), EF/ET (Polnaria + alpine), Dfa, BSk (steppe), Af (rainforest, 494).
C+D (comfortable temperate + continental) = **72.3%** of land.

## Against the design goals

- **Minimize true deserts:** met emphatically — **0.1% BW desert, ~0% hot desert.**
  The narrow Hadley cell, strong monsoon, moisture recycling and maritime moderation
  leave only scattered steppe where Earth would have deserts.
- **Maximize comfortable habitable land (N-Euro / N-American standard):** the C+D
  groups total **75% of land**, and the single largest type is **Dfb** — precisely
  the southern-Scandinavia / Great-Lakes / central-European climate named as the
  benchmark. Oceanic Cfb (maritime NW-Europe / Pacific-NW) adds more.
- **Sweeping savannahs:** the subtropics resolve as **Cwa/Cwb (dry-winter monsoon)
  and BS steppe** — savannah and grassland belts rather than desert.
- **Tropics:** present but limited (Af 2%), because the world is deliberately ~1°C
  cooler with a flat gradient; the warm-wet niche shows mainly as monsoon savannah,
  not equatorial rainforest.
- **~1°C cooler than Earth, Polnaria ice kept:** mean 13.9°C; Polnaria classifies
  EF/ET (100% frozen), secured by its new orogeny (ridges ~3000 m) so the rest of the
  world could be warmed without melting it.

The world's character: a **cool, green, continental planet** — heavy on humid-continental
and temperate climates, ringed with monsoon savannah in the subtropics, almost no desert,
and a firm polar ice continent. That is the "maximize comfortable, minimize desert" brief.

## Caveats

- The continental (D) fraction is large because so much land sits at 40–65° with cold
  winters (Dfb has cold winters but warm summers — habitable, not hostile). A warmer
  target would trade some D→C but require lifting the mean off the canon 13.9°C.
- Seasonal temperature is a parametric amplitude, not a full 2-D seasonal integration;
  it is adequate for Köppen boundaries. A dynamical seasonal pass is a possible refinement.

## Artifacts

- `modeling/climate/l7_koppen.npy` — class index per cell (22 Köppen types).
- `modeling/climate/l7_koppen.json` — type counts + group/aridity summary.
- `modeling/climate/l7_koppen_map.png` — classified map.
- `modeling/scripts/l7_koppen.py`, `l7_koppen_figure.py`.
- Temperature basis: `l45b_T2d.npy`, `l45b_temp2d.json`, `l45b_temp.png`.
