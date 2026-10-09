# L4 — Ocean Currents

**Purpose.** Build the surface ocean circulation — wind-driven gyres, western-boundary currents, coastal upwelling, the circumpolar current, and the thermocline — so that L5/L6 have the sea-surface temperatures (SST) and moisture sources they need, and so coastal habitability (warm vs. cold coasts, the Norway effect) comes out right.

**Inputs:** L5 winds (wind stress τ), L3 bathymetry + coastlines, EBM temperatures.
**Outputs:** `step3_l4_currents_v12.npz` (streamfunction ψ, u/v transport, u/v surface, thermocline h, Ekman). Status: v13-era method built (v2 pipeline); **v3 re-run pending** on the new bathymetry (do not inherit v2 fields — no-inherited-fields rule).

> L4 and L5 are coupled through SST feedback and ocean-heat advection; they're run as an outer loop (see the convergence note). Order in practice: winds → L4 solve → Ekman → 1.5-layer thermocline → SST feedback → ocean-land advection, iterated until SST stops moving.

---

## Physics this layer rests on

**Wind-driven gyres (the hand heuristic, for sanity-checking the solver).** The 5-step community method (rollforfantasy / worldbuildingpasta / cookbook): draw current arrows at ~5°, ~35°, ~65° latitude in the prevailing-wind direction, then connect them into closed loops with return currents; **verify every loop closes.** Subtropical gyres turn anticyclonically (clockwise N / anticlockwise S); subpolar gyres the other way.

**Warm vs. cold currents (cookbook rule).** Poleward-flowing = **warm**; equatorward-flowing = **cold** — relative terms. Consequence for coasts: **warm currents wet and mild a coast; cold currents stabilize the air, suppress rain, and make fog** (desert west coasts). This is the single most important current→climate link for habitability.

**Sverdrup balance + western intensification.** Interior flow is Sverdrup (βV = curl τ / ρ); the return is a narrow, fast **western boundary current** (Stommel/Munk closure) — the Gulf-Stream/Kuroshio analog. Cëaroi's solver uses **Munk lateral viscosity** on a 656×1312 grid, direct sparse LU solve, then upsample (coarse-solve-then-upsample, forced by the 3.8 GB RAM ceiling).

