# Cëaroi — Layer 0: Planetary & Stellar Reference (rev 7)

> 📚 **AUDIT TRAIL / REFERENCE ONLY.** The current go-forward canon is in `canon_final/`. This document is kept as the detailed derivation record behind it; where the two differ, `canon_final` governs — do not treat a figure here as current without re-checking it there.


**Source of truth:** the Worldsmith tracking sheet, as confirmed by the author 2026-09-06/07; moon orbit revised 2026-09-09 (rev 7, see §5).

**What rev 7 changed.** The moon's own body is untouched — mass, density, radius, surface gravity, escape velocity, albedo, eccentricity and inclination all match rev 6 exactly, confirmed independently below. Only its **semi-major axis moved outward, 448,748 → 508,748 km (+13.4%)**, on the author's newly-supplied data. Consequences, all recomputed on the unchanged Planet-tab block: the month lengthens (synodic 22.144 d export → **23.732 d Kepler-derived canon**, cutting synodic months/year from 32.73 to about **26.0**), the moon's apparent disk shrinks about 11.5% on average (mean angular diameter now lands almost exactly at real Earth-Moon's own apparent size, down from 12% wider), and tides weaken by roughly 30% (§5b). Roche limit and Hill sphere are unaffected by the moon's own orbit changing (they depend on the bodies' bulk properties, not the moon's distance) and remain comfortably satisfied, if anything more so now. Eclipses stay comfortably total at every point in the orbit. *(Note: an earlier draft of this paragraph quoted "about 26.9" months/year, computed against the stale 638.5-day year figure below rather than the 616.5-day year §2/§4 now carry after the sweep noted there — 26.0 is the figure consistent with current canon on both counts.)*

**What rev 6 changed.** New canon: Cëaroi's materials run on **illiriac isotope compounds** — 30% of the planet's total metals, almost exclusively crustal, giving rock strength and weathering resistance beyond terrestrial equivalents and biochemistry that can push past terrestrial ceilings wherever ecological pressure calls for it. The one figure this document carries: illiriac rock strength raises the sustainable peak ceiling **1.10×**, from the gravity-only 25,128 ft (§6) to **27,641 ft** — still under Earth's 29,032 ft Everest, and the modelled maximum of 22,540 ft sits comfortably inside it, 5,101 ft of headroom, so no topography needs redrawing. The full illiriac canon — biology, trees, megafauna, the two modes of the seemingly-magical, and the great-hull seafaring class — is worked through in `CEAROI_WORLD_REFERENCE.md`'s new §3; this document carries only the peak-height number, because that is the planetary constant.

**What rev 5 changed.** Two canon decisions, both load-bearing. First, rotation drops from 30 to **28 Earth hours**. The value first landed at a compromise 28.5 h — at 27 h the Hadley terminus contracts to 20.5°, inside the 21° tropic circle, which would collapse the moist tropical belt, while 28.5 h held the terminus at 21.7°, comfortably outside the tropics. The author has since rounded that to a flat **28.0 h**: having a half hour on the clock created narrative and calendar-legibility problems throughout the setting, and the round number was judged worth the small further climatic cost. That cost is real, if modest — at 28 h the Hadley terminus sits at **21.3°**, only **0.3° poleward of the 21° tropic circle**, against the 0.7° of margin the 28.5 h draft had. The arid subtropical belt's position just outside the tropics is preserved, but only barely: expect the descending branch of the Hadley cell, and the desert margin it drives, to sit almost exactly on the tropic line rather than clearly outside it. This is a narrowing of margin, not a reversal — the belt does not collapse into the tropics the way it would at 27 h — but it is the one place where rounding 28.5 to 28 has a genuine climatic consequence rather than a cosmetic one. Second, orbital eccentricity rises from 0.0067 to **0.0167** (Earth's own value), with **perihelion fixed at solar longitude 337.5°** — 22.5° before the northern vernal equinox. That placement is deliberate, not decorative: the northern hemisphere holds essentially all the livable mid-to-high-latitude land (§4), so biasing perihelion toward the northern winter solstice hands the north the mild regime — longer, cooler summers and shorter, milder winters — while the south inherits short, fierce, perihelion-timed summers, which is exactly the regime that lets its ice dome survive. See the new §4 for the full orbital and seasonal reckoning. Every figure downstream of rotation or eccentricity has been swept through this document and through `CEAROI_WORLD_REFERENCE.md`.

**What rev 4 changed.** Global mean raised to **13.80 °C**, exactly 1.2 °C below Earth, by moving the greenhouse factor 2.156 → 2.187. The two polar sheets have been drawn and measured; see `CEAROI_L5_POLAR_SHEETS.md` for the fit, the rotation search and the proposed orogeny.

