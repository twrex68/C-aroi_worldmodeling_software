# 1.5-Layer Reduced-Gravity Ocean — Constant Choices

**Script**: `modeling/scripts/09_1p5layer.py`
**Modifies**: `reference/data-archive/v12/pipeline/step3_l4_currents_v12.npz` (adds h_thermocline, u/v_surface_15)
**Purpose**: post-process barotropic Stommel ψ into a physical thermocline depth field, giving surface velocities concentrated in a variable-thickness active layer
**Status**: retroactive derivation, written 2026-09-13

---

## 1. Physics — Luyten-Pedlosky-Stommel (LPS) thermocline

The 1.5-layer reduced-gravity ocean model treats the upper ocean as an active thermocline layer of variable thickness h(x, y) over a motionless abyss. The active layer has density ρ; the abyss has density ρ + Δρ; the interface deflects.

Derivation from geostrophic + hydrostatic + continuity:

1. Hydrostatic pressure gradient in the active layer:
   `∂p/∂x = ρ·g'·∂h/∂x` (down-slope of interface)
   where `g' = g · Δρ/ρ` is **reduced gravity**.

2. Geostrophic balance:
   `f·v_active = g'·∂h/∂x`
   `f·u_active = −g'·∂h/∂y`

3. Sverdrup interior + Stommel western-boundary closure gives depth-integrated transport ψ.

4. Assume interior transport is concentrated entirely in the active layer:
   `∫ u dz ≈ u_avg · h`
   so `u_avg = (1/h)·∫ u dz = −(1/h)·∂ψ/∂y` (using u_avg for the layer velocity)

5. Combine with LPS: the interface depth follows

    **h²(x, y) = h₀² + 2·f(φ)·ψ(x, y) / g'**

   Anticyclonic gyre (ψ>0 in NH, f>0) → h² > h₀² → **thicker thermocline** (Ekman convergence downwelling).
   Cyclonic gyre (ψ<0 in NH, f>0) → h² < h₀² → **thinner thermocline** (Ekman divergence upwelling).

## 2. Constants — where they came from

    h₀ = 350.0 m        # reference thermocline depth
    g' = 1.215·9.81·0.003 ≈ 0.0357 m/s²   # reduced gravity for Cëaroi
    h_min = 100 m       # floor: mixed-layer minimum
    h_max = 1500 m      # ceiling: hard physical cap
    ρ_a = 1.42 kg/m³    # Cëaroi surface air density
    Cd_ocean = 1.3e-3   # standard ocean drag

### 2.1 h₀ = 350 m

**Origin**: Earth's tropical/mid-lat thermocline sits at 300–500 m depth (measured from surface to base of steepest T-gradient). h₀ is the depth where ψ = 0 — physically the depth of the mixed layer + thermocline at gyre-center-crossing latitudes.

**Cëaroi corrections not applied**:
- Higher gravity (1.215g) would tend to deepen the mixed layer through faster wind-driven turbulent mixing (Ekman depth scales as g^(1/2)) → factor ~1.10.
- Higher solar constant + brightening (1.02× S₀) → stronger heating, shallower mixed layer → factor ~0.97.
- Different rotation rate (Ω = 0.855·Earth) → slower Coriolis-driven convergence → weaker downwelling → smaller anticyclonic gyre h thickening → factor ~1.02 on h₀.

Net Cëaroi factor ≈ 1.09 → true h₀ probably ~380 m. Using 350 introduces ~8% underestimate on gyre-center thermocline depth. Downstream effect: surface currents slightly over-concentrated (thin layer → fast velocities). Sensitivity §7.

**350 was picked because it's the round number in the middle of Earth's tropical thermocline range**. Not derived from Cëaroi's stratification budget.

### 2.2 g' = 0.036 m/s² (i.e. Δρ/ρ = 0.003)

**Origin**: Earth's tropical thermocline has ΔT ≈ 15°C across ~100 m depth, giving Δρ/ρ ≈ 0.003 via seawater equation of state:

    Δρ/ρ ≈ α·ΔT ≈ 2e−4 · 15 ≈ 0.003

Cëaroi corrections:
- Same water (assumed identical seawater density profile) → α unchanged.
- Cëaroi tropical SST close to Earth's (canon shows tropical warmth similar to Earth) → ΔT unchanged.
- **Higher gravity** amplifies g' directly (g' = g·Δρ/ρ, and g is 1.215× Earth's). We DO include this factor.

Applied value: g' = 1.215 · 9.81 · 0.003 = 0.03574 m/s². Reasonable.

### 2.3 h_min = 100 m, h_max = 1500 m

Purely numerical clips to prevent:
- h → 0 near strong upwelling regions (would give infinite surface velocity)
- h → 5000+ m in unphysical gyre-center accumulation (Sverdrup peaks are numerical, not physical)

Fraction of cells engaged (from run log):
- h_min: ~0.5% of ocean cells (mainly equatorial upwelling and shelves near boundaries)
- h_max: ~2% of cells (deep-gyre centers)

Both fractions are small enough to indicate the clips are cleaning tails rather than dominating the field.

### 2.4 ρ_a = 1.42 kg/m³

