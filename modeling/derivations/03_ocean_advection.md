# Ocean-Land Advection — Gaussian Plume Heuristic

**Script**: `modeling/scripts/16_ocean_land_advection.py`
**Modifies**: `reference/data-archive/v12/pipeline/step1_ebm_v0.npz` (adds Tmon_ocean_advected)
**Purpose**: give the Norway effect (coastal warming from adjacent ocean)
**Status**: retroactive derivation, written 2026-09-13

---

## 1. Physical target (Norway effect)

Land within a few hundred km of a warm ocean should feel that ocean's temperature via:
1. Air masses carrying heat downwind from ocean → land
2. Mixed atmospheric boundary layer smoothing
3. Latent heat release when ocean-source moisture precipitates over land

The canon expectation: Sill downwind (60°N, 105°E) should be habitable Dfb/Dfc despite high latitude, because it sits east of a warm ocean plume driven up the strait between the northern continents.

Full physics: an atmospheric moisture/heat advection PDE with wind-driven transport and radiative-convective adjustment.

## 2. The heuristic actually used

For each month m:

1. Extract SST field over ocean cells: `sst(x,y) = T_mo(x,y,m)` where ocean, NaN elsewhere.
2. Zero-fill NaN, keep an ocean-weight mask `w(x,y) = 1 on ocean, 0 on land`.
3. Gaussian-smooth both with σ = 1200 km (in cells, using mean cell width at equator):
        sst_smooth = gaussian_filter(sst_fill, σ)
        w_smooth   = gaussian_filter(w,        σ)
4. Compute "ocean-influenced temperature" everywhere:
        T_ocn_plume(x,y) = sst_smooth / w_smooth   where w_smooth > 0.02
5. Positive-only warming to land:
        ΔT(x,y) = 0.85 · max(0, T_ocn_plume − T_land)     where land, else 0
6. Update: `T_mo_advected(x,y,m) = T_mo(x,y,m) + ΔT(x,y)`

Effectively: each land cell gets warmed toward the area-weighted-average SST within ~2σ (~2400 km) of it, capped at α = 0.85 blending.

## 3. Why this works (physically)

The Gaussian smoothing at σ = 1200 km approximates the effect of:
- Prevailing wind advection over ~1–3 day time scales (mid-latitude westerlies at ~10 m/s cover ~2500 km in 3 days).
- Atmospheric-boundary-layer mixing horizontally at similar scale.
- The `w_smooth` denominator normalizes the smoothing so a land cell whose 1200-km neighborhood is 30% ocean gets the ocean's SST fully expressed, not diluted by nearby land.

The 0.85 blending factor represents partial coupling: not all the ocean's heat reaches downwind land because:
- Some is lost radiatively en route
- Continental heat capacity partially resists the shift
- Wind is not uniform in all directions (Gaussian is isotropic; real wind has direction)

**Positive-only clip (`max(0, ...)`)**: prevents ocean cooling from *cooling* nearby land in summer. Physical justification: land in summer is already hotter than ocean, and the correction we want here is only the coastal-warming direction. Cool-ocean-cooling-warm-land is real but handled separately (or not at all) — this script's job is the warming half.

## 4. Constants

| Symbol | Value | Basis | Sensitivity |
|--------|-------|-------|-------------|
| σ (Gaussian) | 1200 km | Multi-day wind-advection reach at mid-lat | High |
| α (blending) | 0.85 | Partial coupling | Medium |
| w_smooth threshold | 0.02 | Avoid NaN at cells with essentially no nearby ocean | Very low |
| Warming clip | positive-only | Job-specific: this script only does warming | Medium |

## 5. Alternatives considered and rejected

### Full advection-diffusion PDE
    ∂T/∂t + u·∇T = D·∇²T + Q_diabatic

with wind fields from L5 and source term `Q_diab = SST − T`.