**What rev 3 changed.** The sheet carries two incompatible planet stat blocks, and rev 2 adopted the wrong one. The author has confirmed the **Planet-tab block** — mass 3.306 M⊕, radius **1.650 R⊕**, gravity 1.215 g, CMF 36% — and the Moon-tab block (3.851 M⊕, 1.746 R⊕, 1.263 g, CMF 30%) is retired. The block is internally consistent and checks out three ways: g = M/R² gives 1.214, density = M/R³ gives 4.058 g/cm³, and the sheet's own horizon distance of 6.202 km for a 1.83 m observer requires R = 1.650 to within a metre. The planet is therefore **5.5% smaller in every linear dimension and 10.8% smaller in area** than rev 2 had it, and every distance in Layers 1–4 has been rescaled. The moon is also re-specified, and it is farther out and its tides are stronger.

---

## 1. The star — Anas

| Property | Value |
|---|---|
| Class | **F5.6V** *(superseded: F3V)* |
| Mass | **1.220 M☉** *(superseded: 1.233)* |
| Radius | **1.120 R☉** *(superseded: 1.126)* |
| Luminosity | **2.2194 L☉** *(R69, +0.2%; superseded: 2.215, 2.310)* |
| Temperature | **6,658 K** *(superseded: 6,706)* |
| Age | **3.200 Gyr** (naive main sequence 10 × M/L = **5.507 Gyr**; with rotational mixing and metal-rich opacity **6.94–7.57 Gyr**, reproducing the 7.4–7.7 in §1a) *(superseded: 2.700 Gyr / ~5.9)* |
| Habitable zone | **1.419 – 2.044 AU** *(superseded: 1.450 – 2.088)* |
| Frost line | **7.373 AU** |
| Absolute magnitude | 3.90 |

⚠ **THE BRIGHTENING IS RETIRED — R54-1, 2026-09-22.** The paragraph below is preserved as the record of why it was done, and it was sound for the star it addressed: the **F7.4V** star was **25% below** Earth-normal insolation and needed a greenhouse 55 W/m² stronger than Earth's, which flattened the profile until the tropics capped at 23 °C. **That reasoning does not extend to F5.6V, which is only 4% below.** The reef case was re-run at R54-2 on an EBM validated four ways — including reproducing this very F7.4V failure (tropics 22.28 °C) — and the adopted star gives tropics **24.55 °C** and max SST **28.31 °C**, inside the 23–29 reef band. Evidence: `rf1/star_reef_test_20260922_v1/`.

*(Superseded rationale follows.)* **Anas was brightened this revision, on the author's ruling.** The old F7.4V star delivered only
0.754 × Earth's insolation, and the greenhouse factor of 2.187 needed to hold the planet at 13.8 °C
flattened the latitude profile so far that the tropical ocean capped at 23 °C and could not support
reefs. Raising the luminosity to 2.310 L☉ **at the unchanged 1.52 AU orbit** restores Earth-normal
insolation, lets the greenhouse fall to Earth's own value, and steepens the profile — warm tropics,
colder poles, more sea ice. It also gives a hotter, UV-richer star, which is the physical
justification for illiriac isotope chemistry that the F7.4 star never provided.

Two consequences for the system: **Nairus at 1.26 AU now falls outside the habitable zone**, and
**Reza at 2.04 AU falls inside it**.

---

## 1a. Anas spins fast — and that is why it lives long enough

The brightened star raises a fair question: an F3V burns its hydrogen quickly, and the naive
main-sequence lifetime is about **5.9 Gyr** against Anas's stated 2.700 Gyr age. That is workable
but tight. It is also an underestimate, for a reason that is ordinary stellar physics rather than
special pleading.

**Rotational mixing extends the main sequence by 20–25%.** In a rotating star, meridional
circulation and shear instabilities dredge fresh hydrogen from the radiative envelope down into the
convective core and carry helium out of it. The core is refuelled as it burns, and the
hydrogen-burning phase runs longer. Rotating stellar-evolution models return main-sequence
lifetimes a fifth to a quarter longer than non-rotating models of the same mass.

**And Anas is necessarily a fast rotator, because of what it is.** Above roughly 6,200 K — the Kraft
break — stars no longer have the deep convective envelopes that drive magnetic braking, so they
never spin down. They keep their birth angular momentum for their whole lives. Observed F0–F5
dwarfs typically show equatorial velocities of **100–150 km/s** where the Sun manages 2. A
*slowly*-rotating F3V would be the anomaly needing explanation; a fast one is the prediction.

Taking Anas at **150 km/s**, a third of its 457 km/s break-up speed:

| | value |
|---|---|
| Equatorial velocity | 150 km/s (Sun: 2) |
| Rotation period | **9.1 hours** (Sun: 25 days) |
| Oblateness | **3.2%** — equatorial radius exceeds polar by that much |
| Pole-to-equator temperature difference | **278 K** — the poles are hotter and brighter |
| Main-sequence lifetime | **~7.4 Gyr** with mixing, from 5.9 without |

**Composition adds the rest.** Lifetime scales as fuel over burn rate, M/L. A metal-rich star has
higher opacity and so reaches a given luminosity at *higher* mass — and since Cëaroi only cares
about the luminosity, a metal-rich Anas carries more fuel for the same output. Worth another
**5–10%**, taking the total to roughly **7.4–7.7 Gyr**, or **25–30% above the naive figure**.

