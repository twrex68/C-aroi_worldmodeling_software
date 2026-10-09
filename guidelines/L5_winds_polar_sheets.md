# L5 — Winds & Polar Sheets

**Purpose.** Build the atmospheric circulation — pressure belts, the three-cell structure, prevailing and seasonal (monsoon) winds, the ITCZ — that drives L4 currents and L6 precipitation, plus the polar ice sheets and their effect on winds and albedo. This is the layer where Cëaroi's slower rotation and larger obliquity change the Earth template most.

**Inputs:** EBM temperatures (L1 constants → step 01), L3 topography, L4 SST (outer-loop coupled).
**Outputs:** `step2_l5_winds_v0.npz` (annual + monthly τ), polar-sheet masks/heights. Status: v13-era method built; **v3 re-run pending** (no inherited fields).

---

## Physics this layer rests on

**Three-cell model.** Hadley (equator→~subtropics, rising at ITCZ, sinking at the subtropical high), Ferrel (mid-latitude, indirect), Polar. Between them: **ITCZ** (equatorial low, wet), **subtropical high** (STHZ, ~30° on Earth, dry — the desert belt), **polar front** (subpolar low, wet), **polar high** (dry). Winds blow down-pressure, deflected by Coriolis: **trades** (tropics, easterly), **westerlies** (mid-lat), **polar easterlies**.

**Cëaroi's geometry changes the template — use BOTH rotation and radius.** Held–Hou scaling: Hadley-cell poleward edge **φ_H ∝ 1/(Ω·a)** — it depends on rotation rate *and* planetary radius, and for Cëaroi the two pull opposite ways:
> - Rotation alone (Ω = **0.855× Earth**, slower 28-hr day) would *widen* the cell (×1.17).
> - Radius (a = **1.65× Earth**) *compresses* it (×0.61).
> - **Net: Ω·a = 1.41× Earth → φ_H ≈ 30° / 1.41 ≈ 21° annual mean.** The large radius dominates the slow spin, so Cëaroi's annual-mean Hadley terminus / subtropical high sits **equatorward of Earth's ~30°, not poleward.** (The `hadley-cell-and-wind-model` skill computes 21.3° — consistent.)

**Separately**, the lower Coriolis (f ∝ Ω = 0.855×) makes the Rossby radius larger, so individual synoptic *systems* (eddies, storms) are **~17% broader** — a distinct effect from the cell *latitude*, and easy to conflate. Cells sit lower (radius); systems are wider (rotation). Both hold.

> ⚠ **The day-length-only reasoning is a trap — don't stop at rotation.** "Slower day → wider cell → poleward belt" is true for rotation *in isolation* but gives the wrong answer for Cëaroi, because the 1.65× radius more than cancels it. Any day-length→cell-boundary table that keys on rotation alone (including the one in the worldbuildingpasta reference doc) will be wrong here — use the full **1/(Ω·a)** form. The annual-mean terminus is ~21°; the **seasonal ITCZ migration** then pushes the *summer* cell edge back out to ~39° (see below), which is what actually governs monsoons and seasonal deserts.

**Obliquity.** Tilt sets seasonal amplitude and ITCZ excursion. Sensitivity ~**0.22 °C per degree of tilt** on seasonal extremes; the ITCZ migrates ~±(tilt) toward the summer hemisphere. Cëaroi tilt is **provisional 24°** (Earth 23.5°) → slightly larger seasonal swing and ITCZ excursion. Combined with the **620-day year**, seasons are long (~155 Earth days each) → protracted monsoon-on/monsoon-off states. Tilt is the quantity to **lock empirically at this stage** (sweep 22/24/26° for max-comfortable-land / min-desert — present the sweep before running it).

**ITCZ (sourced).** Migrates with the latitude of peak solar heating (~±tilt); excursion is **much larger over land** than ocean (land heats fast) — the mechanism behind monsoons. Earth ~20°S–25°N; Cëaroi a bit wider from the larger tilt. To place it you need tilt (amplitude) + low-latitude land/ocean distribution (continents pull it further off the geographic equator). (`siddhartha01writes.medium.com`)

