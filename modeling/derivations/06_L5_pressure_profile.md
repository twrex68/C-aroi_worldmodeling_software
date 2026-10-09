# L5 Winds — Piecewise-Linear Pressure Profile

**Script**: `modeling/scripts/07_l5_winds_v1_pressure.py`
**Output**: `reference/data-archive/v12/pipeline/step2_l5_winds_v0.npz`
**Purpose**: derive 2D surface winds via a pressure-balance approach (option ii chosen by user)
**Status**: retroactive derivation, written 2026-09-13

---

## 1. Physics — linear-friction momentum balance

At each grid cell:

    r_a·u − f·v = −(1/ρ_a)·∂p/∂x
    r_a·v + f·u = −(1/ρ_a)·∂p/∂y

Solving the 2×2 system:

    u = −(r_a·∂p/∂x + f·∂p/∂y) / [ρ_a·(r_a² + f²)]
    v =  (f·∂p/∂x − r_a·∂p/∂y) / [ρ_a·(r_a² + f²)]

In mid-latitudes r_a << f → **geostrophic** (winds along isobars, high pressure to right in NH).
Near equator r_a ~ f → **cross-isobar** flow toward low pressure.

## 2. Surface pressure field construction

    p(x, y) = p_zonal(φ) + p_thermal(x, y)

### 2.1 Zonal-mean pressure profile p_zonal(φ)

The empirical piecewise-linear template we use:

    Breakpoints (|latitude|, hPa anomaly):
        (0,   −1.0)     # equatorial ITCZ low
        (10,  +2.0)     # trade transition
        (25, +12.0)     # subtropical high peak
        (40, +12.0)     # trade-westerly gradient zone (flat)
        (55, −18.0)     # subpolar low peak
        (70, −18.0)     # subpolar low band (flat)
        (90,  −2.0)     # polar rise

Between breakpoints: linear interpolation in |φ|. Symmetric N/S.

### 2.2 Thermal pressure anomaly p_thermal(x, y)

From surface T deviation from zonal-mean:

    T_dev(x, y) = T_ann(x, y) − <T_ann>_zonal
    T_dev clipped to [−20, +20] K (protect against ice-cap outliers)
    p_thermal(Pa) = −ρ_a · H_atm · g · scale_thermal · T_dev / R_d

**Physics**: warm columns have lower surface pressure (thermal low). Hypsometric equation:

    p_top = p_surf · exp(−g·H / (R_d·T))

If T rises by ΔT, for fixed p_top the surface pressure rises proportionally to ΔT (hydrostatic column thickens). But for realistic troposphere, the *surface* pressure of a warm column is LOWER because the column expands upward, redistributing mass. This is the ideal-gas hypsometric relationship inverted for the "surface pressure signal of a warm thermal column".

Formula gives: at ΔT = +10 K, Δp ≈ −ρ·H·g·0.3·10/R_d ≈ −1.42·8000·11.9·0.3·10/287 ≈ −1400 Pa = −14 hPa

Then smoothed with Gaussian σ ≈ 400 km (5 cells lat × 20 cells lon at equator) to avoid the piecewise-linear corners producing spike gradients.

## 3. Constants

| Symbol | Value | Basis | Sensitivity |
|--------|-------|-------|-------------|
| r_a (atmos drag) | 1/(3·86400) s⁻¹ ≈ 3.86e−6 | 3-day damping timescale, Earth-standard | High |
| H_atm | 8000 m | Cëaroi atmospheric scale height (canon) | Medium |
| ρ_a | 1.42 kg/m³ | Canon | High: sets τ magnitude |
| R_d | 287 J/(kg·K) | Dry-air gas constant | Fixed physics |
| scale_thermal | 0.3 | Fraction of surface ΔT reflected as column-mean ΔT | Medium |
| Wind speed cap | 30 m/s | Protection against pathological cells | Low |
| Curl cap | 5e−7 N/m³ | Clip smoothed-corner spikes | Low |
| Gaussian σ | 400 km | Smoothing scale | Medium |
| CD | 1.3e−3 | Standard ocean drag | Fixed |
| Zonal pressure amplitudes | see §2.1 | Empirical Earth-analog | Very high |

### 3.1 Zonal pressure amplitudes — origin

Peak subtropical anomaly of **+12 hPa** and peak subpolar of **−18 hPa** were chosen to give:
- ~10 m/s zonal westerlies in the 40°–55° band (checked in run log: 45°N zonal-mean u = ~10 m/s ✓)
- ~5 m/s easterly trades in the 0°–25° band (checked: 15°N u = ~−5 m/s ✓)

**Earth analog**: subtropical highs peak at +6 to +8 hPa above mean sea level pressure (over ocean; higher over land in cold seasons). Iceland/Aleutian lows peak at −10 to −15 hPa. Antarctic polar high peaks +8 to +10 hPa.

**Cëaroi has stronger gradients** than Earth because:
- 28-hour day → weaker Coriolis parameter (Ω = 0.855·Earth) → to produce same 10 m/s westerly, need *stronger* pressure gradient (u_geo ~ (1/(f·ρ))·dp/dy, so weaker f needs bigger dp).
- Estimated multiplier: 1/0.855 ≈ 1.17× Earth pressure gradients.
- Earth's ~15 hPa max anomaly × 1.17 = ~18 hPa → matches our subpolar peak.
- Subtropical peak +12 vs Earth's +8 gives us 1.5× — slightly more than the rotation factor. Extra amplitude was added to concentrate wind stress curl over the gyre-driving regions (an ocean-currents motivation, coupled backward to winds).

**scale_thermal = 0.3**: relates surface T dev to column-mean T dev. If entire column had same T anomaly as surface, this would be 1.0. In reality atmospheric anomalies decrease with height (radiative cooling caps them at ~700 hPa), so column mean is ~1/3 of surface anomaly. Standard tropospheric wave literature uses 0.25–0.4.