**One origin explains three things.** If Anas formed from gas enriched by a nearby r-process event —
a neutron-star merger, or a rare supernova — then the same history accounts for the anomalous
heavy-element abundance that puts illiriac isotopes in a planetary crust at 30% of total metals, the
modified opacity that lengthens the star's life, and a formation environment exotic enough to
justify chemistry Earth does not have. The star's longevity, its spectrum and illirium's existence
stop being three separate assumptions and become one.

*Open: the 5.9 Gyr figure in §1 is the un-mixed value. If the mixing and composition arguments are
taken as canon, the ceiling is 7.4–7.7 Gyr and the age of 2.700 Gyr sits comfortably inside it.*

---

## 2. Cëaroi — the Planet-tab block, canon

| Property | Value |
|---|---|
| Mass | **3.261 M⊕** *(superseded: 3.306)* |
| Core mass fraction | **36%** |
| Density | **4.000 g/cm³** *(superseded: 4.057)* |
| Radius | **1.650 R⊕** = **10,512.07 km** = **6,531.9 mi** *(superseded: "10,512 km = 6,532 mi"; the 6,530 mi rounding in the constants doc caused debt D3)* |
| Surface gravity | **1.198 g** (11.751 m/s²) *(superseded: 1.215 / 11.92)* |
| Escape velocity | **1.406 v⊕ (15.73 km/s)** *(superseded: 1.416 / 15.84)* |
| Circumference | **41,041 mi** |
| Surface area | **536.2 M sq mi** (2.72 × Earth) |
| 1° of latitude | **114.003 mi** |
| Axial tilt | **24°** *(superseded: 21°)* |
| Tropics | 0–21° N/S |
| Polar circles | 69–90° N/S |
| Rotation | 28 Earth hours, prograde |
| Equatorial flattening | 1/233 |
| Orbit | 1.52 AU, e = 0.0167, perihelion at solar longitude 337.5° |
| Orbital period | **616.5 Earth days = 528.4 local days** |
| Horizon from 1.83 m | 6.202 km |

**Map frame.** The two sheets tile the globe as 90 + 120 = 210 cells, so **1 cell = 195.4 mi** and the mapped belt runs to **±51.43°**. The chart's printed "200 miles" is the in-world round number and is 2.4% optimistic — which is a *better* fit than the old radius gave, and exactly the kind of small error an age-of-sail survey would carry.

**The 36% core is not a footnote.** A third again more iron than Earth by mass fraction, in a body 3.3 Earth masses, means a substantially larger liquid-iron dynamo. Expect a magnetic field well above Earth's: aurorae routinely visible into the mid-latitudes rather than only near the poles, better atmospheric retention across 2.7 Gyr (which is part of why a 1.15 atm atmosphere survives on a young planet), and a lodestone compass that works crisply — a real advantage for the age-of-sail navigators who drew your chart.

---

## 3. Atmosphere and climate

