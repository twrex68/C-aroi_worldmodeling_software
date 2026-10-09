# Layer 5 — seasonal temperature model, calibration record

Final parameters: `python3 l5_temp.py 8.0e6 4.0e5 4.0`

| Parameter | Value | Set against |
|---|---|---|
| NU_Y meridional heat diffusivity | 8.0e6 m²/s | equator-to-60° drop = 16 °C (Layer 0 canon) |
| NU_X zonal heat diffusivity | 4.0e5 m²/s | continents free to decouple from the sea beside them |
| K_LAND dry-surface coupling floor | 4.0 W/m²/K | tropical land–sea contrast = +2.3 °C (Earth +1 to +3) |
| K_EX land | 4 + 22·β | wet ground convects and couples; dry ground under an inversion does not |
| K_EX ocean | 25 W/m²/K | — |
| A (OLR intercept) | 178.03 W/m² | global annual mean = 13.80 °C (Layer 0 canon) |
| B (OLR slope) | 2.09 W/m²/K | Layer 0 |
| C ocean / land / ice | 2.46e8 / 2.5e6 / 3.8e6 J/m²/K | 60 m mixed layer; 1 m soil; 2 m ice |
| CE_LAT | ρ·L_v·C_E·U with U = 4.5 m/s | ocean evaporation 1,183 mm/yr |

## Validation

| Diagnostic | Model | Target | |
|---|---|---|---|
| Global annual mean surface T | 13.76 °C | 13.80 | ✓ |
| Equator-to-60° drop | 16.3 °C | 16 | ✓ |
| Tropical land–sea contrast | +2.3 °C | +1 to +3 (Earth) | ✓ |
| Ocean evaporation | 1,183 mm/yr | ~1,200 (Earth) | ✓ |
| Land evaporation | 759 mm/yr | ~500 (Earth), more land in the tropics here | ok |
| TOA insolation, global | 256.7 W/m² = 0.755 × Earth | 0.754 (Layer 0) | ✓ |

Earth check on the insolation code: global 340.30 W/m² against the analytic 340.3, equator 415.6,
pole 172.4 — the orbital geometry is exact.

## Three bugs found and fixed, recorded because each was invisible in the output

1. **Explicit surface step diverged.** Land relaxes to the air in 1.9 days against a 6.65-day
   timestep. The surface equation has no spatial coupling, so making it implicit is exact and free.
2. **No latent heat.** Dry-surface land reached 39.8 °C as a 40-day mean against a 24 °C sea — a
   16 °C tropical land–sea contrast that does not exist. Evaporation with Clausius-Clapeyron,
   switched by moisture availability rather than latitude, is what makes a desert hot and a
   rainforest not.
3. **Operator splitting damped the continents.** The implicit diffusion needs a zonally invariant
   operator for the FFT, so a single reference coupling sat on the diagonal while the true value
   ran 4–25. Lagging that mismatch acted as spurious damping — the giveaway was that halving the
   diffusivity barely moved the seasonal swing. Three Picard sweeps per step removed it and moved
   the equator-to-60° drop from 14.5 °C to 16.3.