**Pressure belts over land (cookbook).** Belts bend poleward in summer, equatorward in winter; **continental highs form in winter, continental lows in summer**, merging into the main belts. Semi-permanent pressure centers (oceanic highs, subpolar lows) steer winds and storm tracks and migrate seasonally. *(Iowa State semi-permanent-highs source didn't fetch; treat the specific centers as synthesized from standard meteorology, and verify placement empirically in the pressure solve rather than by analogy.)*

**Monsoon override (cookbook).** On landmasses **larger than North America**, seasonal land–sea pressure gradients override the trades: offshore (dry) flow in winter, onshore (wet) flow in summer, especially on **east/southeast coasts**. Cëaroi has continent-scale masses → expect real monsoons; identify which coasts qualify.

**Polar ice sheets.** Grow where cold + moisture supply allow; parabolic **dome profile** (surface height ∝ √(distance from margin), the plastic-ice equilibrium form); depress the crust isostatically. Laurentide reference: >13,000,000 km², 2,400–3,000 m thick, centered on a low dome, reaching ~37°N at glacial max (`britannica.com/place/Laurentide-Ice-Sheet`). Ice raises albedo (cooling feedback into the EBM) and steers polar winds. **Cëaroi canon has NO fjords** — cold coasts are ice-floe coasts + cliffs, so don't carve fjords from the sheets; the glacial-landform catalog (cirques, moraines, U-valleys, erratics, outwash) is available for L8-era detail but fjords specifically are excluded.

---

## Method (v3 re-run)

1. **EBM** (step 01) for annual + monthly T on the v3 constants (insolation 0.958×, GH 1.05, tilt 24° provisional). Watch the greenhouse-toward-cold flag — if the EBM also lands cold, revisit; otherwise report-don't-tune.
2. **Annual pressure-balance winds** (`07`), then **monthly** (`10`) once SST is advected — pressure belts, ITCZ position, subtropical highs (computed terminus, not assumed 30°), monsoon override on qualifying continents.
3. **Wind stress τ** out to L4; iterate the outer loop with L4 SST to convergence.
4. **Polar sheets:** place where the climate supports them, dome profile, isostatic depression into L3, albedo feedback into the EBM. Respect the no-fjords rule.
5. **Lock axial tilt** here via the sweep (present it first).

### Validation checks
- ITCZ excursion matches tilt (±~24°, larger over land); rain follows it (feeds L6).
- Subtropical-high latitude computed from the rotation regime (poleward of 30°), not assumed.
- Monsoon coasts identified on all continents larger than N. America.
- Circumpolar/polar winds consistent with the ice sheets and the L4 circumpolar current.
- **Render the wind and pressure fields and look** (belts continuous, no artifact jets).
- Tilt-sweep results reported in full (all values, not just the winner).

### Pitfalls
- **Using rotation alone for the Hadley terminus** (see the boxed warning) — the #1 L5 trap. Use 1/(Ω·a); the radius makes Cëaroi's belt *compressed* to ~21°, not widened.
- **No inherited fields** — the v3 temperature field must be re-derived, not built from the current zonal profile + an old longitudinal pattern (the v17/v18 two-calibrations-at-once bug). If a field is carried forward deliberately, say so in the version log and justify it.
- **Assuming Earth's 30° subtropical high** — Cëaroi's annual-mean belt is ~21° (equatorward of Earth's), with the summer edge migrating to ~39°.
- **Treating one outer-loop pass as converged** — iterate until SST/winds stop moving; report the contraction ratio.

---

## §2a material-property flags
- **Ice-sheet flow & dome profile** depend on ice rheology — illiriac may make Cëaroi ice stronger/stiffer, giving a *different dome shape* (steeper, thicker) than Earth's parabola. **Flag before setting sheet heights/profiles.** This is the ice analog of the rock relief-ceiling flag.
- Wind/pressure dynamics are not material-limited — no illiriac flag on the circulation.

## ASK-don't-decide choices at L5
- **Axial tilt** — the big one; lock by sweep, present the sweep first (empirical-sweep ASK). 24° is provisional, not canon.
- **Ice-sheet extent** — how far the sheets reach is climate-driven but also a §2a (ice-strength) and habitability call; if the model puts them further/nearer than canon, flag per §2c.
- **Which coasts are monsoon coasts** — usually inferable, but a borderline continent size ASKs.

## Habitability read-out (L5 level)
Winds and ice decide the *rhythm* of habitability. The wet ITCZ band → tropical/savanna life; the subtropical high → the desert belt (kept minimal by the temperate-heavy geography, but this is where deserts *want* to form). Westerly coasts → mild, rain-fed (the good temperate land); monsoon coasts → wet-summer/dry-winter agriculture, feast-or-famine years amplified by the long seasons and any ENSO/IOD analog. Polar sheets → uninhabitable ice, and their cold-air outflow chills the neighboring lands. Flag for the author: the **subtropical-high latitude and ITCZ excursion are set by tilt** — the tilt-lock decision here directly sets how much desert vs. temperate land the planet gets, so it's the single highest-leverage climate choice, and it's *not* a drawing decision (it's a constant) — the drawing-decision levers for fixing a bad climate outcome are back at L1–L3 (move a continent, lower a barrier, open a strait).

## Tools
- Cëaroi: `01_ebm.py`, `07_l5_winds_v1_pressure.py`, `10_l5_winds_v2_monthly.py`, `16_ocean_land_advection.py`. numpy/scipy.
- **ExoPlaSim** for a full GCM cross-check if ever warranted.
- Estimation: EBM + pressure-balance winds on this grid are **minutes**, not hours. Tilt sweep = a handful of EBM runs.
- Reproducibility: save the pressure-belt/ITCZ helpers; `_meta` on the npz; a **derivation doc** for the parametric wind formulation (it's empirical → needs `modeling/derivations/NN_l5_winds.md` with constants, basis, sensitivity).

## Sources
- Cëaroi: `project_scripts_inventory`, `project_l4_l9_v13_rebuild`, `modeling/derivations/`, `SESSION_LESSONS_2026-09-13.md` (the six-point Sill test panel).
- Method: `references/worldbuildingpasta` (cells, ITCZ, monsoon, day-length effects — verify the table), the Climate Cookbook (pressure belts, monsoon override, forest sub-rules), ITCZ + Laurentide + glacial-landform sources. See `REFERENCES.md` → "L5 / winds, pressure, ice."