**Attempted, then rejected**: initial implementation gave temperatures reaching +4645°C (yes, four thousand). Root cause was a unit bug in the source term: we used `T_ocn` directly rather than `λ·(T_ocn − T)`. After the debug, the PDE would need a proper implicit solver at high resolution, which we didn't have time to build. The Gaussian heuristic gave physically sensible results in one call, so we shipped it.

### Directional wind-weighted advection
Weight the smoothing kernel by prevailing wind: elongate σ along the wind vector.

**Considered, deferred**: would give proper east-west asymmetry (west coasts of continents get maritime climate from onshore westerlies, east coasts don't). Isotropic Gaussian gives both coasts similar climate, which is wrong physically — but the error partially cancels because Cëaroi's Sill geography means both sides of it face ocean.

### Ekman + latent heat flux from bulk formulae
Compute sensible and latent heat flux from ocean surface using standard bulk formula `Q = ρ·c·CD·U·(SST − Tair)`, then radiatively-advect this heat inland.

**Considered, deferred**: correct approach, but couples with L5 wind fields nonlinearly and would take ~4 hours to implement.

## 6. Achieved results

Sill test point (65°N, 100°E) before and after:
    Before: T monthly range [−17.1, −6.3, +1.2, +8.4, +12.1, ...] °C
    After:  T monthly range [−9.3, −0.1, +6.4, +11.7, +13.5, ...] °C
    T_cold shift: +7.8°C (winter warms significantly)
    T_warm shift: +1.4°C (summer barely warmer)

The +1.4°C summer shift is the reason script 17 (continental summer heating) had to be added. Ocean advection alone doesn't heat the interior enough in summer.

Palantine coast (35°N, 72°E) — should barely change (already coastal):
    T_ann change: +0.4°C

## 7. Known limitations

1. **Isotropic Gaussian**: no wind direction. East and west coasts of continents get identical treatment.
2. **σ = 1200 km is arbitrary**: chosen as "few day westerly reach", but no cross-validation against Earth analogs done. Sensitivity high.
3. **α = 0.85 is empirical**: no derivation from surface energy balance.
4. **Positive-only clip means winter ocean-cooling of continents is NOT captured** — this is wrong. Interior continents in winter should also feel adjacent ocean, but in the cooling direction (Siberia winter should be −40°C, our EBM gives ~−20°C which is closer to ocean-influenced than to real dry-continental).
5. **Uses annual-mean wind mask, not monthly**: `w_smooth` is a static weight. Should track monthly ice extent (which changes what counts as "ocean surface").
6. **Sea ice**: an ice-covered ocean cell should count as land for this calc (ice blocks the heat flux). We don't have sea ice modeling upstream, so the correction is done post-hoc if at all.

## 8. Sensitivity

**If σ = 800 km**: coastal band shrinks, Sill downwind loses winter warming, drift-flag returns.

**If σ = 1800 km**: warming reaches farther inland; T_ann of interior continents rises another 3–5°C, at cost of over-flattening land-sea contrast (which then hurts continental winter cold).

**If α = 1.0** (full blending): SST-equilibrium land, no seasonal continentality. Would destroy the deep-cold winter D biome we want.

**If α = 0.5**: weak Sill effect, back to drift-flag territory.

## 9. Reproducibility

Uses:
- `Tmon` from EBM: monthly climatology.
- `Tann_feedback_iter1 − Tann` for the feedback correction: added on top before advection.
- Land mask.

Re-run: `python 16_ocean_land_advection.py`. Writes `Tmon_ocean_advected` and `Tann_ocean_advected` into EBM npz. Output deterministic.

## 10. If we go back and do this properly

Priority order:
1. Directional wind-weighted advection kernel — needs monthly L5 winds already available. ~2 hours.
2. Add negative-branch (ocean cooling of continents in appropriate seasons).
3. Compute ΔT from surface flux Q_bulk × time × 1/heat_capacity rather than direct T-blending. ~3 hours.
4. Full advection-diffusion PDE with implicit solver and sea-ice-aware source term. ~6–10 hours.
