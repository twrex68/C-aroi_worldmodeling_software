# REFRESHER — Planet & System (Cëaroi / Anas)

> ⚠️ **DO NOT COMMIT CHANGES WITHOUT THE AUTHOR’S CONFIRMATION.** This is locked canon; propose edits and wait for sign-off before altering.


Compact load-in reference. Current reconciled state. Companion narrative: `01_planet_and_system_NARRATIVE.md`.
Numbers trace to `CEAROI_PLANETARY_REFERENCE.md` (rev 7) and `working/L5_STATE.md`.

## Star — Anas
- F3V, 6,706 K, **2.310 L☉**, **1.233 M☉**, 1.126 R☉, age 2.700 Gyr, abs mag 3.90.
- HZ **1.450–2.088 AU**; frost line 7.373 AU.
- **Colour/spectrum:** energy peak 432 nm (blue), but *photon* peak ~547 nm (green); perceived white point ≈ **D65 (Earth daylight)** — CCT 6,706 K vs D65's 6,504. **Looks Earth-white, a shade cooler, NOT violet.** Surface daylight spectrum peaks **blue-green ~500–520 nm** via **Rayleigh scattering** (dense atmosphere + bluer source scatters the deepest violet into the sky); scattering redistributes rather than absorbs → UV budget AND red end intact. (No absorbing haze invoked — Rayleigh alone.) Sky a deeper blue than Earth. Foliage spans green/blue/teal/red/purple (see biology doc) — the one non-Earth-like everyday sight.
- Apparent disc **0.395°** from Cëaroi (Sun is 0.533°).
- UV load: **2× UV-A, 2.3× UV-B** of Sun at equal total flux. Peak clear-sky surface UV ~70–90 W/m² (Earth ~35–40).
- Fast rotator (above Kraft break, no magnetic braking): ~150 km/s, **9.1 h** spin, oblate **3.2%**, pole 278 K hotter than equator, gravity-darkened. Strong dynamo → frequent violent flares, mid-latitude aurorae.
- MS lifetime: naive 5.9 Gyr → **7.4–7.7 Gyr** with rotational mixing (+20–25%) and metal-rich opacity (+5–10%). Age fits comfortably.
- **Origin: r-process event** (neutron-star merger / rare supernova) — single cause of (a) illiriac heavy-element abundance, (b) extended lifetime, (c) exotic chemistry.

