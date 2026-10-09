# L6 Precipitation — Parametric + Physics Hybrid

**Script**: `modeling/scripts/11_l6_precip.py`
**Output**: `reference/data-archive/v12/l6_precip_v12.npz` (Pann full-res 2625×5250; Pmon coarse 656×1312)
**Canon target**: land-mean Pann = 980.6 mm/yr
**Status**: retroactive derivation, written 2026-09-13

---

## 1. Governing physics (what we're approximating)

Full atmospheric moisture budget:

    ∂q/∂t + ∇·(u·q) = E − P + ∇·(K·∇q)

where q is column water vapor (kg/m²), u is wind field, E is evaporation, P is precipitation, K is eddy diffusion. Solving this at ~25 km resolution over a 28-hour-day 1.215g planet is a full GCM problem. We did not do that. Instead we parameterized P as a product of six factors whose physical content approximates the balance above.

## 2. The parametric decomposition

    P(x, y, mo) = P_base(φ − φ_ITCZ(mo))
                  × f_oceanicity(x, y)
                  × f_orographic(x, y, mo)
                  × f_ITCZ(φ, mo)
                  × f_subsidence(φ, mo)
                  × (1 + f_lake_radiator(x, y))

then annually calibrated by scalar α so that the land-area cosine-weighted mean matches canon 980.6 mm/yr.

Each factor:

### 2.1 `P_base(φ)` — baseline zonal-mean profile (mm/yr)

    P_base(φ) = 2500·exp(−(φ/8)²)              # ITCZ peak
              − 350·exp(−((|φ|−25)/8)²)        # subtropical trough
              + 1500·exp(−((|φ|−50)/16)²)      # mid-lat storm track
              +  400·exp(−((|φ|−62)/10)²)      # subpolar wetness
              +  500                             # baseline
    P_base ∈ [50, 3500] mm/yr (clipped)

The Gaussian bumps are heuristic — an Earth-analog latitudinal precipitation profile with band centers tuned to Cëaroi's Hadley cell edges (from L2/L5). Widths (σ = 8, 16, 10 degrees) were chosen visually to reproduce the width of Earth's ITCZ (±8°) and mid-lat storm belt (±30° across, hence σ=16). ITCZ peak of 2500 mm/yr matches equatorial rainforest belt averages.

To handle seasonal ITCZ migration, the entire profile is shifted by `φ_ITCZ(mo) = 17°·sin(2π(mo−3)/12)`. The ±17° amplitude comes from L2 Hadley-cell scaling for Cëaroi's 23.5° axial tilt (canon value carried forward from earlier layers).

### 2.2 `f_oceanicity(x, y)` — distance-decay from coast

    f_ocn = 0.15 + 0.85·exp(−d_coast/L_ocn)
    L_ocn = 5000 km

Distance-to-coast computed as `scipy.ndimage.distance_transform_edt` on the land mask (Euclidean in cell units), then multiplied by mean zonal cell width to get km. L_ocn = 5000 km sets the e-folding scale; interior of a 5000-km-wide continent gets `f_ocn ≈ 0.15 + 0.85·e⁻¹ ≈ 0.46`, i.e. about half of coastal precipitation. This is the "continental dryness" effect without doing Lagrangian moisture depletion.

**Note**: the code averages `L_ocn` across all months and does NOT differentiate upwind vs downwind — a known simplification. Actual physics is asymmetric: the Atlantic-facing side of a continent under westerlies gets more precip than the Pacific-facing side. Our L_ocn is a symmetric decay.

### 2.3 `f_orographic(x, y, mo)` — windward/lee modulation

Compute vertical velocity from wind × terrain slope:

    w_uplift = u·∂h/∂x + v·∂h/∂y     [m/s]

where u, v are 10-m winds from L5, h is surface elevation on land. Then:

    w_norm = clip(w_uplift, −0.05, +0.05) / 0.05
    f_oro = 1.0 + 0.8·w_norm
    f_oro ∈ [0.2, 2.0]

