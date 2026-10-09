# Physics and Modelling Risks for the L6–L9 Rebuild

**Date**: 2026-09-14 · **Baseline**: v18 (`g9_bathy_v15`, `ebm_v17`, `q_ocean_v17`, `l4_advect_relax_v18`, `sst_overturning_v18`)
**Supersedes**: `REBUILD_RISKS_v15.md` (kept in `derivations/` for provenance)

Two of the four v15 blockers are closed. What remains is listed first, then the closed
items with what closed them, then the standing tolerable set.

---

## STILL BLOCKING

### 1. Köppen thresholds assume Earth months — a twelfth of a Cëaroi year is 51.7 days
Cëaroi's year is 1.697 Earth years = 620 Earth days = 531 Cëaroi days. Köppen's criteria
("coldest month below 0 °C", "≥4 months above 10 °C") are defined on Earth months.

**Author ruling, settled**: use **30-Earth-day months** for Köppen and for anything else that
needs a month-length framing. A Cëaroi calendar and a translation table between the two get
built in the culture layer. L7 must therefore bin the seasonal cycle into
**620/30 ≈ 20.7 bins of 30 Earth days**, not twelve.

### 2. The seasonal EBM's land is unphysical — 66 °C annual range at 60°N
Unchanged from v15 and unaddressed by v16/v17, both of which only touched the ocean side.
A 1-D zonal EBM with small land heat capacity and no maritime advection has nothing to
moderate a continental interior. v12's `16_ocean_land_advection.py` and
`17_continental_summer_heating.py` **must be carried forward** or L7 continentality is absurd
and the D→E flip returns. The ocean half of the seasonal field is sound and is what v17 uses.

---

## CLOSED SINCE v15

### ~~Maris and Kal Torith carry −4.0 and −3.9 °C of wind-driven advective cooling~~ → **artifact**
Closed by `l4_advect_relax_v18.py`. The v17 advective term was a local balance damped at
39.5 W/m²/K against the overturning's 3.1, never budget-checked (18.8 PW gross against a
2.77 PW ceiling), unbounded (largest raw value 2,648 °C) and clamped — with 18.9% of Maris's
and 16.6% of Kal Torith's coastal cells sitting on the ±15 °C clamp, so those two coasts were
reporting the clamp. The velocity driving it was `transport/column` evaluated on shelf cells
six cells from land: Maris's mean v was −29.6 cm/s against a median of −6. Replaced by a solved
advection-relaxation field with λ derived from B_eff, zero-sum, and bounded by a maximum
principle. All four coasts are now above freezing: **+7.06 / +1.35 / +4.11 / +1.75**.

### ~~The three seas are 96–100% outcropped~~ → **correct, and it never touched the heat budget**
Investigated in `diag_outcrop_v17.py`. Outcrop is 0.0% through the subtropics and 97–100% in
both subpolar bands — a clean LPS signature, and Earth's Nordic Seas do the same. The full
4,700 m column substituted where h² ≤ 0 is right for velocity and was never used for heat. The
heat depth is the inflow layer: 71–76 m from residence time, sill-capped at 427 m, i.e. within
3% of the 75 m mixed layer already in use.

### ~~Hard sector edges in the SST field — 9.58 °C in one cell~~ → **0.95 °C**
Closed by `q_ocean_v17.py`. The overturning heat is no longer applied basin-uniform; it is a
zero-sum convergence field, decayed from each mouth over a **derived** length
`L = ρ·c_p·h·v/B_eff` (5,750–16,748 km per sea) and smoothed 350 km. Worst remaining
ocean-to-ocean jump 0.95 °C; p99.9 of the field 0.50 W/m². Safe for L6 gradients.

### ~~Ice-albedo double-count~~ → **inside the EBM, interactive**
Closed by `ebm_v16.py`/`ebm_v17.py`. Albedo is keyed to the **fraction of the year under ice**
(annual-mean temperature cannot see winter ice — it returned `ice line = NaN` for Earth too),
`A` re-tuned to 196.419 against canon's 14.20 °C, and the post-hoc `dT_albedo` field deleted.
Global albedo 0.31648 is now **emergent** against canon's 0.31506. Feedback worth +1.57 °C.