## Planet — Cëaroi (Planet-tab block, canon)
- Mass **3.306 M⊕**; radius **1.650 R⊕ = 6,532 mi = 10,512 km**; gravity **1.215 g** (11.92 m/s²).
- Core mass fraction **36%**; density 4.057 g/cm³; escape velocity 15.84 km/s (1.416 v⊕).
- Circumference **41,042 mi**; surface area **536.2 M sq mi** (2.72× Earth); 1° lat = **114.01 mi**.
- Rotation **28 Earth h**, prograde (0.855× Earth rate; β = 0.518× Earth). Axial tilt **21°** (tropics 0–21°, polar circles 69–90°).
- Map frame: 210 cells around globe → 1 cell = **195.4 mi** (legend's "200 mi" is 2.4% optimistic); mapped belt ±51.43°.
- **Retired:** 30-hour day (all rotation-derived figures re-run at 28 h).

## Atmosphere & climate
- Surface pressure **1.15 atm**; density 1.420 kg/m³; N₂/O₂/Ar 77.70/21.25/0.95; CO₂ 965 ppm.
- **O₂ partial pressure 1.17× Earth** (biology leans on this).
- Bond albedo 0.31506; **greenhouse 1.658** (Earth 1.653); insolation **1,361.2 W/m² = 1.000× Earth**; effective T −19.9 °C.
- **Global mean ~14.2 °C** (v3-cascade build 14.35, ~0.15 above target — small residual). Tropical land–sea contrast fixed by joint K_LAND/A refit → **+2.1..+2.6 °C, inside Earth's band** (was +3.6). *Retired: 13.8 °C / greenhouse 2.187 on the fainter F7.4V star.*
- Latitude profile: `T = 24.140 − 22.275s² − 56.801s⁴ + 166.860s⁶ − 212.432s⁸ + 94.599s¹⁰`, s=sin φ. Equator **24.14 °C**, pole **−5.91 °C**, **0 °C isotherm 62.2°**, equator-to-60° drop **23 °C**. *Retired flat profile: equator 20.6, isotherm 73.1°, drop 16 °C.*

## The year (CORRECTED — was stale in legacy docs)
- **616.5 Earth days = 528.4 local days.** Cause of change: star mass rose 1.149→1.233 M☉ on brightening; P ∝ 1/√M → year fell from 638.5 Ed / 547.3 ld. *Any doc still showing 638.5/547.3 is stale.*
- Orbit: 1.52 AU, **e = 0.0167** (Earth's), perihelion at **solar longitude 337.5°** (biased to N winter solstice → north gets mild regime, south gets fierce short perihelion summers that sustain its ice dome).
- Seasons (Earth days): N spring 152.3 / **N summer 158.4 (longest, coolest)** / N autumn 155.9 / **N winter 149.9 (shortest, mildest)**.
- Daylight novelties: refraction 54.5′ + semidiameter 11.8′ → sun centre −1.106° at rise/set; every day ~9 min longer than geometry; midnight-sun band starts **67.9°**, polar night starts **70.1°** (2.2° ring of all-year sun-but-sets); civil twilight 28 min at equator.

## Major moon (rev 7)
- Body (unchanged): **3.2096 lunar masses**, radius 1.312 R_moon (2,279.5 km), density 4.750, gravity 0.309 g, escape 3.72 km/s, albedo 0.16078. Tidally locked to planet; planet NOT locked.
- Orbit (revised): semi-major **508,748 km** (was 448,748), periapsis/apoapsis **478,223 / 539,273 km**, e 0.06, incl 7.15°.
- **Sidereal 22.85 Ed; synodic 23.73 Ed = 20.34 ld; ~26.0 months/yr** (Kepler-derived on canon mass; export's 22.144/22.941 d figures NOT reproduced — distance is input, period derived).
- Apparent diameter **0.484°–0.546°** (mean 0.515°, ≈ real Moon's). Eclipses total throughout (1.23–1.38× Anas's 0.395° disc).
- Roche 24,336 km, Hill 3,235,112 km — unchanged (bulk-property), comfortably satisfied.
- Moonlight ~22% dimmer at given phase (1/d² over +13.4% distance).
- Tides: see oceans doc. Spring ~1.84 m / neap ~1.48 m (option A), 2.4×/5.1× Earth. Distance-driven (e=0.06, +20/−16% swing), NOT phase-driven; near-zero spring–neap cycle; great tides when moon looks biggest.
- Calendar cycles that don't divide: year 528.4 ld / synodic month 20.34 ld / anomalistic (tidal) month ≈22.85 Ed (no precession term modelled; ≥ sidereal). → intercalation dispute + almanac priesthood (story beat).

## System (AU)
Pora 1.00 · Kir's Belt 1.13 · Nairus 1.26 (**now outside HZ**) · **Cëaroi 1.52** · Reza 2.04 (**now inside HZ**, mag −4.75) · Remnant Belt 3.08 (mag −4.94) · Hicar 5.16 (gas giant) · Ora 9.32 · Ninis 45.5 · Debris disk 88.5–107.2.
- **Open:** debris-disk inner edge (88.5 AU) was tied to Ninis at 67.56 AU; Ninis now 45.5 AU, so edge is unsupported — set by Hicar/Ora scattering or primordial truncation, or move it.

## Metaphysical frame
- Magic = illiriac biochemistry, **two distinct mechanisms**: (1) non-sapient *unconscious bio-illiriac loop*; (2) sapient *willed reality-manipulation* (categorically broader). Both fuelled by **actinosome/illirogen** (UV→storable energy; see biology doc).
- Sapient magic rules = **open layer** (costs, limits, access undefined). No cosmology/pantheon/planes invented. Metaphysics = the illiriac system only.

## Open items (this doc)
1. Tectonics-tab gravity for peak ceiling: 1.215 g or retired 1.263 g? If 1.263 → gravity-only ceiling ~26,100 ft, illiriac ~28,710. **Only remaining number-level open item on the physical planet.**
2. Debris-disk inner edge unsupported (Ninis moved).
3. Sapient magic rules — open by design.
4. Peoples/population layer unbuilt.