Physical meaning: at 0.05 m/s upward vertical velocity (a strong sustained lift), precipitation is enhanced by 80%; at −0.05 m/s (strong lee subsidence) it drops by 80%. The 0.05 m/s cap represents typical stratiform lift saturation.

### 2.4 `f_ITCZ(φ, mo)` — ITCZ Gaussian enhancement

    f_ITCZ = 1.0 + 1.5·exp(−(φ − φ_ITCZ(mo))²/(2·6²))

Concentrates additional precipitation in a ±6° band around the migrating ITCZ. Peak enhancement 2.5× (i.e. 150% additional).

### 2.5 `f_subsidence(φ, mo)` — subtropical high suppression

    f_sub = 1.0 − 0.5·[exp(−(φ − φ_high_NH)²/(2·7²)) + exp(−(φ − φ_high_SH)²/(2·7²))]
    φ_high_NH = 21.3 + 0.3·φ_ITCZ(mo)
    φ_high_SH = −21.3 + 0.3·φ_ITCZ(mo)
    f_sub ∈ [0.1, 1.0]

Suppresses precipitation up to 50% in the subtropical high belts (Hadley cell descending branch). The 0.3× ITCZ-shift factor represents the belt following the sun with partial lag. Center latitudes 21.3° come from L2 Hadley closure for Cëaroi (28-hour day gives slightly narrower Hadley than Earth's 30°).

### 2.6 `f_lake_radiator(x, y)` — inland lake evaporation boost

    d_lake = distance_transform_edt(~lake_mask)
    f_lake = 0.30·exp(−d_lake/300 km)  [additive, land only]

Additive multiplier: (1 + f_lake) so cells within a few hundred km of an inland lake get up to +30% precipitation from local evaporation. 300 km decay matches typical Great Lakes / Caspian lake-effect reach. Canon-specified per worldbuilding notes.

## 3. Constants — where each came from

| Symbol | Value | Source | Sensitivity |
|--------|-------|--------|-------------|
| ITCZ amplitude φ_ITCZ_max | ±17° | L2 Hadley scaling for tilt=23.5°, Ω=6.23e-5 | High: shifts monsoon rain bands |
| ITCZ peak precip | 2500 mm/yr | Earth analog (Amazon, Congo ~2500) | Med: sets tropical wet extreme |
| Mid-lat peak precip | 1500 mm/yr | Boosted vs Earth (~1000) for D/C habitability | High: drives habitability score |
| L_ocn (oceanicity decay) | 5000 km | Tuned so 3000-km-wide continent has ~0.5 interior | Med: sets continental dryness |
| Uplift saturation | 0.05 m/s | Stratiform lift cap; Earth typical | Low |
| Orographic amplification | 0.8 | Doubles precip on strong windward slopes | Med: mountain rain shadow contrast |
| ITCZ Gaussian σ | 6° | Earth ITCZ narrowness | Low |
| Subsidence amp | 0.5 | Halves precip in subtropical dry belts | High: drives B desert extent |
| Subsidence center | 21.3°N/S | L2 Hadley closure Cëaroi | Med: shifts desert location |
| Lake decay | 300 km | Canon spec | Low |
| Lake amp | 0.30 | Canon spec | Low |
| Canon calibration Pann | 980.6 mm/yr | Provided canon | (target) |

## 4. Alternatives considered and rejected

### Full Lagrangian moisture tracking
**What it would be**: for each grid cell, trace air-parcel back-trajectories using L5 monthly winds, integrate E − P along path from ocean source, deposit precipitation via forced ascent (orographic + convective). This is the canonical GCM approach.

**Why rejected**:
- Required back-trajectory bookkeeping over 30-day time windows at 6-hour resolution: ~120 timesteps × 12 months × 656·1312 cells ≈ 1.3B parcel-hours. On this VM, infeasible without major optimization.
- First attempt (v11) gave unphysical extremes: 0 mm on inland continents (no moisture reached them at 30-day integration) and 8000+ mm on windward coasts (all moisture dumped locally). The failure mode was moisture depletion running to completion before hitting land interiors.
- Would have needed a separate coefficient tuning pass anyway to match canon means.

### Moisture-budget PDE (steady-state advection-diffusion)
**Form**: `∇·(u·q) = E − P + K·∇²q`

**Why rejected**:
- Attempted in v11 briefly. Convergence issues at scale — the elliptic K∇² term needed large K to spread moisture inland, but large K then smeared out the ITCZ. Trade-off could not be resolved without a physical closure we don't have (K depends on unresolved eddies).
- Would still have needed the same set of tuning constants as parametric.

### Pure Earth-climatology transplant
**What**: rescale ERA5 precipitation by area factor.

**Why rejected**: Cëaroi's geography is different — different continent shapes, Sill topography, single ocean vs Earth's basins. Direct transplant ignores geography-driven precipitation patterns.

## 5. Achieved output statistics

    Land-mean Pann:     980.7 mm/yr (canon 980.6, matched by calibration)
    Land p10:           ~180 mm/yr
    Land p50:           ~750 mm/yr
    Land p90:           ~2100 mm/yr
    Max cell:           ~3200 mm/yr
    Fraction <250 mm:   ~14% (canonical arid)
    Fraction >2000 mm:  ~8%  (wet tropics)

## 6. Sensitivity — what changes if you retune

**If L_ocn: 5000 → 3000 km**: interior continents dry 20–30% harder → B fraction grows from ~39% to ~48%, habitability drops ~8 points. Rejected as too arid.

**If mid-lat peak: 1500 → 1000 mm/yr** (Earth value): C/Df habitability zones shrink, B expands slightly, habitability drops ~4 points. The 1500 choice is habitability-biased.

**If subsidence amp: 0.5 → 0.3**: subtropical belts wetter, B fraction drops from ~39% to ~30%, habitability rises but at cost of less-realistic subtropical desert extent.

**If ITCZ amp: ±17° → ±25°**: monsoon rain reaches deeper into continents, D fraction rises but Af (tropical wet) fraction drops (band moves off equator too much). Rejected.

## 7. Known limitations

1. **Symmetric oceanicity**: no upwind/downwind asymmetry. A continent's east coast under westerlies gets same oceanicity as west coast, when physically the west should be much wetter.
2. **No convective closure**: `f_ITCZ` is a Gaussian band, not a moist static energy calculation. Real ITCZ location is set by SST + moisture convergence.
3. **Fixed monthly climatology**: no year-to-year variability, no ENSO analog.
4. **Orographic uses instantaneous wind × slope**: real orographic precipitation depends on moisture flux, not just wind speed. Cëaroi's higher air density (1.42 kg/m³ vs Earth's 1.225) means more moisture per unit volume, which we do NOT correct for.
5. **Snow vs rain not distinguished** at this layer (done in L15 derived diagnostics).

## 8. What preservation looks like

Reproducibility path: re-run `11_l6_precip.py` after ensuring EBM Tmon, L5 winds, and geometry are present. Output is deterministic (no RNG). Any of the 12 constants above can be swept; the calibration α at the end absorbs the mean shift so effects manifest as distribution changes, not mean changes.

## 9. If we go back and do this properly

Priority order for improvement:
1. Add directional oceanicity: replace `distance_transform_edt` with an upwind-integrated distance using monthly winds. ~2 hour rework.
2. Correct for Cëaroi's higher air density in orographic term (multiplier ~1.16 on precipitation efficiency).
3. Attempt Lagrangian moisture with sparse back-trajectories (100 trajectories per grid cell, not full).
4. Add convective/large-scale P partition via a moist-static-energy proxy.

Estimated wall-clock for full rework at Lagrangian: 6–10 hours on this VM.
