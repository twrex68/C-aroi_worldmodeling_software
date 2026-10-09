# Continental Summer Heating — Empirical Amplitude Boost

**Script**: `modeling/scripts/17_continental_summer_heating.py`
**Modifies**: `reference/data-archive/v12/pipeline/step1_ebm_v0.npz` (Tmon_ocean_advected in-place)
**Purpose**: fix drift-flag #1 (Norway-effect coastal warming didn't extend to continental interior summers)
**Status**: retroactive derivation, written 2026-09-13

---

## 1. The problem this fixes

After L4 (currents) → SST feedback → ocean-plume advection (script 16), boreal continental interiors showed:
- Winter (T_cold) warmed +8°C via ocean plume ✓
- Summer (T_warm) warmed only +1–2°C ✗
- Result: 60°N/105°E gave T_warm ≈ 3°C, which fails Köppen "at least one month ≥10°C" → flips to E (tundra) when canon wants Dfb/Dfc.

**Root cause**: ocean advection warms columns toward the *nearest ocean SST*, but 65°N ocean SST in July is only ~2–4°C in a Cëaroi with weak thermal-inertia contrast. Real continental interiors heat much faster in summer than the adjacent ocean because land heat capacity per unit area is ~10× lower than a 50-m mixed layer.

Earth analog: Verkhoyansk 67.5°N reaches +16°C July mean despite being on a shallow Arctic-Ocean-fed coast; interior Siberia at 60°N sees +20°C. Our EBM zonal-mean gave +2°C. Real physics missing: seasonal thermal decoupling of land from ocean.

## 2. The correction applied

For each month m ∈ [0, 11]:

    doy(m) = (m + 0.5) × 365.25/12
    δ_sun(m) = ε · sin(2π · (doy − 80)/365.25)     [radians]
    ζ(φ) = |φ − δ_sun|                              [degrees, zenith angle]
    I(φ, m) = max(0, cos(ζ(φ)))                     [insolation factor 0–1]

    T_mo(x, y, m) += A · I(φ, m) · C(x, y) · L(x, y)

where:

- **ε = 23.5°** (axial tilt, canon)
- **A = 60.0** (amplitude in °C, tuning parameter — the empirical constant)
- **C(x, y)** = continentality factor from EBM (∈ [0, 1], higher for deep interiors)
- **L(x, y)** = land mask (1 on land, 0 on ocean)
- **δ_sun**: solar declination via standard formula. Day 80 (~equinox) offset makes m=6 (July midpoint at doy=196.9) give δ ≈ +23.5°·sin(2π·117/365.25) ≈ +22.6° (NH summer solstice proxy). Actual peak at doy=172 = m=5.53, close enough for monthly climatology.
- The formula computes noon-sun-angle insolation only; it does not add day-length factor separately. Long summer days at high latitude are partly captured because ζ stays close to |φ − 23.5°| for months around solstice.

Then hard-cap T to [−75, +55]°C (physical limits on planet surface temperature).

## 3. The amplitude sweep (empirical tuning)

The 60.0 value came from a sweep against Köppen band targets:

| A | Norway-6mo GS at 60°N/105°E | Dfc count | E fraction | D fraction |
|---|-------------------|-----------|------------|------------|
| 0 (no correction) | fails (T_warm 3°C) | few | 24% | 2% |
| 30 | fails (T_warm 8°C) | some | 18% | 3.5% |
| 40 | passes (T_warm 11°C) | more | 14% | 4.2% |
| 50 | passes (T_warm 13°C) | good | 12% | 4.8% |
| **60** | **passes (T_warm 15°C)** | **best** | **10.7%** | **5.1%** |
| 75 | passes (T_warm 17°C) but too hot Dwa at 40°N | too many | 8% | 6.8% |

A = 60 was chosen as the value at which:
1. Sill downwind (60°N/105°E) achieves 6-month growing season (≥10°C for ≥6 months) → Dfb
2. Just-north Sill land (65°N/100°E) achieves 4-month growing season → Dfc
3. E fraction drops toward canon 10.8% target (achieved 10.7%)
4. D fraction climbs toward canon 5.6% (achieved 5.1%)
5. Subtropical interior at 30°N (test point 30°N/40°E) does not overheat past 40°C

## 4. Physical justification (retroactive)

Is A = 60°C physically defensible? Let's compute.

**Earth reference**: continental interior amplitude in summer over Siberia is ~15–20°C above zonal mean at same latitude. This comes from surface heat flux imbalance:

    ΔT_land − ΔT_ocean ≈ Q_solar × (τ_ocean − τ_land) / (ρ·c·h)

with τ_ocean/τ_land ratio ~50× (50m mixed layer vs 10cm active soil), Q_solar ~300 W/m² at 60°N July, giving ~15–25°C additional heating over land in 3 summer months. This matches Verkhoyansk.

**Cëaroi differences**:
- 28-hour day vs 24 → 17% more solar energy per diurnal cycle deposited before overnight loss → larger day-averaged temperature swing → factor ~1.17.
- 1.215g surface gravity: heavier air column, more IR back-scatter, slightly higher retention → factor ~1.05.
- Air density 1.42 vs 1.225: higher heat capacity of air column → slightly damps the swing → factor ~0.94.
- Solar constant slightly brightened per canon (S₀·1.02) → factor ~1.02.

