# 1.5-Layer Thermocline and SST Feedback — v13

**Scripts**: `thermo_constants_v13.py`, `l4_thermocline_v13.py`, `l4_ocean_v13b_islands.py`, `sst_feedback_v13.py`
**Date**: 2026-09-14
**Supersedes**: `derivations/05_1p5_layer.md` (v12), whose priority-1 and priority-2 "do this properly" items are both discharged here.

---

## 0. Headline

**The four Norway/Scotland coasts do not get their warming, and the reason is structural rather than a tuning failure.** Canon asks for +10 to +15 °C. The model delivers between −2.6 and −0.4 °C. Applying the island rule — the one known correctness bug — improved the circulation substantially and made the coastal temperatures slightly *worse*, for a reason that is physically coherent and is spelled out in §5.

A wind-driven barotropic ocean cannot produce a North-Atlantic-Drift analogue. Canon already says so ("Modelling the overturning it enables is a later layer's job"). This run is the quantitative confirmation, and it locates the missing piece precisely.

---

## 1. h₀ — derived, not inherited

v12 used 350 m and said plainly why that was unsatisfactory: *"350 was picked because it's the round number in the middle of Earth's tropical thermocline range. Not derived from Cëaroi's stratification budget."*

v13 derives it from the ventilated-thermocline scaling, in which subtropical thermocline depth is set by Ekman convergence pushing warm water down against the layer's own buoyancy:

    h₀² = 2 f² W_e L_x / (β g')

| term | source | value |
|---|---|---|
| W_e | median subtropical downwelling from `l5_winds_v13` curl | 9.25e-7 m/s (29.2 m/yr) |
| L_x | median widest basin, 12–40°N, from the v11b mask | 8,793 km |
| f, β | Cëaroi Ω and R at the 26°N gyre centre | 5.465e-5, 1.066e-11 |
| g' | §2, at 26°N | 0.04500 m/s² |

**Earth benchmark first.** The same formula on Earth numbers (f@30°N, W_e ≈ 30 m/yr, L_x ≈ 5,000 km, g' = 0.020) returns **357 m** against an observed 300–500 m subtropical thermocline. The scaling is sound, so the Cëaroi number is trustworthy.

**h₀ = 318 m** — 9% shallower than v12's 350, and in the *opposite* direction from v12's own estimated correction to 380 m. The reason is §2: Cëaroi's tropical thermocline is considerably stiffer than v12 assumed, and a stiffer layer resists Ekman pumping.

## 2. g'(φ) — latitude-varying, from the EBM

    g'(φ) = g_Cëaroi · α(T) · ΔT(φ),   ΔT = SST_zonal(φ) − T_abyss

α is the thermal expansion coefficient of seawater, itself strongly temperature-dependent (5.2e-5 /K at 0 °C rising to 2.2e-4 /K at 25 °C). v12 used a constant α *and* a constant ΔT, which overstates polar stratification twice over.

**A bug caught mid-derivation.** The first run read `T_abyss = −6.56 °C` straight off the EBM and produced stratification ~20% too stiff everywhere. That figure is an **air** temperature over ice-covered ocean; liquid seawater bottoms out at −1.9 °C, and the mixed layer beneath sea ice sits *at* the freezing point. Ocean temperature is now the EBM field floored at −1.9 °C. This is the same class of error as letting the ice dome inflate the land-elevation mean — a field measured over a surface that cannot hold the value being read off it.

Result: g' ranges 0.0238 to 0.0651 m/s² (v12: one value, 0.0357).

**The floor is load-bearing and must not be glossed.** g' sits in a *denominator* in the LPS relation, so a soft high-latitude thermocline amplifies the gyre signal — precisely where the four coasts are tested. The floor is set at Δρ/ρ = 2e-3, the Arctic halocline value, because real polar stratification is haline (a fresh cold lid over saltier water) rather than thermal. It engages poleward of **|lat| 40.7**, on 52.8% of ocean-bearing rows.

**Consequence worth stating flatly: across all four test coasts (47–72°N), the "latitude-varying" treatment is in practice a constant.** It is the *right* constant, for a real physical reason, but the result must not be read as if the EBM were shaping g' at those latitudes.

## 3. Outcrop, not clipping

v12 reported 0.6% of cells at its low clip and treated it as tail-cleaning. On the v13 ψ field it is **26%**.

An A/B run settles the cause: v12's own constants (h₀ = 350, g' = const) give **23.2%** on this same ψ. The new derived constants are not responsible — the v13 geography and wind field are.

And it lands where it should. LPS is a ventilated *subtropical* thermocline theory; in cyclonic gyres it runs past its own domain of validity, and the h² ≤ 0 contour is the physically meaningful object it produces there: **the outcrop line, the subpolar front where the warm layer meets the atmosphere directly.** 93% of the 45–60°S band outcrops — the Austral circumpolar band, exactly where Earth's thermocline outcrops too.

Treatment: outcrop cells are flagged, not floored at a fictitious 100 m. With no stratified layer to concentrate it, the flow there is barotropic, so transport is spread over the full water column rather than divided by a made-up thin layer.

## 4. Two Ekman velocities, which v12 conflated

This was a real error inherited from v12 and it mattered.

"2.5% of wind speed, deflected 45°" is the **skin drift** — the velocity of the top few metres, what a drifting buoy measures. It is the right number to compare against canon's surface-speed targets. It is the *wrong* number to advect a 300 m warm layer with. The layer-mean Ekman velocity is the Ekman **transport** spread through the layer, M/h where M = τ/(ρf), which at τ = 0.1 Pa and 40° is ~1 m²/s over 300 m ≈ 0.003 m/s — against a skin drift of ~0.15 m/s, a factor of ~40.

Using the skin drift for advection, the first v13 run had **91% of cells at 30–50°N flowing southward at a mean 0.127 m/s.** That is not circulation; it is Ekman drift under the westerlies swamping a geostrophic signal of p50 0.028 m/s. Every SST anomaly computed from it came out near zero.

Both are now computed and kept separate — `u_drift` for the surface-speed comparison, `u_surf` (layer-mean) for advection.

| | p50 | p90 | p99 | p99.9 | canon |
|---|---|---|---|---|---|
| surface drift (cm/s) | 14.7 | 30.5 | 69.4 | 213.6 | p50 ~13, p99 ~84, WBC ~220 |
| layer-mean (cm/s) | 2.6 | 13.9 | 52.7 | 200.2 | — |

WBC intensification: median 10.1 (canon ~5+).

## 5. The island rule, and why fixing it made the coasts colder

`l4_ocean_v13.py` imposed ψ = 0 on every landmass and flagged it in its own header. In a global ocean with no lateral walls **every** landmass is an island; none has any a-priori reason to sit on the ψ = 0 contour. Forcing them all onto it forbids net circulation *around* a landmass, so no throughflow can pass *between* two of them — and three of the four test coasts are northern shields of 2.0–2.6 M sq mi standing in open ocean.

Fixed per Godfrey (1989): each island carries its own constant of integration ψ_k, solved for, with one extra equation per island requiring net torque to vanish —

    ∮ r (∂ψ/∂n) dl = (1/ρ) ∮ τ · dl

86 islands carry constants; the south-polar cap is the gauge. 593,960 unknowns, direct sparse LU, relative residual 8.7e-13.

| transport (Sv) | v13a | **v13b** | canon |
|---|---|---|---|
| Austral circumpolar | 224 | **230** | 232 |
| N subtropical gyre | 100 | **100** | 120 |
| S subtropical gyre | 74 | **71** | 75 |
| N subpolar gyre | 119 | **140** | 190 |

Island constants run to ±98 Sv (median \|ψ_k\| 11.6 Sv) — every bit of that is circulation the old run forbade outright.

**And the coasts got slightly colder.** This is not a contradiction; it is the physics closing.

A stronger N subpolar gyre is a stronger **cyclonic** gyre. Cyclonic means Ekman divergence, means upwelling, means the warm layer **thins**. Strengthening it from 119 to 140 Sv pushed the northern outcrop fraction at the coasts from 0–6% to **90% (Maris), 89% (Sironia), 100% (Kal Torith)**. The warm layer now surfaces *before* it arrives and loses its heat to the atmosphere en route.

The figure `CEAROI_v13_thermocline.png` shows it directly: a continuous outcrop belt closes across 50–72°N, and the subtropical warm layer (700–800 m) stops dead at ~45°N.

## 6. Results against canon

| | vs zonal mean | canon |
|---|---|---|
| L/P north fjord coast | −0.38 °C | +10 to +15 |
| Maris | −2.65 °C | +10 to +15 |
| Sironia | −0.81 °C | +10 to +15 |
| Kal Torith | −2.58 °C | +10 to +15 |
| Palantine WBC | +0.42 °C | +3 |
| the Sill | +0.05 PW northward | — |

Coasts meeting the bar: **0 of 4.**

One methodological note: v12 capped the SST anomaly at ±8 °C. That cap sits *below* the +10 to +15 °C canon asks the northern coasts to show, so the test was unpassable by construction. Raised here to ±15 °C, the top of canon's own range; 0.23% of ocean reaches it.

## 7. What is actually missing

Not tuning. Not geometry. **Overturning.**

Every mechanism in this chain is wind-driven and horizontal. Earth's North Atlantic Drift is not: it is the surface limb of a thermohaline overturning cell, warm water drawn poleward to replace dense water sinking behind the Greenland–Scotland Ridge. Canon describes exactly this — the Sill "letting warm surface water in while trapping the cold dense water forming behind it, the way Earth's Greenland–Scotland Ridge feeds the North Atlantic Drift" — and says the overturning is a later layer's job.

The bathymetry built for it is already in place and is doing its part: the Sill passes water poleward (+0.05 PW) rather than blocking it. What is missing is the sinking behind it, which a barotropic solver has no way to represent. A 2-layer-plus-abyss model with a deep-water formation closure is the next honest step; adding a third water mass was explicitly deferred in v12 ("for a narrative-first world we don't yet need the third water mass") and this result is the evidence that we now do.

**Recommendation**: do not adjust the steering troughs, sill crests, or gyre constants to force +10 °C. They are not the binding constraint, and tuning them would hide the finding. Build the overturning layer.

## 8. Known limitations

1. **Annual mean only.** No seasonal cycle; winter deep convection — the very process that drives overturning — is invisible here.
2. **Kinematic SST advection.** dT ∝ u·∇T ignores how *thick* the warm layer is. Layer-weighted heat transport is computed alongside as a cross-check.
3. **Thermocline diagnosed, not solved.** h is computed from ψ after the fact; the flow does not feel its own stratification.
4. **The polar caps poleward of ~75° show thick h** where f is large and ψ small. Numerically benign but not physically meaningful — ignore that band.
5. **g' floored across every test latitude** (§2).