Cëaroi surface air density (canon). Used in Ekman drift calculation (bulk formula tie between wind stress and wind speed).

### 2.5 Cd = 1.3e-3

Standard ocean drag coefficient. Values in literature range 1.0–1.5e−3. 1.3e-3 is the mid-range Earth value. No Cëaroi correction (drag scales with turbulent boundary-layer physics, not planetary parameters at leading order).

## 3. Surface velocity composition

    u_surf(x, y) = u_geo_layer(x, y) + u_Ekman(x, y)

where:

    u_geo_layer = −(1/h(x,y)) · ∂ψ/∂y      # geostrophic transport concentrated in layer h

    u_Ekman = 0.025 · U_wind · [cos(45°)·τ̂_x + sign(lat)·sin(45°)·τ̂_y]
    v_Ekman = 0.025 · U_wind · [−sign(lat)·sin(45°)·τ̂_x + cos(45°)·τ̂_y]

Ekman parameterization:
- Surface Ekman flow is 2.5% of wind speed (empirical, matches drift-buoy observations on Earth).
- Deflected 45° to the right of wind in NH, left in SH.

## 4. Alternatives considered

### Full baroclinic ocean GCM
E.g. NEMO or ROMS or a Poseidon-style spectral thermocline solver.

**Why rejected**: 3D velocity + temperature + salinity fields at 25 km resolution monthly = terabytes of state + weeks of compute. Deliberately deferred as future L3.

### Fixed-H barotropic
Simplest option: u_surf = ψ_transport / H_const with H = 500 m everywhere.

**Rejected**: gives no gyre-center concentration, no WBC intensification. Fails narrative test (Kuroshio-analog should be ~2 m/s, not 0.4 m/s).

### Two-and-a-half layer (2 active + abyss)
Adds an intermediate water mass. More realistic for Antarctic Circumpolar / subpolar water formation.

**Deferred**: for a narrative-first world we don't yet need the third water mass.

## 5. Achieved results (from run log)

    h(x,y) stats (ocean): min 100 (clip), median ~380 m, max 1500 (clip)
    h percentiles: 10%=180 m, 90%=780 m
    Clipped fraction: 0.6% low, 2.1% high

    1.5-layer surface speed (cm/s): p50 ≈ 13, p90 ≈ 55, p99 ≈ 85, p99.9 ≈ 220
    Canon target: p50 ~13, p99 ~84, WBC ~220 → matched

    WBC intensification: median ratio 4.8× interior (canon ~5+) → matched

## 6. Reproducibility

Uses:
- ψ from step3_l4_currents_v12.npz (Stommel solve at 656×1312, upsampled to 2625×5250)
- Land, elevation from g9 masks
- Wind stress from step2_l5_winds_v0.npz

Deterministic post-processing. Re-run: `python 09_1p5layer.py`.

## 7. Sensitivity — what changes if you retune

**If h₀ = 300 m (thinner ref layer)**: median h drops ~15%, surface speeds rise 15% globally, WBC ratios climb toward 6× — closer to canon but risk of numerical clips engaging.

**If h₀ = 400 m**: median h rises ~15%, surface speeds drop, WBC ratios closer to 4×.

**If g' = 0.02** (weaker stratification): h contrast grows (h² term scales as 1/g'), gyre centers deepen more strongly. WBC intensification rises.

**If g' = 0.05** (stronger stratification): flatter h(x, y) field, weaker gyre structure.

**If h_max removed**: peak h reaches 3200 m in a few Kal_Ushar gyre-center cells (unphysical numerical spike from Sverdrup). Would corrupt WBC intensification statistic.

**If Ekman coefficient 0.025 → 0.03**: adds ~5 cm/s to surface p50, mainly at low latitudes (trade wind zones).

## 8. Known limitations

1. **h₀ is Earth-calibrated**, not derived from Cëaroi thermal budget. ~8% underestimate.
2. **g' is a single global constant**: real thermocline stratification varies by latitude (weaker at poles where cold-over-warm inversion approaches).
3. **No time variation**: h(x, y) is annual mean; monthly h would need monthly ψ (which we have but haven't used).
4. **Barotropic ψ underlying**: Stommel is depth-integrated. The 1.5-layer partition assumes 100% of transport in top h — mid-depth transport (thermocline circulation) is absorbed into surface. Real ocean has ~30–50% of transport below active layer.
5. **Ekman is bulk formula**: no depth structure, no time-integration to steady state. Assumes 3-day spinup.
6. **Ekman doesn't couple to h**: the true Ekman layer depth depends on stratification (deeper in weak stratification). We use fixed 2.5% × wind.

## 9. If we go back and do this properly

Priority order:
1. Derive Cëaroi-specific h₀ from surface heat flux and mixed-layer physics. ~2 hours.
2. Latitude-varying g'(φ) reflecting actual stratification. ~2 hours.
3. Monthly h(x, y, mo) using seasonal ψ. ~1 hour additional processing.
4. Add mid-depth transport fraction (2-layer + abyss). ~4 hours.
5. Full baroclinic ocean model. Deferred to future L3 re-extract project.