### ~~The 0.67 derate applied inconsistently~~ → **B_eff = 3.1, Earth-calibrated**
The derate was never a fudge, but it was never checkable either. It is now a stated effective
damping for a *zonal anomaly*: the atmosphere smooths zonal anomalies, so effective damping
exceeds `B`. Earth calibrates it (North Atlantic drift ~39 W/m², ~+12.5 °C above its zonal
mean → 3.1; and 2.09/0.67 = 3.12). Applied to the ocean anomaly term only, by construction.

### ~~The ocean heat added heat from nowhere~~ → **zero-sum to 3.9e-17 PW**
The EBM's `D` already carries the planet's entire poleward transport. Through v16 the drift
heat was added on top of it, uncompensated. In v17 the seas' gain is charged against the real
source region (the 0–56°N ocean that feeds the drift, 156.2 M sq mi) at 2.94 W/m².

### ~~The 1.6 PW ceiling~~ → **2.77 PW**
The old ceiling was a circumference × ocean-fraction scaling of Earth's 0.5 PW. Replaced by
the EBM's own diffusive transport `F(x) = 2πR²D(1−x²)dT/dx`, Earth-benchmarked (the method
under-reads by ×1.52, stated and corrected). Cëaroi's **total** transport at 56°N is 14.06 PW;
the ocean's Earth-like share scaled by ocean fraction is **2.77 PW**. v17's drift is
**1.44 PW / 34 Sv** — comfortably inside it, with headroom if more warming is ever wanted.

---

## KNOWN AND TOLERABLE — document, don't fix

4. **The outcrop line is a hard switch.** Velocity flips layer-mean → barotropic
   discontinuously where h² ≤ 0 (~26% of the ocean, mostly Austral). Same species as the
   sector edges but smaller. A blend over ~100 m of h would remove it.
5. **Salinity is parameterised, not a field, and the loop is open.** L6 will produce E−P, from
   which a real salinity field follows, which should feed back into overturning density. That
   coupling does not exist. Accept one-way and say so, or iterate to convergence.
6. **The thermocline is diagnosed, not solved.** h is computed from ψ after the fact; the flow
   never feels its own stratification. Wrong only if something downstream needs frontal
   *positions* rather than basin means.
7. **The N subpolar gyre is 137 Sv against canon's 190.** Author ruling: investigate and
   explain rather than force. Partial explanation in hand — the sea walls partition the region,
   and 127 of the old 129 Sv was inside what is now the Marisian Sea, so the two numbers are
   not measuring the same water. Not yet a complete answer.
8. **The Austral momentum cross-check is 1.5×, not 3×.** Austral island-arc continuity is
   therefore load-bearing: edit the arc and the ACC must be re-checked. ACC now 210 Sv
   (canon 232) after the v16 westerly widening.
9. **Rectangular artifacts survive in the bathymetry** around 55–60°N. A depth step is a
   potential-vorticity step. Audit before L6.
10. **R_CHAN = 0 contradicts canon's calibrated 1.47e-6.** Reproduces the ACC without it.
11. **The habitability bias is kept — and every application is logged.** Author ruling. Each
    place a habitability-favouring choice is made gets a line in the version log naming the
    lever and its size.
12. **The meridional walls have no tectonic origin story.** Needed before L8 if anyone asks
    how the three seas came to be.

---

## Recommended order for the rebuild

1. Carry forward `16_ocean_land_advection` and `17_continental_summer_heating` (§2).
2. Re-run L6 on `sst_overturning_v18.npz` with 30-Earth-day binning (§1).
3. L7 → L8 → L9, then re-derive habitability and the shields' Köppen split.
4. Update canon last, from the finished chain, not mid-flight.
