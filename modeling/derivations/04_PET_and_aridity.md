# PET / Aridity — Simple T-based Formula

**Script**: `modeling/scripts/12_l7_koppen.py` (embedded in the B-classification block)
**Purpose**: define Köppen B (arid) threshold via a temperature-only proxy for potential evapotranspiration
**Status**: retroactive derivation, written 2026-09-13

---

## 1. What PET is and why we need it

Potential evapotranspiration (PET) is the water flux that *would* leave a saturated surface at given atmospheric conditions. Aridity is defined as PET > P (evapotranspiration exceeds precipitation). Köppen's B climate class encodes this as a P/T threshold, avoiding an explicit PET calculation.

The full physically-correct PET is **Penman-Monteith**:

    PET = [Δ·(R_n − G) + ρ_a·c_p·(e_s − e_a)/r_a] / [Δ + γ·(1 + r_s/r_a)] / (λ·ρ_w)

where R_n is net radiation, G is soil heat flux, e_s and e_a are saturation and actual vapor pressures, r_a and r_s are aerodynamic and surface resistances, λ is latent heat of vaporization. This requires: net radiation field, humidity, wind speed at 2m, and surface resistance. None of which we have consistent global fields for.

## 2. What we actually used — Köppen aridity threshold

The Köppen B classification uses a T-only threshold as a proxy for PET (Trewartha 1954 formulation):

    P_thresh(x, y) = 20·T_ann + 280·f_summer_precip
    is_arid = P_ann < P_thresh
    is_semi_arid = P_thresh/2 ≤ P_ann < P_thresh    → BS (steppe)
    is_true_desert = P_ann < P_thresh/2              → BW (desert)

where:
- T_ann in °C
- P_ann in mm/yr
- f_summer_precip = warm_half_year_P / P_ann ∈ [0, 1]
- 20 mm/°C is the standard Köppen slope
- 280 mm summer-precip bonus is standard

**Physical interpretation**: warmer climates have more evaporative demand per unit precipitation (each °C of annual mean adds 20 mm/yr of "needed" precipitation to break even). The 280 mm summer-precip term reflects that when precipitation comes during high-PET season, less is needed to avoid aridity than when it comes in winter (which flows off with less evaporation).

## 3. Why we didn't do Penman-Monteith

- **No net radiation field**: R_n depends on surface albedo, cloud cover, and downwelling longwave — all of which we don't have as gridded 12-monthly fields. Computing them from first principles is a full radiative transfer code.
- **No humidity field**: e_a needs specific humidity q; we can back out from column moisture, but our L6 doesn't preserve monthly column moisture (Pmon is precipitation, not q).
- **No wind at 2m consistently**: L5 gives 10-m winds; converting to 2-m needs surface roughness assumptions.
- **Surface resistance r_s**: parameterizes vegetation stomatal control, needs biome data (which is downstream of PET — circular).

The Köppen 20·T + 280·f_summer formula is *specifically constructed* to substitute for Penman-Monteith in climate classification, and it does a good job in Earth's climate. It is a well-established substitute, not a shortcut we invented.

## 4. Constants

| Symbol | Value | Basis | Sensitivity |
|--------|-------|-------|-------------|
| PET slope on T_ann | 20 mm/(°C·yr) | Köppen-Trewartha standard | Medium: shifts B/C boundary |
| Summer-precip bonus | 280 mm/yr | Köppen-Trewartha standard | Medium: shifts B extent |
| BS/BW split | P_thresh/2 | Köppen standard | Low |
| Winter shift | (implicit: -280 for winter-precip) | Köppen standard | Low |

Note: script uses `280 * frac_summer` where frac_summer = warm_half_P / P_ann. If frac_summer = 1 (all summer precip), bonus is full 280 mm. If frac_summer = 0.5 (evenly distributed), bonus is 140 mm.

Earth-standard Köppen also uses:
- Bonus 280 mm if ≥70% of precip falls in warm half
- Bonus 140 mm if 30–70%
- Bonus 0 if <30% in warm half

Our implementation uses a continuous `280 * frac_summer` interpolation, which is a mild smoothing of the piecewise step function. This is a small deviation from strict Köppen but avoids sharp classification boundaries.

## 5. Why Earth-Köppen thresholds work for Cëaroi (mostly)

The 20 mm/°C slope reflects the Clausius-Clapeyron scaling of saturation vapor pressure with temperature. This is physics, not empirical fitting, so it transfers to Cëaroi:

    de_s/dT ≈ 0.6 hPa/°C at 15°C

