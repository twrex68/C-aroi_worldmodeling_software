# L0 — Planetary Constants

**Purpose.** Establish and validate the fixed physical parameters every other layer consumes: the star, the orbit, the day and year, gravity, the atmosphere, axial tilt, the Coriolis regime, insolation, and the relief ceiling. L0 is arithmetic and physics on given inputs — no maps yet. Its job is to make the constants *mutually consistent* and to flag where an input the author gave collides with physics.

**Inputs:** author's `CEAROI_PROJECT_AND_GOALS.md` + Worldsmith canon sheet.
**Outputs:** `CEAROI_V3_CONSTANTS.md`, the constant block in `project_cearoi_map`, `modeling/scripts/00_constants.py`. Status: ✅ built (v3).

> Authoritative values are the quick-reference table in `00_INDEX.md` and `project_cearoi_map`. This doc explains *how to derive and check them*, not restate them.

---

## Physics this layer rests on

**Stellar luminosity & insolation.** Stefan–Boltzmann: L = 4πR★²σT★⁴. Cross-check the canon L☉ against R★ and T_eff (Anas: 2.221 from S–B vs 2.215 canon — consistent, good). Flux at the planet: S = L / (4πa²), with a the semi-major axis. Cëaroi: 1,304 W/m² = 0.958× Earth's 1,361. Convert to the number every downstream EBM uses.

**Habitable zone.** Conservative HZ inner/outer edges scale with √(L/L☉) around the Sun's ~0.95–1.37 AU (or use the Kopparapu bounds). Anas HZ ≈ 1.42–2.04 AU; a = 1.520 AU sits inside, comfortably. Report where in the zone, not just "in it" — position affects the greenhouse margin.

**Blackbody equilibrium temperature.** T_eq = [S(1−A) / 4σ]^¼, A = Bond albedo (~0.3 Earth-like as a first guess). This is the *no-atmosphere* baseline; the real mean is T_eq × greenhouse-related factor. **Do not treat the crude equilibrium estimate as the answer** — it ignores ocean heat transport and latent flux and is the source of the "greenhouse-toward-cold" flag (crude GH 1.05 → ~−9 °C). The EBM (L-stack step 01) is where mean T is actually set; L0 only sanity-bounds it.

**Gravity.** g = GM/R². Given M = 3.306× and R = 1.65×, g = 3.306/1.65² = 1.214 ≈ 1.215 g. Escape velocity v_esc = √(2GM/R) matters for atmospheric retention (light world, but massive — retention is fine).

**Atmosphere & scale height.** H = RT/(Mg) (R gas constant, M mean molar mass). Higher g *lowers* scale height; Cëaroi ~6,815 m vs Earth ~8,500 m despite denser air, because g is up. Denser air (1.435 kg/m³, 1.171×) raises wind stress and storm energetics and shifts the adiabatic lapse slightly — carried as the 4.46 °C/km working lapse.