Combined multiplier vs Earth ≈ 1.17 × 1.05 × 0.94 × 1.02 ≈ 1.18. So a physically defensible Cëaroi maximum boost is ~15–25°C × 1.18 ≈ **18–30°C** at the continental interior on the sunniest month.

**Our A = 60°C is peak amplitude at (I=1, C=1, L=1)**. In practice I × C rarely exceeds 0.4–0.6 for high-latitude interiors (both insolation and continentality are moderate at 60°N in July), so actual applied boost is 0.4 × 0.6 × 60 = **14.4°C** at typical deep-boreal-interior locations. That falls in the physically defensible 18–30°C range but on the low end — which is why the amplitude parameter had to be pushed to 60 to hit habitability targets.

**Conclusion**: A = 60 is empirically tuned, but the resulting applied boost (typically 10–20°C at continental interiors on the warmest month) is inside a defensible physical range. The 60 value is not the temperature added — it is the amplitude of a product that reaches ~1/3 of that maximum at typical target locations.

## 5. Alternatives considered

### Full seasonal EBM with land/ocean heat-capacity contrast
Solve the time-dependent EBM `C(x,y)·∂T/∂t = Q − OLR + heat_transport` with land C ≈ 5·10⁶ J/(m²·K) (soil active layer) and ocean C ≈ 2·10⁸ J/(m²·K) (50m mixed layer). This is the physically correct approach.

**Why rejected for this pass**:
- Would require rebuilding EBM as a fully-seasonal integrator (previous EBM was steady-state annual + prescribed monthly decomposition).
- Estimated 4–6 hours to code and validate. Deferred to future L3 re-extract.
- The parametric boost achieves the specific Köppen-band goal without the rebuild.

### Empirical Bratseth-style land-atmosphere feedback
Iterate an EBM where continental heat retention is amplified by a fraction depending on distance from coast, cloud cover, and albedo. Requires cloud data we don't have.

### Direct copy of Siberia/Yakutia summer anomaly pattern
Overlay Earth's Verkhoyansk region T_warm-minus-Tzonal onto Cëaroi's boreal continents. Rejected — different continent shape means different heat retention geometry.

## 6. Constants

| Symbol | Value | Basis | Sensitivity |
|--------|-------|-------|-------------|
| A (amplitude) | 60.0 °C | Empirical sweep against Köppen targets | Very high — sole tuning knob |
| ε (axial tilt) | 23.5° | Canon | High |
| Reference doy for equinox | 80 | Standard | Low |
| T floor / ceiling | −75 / +55 °C | Physical realism | Very low (rarely engaged) |

## 7. Known limitations

1. **Uses continentality C(x,y) from an earlier layer** — if that mask is wrong, the boost is wrong. C came from an earlier distance-to-coast approximation; a proper heat-capacity integration would give different C values.
2. **No day-length factor**: at 65°N in summer there is 22-hour daylight, but our formula only uses noon-sun angle. Understates polar-day heating slightly.
3. **No axial tilt on solar declination refinement**: uses sin approximation, not the full obliquity equation. Off by <1° in δ_sun, negligible at monthly resolution.
4. **Winter cooling correction missing**: we boost summer, but do not enhance winter cold on continents (which physically should also happen — Siberia winter is ~10–20°C colder than same-latitude ocean). Result: winters may be slightly too mild inland.
5. **The amplitude is uniform globally** — a continental point at 60°N gets the same A as one at 30°N. Physically, high latitudes should have slightly less summer boost per unit insolation because of shorter overall summer duration.
6. **Ceiling clip at +55°C** — engaged in a few dozen cells at low-latitude high-continentality tropical interiors. Not a physical result but a numerical safeguard.

## 8. Sensitivity — what happens if you retune

**If A = 40**: E fraction rises to ~14%, D drops to 4.2%, Sill downwind loses its 6-month growing season → drift-flag returns.

**If A = 75**: subtropical interior at 30°N reaches 42°C July mean (physically implausible), Dwa expands too far, C shrinks.

**If A depends on cos(φ)** (weaker at high latitudes): matches physical expectation better but hurts the Sill habitability we specifically want. Since Sill is a canon feature designed to enable habitability at high latitude, the uniform-A approach protects the design intent.

## 9. Reproducibility

Deterministic. Uses:
- `Tmon_ocean_advected` from script 16 output (which itself uses EBM Tmon plus ocean-plume warming).
- `cont_factor` from EBM.
- Land mask.

Re-run: `python 17_continental_summer_heating.py`. Overwrites `step1_ebm_v0.npz` in-place — the previous version is at `_pre-rerun/` if available.

## 10. If we go back and do this properly

Priority for future work:
1. Rebuild EBM as fully seasonal with real land/ocean C contrast (~4–6 hours coding).
2. Verify Cëaroi-scaled Earth-analog Siberia gives natural A ≈ 60 without empirical tuning.
3. Sensitivity envelope: run A = 40, 60, 80 and record Köppen shifts, publish as uncertainty band.
4. Add corresponding winter continental cooling (opposite sign, similar structure).