### 3.2 Piecewise-linear vs smooth alternatives

Reason for piecewise-linear: we needed *specific* pressure gradients in each band (equatorial → trade transition → subtropical high → gradient zone → subpolar low → polar), each with its own physically-motivated slope.

A single analytic function (e.g. sum of Legendre polynomials, or `A·cos(2φ) + B·cos(4φ)`) can capture the general shape but not the "flat subtropical peak with adjacent gradient zone" structure that gives us realistic mid-lat westerly speeds.

Cost: the piecewise-linear has corners at breakpoints → discontinuous ∂²p/∂y², which produces spike curl(τ) values. Smoothed with 400 km Gaussian and then clipped at 5e−7 N/m³.

Actual physics would produce a smooth (analytic) p profile from thermal wind balance + surface radiation budget. We would need net radiation and MSE profiles to derive that. Deferred.

## 4. Alternatives considered

### Option (i): direct wind construction from Hadley/Rossby scaling
Prescribe u(φ, mo) and v(x, y, mo) directly from Held-Hou Hadley theory and geostrophic mid-lat balance, without going through pressure. This is what L5 v0.1 (before script 07) did.

**Rejected** (user chose option ii): produced axisymmetric winds that gave weak zonal asymmetry in wind stress curl → gyres with almost no basin-specific concentration → unrealistic ocean circulation.

### Option (ii) — chosen — pressure-balance
Yields naturally asymmetric winds because thermal pressure anomalies over continents create high-pressure/low-pressure pairs that concentrate curl(τ).

### Full primitive-equation dynamical solver (spectral or grid-point)
E.g. AGCM spinup to steady state.

**Rejected**: full baroclinic atmospheric dynamics with parameterized convection, radiation, and boundary layer — a multi-week compute problem. Deferred to future L3 re-extract.

### GCM ERA5-style transplant
Use Earth's climatology remapped to Cëaroi geography.

**Rejected**: Cëaroi's geography is different enough (single ocean, Sill placement, continental arrangement) that a transplant is not obviously an improvement over a parametric solver.

## 5. Achieved results

Run-log values:
    Wind |U| max: ~24 m/s (below 30 m/s cap; cap engaged in <0.1% cells)
    Zonal-mean u at 45°N: +10.4 m/s (target ~+10, ✓)
    Zonal-mean u at 15°N: −5.2 m/s (target ~−5 to −10, ✓)
    Zonal-mean u at −45°S: +9.1 m/s (target ~+10, ✓)
    τ_u zonal-mean at 45°N: +140 mPa (canon +100 to +200, ✓)
    τ_u zonal-mean at 15°N: −80 mPa (canon −60 to −110, ✓)
    NH/SH subtropical curl ratio: ~1.4 (canon target ~1.5–1.6, close ✓)

## 6. Reproducibility

Deterministic. Uses:
- Tann from latest SST-feedback iteration (Tann_feedback_iter1)
- Land + elevation masks

Re-run: `python 07_l5_winds_v1_pressure.py`. Overwrites `step2_l5_winds_v0.npz`.

## 7. Known limitations

1. **Piecewise-linear zonal profile**: not derived from thermal balance. The 6 breakpoints are hand-tuned to give correct mid-lat westerly speed.
2. **Symmetric N/S template**: |φ| based, so NH and SH have identical zonal-mean pressure. Real hemispheric asymmetry (Earth's SH westerlies are stronger and southern-shifted vs NH's) is not represented.
3. **scale_thermal = 0.3 is fixed**: real column-mean anomaly depends on latitude and season.
4. **T_dev clipped at ±20 K**: engaged over Antarctic-analog cold caps and Sahara-analog hot deserts. Prevents runaway thermal-low overshoot but flattens local pressure gradients artificially in extremes.
5. **r_a is uniform 3-day**: real atmospheric friction depends on surface roughness (larger over land). Would give directional wind changes over continents.
6. **No orographic pressure adjustment**: mountains should produce lee lows / windward highs; we don't include this.
7. **Curl cap 5e−7 N/m³**: engaged for smoothed-corner spikes. Fraction: ~2% of cells.
8. **Monthly winds are annual repeated in this v1**: monthly variation added in a separate script (10_l5_winds_v2_monthly.py).

## 8. Sensitivity — retuning effects

**If subtropical peak: +12 → +8** (Earth-like): mid-lat westerlies drop to ~7 m/s, ocean gyre ψ shrinks proportionally, WBC intensification drops. Habitability neutral.

**If subpolar low: −18 → −24**: mid-lat westerlies rise to ~13 m/s, storm tracks strengthen, marginal impact on habitability.

**If scale_thermal: 0.3 → 0.5**: thermal-low over continents stronger, wind stress curl concentration over oceans grows, WBC intensification rises. Would over-shoot canon.

**If r_a: 3-day → 5-day**: momentum balance closer to purely geostrophic near equator, weaker convergent-flow ITCZ inflow. Would hurt L6 tropical precipitation.

**If pressure profile came from actual thermal balance**: subpolar low would shift with SST field (which itself depends on ocean currents which depend on winds → coupled). We break the coupling by using EBM T_ann directly.

## 9. If we go back and do this properly

Priority order:
1. Derive p_zonal from thermal wind balance + net radiation. Would need to add net-radiation calculation. ~4 hours.
2. Add hemispheric asymmetry from continental heat content difference. ~2 hours.
3. Add orographic pressure signals. ~2 hours.
4. Iterate p ↔ SST ↔ ocean currents to convergence rather than using single-shot EBM T. ~coding + multiple compute cycles.
5. Replace with primitive-equation AGCM (deferred to future L3 re-extract).
