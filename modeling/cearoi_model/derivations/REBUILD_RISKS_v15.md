# Physics and Modelling Risks for the L5–L9 Rebuild

**Date**: 2026-09-14 · **Baseline**: v15 (`g9_bathy_v15`, `sst_overturning_v15`)

Ordered by how much damage each will do if it is not addressed *before* the rerun. The first four are blocking; the rest are known-and-tolerable if documented.

---

## BLOCKING

### 1. The SST field has hard sector edges — 9.6 °C in one cell

**Verified**: along 65°N there are **20 discontinuities** in `dT_overturning`, the largest a **9.58 °C jump between adjacent cells**, at the sector boundaries (0°, 30°, 35°, 84°, 112–115°E…).

The overturning warming is applied basin-uniform: every cell in a sea gets the same number, and the cell next door outside the wall gets zero. Physically the inflow enters over one mouth and warms the drift-facing shore most, decaying around the basin.

**Why it blocks**: L6 precipitation is driven by SST and its gradients. A 9.6 °C step produces an infinite gradient, which will generate a rectangular precipitation artifact locked to the sector longitudes — and then L7 Köppen will draw biome boundaries along them. This is the same failure mode as the lat/lon box bathymetry overlays caught during L3, which had to be smoothed for exactly this reason.

**Fix before rerun**: distribute the overturning heat along the actual inflow path rather than uniformly — advect it from the mouth with the surface velocity field, or at minimum apply a great-circle-distance-weighted decay from each mouth and smooth across the walls with a ~300 km kernel. Budget: half a day.

### 2. Ice-albedo will double-count unless the EBM owns it

L5 was applied as a **post-hoc flux added to the three seas**. That is defensible as a one-off estimate, but it is not where the term belongs: albedo feedback is *interactive* — warmer water → less ice → more absorbed sunlight → warmer still.

**Two problems if the EBM gains an ice-albedo term at rerun:**
- the v15 `dT_albedo` field and the EBM's own term would both be present → **double counting**;
- the EBM's `A` is currently tuned so the global mean lands on canon's 14.20 °C. Adding an interactive albedo term changes the global mean, so **A must be re-tuned**, and the entire v13 calibration (and therefore L5 winds, which consume `T`) becomes inconsistent.

**Decide explicitly, one or the other.** My recommendation: put it in the EBM where it belongs, delete `dT_albedo`, re-tune A against 14.20, and accept that L5 winds must be re-run. That is the honest order; the shortcut leaves two versions of the same physics in the chain.

### 3. Köppen thresholds assume Earth months — a Cëaroi month is 51.7 days

Cëaroi's year is **1.697 Earth years = 620 Earth days = 531 Cëaroi days** (28-hour day). A twelfth of that is **51.7 Earth days**, not ~30.

Köppen's criteria are defined on Earth months: "coldest month below 0 °C", "≥4 months above 10 °C", the growing-season counts. Applied to twelfths of a Cëaroi year they are measuring something 1.7× longer. Every threshold that counts months — and all the growing-season figures quoted in canon and the habitability docs — is affected.

**Decide before L7**: either define a Cëaroi "month" as ~30 Earth days (20 per year, and rewrite the Köppen month-counts accordingly) or keep twelfths and restate the thresholds in days. Either is defensible; silently keeping "months" is not.

### 4. The seasonal EBM's land is unphysical — 66 °C annual range at 60°N

The seasonal run gives ocean amplitudes of 7.7 °C at 60°N (right) and **land amplitudes of 66 °C** (not right). It is a 1-D zonal EBM with a small land heat capacity and no maritime advection, so nothing moderates a continental interior.

v12 hit this and needed two corrections — `16_ocean_land_advection.py` and `17_continental_summer_heating.py`. **Those must be carried forward**, or L7 will produce absurd continentality and the D→E flip will return.

The ocean half of the seasonal field is sound and is what v15 uses. Only the land half is broken.

---

## KNOWN AND TOLERABLE — but document them

### 5. Two different `A` values are already in the chain
L5 winds were built with **A = 193.30**; the seasonal EBM re-derived **A = 193.139**. A 0.16 W/m² difference, about 0.08 °C. Harmless now, but it means the winter field and the annual field are not from *exactly* the same calibration. Reconcile when the EBM is re-tuned for §2 anyway.

### 6. The 0.67 derate is applied inconsistently
The overturning warming is multiplied by 0.67 (calibrated against Earth's Nordic Seas, where the method read a third high). The **advective** anomaly is not derated. So the SST field L6 consumes is a de-rated term plus an un-derated term. Better: fix the underlying area/flux estimate so no derate is needed, or apply it to both and say so.

### 7. The outcrop line is a hard switch
Where h² ≤ 0 the velocity flips from layer-mean (transport/h) to barotropic (transport/H) discontinuously. 26% of the ocean is outcropped, mostly the Austral band. There is a step in the advection field along that contour which will propagate into SST and precipitation. Smaller than §1 but the same species. A blended transition over ~100 m of h would remove it.

### 8. Salinity is parameterised, not a field — and the loop is open
L4 uses a brine-rejection *term*, not a salinity field. Once L6 runs it produces E−P, from which a real salinity field follows, which should feed **back** into the overturning density. That coupling does not exist. Decide: accept one-way (document it) or iterate L6 ↔ overturning to convergence.

### 9. The thermocline is diagnosed, not solved
h is computed from ψ after the fact; the flow never feels its own stratification. Fine for the diagnostics it was built for, wrong if anything downstream depends on frontal *positions* rather than basin means.

### 10. The N subpolar gyre is still 32% low
129 Sv against canon's 190. The island rule took it 119 → 140; the v14/v15 ridges took it back to 129 via added form drag. Wind-driven and unresolved. If canon's 190 is load-bearing, it needs its own investigation — it is not explained by anything fixed so far.

### 11. The Austral momentum cross-check is 1.5×, not 3×
Wind momentum input 2.59e13 N against arc form drag 3.99e13 N. Below the comfort threshold, so **Austral island-arc continuity is a load-bearing design constraint** — if the arc is ever edited, the ACC must be re-checked.

### 12. Rectangular artifacts survive in the bathymetry
The v13 designed overlays left blocky steps visible around 55–60°N in the bathymetry figures. A depth step is a potential-vorticity step and steers currents artificially. Most were smoothed; some remain. Audit before L6.

### 13. R_CHAN = 0 contradicts canon's calibrated 1.47e-6
v13 reproduces the ACC at 230 Sv (canon 232) with **no** form-drag brake. Canon's calibrated value is not needed on this geography. Already noted, but it will look like an error to anyone reading canon alone.

---

## Recommended order for the rebuild

1. Smooth the overturning field along inflow paths (§1) — blocking, and cheap.
2. Decide the ice-albedo home, re-tune `A`, reconcile the two A values (§2, §5).
3. Re-run the EBM → L5 winds → L4 ocean → thermocline → overturning on the new calibration.
4. Settle the Cëaroi month (§3) before touching L7.
5. Carry forward `16_ocean_land_advection` and `17_continental_summer_heating` (§4).
6. L6 → L7 → L8 → L9, then re-derive the habitability figures and the shields' Köppen split.