**Coriolis regime (from L0).** f = 2Ω sin φ, **0.855× Earth**. Rossby radius L_R = √(g'H)/f is larger ⇒ **gyres and boundary currents ~17% broader**; western boundary currents a touch wider/slower per unit forcing. β = df/dy is also 0.855×, widening the Sverdrup interior.

**Ekman transport & upwelling.** Surface stress drives transport 90° to the wind (right N / left S). Divergence → **upwelling** (cold, nutrient-rich, dry-coast-making); convergence → downwelling. Coastal upwelling on eastern ocean boundaries (west coasts of continents) under equatorward winds → cold currents + fog + coastal desert (cookbook's desert-west-coast fog). Equatorial upwelling under the trades.

**Thermocline — 1.5-layer reduced-gravity (the chosen fidelity).** Middle-ground pick (§7): not fixed-H barotropic (too crude), not full baroclinic (too expensive) — a 1.5-layer reduced-gravity model with reduced gravity **g′ = 0.036 m/s²** and reference thermocline depth **H₀ = 350 m**. Gives a thermocline field h and a surface geostrophic velocity, enough for SST without a full GCM.

**Circumpolar current.** Cëaroi has a south-polar continent (Polnaria) with a **circumpolar seaway** → an Antarctic-Circumpolar-Current analog. On the v3 bathymetry the natural blocking suffices (form-drag brake R_CHAN = 0). This current thermally isolates the pole (a real habitability lever for the southern high latitudes).

**SST feedback & ocean-heat advection (the Norway effect).** SST feeds back on the EBM (iterate with α = 0.3 for clean convergence). Then **ocean-land advection** carries ocean warmth downwind onto land — this is what makes the **Sill** (~60°N/100°E) deliver a Norway-effect warm coast, a *designed* habitability feature (§2c): physics that removes it is a negative drift flag even if numerically "correct."

**Oscillations/dipoles (ENSO/IOD analogs).** An equatorial ocean basin bounded E/W by continents, with a mean thermocline tilt and coupled wind–SST feedback, will generate an irregular multi-year dipole (warm/dry ↔ cool/wet on paired coasts). Ingredients present → expect one; its *variability* is an L9 storm/interannual concern, but the *mean* thermocline tilt that enables it is set here. (`salinity.oceansciences.org`)

---

## Method (v3 re-run)

1. **Rebuild wind stress τ** from L5 v3 winds (annual first, then monthly).
2. **Assemble & solve** the Sverdrup–Munk system (`05a`→`05b`→`05c`): sparse system on 656×1312, direct LU, derive u/v, validate, upsample.
3. **Add Ekman surface velocity** + coastal/equatorial upwelling (`06`).
4. **Run the 1.5-layer thermocline** (`09`) for h and surface geostrophic velocity.
5. **SST feedback** (`08 1 0.3`), optionally iterate 07–08 to converge.
6. **Ocean-land advection** (`16`) — Norway effect onto coastal continents.
7. **Iterate the outer loop** (q_ocean → EBM → 2-D T → winds → ocean → thermocline → SST → q_ocean) **until the argued quantity stops moving; report the movement per pass and the contraction ratio.** One pass is a first iterate, not an answer.

### Validation checks
- Every gyre loop closes; western boundary currents present and on the correct (western) side.
- Warm currents on the coasts that should be mild; cold/upwelling currents on the coasts that should be dry/foggy — cross-check against the hand heuristic.
- Circumpolar current continuous around Polnaria.
- SST feedback converged (report per-pass ΔSST and contraction ratio, not "converged" after one pass).
- **Render the SST and current fields and look** — the v19-class lesson: budget/edge tests pass on fields with visible hot spots and coasts warmer than their own inflow water. Check for cells warmer than the water feeding them.
- Prefer a **provable bound** (upwind advection-relaxation carries a maximum principle) to a **chosen clamp** — if a term needs a ±15 °C clamp to be presentable, the clamp is setting the result.

### Pitfalls
- **No inherited fields from v2** — re-derive on v3 bathymetry; don't load v2 currents/SST.
- **Don't derive q_ocean from a convenient subset** — the v17 bug took `median(h where h>0)` over seas that were 96–100% outcropped (2.1% of cells, least representative) → decay lengths 3.4× too long. Check what fraction a statistic is computed over and whether it's representative.
- **Don't over-clamp** to hide a bad term (see the bound-vs-clamp rule above).
- **Great-circle distance** (3-D unit sphere + cKDTree, chord→arc) for any distance metric — per-point cos(lat) flattening is not a metric.
- **Longitude wrap** on any current polyline (the v3 map is a full 360° wrap).

---

## §2a material-property flags
- **Reef / shell-building** depends on ocean chemistry *and* illiriac-boosted shell material — flag when reef zones are placed (warm shallow seas: Libera, tropical shelves). Ask whether illiriac shifts the reef depth/temperature envelope from Earth's.
- Current *dynamics* are not material-limited (water is water) — no illiriac flag on the circulation itself.

## ASK-don't-decide choices at L4
- **Circumpolar seaway width / blocking** — how open the Polnaria seaway is drawn changes the circumpolar current strength and southern-pole isolation; if ambiguous, ASK.
- **Which straits/sills are open** (the Sill especially) — a drawn narrow could be a closed land bridge or an open strait, with opposite habitability results. This is a Rule-1 + §2c (design-feature) ask.
- **Reef envelope** — a §2a ask (above).

## Habitability read-out (L4 level)
Currents decide which coasts are livable. Warm poleward currents + the Norway-effect Sill make high-latitude coasts (Marisian west coast 47–57°N; the northern shields) *mild and rain-fed* — the "good temperate land" the design targets. Cold upwelling coasts become **dry, foggy, coastal-desert** margins — survivable (fisheries, fog-water) but not comfortable, and a source of the deserts the author wants minimized. The circumpolar current freezes the southern pole into isolation (Polnaria ice dome). Flag for the author (§2c): warm-drift here is *positive* — if the model comes out milder/wetter on more coasts than canon expected, keep it. Cold/dry drift on a coast the author wanted habitable is a **negative flag** → diagnose (usually an upwelling or a missing warm current), propose a fix (open a strait, adjust a wind), and wait. Many of these outcomes trace to a **drawn strait/sill** — a drawing decision the author can revisit.

## Tools
- Cëaroi solver: `05a/05b/05c` (Sverdrup–Munk), `06` (Ekman), `09` (1.5-layer), `08` (SST feedback), `16` (ocean-land advection). scipy sparse (LU), numpy.
- **ExoPlaSim** is the community GCM if a full coupled ocean is ever wanted; current approach is deliberately the middle-ground diagnostic (§7).
- RAM ceiling drives coarse-solve-then-upsample. Estimation calibration: a bounded sparse solve on this grid is **minutes to tens of minutes**, not hours.
- Reproducibility: save the τ-builder and any coastline/mask helpers as versioned scripts; `_meta` string on the npz.

## Sources
- Cëaroi: `project_scripts_inventory` (L4 scripts + constants), `project_l4_l9_v13_rebuild`, `project_drift_flags_open`, `modeling/derivations/` (L4 derivation docs).
- Method: `references/worldbuildingpasta` + `references/rollforfantasy` (gyre heuristic, warm/cold rule), NASA oscillation/dipoles, NatGeo upwelling. See `REFERENCES.md` → "L4 / currents & upwelling."
