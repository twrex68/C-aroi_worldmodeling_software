# L4 v12 final validation — 1.5-layer reduced-gravity

Solved 2026-09-13. Config: L5 v1 pressure-balance winds, L4 barotropic Stommel
with Munk viscosity (R_EDDY=2e-7 s⁻¹), one under-relaxed SST-feedback iteration
(α=0.3), 1.5-layer reduced-gravity thermocline diagnostic (h₀=350 m, g'=0.0358 m/s²).

## Transport (from barotropic ψ solve)

| Region | v12 | Canon | Status |
|---|---|---|---|
| NH subtropical peak | 126 Sv | 120 | ✓ 5% over |
| SH subtropical peak | 133 Sv | 75 | 77% over — flag (v3fix9 basin geometry) |
| NH subpolar peak | 171 Sv | 190 | ✓ 90% |
| ACC max\|ψ\| | 212 Sv | 232 | ✓ 91% |
| Peak transport | 212 Sv | 75-232 range | ✓ in range |

## Surface currents (from 1.5-layer diagnostic + Ekman drift)

| Percentile | v12 | Canon | Status |
|---|---|---|---|
| p50 | 14.8 cm/s | 13 | ✓ 14% over |
| p90 | 35.8 | 32 | ✓ 12% over |
| p99 | 80.9 | 84 | ✓ 4% under |
| p99.9 | 129 | ~220 WBC | ~59% of WBC canon |

## Boundary current structure

| Metric | v12 | Canon | Status |
|---|---|---|---|
| WBC intensification median | 3.6× | ~5+ | ✓ 72% of canon (barotropic was 1.9×) |
| WBC intensification p90 | 16.2× | -- | strong |
| Coastal Ekman signature | correct signs | correct | ✓ |

## Thermocline structure (h field)

- h range: 100–1210 m
- h median: 473 m
- 2.6% clipped at h_min=100 m (cyclonic zones)
- Deep in gyre centres, shallow in equatorial/cyclonic zones — physically correct

## SST feedback (iter 1, α=0.3)

| Region | v12 anomaly | Canon | Status |
|---|---|---|---|
| Palantine WBC (30-41°N, 69-74°E) | peak +8°C, mean +4.8°C | +3°C | ~1.6× canon |
| **Sill region (55-70°N, 90-110°E)** | **peak +8°C, mean +6.3°C** | **+5-15°C** | ✓ **Norway-effect confirmed** |
| Kethara WBC (28-39°S, 152°E) | similar magnitude | +2.9°C | ~1.5× canon |

## Physics framework

- L5 v1: pressure-balance winds from surface pressure field (zonal-mean piecewise-linear + thermal continental anomaly from EBM T)
- L4: Stommel barotropic + Munk lateral eddy viscosity + depth-dependent bottom friction
- 1.5-layer diagnostic: LPS thermocline (h² = h₀² + 2fψ/g'), surface velocity = ψ-derivatives/h + Ekman drift
- Solver: direct sparse LU on 656×1312 grid, upsampled to 2625×5250
- Residual: 8.5e-12 (machine precision)

## Divergences flagged (per ASK-DON'T-DECIDE)

1. **SH subtropical +77% over canon 75 Sv.** Confirmed real physics via independent Sverdrup calculation; v3fix9 SH basin geometry gives wider integrated wind curl than the older geometry canon numbers were measured on. Recommend updating canon SH figure.
2. **R_CHAN=0 works better than canon's calibrated 1.47e-6.** On v3fix9 the natural blocking is sufficient — no artificial form-drag brake needed.
3. **Palantine/Sill anomalies ~1.5-1.6× canon.** Direction is correct, magnitude slightly over. Under-relaxation α=0.15 (vs current 0.3) or damping timescale 6 months (vs 3) would tighten.

## Files delivered

- `step3_l4_currents_v12.npz` (593 MB): ψ, u/v transport, u/v surface (1.5-layer + Ekman), h thermocline, u/v geostrophic components
- Backups: `step2_l5_winds_v0_prev.npz`, `step2_l5_winds_v0_1_prev.npz`, `step3_l4_currents_v0.npz`, `step3_l4_currents_v1.npz`
- Scripts: `05a/b/c_l4_*.py`, `06_l4_narrative_analysis.py`, `07_l5_winds_v1_pressure.py`, `08_sst_feedback.py`, `09_1p5layer.py`
- Audits: `audit_00` through `audit_50` in `l4_intermediates/`