**Coriolis regime.** f = 2Ω sin(φ). Cëaroi Ω = 0.855× Earth ⇒ **f is 0.855× Earth at every latitude.** Consequences that propagate to L4/L5/L9: the Rossby deformation radius L_R = √(g'H)/f is *larger*, so gyres, pressure systems, and storms are **~17% broader**; geostrophic balance is weaker per unit pressure gradient; Hadley cells reach a bit further poleward (see L5 day-length table). The 28-hr day reinforces the broader-cells effect.

**Relief ceiling.** h_max ∝ σ/(ρg): the tallest a mountain can stand before its base rock fails. Lower g raises the ceiling; illiriac rock strength (σ up) raises it further. v3: gravity-only limit × illiriac 1.10× × (Everest basis) ⇒ **8,011 m**. This caps L3 and is a §2a material-property result — see the flag below.

---

## Method

1. **Take the author's inputs verbatim** and list which are *given* (radius, mass, day, year, star, atmosphere composition) vs. *derived* (g, density, circumference, insolation, scale height, Coriolis factor, relief ceiling).
2. **Derive each derived quantity from first principles**, showing the formula and units inline (per Rule 4). Cross-check redundant paths (e.g. S–B luminosity vs. canon; g from M/R² vs. stated).
3. **Flag every collision** between a given input and physics as an open item — do not quietly "fix" a given value. (Air-density flag was resolved this way: Worldsmith sheet 1.435 authoritative, goals-doc "1.5×" superseded.)
4. **Leave tilt provisional** (24°) and mark it for empirical locking at the climate stage. Tilt is nearly tilt-independent for L2/L3, so downstream geology can proceed; climate cannot be finalized until it's locked.
5. **Persist** to `00_constants.py` as named constants with a comment giving the source of each, and to `CEAROI_V3_CONSTANTS.md` in prose with derivations.

### Validation checks
- S–B luminosity vs. canon L☉ agree to <1%. ✅ (2.221 vs 2.215)
- g from M/R² matches stated g. ✅
- a inside HZ with margin stated. ✅
- Crude T_eq computed and its limitations noted (not used as the mean). ✅ flagged
- Scale height consistent with g and mean molar mass from the stated composition.
- Coriolis factor 0.855× recorded and its downstream "17% broader" consequence written where L4/L5/L9 will read it.

### Pitfalls
- **Don't carry v2 constants.** v2 radius 6,912 mi / 1.263 g / 30-hr day / 21° tilt / star F7.4V 1.743 L☉ are all retired — the F7.4V star gave 0.785× insolation (too cold), the error the author caught. Any v2 EBM/climate output is void.
- **Don't reuse the v2 relief ceiling** (17,800 ft / 7,707 m). v3's lower gravity *raises* it to 8,011 m; recompute, don't inherit. (This is a live instance of the no-inherited-fields rule.)
- **Don't over-trust the crude equilibrium T.** It is a bound, not the mean.

---

## §2a material-property flags

- **Relief ceiling (8,011 m)** is a §2a result: it uses illiriac rock strength (1.10× the gravity-only limit). Confirm the 1.10× figure against `CEAROI_WORLD_REFERENCE.md` §3 before locking L3 heights on it.
- **Atmospheric retention / composition** are *not* material-limited — they're set by mass, temperature, and the canon composition. No illiriac flag.
- Biology limits (tree height 1.5×, megafauna, hull spans) are downstream of the physical model; raise them here only if a metabolic ceiling interacts with O₂ partial pressure and air density in an L0 derivation. O₂ is 21.25% at 1.15 atm ⇒ O₂ partial pressure ~1.15× Earth — worth noting for later biology, not an L0 blocker.

## ASK-don't-decide choices at L0
- **Axial tilt** is the live one: 24° is *my* provisional recommendation, not canon. Lock it by the climate-stage sweep, and present the sweep before running it (empirical-sweep ASK).
- Any place a canon sheet and the goals doc disagree (as air density did) is an ASK, not a silent pick.

## Habitability read-out (L0 level)
At L0 the read-out is coarse but sets expectations: insolation 0.958× Earth + GH 1.05 points to a planet **slightly cooler than Earth on average** (author target ~13.9 °C), consistent with the "temperate-heavy, minimize deserts" design goal. The 28-hr day means longer days and nights — bigger diurnal temperature swings than Earth, especially in clear-sky (desert) interiors (amplified further by the denser but thinner-scale-height air). The 620-day year with 24° tilt means **long seasons**: a season is ~155 Earth days, so winters and summers are protracted — a real habitability factor at high latitude (long, deep winters) that the Norway-effect design features exist to soften. Lower Coriolis → broader, possibly more sluggish weather systems. None of this is a drawing decision; it's the planetary stage on which the geography plays.

## Tools
- Pure arithmetic — `00_constants.py` (numpy). No external tools needed.
- For HZ bounds, Kopparapu et al. coefficients or a spreadsheet; for stellar cross-checks, Stefan–Boltzmann by hand.
- **Local-compute note:** trivial; runs anywhere. (device_bash is down on Tyler's machine anyway — see `TOOLS` discussion in `REFERENCES.md`.)

## Sources
- Cëaroi canon: `project_cearoi_map`, `CEAROI_V3_CONSTANTS.md`, Worldsmith canon sheet (2026-09-16), `CEAROI_WORLD_REFERENCE.md` §3 (illiriac).
- Method: `references/artifexian` (astronomical setting, star/orbit/day-length derivations), `references/worldbuildingpasta` (planetary parameters, exotic-world climate). See `REFERENCES.md` → "L0 / astronomy."
