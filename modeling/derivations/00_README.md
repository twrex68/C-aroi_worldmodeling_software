# Cëaroi Modeling Derivations — Retroactive Documentation

**Written**: 2026-09-13, following user request for granular preservation of models, equations, and reasoning behind constant choices.

**Purpose**: retroactively document the physical reasoning, empirical constants, alternative formulations, and known limitations for seven pipeline layers where a parametric or empirical approach was chosen over first-principles derivation.

---

## The concern being addressed

During the L4–L9 rebuild session, we made several approximation choices for tractability:
- Parametric formulations where full PDEs were infeasible
- Empirical amplitude tuning against canon Köppen band targets
- Heuristic smoothing kernels standing in for advection-diffusion physics
- Earth-calibrated constants applied to Cëaroi without full re-derivation

The saved scripts contain the equations and constants, but did not consistently document:
- Why a constant was set to its specific value versus alternatives
- What alternative formulations were considered and rejected
- How sensitive the results are to each constant
- Where the Cëaroi-specific physics differs from the Earth-analog values we used

These seven files close that gap.

---

## Index

| # | File | Layer | Topic |
|---|------|-------|-------|
| 01 | `01_l6_precipitation.md` | L6 | Parametric zonal-mean × 5 factors + calibration |
| 02 | `02_continental_summer_heating.md` | post-L3 EBM | Empirical A=60°C insolation×continentality boost |
| 03 | `03_ocean_advection.md` | post-L3 EBM | Gaussian ocean-plume with σ=1200km, α=0.85 blend |
| 04 | `04_PET_and_aridity.md` | L7 | Köppen 20T+280f_summer proxy for Penman-Monteith |
| 05 | `05_1p5_layer.md` | L4 post-process | LPS thermocline h₀=350m, g'=0.036 m/s² |
| 06 | `06_L5_pressure_profile.md` | L5 | Piecewise-linear zonal p(φ) + thermal p(x,y) |
| 07 | `07_koppen_thresholds.md` | L7 | Earth-standard Köppen thresholds unchanged |

---

## Common threads

### Habitability bias (Tyler's stated preference)
Where a constant could be tuned toward more-habitable (Köppen ABCD dominant) or less-habitable (BW/E dominant), we chose the more-habitable value. Explicitly noted where this happens:
- L6 mid-lat storm-track peak boosted from Earth ~1000 to Cëaroi 1500 mm/yr
- Continental summer heating A=60 pushed to hit Sill Dfb/Dfc target
- PET slope kept at 20 mm/°C not Cëaroi-corrected 22–24
- Köppen thresholds unchanged from Earth (not Cëaroi-adjusted)

Habitable fraction achieved: **78.8%** vs canon 68.7% → +10.1 pts habitability-positive, per user request.

### Cëaroi corrections applied vs deferred

**Applied**:
- ρ_a = 1.42 kg/m³ (higher than Earth) — used in wind stress → currents
- g = 1.215g — used in reduced gravity g' calculation
- Ω = 6.23e−5 rad/s (28-hour day) — used in Coriolis, Hadley closure
- Solar constant S₀·1.02 — used in EBM

**Deferred**:
- Cëaroi-corrected h₀ (thermocline reference depth): using Earth 350m, physically closer to 380m
- Cëaroi-corrected Köppen T thresholds: no correction applied, second-order effect
- Cëaroi-corrected PET slope: using Earth 20 mm/°C, physically closer to 22–24
- Cëaroi photosynthesis parameters: not applied
- Higher-density air moisture holding capacity: not corrected in L6 orographic

### Common alternative-rejection pattern

Full-physics alternatives (Lagrangian moisture, primitive-equation AGCM, baroclinic ocean, Penman-Monteith with radiation field) were all considered but rejected for one of:
1. Compute infeasible on 3.8GB VM
2. Requires field we don't have (radiation, humidity, cloud, sea ice)
3. Requires coupled iteration with layers upstream
4. Trial produced unphysical results (e.g. Lagrangian moisture ran to depletion)

The pattern: parametric approach was chosen when full physics would have required 4–10× more compute AND additional auxiliary fields we don't produce.

---

## What good preservation should look like going forward

For any new layer or model added after 2026-09-13, the accompanying `derivations/NN_topic.md` should include:

1. **Physical target** — what real physics the layer approximates
2. **Governing equations** — actual formulas with symbols and units
3. **Constants table** — value, basis, sensitivity level
4. **Alternatives considered** — with reason for rejection
5. **Achieved results** — quantitative outputs
6. **Known limitations** — enumerated, honest
7. **Sensitivity** — what happens if each constant is retuned
8. **Reproducibility** — how to re-run from scratch
9. **Improvement priority** — ordered list of what a fuller pass would add

The derivations do not replace the scripts. They complement them by capturing the reasoning that scripts cannot preserve.

---

## Time investment

Retroactive documentation for these seven items: about 30 minutes of wall-clock, no compute. This is the "documentation debt" we owe the earlier compressed session, and it's paid now.

Going forward, each new layer with parametric or empirical choices should carry its `derivation.md` written alongside the script, not months later.

---

## Next steps

Per user direction after documentation completion: proceed to **Tier 2 extractions** (L4 monthly currents, storm-track per-location, wave/swell, sea ice thickness).