| Property | Value |
|---|---|
| Surface pressure | 1.15 atm (116.5 kPa) |
| Nitrogen / Oxygen / Argon | **77.7435% / 21.25% / 0.95%** (with CO₂ 0.0565%, summing to exactly 100%) |
| CO₂ | **565 ppm** *(superseded: 965)* |
| Atmospheric density | 1.420 kg/m³ |
| Bond albedo | **0.31** — an AUTHORED SCENARIO INPUT (R53-4), declared not fitted; the cascade also computes its own and reports both. *(superseded: 0.31506.)* Expect the realized value to FALL — 0.31506 was solved with a Polnaria three times larger. |
| **Greenhouse** | **1.065 × Earth's — LOCKED (R69)**, the multiple applying to Earth's greenhouse **temperature increment (≈33.4 K)**, NOT a flux ratio. Design global mean **14.40 °C** = airless −21.17 °C (at 2.2194 L☉) + 35.57 K. *Superseded: **1.05** / 13.77 °C (R55-1); the **1.15** on the planet tab (a tune; the tab's own 286 K follows from 1.05, not 1.15), and **"1.658 — Earth's is 1.653"**, a flux ratio amounting to 1.003× Earth.* |
| Insolation | **1,361.2 W/m² = 1.000 × Earth** |
| Effective temperature | **−19.9 °C** |
| **Global mean surface** | **287.35 K = 14.20 °C** — 0.7 °C below Earth |
| Circulation cells | 3 per hemisphere (0–30, 30–60, 60–90) |

**Global mean is 14.20 °C — 0.7 °C below Earth — on the brightened star.** Restoring 1.000 × Earth insolation let the greenhouse factor fall to Earth's own value (1.658) and *steepened* the latitude profile rather than flattening it: warm tropics, genuinely cold poles, real sea ice. This is the opposite of the pre-brightening regime, whose flat profile capped the tropical ocean at 23 °C and could not support reefs.

*(History: rev 2 tuned to 14.3 °C; rev 3 adopted the sheet's own pair at 12.79 °C; rev 4 set 13.80 °C on a greenhouse of 2.187, on the F7.4V star; the star was then brightened to F3V, which is the current regime — 14.20 °C at greenhouse 1.658. The old 13.80 °C / 2.187 pairing is retired.)*

**Latitudinal profile** (energy-balance model, validated against Earth — it returns Earth's 14.9 °C mean, 23.6 °C equator and 65° zero isotherm correctly):

`T = 24.140 − 22.275 sin²φ − 56.801 sin⁴φ + 166.860 sin⁶φ − 212.432 sin⁸φ + 94.599 sin¹⁰φ`

Equator **24.14 °C**, pole **−5.91 °C**, 0 °C isotherm at **62.2°** (was 20.62 / −2.53 / 73.1). The higher order is needed because the profile is now steep in mid-latitudes and flat at both ends; a two-term fit missed the pole by a full degree.

| Lat | 0° | 10° | 20° | 21° | 30° | 40° | 50° | 60° | 69° | 80° | 90° |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Annual mean °C | 24.1 | 23.2 | 20.6 | 20.3 | 16.9 | 12.0 | 6.6 | 1.1 | −3.2 | −5.6 | −5.9 |

**0 °C isotherm at 62.2°; −2 °C at ~72°.** The brightened star's steeper profile pulls the freezing line ~11° equatorward of the old flat-profile figure (73.1°), which is what gives the planet a real polar zone with sea ice rather than temperate polar-continent rims. The equator-to-60° drop is now **23.0 °C** (was 16 on the flat profile), close to Earth's 26.

**Sea ice.** The drawn winter maximum reaches 39.9–46.3°N and 41.0–48.3°S. Against the current **62.2° annual zero isotherm** that is an offset of about 16–22°, close to Earth's 20° (Okhotsk ice at 45°N against a 65°N zero isotherm) — a comfortably Earth-like sea-ice margin, where the old flat-profile 73.1° isotherm had forced an implausibly wide 27° offset. **The drawn northern sheet closes every latitude circle from 52° to 75°N, which abolishes the northern circumpolar current** and makes the two hemispheres behave differently. See `CEAROI_L5_POLAR_SHEETS.md`.

**Extremes.** Tropical continental daily maxima ~36–39 °C, touching 39 °C in the warmest months. Desert peaks 45–49 °C. Those come from dry ground, subtropical subsidence and the **14.17-hour daylight** of a 28-hour day, not from a warm mean. The faster rotation itself trims these slightly against the old 30-hour figures: a shorter day cuts the diurnal temperature range by about 3.4% and pulls desert afternoon peaks down roughly 1 °C.

**Vertical structure.** Dry adiabatic lapse rate is g/cp = **11.9 K/km** against Earth's 9.8, so the environmental lapse runs about **7.9 K/km** (Earth 6.5): mountains get cold faster with height here, and snow lines sit lower than the latitude alone suggests. Scale height is ~6.87 km against Earth's 8.4, so pressure falls off faster — but it starts from 1.15 atm, so the two effects nearly cancel. Air pressure equals Earth sea level at **3,150 ft**, and Earth's half-atmosphere altitude limit (≈18,050 ft) sits at **18,770 ft** here. Altitude sickness behaves almost exactly as it does on Earth.

---

## 4. The year — orbit, seasons and daylight

| Property | Value |
|---|---|
| Semi-major axis | 1.52 AU |
| Eccentricity | **0.0167** (Earth's value) |
| Orbital period | **616.5 Earth days = 528.4 local days** |
| Obliquity | 21° |
| Perihelion | solar longitude **337.5°** — 22.5° before N vernal equinox |
| Perihelion distance / insolation | 1.4946 AU / **1,061.9 W/m²** |
| Aphelion distance / insolation | 1.5454 AU / **993.3 W/m²** |
| Insolation swing, perihelion–aphelion | **6.9%** (Earth's is also 6.9%) |
| Radiative-equilibrium temperature swing | 4.82 K |

Cëaroi's orbit is now, by design, exactly as eccentric as Earth's. The 6.9% insolation swing between perihelion and aphelion matches Earth's own perihelion-to-aphelion swing almost exactly, which is not a coincidence — the author chose Earth's e on purpose so that the *shape* of the seasonal forcing would already be a known, livable quantity, and put the interesting decision entirely into *where* perihelion falls. The 4.82 K swing this implies at radiative equilibrium is a top-of-atmosphere number; a 73%-ocean world with the thermal inertia Cëaroi has damps that heavily in practice, and the felt effect on surface temperature is much smaller than 4.82 K.

**Why perihelion sits at 337.5°.** The northern hemisphere carries the overwhelming majority of Cëaroi's livable land — 70.5 M sq mi against the south's 57.7 M sq mi — and almost all of the mid-to-high-latitude livable land in particular: 8.23 M sq mi between 45° and 69°N against a mere 0.57 M sq mi in the equivalent southern band. A planet whose north holds fourteen times the temperate and subpolar land of its south cannot afford a southern-favoring seasonal cycle without wasting most of its habitable area on the harsher regime. Placing perihelion near an equinox — rather than near a solstice — keeps the four seasons close to equal in length, which is the conservative choice; biasing it 22.5° toward the northern winter solstice then tips the *severity*, not the length, toward the south. The north gets the mild regime: summers 3.0% dimmer than the mean and the longest season of the four; winters 3.2% brighter than the mean and the shortest. The south gets the opposite — summer arriving at or near perihelion, short and intense, which is precisely the regime Antarctica endures on Earth and is why the southern ice dome (§3) is credible rather than borrowed. The tradeoff is real: expect violent southern summer melt seasons and large meltwater pulses timed to perihelion.

This is a tunable knob, not a law of physics. Moving perihelion toward 270° (the northern winter solstice itself) would make northern winters shorter and milder still, at the cost of stretching northern summer further and pushing the southern extremes higher; moving it toward 90° or 180° would hand the mild regime to the south, which has almost no mid-latitude land to spend it on, and is why that direction was rejected; moving it to 0° or close to an equinox exactly would flatten the north/south asymmetry toward nothing, symmetric seasons in both hemispheres, at the cost of losing the argument above entirely. 337.5° is the point the author picked to maximize the benefit to the hemisphere that has land to benefit from it.

**Season lengths** (solar-longitude quarters, e = 0.0167, perihelion at 337.5°):

| Season | Earth days | Local days |
|---|---|---|
| N spring | 152.32 | 130.56 |
| **N summer** (longest) | **158.44** | 135.80 |
| N autumn | 155.87 | 133.60 |
| **N winter** (shortest) | **149.87** | 128.46 |
| Total | 616.50 | 528.42 |

*(These lengths are shorter than earlier drafts because the year itself shortened: when Anas was brightened its mass rose 1.149 → 1.233 M☉, and orbital period goes as 1/√M at the unchanged 1.52 AU, so the year fell 638.5 → 616.5 Earth days. Season **shape** — the 337.5° perihelion bias — is unchanged.)*

The spread between longest and shortest season is 8.57 Earth days, 1.4% of the year. Earth's equivalent spread is 4.66 days on a year less than two-thirds as long, so proportionally the two worlds are close in seasonal asymmetry — Cëaroi is not an outlier here, it simply runs the same shape of clock more slowly. The pattern that matters is that **northern summer is both the longest and the coolest season, and northern winter is both the shortest and the mildest.** That combination — long, temperate summers and short, gentle winters — is the northern hemisphere's whole climatic character in one sentence, and it is the mirror image south of the equator: short, hot summers and long, cold winters.

**Daylight by latitude**, hours per 28 h local day, at the two solstices and the equinox:

| Latitude | N summer solstice | Equinox | N winter solstice | Annual swing | Equinox slew (min/local day) |
|---|---|---|---|---|---|
| 0.0° | 14.18 h | 14.17 h | 14.18 h | 0.00 h | 0.0 |
| 10.0° | 14.79 h | 14.17 h | 13.58 h | 1.21 h | 0.4 |
| 21.0° | 15.52 h | 14.18 h | 12.88 h | 2.64 h | 0.9 |
| 30.0° | 16.21 h | 14.20 h | 12.23 h | 3.98 h | 1.3 |
| 40.0° | 17.18 h | 14.22 h | 11.33 h | 5.85 h | 1.9 |
| 50.0° | 18.56 h | 14.27 h | 10.08 h | 8.48 h | 2.7 |
| 60.0° | 20.99 h | 14.34 h | 8.00 h | 12.99 h | 3.9 |
| 65.0° | 23.44 h | 14.41 h | 6.11 h | 17.34 h | 4.8 |
| ~~67.9°~~ | 28.00 h | 14.46 h | 4.21 h | 23.79 h | 5.5 |
| ~~70.1°~~ | 28.00 h | 14.51 h | 0.23 h | 27.77 h | 6.2 |

⚠ **The two struck rows are 21°-derived band starts, superseded by D05 (2026-09-22): the midnight-sun band now begins at 64.9° and polar night at 67.1°.** The remaining rows are ordinary latitudes and stand. The daylight columns at the NEW band latitudes have not been recomputed — flagged, not silently rescaled.
| 75.0° | 28.00 h | 14.67 h | 0.00 h | 28.00 h | 8.4 |
| 80.0° | 28.00 h | 14.99 h | 0.00 h | 28.00 h | 12.8 |
| 90.0° | 28.00 h | 28.00 h | 0.00 h | 28.00 h | 0.0 |

**Refraction makes every day longer than geometry says, and this is a genuinely novel finding.** Cëaroi's atmosphere is 1.15 atm at the surface with a 6.87 km scale height on a 1.650 R⊕ globe — a shallower, denser blanket over a bigger planet — so horizontal refraction bends light by **54.5 arcmin**, against Earth's 34. Anas itself is smaller in the sky than our Sun despite being a hotter, more luminous star, because it sits farther off: at 1.52 AU it subtends only 0.395° (Earth's Sun: 0.533°), contributing 11.8 arcmin of semidiameter. The two effects stack: sunrise and sunset occur with the sun's true center **1.106° below the geometric horizon**, against Earth's 0.833°. That has three consequences. Every day runs about 9 minutes longer than the geometric daylight tables above would suggest. The midnight-sun band begins at **64.9°** rather than the geometric 66°, while polar night does not begin until **67.1°** — a 2.21°-wide ring of latitude where the sun rises on every day of the year but never fails to set even at midwinter. *(**D05 re-derived at 24° obliquity, 2026-09-22**; superseded: 67.9° / 70.1°, which were 21°-derived. Both bands moved equatorward by exactly the 3° change in tilt; the ring's width is set by refraction alone and did not move. Evidence: `rf1/polar_bands_20260922_v1/`.)* And the sun crosses the horizon more slowly here, at **12.86°/h**, giving **28 minutes of civil twilight at the equator** against Earth's 24 — dusk and dawn both last visibly longer.

**Polar day and polar night**, by latitude (Earth days, then local days):

| Latitude | Midnight sun | Polar night |
|---|---|---|
| ~~67.9°~~ | 4.7 Ed = 4.1 ld | 0.0 Ed = 0.0 ld |
| ~~70.1°~~ | 93.3 Ed = 79.9 ld | 0.0 Ed = 0.0 ld |
| **64.9°** *(new band start)* | 0.0 Ed | 0.0 Ed |
| **67.1°** *(new polar-night start)* | **84.2 Ed** | 0.0 Ed |
| **70.0°** | **129.8 Ed** | **94.2 Ed** |
| 72.0° | 128.5 Ed = 110.2 ld | 84.2 Ed = 72.1 ld |
| 75.0° | 171.9 Ed = 147.3 ld | 137.6 Ed = 118.0 ld |
| 80.0° | 230.9 Ed = 197.9 ld | 201.7 Ed = 172.9 ld |
| 85.0° | 283.0 Ed = 242.6 ld | 255.5 Ed = 219.0 ld |
| 90.0° | 332.8 Ed = 285.3 ld | 305.7 Ed = 262.0 ld |

**What this means for people.** The north's long, cool summers and short, mild winters make for a broad effective growing season across the temperate belt that has almost all of the mid-latitude land to use it on; the south's short, fierce, perihelion-timed summers and long cold winters push its agricultural calendar into a much narrower and more urgent window, on the little temperate land it has. Any calendar has three cycles to reconcile, not one: the **528.4-local-day** year itself, the **~26.0** synodic months of **20.34 local days** each (§5a), and a tidal — anomalistic — month of yet another length again (§5b). None of the three divides evenly into either of the others, which is exactly the kind of mismatch that gives a worldbuilder a standing intercalation dispute and a priesthood with a reason to own the almanac, rather than a solved problem.

---

## 5. The major moon

**Physical block: confirmed, and it checks out exactly — and it is untouched by rev 7.** Density recomputes to 4.750 g/cm³ against the stated 4.75, gravity to 0.3086 g against 0.309, escape velocity to 3.715 km/s against 3.723. Nothing to question, and none of it changed this revision.

| Property | Value |
|---|---|
| Mass | 3.2096 lunar masses (2.3565 × 10²³ kg) |
| Radius | 1.312 R_moon (2,279.5 km) |
| Density | 4.750 g/cm³ |
| Surface gravity | 0.309 g |
| Escape velocity | 3.72 km/s |
| Albedo | 0.16078 |
| **Semi-major axis** | **508,748 km** (rev 7; was 448,748 km) |
| **Periapsis / apoapsis** | **478,223 / 539,273 km** (rev 7; was 421,823 / 475,673 km) |
| Eccentricity | 0.06 (unchanged) |
| Inclination | 7.15°, prograde (unchanged) |
| Rotation | tidally locked to the planet |

### 5a. Rev 7 — the orbit moved out, on the author's newly-supplied data

The author supplied a fresh Worldsmith export with the moon's semi-major axis at 508,748 km — 13.4% farther out than the 448,748 km on file. The physical-body block above is identical between the two exports, so this is purely an orbit change, not a new moon.

**Same resolution as rev 6 §5a, and for the same reason: the distance is the input, the period is derived.** The export's own period figures (22.144 d sidereal / 22.941 d synodic) don't reproduce on the canon Planet-tab mass (3.306 M⊕) — Kepler's third law on the stated distance and canon mass gives **22.852 d sidereal**, about 3% off the export's figure, the same size and direction of mismatch rev 6 found and resolved by trusting the distance and recomputing the period. Applying that same rule here:

| | Value |
|---|---|
| Semi-major axis | **508,748 km** (as supplied) |
| **Sidereal period** | **22.852 Earth days** (Kepler-derived on the canon block; export's own figure was 22.144 d) |
| **Synodic period** | **23.732 Earth days = 20.34 local days** |
| **Months per year** | **~26.0** (was 32.73) |

**Roche limit and Hill sphere are unchanged** — 24,336 km and 3,235,112 km respectively, both bulk-property figures independent of the moon's own orbit. The new periapsis (478,223 km) sits at **19.65× the Roche limit**; the new apoapsis (539,273 km) sits at **16.7% of the Hill radius** (was 14.7%) — comfortably stable either way, and if anything more so now.

**The lunar day barely moves.** The interval between successive lunar transits (the "lunar day," what paces the tides against the 28-hour clock) shifts only slightly, to about **29.5 h**, so the two daily high tides arrive roughly every **14.75 h**. This is a small effect and does not change the qualitative tidal picture in §7/§8 of `CEAROI_WORLD_REFERENCE.md`.

**Apparent size shrinks, and lands almost exactly on real Earth-Moon's own.** Angular diameter now ranges **0.484° (apoapsis) to 0.546° (periapsis)**, mean 0.515° — down from the old 0.582° mean (12% wider than our Moon) to within half a percent of our Moon's own 0.518° mean apparent size. **Eclipses remain comfortably total throughout the orbit regardless** — the moon subtends 1.23× to 1.38× Anas's 0.395° disc at every point in the cycle, never a near thing.

**Moonlight on the ground dims by about 22%** at a given phase (the moon's own reflected luminosity is unchanged — same albedo, same cross-section, same stellar flux at the system — but that light is now spread to a farther point, so received flux falls as 1/d² for the +13.4% distance). A minor, easily-missed consequence, but a real one: night is a little darker under this moon than it was.

### 5b. Tides — recomputed on the same formula as rev 6, not on the export's raw output

**The export's absolute tide figures (spring 2.808 m / neap 2.256 m) do not reconcile with rev 6's equilibrium-tide formula scaled to the new distance, and this is the same unresolved convention gap rev 6 already flagged for the previous distance** ("its absolute convention differs from the standard equilibrium formula by a constant I cannot identify"). Per the author's instruction, this revision keeps using the document's own consistent formula rather than the export's raw numbers, exactly as rev 6 did:

| | Cëaroi (A), rev 7 | Cëaroi (B), rev 7 | Cëaroi (A), rev 6 | Earth |
|---|---|---|---|---|
| Lunar equilibrium tide | **1.107 m** | **1.288 m** | 1.613 m | 0.357 m |
| Solar tide | 0.120 m (unchanged — depends on the Anas–Cëaroi distance, not the moon's) | 0.120 m | 0.120 m | 0.164 m |
| **Solar as a fraction of lunar** | **10.8%** | 9.3% | 7.5% | **46%** |
| Spring range | **1.84 m** | **2.12 m** | 2.60 m | 0.78 m |
| Neap range | **1.48 m** | **1.76 m** | 2.24 m | 0.29 m |
| **Spring ÷ neap** | **1.24×** | 1.21× | 1.16× | **2.70×** |

Against Earth: **spring tides 2.4× and neap tides 5.1×** on option A (2.7× and 6.1× on B) — weaker than rev 6's 3.3×/7.7×, but still a materially bigger tide than Earth's, and still governed by the same qualitative picture:

**The tide still barely varies with lunar phase, and this did not change.** Solar tide's share of the total actually rose slightly (7.5%→10.8%) as the lunar contribution weakened, but it is still far short of Earth's 46% — spring and neap differ by 21–24% here against Earth's 170%. **Cëaroi still has no meaningful spring–neap cycle.**

**Distance still dominates, and the swing is identical in percentage terms** — it is set by eccentricity alone (e = 0.06, unchanged), so the tide still runs **+20% to −16% about the mean** (43% total swing) across the anomalistic cycle, still bigger than the phase-driven swing, and the harbour-master folk-inversion still holds exactly as stated in rev 6: **the great tides come when the moon looks biggest, not when it is full or new.**

**Net effect on the seafaring/harbour canon in `CEAROI_WORLD_REFERENCE.md` §7–§8:** real, but moderate — call it roughly a 30% reduction in ordinary tidal range, not a change of kind. The qualitative picture (drying harbours as the norm, tidal docks as early technology, no spring–neap cycle, distance-driven tides, tidal mills, tidal bores and races) all survive; only the specific range figures there (currently keyed to rev 6's 2.60–3.00 m spring / 10–13 ft coastal range) want a refresh to roughly **1.8–2.1 m spring / 7–9 ft ordinary coastal range** once that document is next touched. This is tracked in the reconciled ocean/climate document produced alongside this revision.

**For the calendar rebuild.** The year now holds **~26.0 synodic months** (was 32.73) of **20.34 local days** each (was 16.72), on the corrected 528.4-local-day year. The tidal (anomalistic) month is taken as **≈ the 22.85-day sidereal period** (this model carries no apsidal precession; on Earth the anomalistic month runs slightly longer than sidereal, so treat that as a lower bound), against the **23.73-day** synodic (phase) month. The two remain different lengths, so the standing intercalation-dispute/priesthood-almanac story beat from rev 6 survives unchanged, just with new numbers to argue about: a calendar built on phases drifts against the tides.

---

## 6. Relief scale — from the Tectonics tab

| Property | Value |
|---|---|
| Maximum sustainable peak, gravity alone | 7,659 m = 25,128 ft |
| **Maximum sustainable peak, with illiriac (×1.10)** | 8,425 m = **27,641 ft** |
| Abyssal plain | 6,400 m = **21,000 ft** below sea level |
| Mid-ocean ridge crest | 2,150 m above the abyssal floor |
| Ocean depth vs crust age | 2,150 m at the ridge → 6,400 m by ~600 Myr |
| Erosion rate, inactive ranges | 5 m/Myr |

**Illiriac raises the ceiling, and it is still below Everest.** Gravity alone caps a sustainable peak at 25,128 ft; illiriac minerals make rock stronger and more weathering-resistant, and the author's ruling is that this buys peaks about **1.10×** higher — 25,128 × 1.10 = **27,641 ft**. That is still short of Earth's 29,032 ft Everest, so Cëaroi's mountains remain modestly lower than Earth's despite the planet being far larger — illiriac narrows the gap without closing it. See `CEAROI_WORLD_REFERENCE.md` §3 for the full illiriac canon and its downstream consequences.

*Check worth making:* the gravity-only figure above also scales as 1/g. If the Tectonics tab computed 25,128 ft at the now-retired 1.263 g, the true gravity-only ceiling at 1.215 g is about 26,100 ft, which the illiriac ×1.10 factor would carry to about 28,710 ft — still under Everest either way. (The 25,199 ft figure once cited here was a stale variant of this same 25,128 ft ceiling, not a separate render maximum. The modelled maximum is **22,540 ft** — the 21,222 ft figure that circulated before the polar rebuild is superseded — 5,101 ft inside the 27,641 ft illiriac ceiling; see `CEAROI_WORLD_REFERENCE.md` §2.) It is still worth confirming which gravity the Tectonics tab used.

---

## 7. The system

| Body | Distance | Note |
|---|---|---|
| Pora | 1.00 AU | |
| Kir's Belt | 1.13 AU | |
| Nairus | 1.26 AU | |
| **Cëaroi** | **1.52 AU** | |
| Reza | 2.04 AU | mag −4.75, brighter than Venus |
| The Remnant Belt | 3.08 AU | mag −4.94, the brightest thing in the night sky after the moon |
| **Hicar** | **5.16 AU** | **smaller gas giant** — named this revision |
| Ora | 9.32 AU | naked-eye at −1.17 |
| **Ninis** | **45.5 AU** | fixed this revision |
| Debris disk | 88.5 – 107.2 AU | |

**One consequence to flag.** The debris-disk resonance arithmetic in the sheet was built on Ninis at 67.56 AU. At 45.5 AU the mean-motion resonances move inward substantially, so the disk's inner edge at 88.5 AU no longer follows from Ninis in the way the sheet assumed. Either the disk edge is set by something else — Hicar and Ora scattering, or a primordial truncation — or the disk's inner radius should move. Not urgent, but it is now an unsupported number rather than a derived one.

---

## 8. Open items

1. **Which gravity did the Tectonics tab use** for the 25,128 ft peak ceiling — 1.215 or the retired 1.263? See §6. Given that the Moon tab is now proven to run on the retired block, the Tectonics tab probably does too, in which case the true gravity-only ceiling is ~26,100 ft, which the illiriac ×1.10 factor would carry to ~28,710 ft. **This is the one remaining number-level open item on the physical planet.**
2. **The tidal (anomalistic) month's absolute length** is taken as ≈ the sidereal period (22.85 Earth days), since this model carries no apsidal-precession term; on Earth the anomalistic month runs slightly longer than sidereal for that reason, so treat 22.85 d as a lower bound. It remains a different length from the 23.73-day synodic (phase) month either way, which is all the calendar/almanac story beat needs.
3. **Population tab** is still stale — deferred to the peoples/cultures layer.

*Closed in rev 7:* the moon's distance-vs-month conflict (resolved by adopting the supplied 508,748 km distance and Kepler-deriving the 23.732-day synodic month, §5a); the calendar rebuild (now runs on **528.4 local days**, **~26.0 synodic months of 20.34 local days**, §4/§5b); and the **stale year** — the brightened star's higher mass shortened the year 638.5 → **616.5 Earth days**, now swept through §2, §4 and the season table.

*Closed this revision: "3.881" is the retired Moon-tab planet mass (3.851; the period requires 3.848), not a new figure — see §5a. Also closed: the three modelled-maximum peak figures previously in circulation are reconciled — 25,199 ft (§6) was a stale variant of the 25,128 ft gravity-only ceiling, 21,222 ft (`CEAROI_WORLD_REFERENCE.md` §2) was the modelled maximum before the polar rebuild and is superseded, and 22,540 ft is the current modelled maximum, 5,101 ft inside the 27,641 ft illiriac ceiling. No conflict, nothing to redraw.*

---

*Constants feed Layers 1–11. Climate validated with a latitudinal energy-balance model checked against Earth. Radius independently confirmed against the sheet's own horizon-distance figure.*
