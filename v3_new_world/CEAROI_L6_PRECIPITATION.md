# Cëaroi v3 — L6 Precipitation (seasonal)

**2026-09-16.** Seasonal precipitation on the 256×120 grid, output in **mm/yr**.
Two solstice states (NH-summer, SH-summer) run and averaged for the annual field;
both seasonal fields are kept for the L7 Köppen step (summer-dry vs winter-dry vs
uniform is a Köppen discriminator).

## Method

A physically-shaped **zonal base profile** (ITCZ convective peak, trade belt,
subtropical-high minimum, westerly storm-track peak, polar floor) — placed with the
L5 belt latitudes (Hadley terminus 21.3°, subtropical high 25.3°, polar front 58°,
ITCZ migrating to +22.2°/−16.2°) — then modified by **geographic factors** computed
from the actual geography:

- **Continentality** — moisture decays with upwind overland fetch (traced cell-by-cell
  against the belt wind), with a precipitation-recycling floor.
- **Orographic** — windward uplift enhances, leeward descent shadows (from L3 elevation
  along the wind).
- **Monsoon** — summer hemisphere large continents draw an onshore moisture flux that
  decays inland.
- **Coastal currents** — warm poleward coasts wetter, cold eastern-boundary upwelling
  coasts drier (from the L4 gyre pattern).

## Tuning levers (per Tyler: optimize toward low-desert, but name each lever)

Each is set toward the low-desert / high-savannah end of its physically-plausible
range, with a stated justification. Full annotations live in `l6_precip.py`.

| Lever | Value | Earth analogue | Justification / implication |
|---|---|---|---|
| `SUBTROP_MIN` | 260 mm | 50–150 | Hadley cell ends at 21° (not 30°) → narrow, less-desiccated subsidence belt → semi-arid, not desert |
| `L_MOIST` | 2400 km | 1000–1500 | Denser air (1.17×) + larger planet advect vapor farther → humid interiors |
| `MOIST_FLOOR` | 0.42 | 0.3–0.5 | Precipitation recycling (land ET re-rains) → interiors bottom out semi-humid, no Sahara-scale cores |
| `MONSOON` | 1.9× | 1.3–1.6 | Bigger continents + denser air + warm-gyre coasts → vigorous monsoon; chief desert-suppressor |
| `MONS_REACH` | 2800 km | 1500–2000 | Planet scale → deep green summer interiors |
| `SHADOW` | 0.55 | 0.2–0.35 | Shallow rain shadows → dry belts behind cordilleras, not deserts |
| `COLD_COAST` | 0.55 | 0.1–0.3 | Mild upwelling suppression → narrow coastal dry strips, not vast coastal deserts |

Auditable bias: zeroing `MONSOON` or dropping `MOIST_FLOOR`/`L_MOIST` to Earth values
re-aridifies the large low-latitude interiors — those levers are doing the anti-desert
work, and they rest on real planetary differences (denser atmosphere, larger continents,
stronger gyres), not arbitrary fudging.

## Result — this is the payoff layer

Land mean **633 mm/yr**, ocean mean 709 mm/yr. Temperature-aware land classification:

| Class | % of land |
|---|---|
| **Hot / warm desert** (<250 mm, T>10°C) | **0.3** |
| Comfortable temperate (≥600 mm, 3–16°C) | 31.7 |
| Warm savannah / steppe (250–600 mm, T>10°C) | 15.5 |
| Tropical / warm humid (≥600 mm, T>16°C) | 15.3 |
| Cold steppe (250–600 mm, T≤10°C) | 17.9 |
| Cold desert / tundra (<250 mm, T≤10°C) | 19.3 |

**Against the goals:**
- **True (hot) deserts ~0.3% of land** — the design goal of "minimize true deserts"
  is met emphatically. The subtropics are savannah, not desert, because the narrow
  Hadley cell + strong monsoon + moisture recycling keep them watered.
- **~63% of land is warm-and-watered** (comfortable temperate + savannah + tropical humid),
  directly serving "maximize comfortable habitable land" and "sweeping savannahs."
- The remaining ~37% is cold (cold steppe + tundra), an inevitable consequence of how
  much L1 land sits at 50–84°; it is boreal/tundra, not desert. The <250 mm fraction is
  almost entirely the cold polar zone (65–90°, Polnaria), where dryness is expected.

## Caveats forward

- The "climate-zone preview" here is a crude precip×temperature bin; **L7 Köppen** does
  the formal classification (including seasonal precip distribution).
- Seasonality is captured by the two-solstice runs, but the ~155-day seasons mean
  continental-interior temperature swings are larger than the annual-mean T used for the
  preview — L7 uses the seasonal logic; a full 2-D seasonal temperature pass is a later refinement.

## Artifacts

- `modeling/climate/l6_precip_N.npy`, `l6_precip_S.npy`, `l6_precip_annual.npy` (mm/yr).
- `modeling/climate/l6_precip.json` — levers + aridity breakdown.
- `modeling/climate/l6_precip_map.png` — precipitation, zone preview, seasonality maps.
- `modeling/scripts/l6_precip.py`, `l6_precip_figure.py`.
