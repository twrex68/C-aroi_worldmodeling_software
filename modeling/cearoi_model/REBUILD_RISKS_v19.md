# Physics and Modelling Risks for the L6–L9 Rebuild

**Date**: 2026-09-14 · **Baseline**: v19 (`g9_bathy_v15`, `ebm_v19`, `q_ocean_v19`, `l4_advect_relax_v19`, `sst_overturning_v19`)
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

### 2. 15% of walled-sea cells are warmer than the water feeding them
Found by the v19 audit figures, not by any scalar test. The inflow over the sills arrives at
**8.45 °C**; 16.8% of Marisian, 12.7% of Torithic and 16.0% of Sironian cells sit above it,
peaking at **19.8 °C at 58.9°N, 328.3°E**, of which +14.2 °C is the overturning anomaly. A sea
cannot be warmer than its inflow plus what the sun adds locally, and solar cannot account for
+11 °C above inflow at 59°N in the annual mean. Cause: v19 corrected the decay length from
244.6 m of layer to the 73 m inflow layer, shortening it 3.4×, which concentrates the mouth
heat into too small an area — v17 spread it too far, v19 too little. **Decide before L6**: a
stated inflow bound, or solve the sea's temperature the way the advective anomaly is solved,
so the bound holds by construction rather than by clamp.

---

## CLOSED SINCE v15

### ~~The seasonal EBM's land is unphysical — 66 °C annual range at 60°N~~ → **32.6 °C**
Closed by `ebm_2d_v19.py`, and by the mechanism rather than by carrying forward v12's two
correction scripts. The 2-D field is now solved as an atmospheric advection-relaxation on this
version's own winds, so maritime air crossing a coast carries the ocean's amplitude inland.
Controlled for latitude the annual range now RISES inland (40–55°: 24.1 → 29.2 → 32.7 °C from
the coast to 1,000 km), which is continentality. Cearoi runs 1.2–1.6× Earth at the same
distance, the expected signature of a 1.70× longer year.

### ~~The 2-D field inherited v16's longitudinal pattern~~ → **derived**
v17/v18 built the 2-D field as this version's zonal profile plus v16's land–sea pattern, so
every layer above ran on two calibrations at once. Now derived from this version's own land
and ocean seasonal solves. Standing rule added to the README: **no inherited fields.**

### ~~A required input was missing from the archive~~ → **committed**
`g9_bathy_v15.npy`, loaded by five scripts; only the `.npz` was on disk.

### ~~The advective term double-counted at the zonal mean~~ → **applied as an anomaly**
The same error v17 fixed for the overturning term, left in place on the advective one. Its
zonal mean reached 1.80 °C against Q_ocean's, which the EBM had already applied.

### ~~The q_ocean decay length rested on 2.1% of the data~~ → **derived from the inflow layer**
`median(h where h > 0)` over 96–100% outcropped seas sampled 15,068 of 703,954 cells and
returned 244.6 m against the inflow layer's 73 m: every decay length was 3.4× too long.

### ~~The outer loop was never iterated~~ → **run to convergence**
Three passes; coasts moved 0.63 °C then 0.09 °C, contraction ratio 0.14.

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

1. Settle the inflow-bound overshoot (§2) — it changes the SST field L6 consumes.
2. Re-run L6 on `sst_overturning_v18.npz` with 30-Earth-day binning (§1).
3. L7 → L8 → L9, then re-derive habitability and the shields' Köppen split.
4. Update canon last, from the finished chain, not mid-flight.