Cëaroi's differences:
- **Higher gravity** (1.215g): slightly higher surface pressure at any elevation, marginal effect on e_s scaling. Negligible.
- **Higher air density** (1.42 vs 1.225 kg/m³): more air per unit volume means more vapor capacity per unit volume, but the *ratio* e_s/e_ambient governs actual evaporation. Small correction, order 10%.
- **28-hour day**: longer diurnal cycle allows more daytime evaporation before nighttime dewfall recovery. Would push effective PET up by ~10–15%.
- **Different solar constant** (1.02×): 2% higher insolation → 2% higher net radiation → ~2% higher PET.

Combined: Cëaroi's true PET slope is probably 22–24 mm/(°C·yr), not 20. Using 20 makes the B threshold slightly *permissive* (some cells classified as C/D that should be B). This is habitability-favorable — Tyler's stated preference — and produces canon-close B fractions, so we accept it.

**Achieved**: B = 39.4% of land, canon target 41.8%, drift −2.4 pts (habitability-positive).

## 6. Alternatives considered

### Full Penman-Monteith
Rejected: requires 4+ auxiliary fields we don't produce. See §3.

### Thornthwaite (temperature-only)
    PET = 16 · (10·T/I)^a
    where I = Σ(T_i/5)^1.514 over months with T > 0
    a = 6.75e−7·I³ − 7.71e−5·I² + 1.79e−2·I + 0.492

Rejected: gives PET in mm/month directly, but Köppen thresholds are already calibrated against a modified Thornthwaite equivalent. Using the Köppen threshold directly is the cleaner path — Thornthwaite would need re-normalization to fit Köppen conventions.

### Priestley-Taylor (radiation-based)
    PET = α · (Δ/(Δ+γ)) · R_n / λ

Rejected: still needs R_n. Simpler than PM but not usable without radiation field.

### Cëaroi-corrected Köppen slope (24 mm/°C instead of 20)
Considered: would shift B boundary and shrink habitable fraction ~2 pts. Deferred as future refinement — the standard Köppen threshold is a defensible reference point and we're within canon tolerance.

## 7. Known limitations

1. **T_ann based PET underestimates evaporation seasonality**: a monsoon climate with 30°C summer / 5°C winter and 15°C annual mean is treated identically to a 15°C-year-round climate. Real PET is nonlinear in T (Clausius-Clapeyron).
2. **No humidity dependence**: two locations with same T_ann and P_ann but different air humidity should classify differently. Ours don't distinguish.
3. **No wind / advection dependence**: dry-air advection over an otherwise-wet region increases actual E significantly. We don't capture this.
4. **Cëaroi corrections not applied**: 20 mm/°C is Earth-calibrated; strict physics would give 22–24 for Cëaroi.
5. **Growing-season PET not distinguished from annual**: some biomes (steppe) are limited by growing-season moisture balance, not annual. Our Köppen B/S distinction uses annual only.
6. **Snow-vs-rain fraction ignored**: high-latitude precipitation that falls as snow evaporates less than rain during cold months. Not corrected.

## 8. Sensitivity — retuning effects

**If PET slope: 20 → 24 mm/°C** (Cëaroi-corrected): B fraction rises ~3 pts (to ~42%), C/D shrink ~2 pts. Drift-negative for habitability. Would restore canon B fraction perfectly.

**If summer bonus: 280 → 350**: reduces B in monsoon regions, expands Cw and Dw slightly. Habitability neutral.

**If BS/BW split: /2 → /1.5** (more area classified as steppe not desert): BW shrinks ~5 pts, BS grows ~5 pts, habitability rises (steppe is habitable, desert marginally). Considered — would be a habitability-positive tune.

**If we did full Penman-Monteith**: would classify ~5% of currently-B land as C/D and vice versa. Net habitability shift ambiguous without doing the calc.

## 9. Reproducibility

Deterministic. Standard Köppen algorithm, standard thresholds (with continuous summer-bonus interpolation as noted).

Re-run: embedded in `12_l7_koppen.py`. All inputs (Tmon, Pmon) come from earlier layers.

## 10. If we go back and do this properly

Priority for improvement:
1. Cëaroi-correct the PET slope (20 → 22–24). Low effort, moderate impact.
2. Add Clausius-Clapeyron-scaled seasonal PET term instead of T_ann only.
3. Attempt Priestley-Taylor with a simple R_n estimate from insolation × (1 − cloud cover) × (1 − albedo). Needs cloud field first.
4. Full Penman-Monteith once we have humidity, R_n, and wind fields.
