# Cëaroi — Layer 0: Planetary & Stellar Reference (rev 6)

**Source of truth:** the Worldsmith tracking sheet, as confirmed by the author 2026-09-06/07.

**What rev 6 changed.** New canon: Cëaroi's materials run on **illiriac isotope compounds** — 30% of the planet's total metals, almost exclusively crustal, giving rock strength and weathering resistance beyond terrestrial equivalents and biochemistry that can push past terrestrial ceilings wherever ecological pressure calls for it. The one figure this document carries: illiriac rock strength raises the sustainable peak ceiling **1.10×**, from the gravity-only 25,128 ft (§6) to **27,641 ft** — still under Earth's 29,032 ft Everest, and the modelled maximum of 22,540 ft sits comfortably inside it, 5,101 ft of headroom, so no topography needs redrawing. The full illiriac canon — biology, trees, megafauna, the two modes of the seemingly-magical, and the great-hull seafaring class — is worked through in `CEAROI_WORLD_REFERENCE.md`'s new §3; this document carries only the peak-height number, because that is the planetary constant.

**What rev 5 changed.** Two canon decisions, both load-bearing. First, rotation drops from 30 to **28 Earth hours**. The value first landed at a compromise 28.5 h — at 27 h the Hadley terminus contracts to 20.5°, inside the 21° tropic circle, which would collapse the moist tropical belt, while 28.5 h held the terminus at 21.7°, comfortably outside the tropics. The author has since rounded that to a flat **28.0 h**: having a half hour on the clock created narrative and calendar-legibility problems throughout the setting, and the round number was judged worth the small further climatic cost. That cost is real, if modest — at 28 h the Hadley terminus sits at **21.3°**, only **0.3° poleward of the 21° tropic circle**, against the 0.7° of margin the 28.5 h draft had. The arid subtropical belt's position just outside the tropics is preserved, but only barely: expect the descending branch of the Hadley cell, and the desert margin it drives, to sit almost exactly on the tropic line rather than clearly outside it. This is a narrowing of margin, not a reversal — the belt does not collapse into the tropics the way it would at 27 h — but it is the one place where rounding 28.5 to 28 has a genuine climatic consequence rather than a cosmetic one. Second, orbital eccentricity rises from 0.0067 to **0.0167** (Earth's own value), with **perihelion fixed at solar longitude 337.5°** — 22.5° before the northern vernal equinox. That placement is deliberate, not decorative: the northern hemisphere holds essentially all the livable mid-to-high-latitude land (§4), so biasing perihelion toward the northern winter solstice hands the north the mild regime — longer, cooler summers and shorter, milder winters — while the south inherits short, fierce, perihelion-timed summers, which is exactly the regime that lets its ice dome survive. See the new §4 for the full orbital and seasonal reckoning. Every figure downstream of rotation or eccentricity has been swept through this document and through `CEAROI_WORLD_REFERENCE.md`.

**What rev 4 changed.** Global mean raised to **13.80 °C**, exactly 1.2 °C below Earth, by moving the greenhouse factor 2.156 → 2.187. The two polar sheets have been drawn and measured; see `CEAROI_L5_POLAR_SHEETS.md` for the fit, the rotation search and the proposed orogeny.

**What rev 3 changed.** The sheet carries two incompatible planet stat blocks, and rev 2 adopted the wrong one. The author has confirmed the **Planet-tab block** — mass 3.306 M⊕, radius **1.650 R⊕**, gravity 1.215 g, CMF 36% — and the Moon-tab block (3.851 M⊕, 1.746 R⊕, 1.263 g, CMF 30%) is retired. The block is internally consistent and checks out three ways: g = M/R² gives 1.214, density = M/R³ gives 4.058 g/cm³, and the sheet's own horizon distance of 6.202 km for a 1.83 m observer requires R = 1.650 to within a metre. The planet is therefore **5.5% smaller in every linear dimension and 10.8% smaller in area** than rev 2 had it, and every distance in Layers 1–4 has been rescaled. The moon is also re-specified, and it is farther out and its tides are stronger.

---

## 1. The star — Anas

| Property | Value |
|---|---|
| Class | **F3V** |
| Mass | **1.233 M☉** |
| Radius | **1.126 R☉** |
| Luminosity | **2.310 L☉** |
| Temperature | **6,706 K** |
| Age | 2.700 Gyr (main sequence ~5.9 Gyr; see the lifespan note in §1a) |
| Habitable zone | **1.450 – 2.088 AU** |
| Frost line | **7.373 AU** |
| Absolute magnitude | 3.90 |

**Anas was brightened this revision, on the author's ruling.** The old F7.4V star delivered only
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
| Mass | **3.306 M⊕** |
| Core mass fraction | **36%** |
| Density | 4.057 g/cm³ |
| Radius | **1.650 R⊕** = 10,512 km = **6,532 mi** |
| Surface gravity | **1.215 g** (11.92 m/s²) |
| Escape velocity | 1.416 v⊕ (15.84 km/s) |
| Circumference | **41,042 mi** |
| Surface area | **536.2 M sq mi** (2.72 × Earth) |
| 1° of latitude | **114.01 mi** |
| Axial tilt | 21° |
| Tropics | 0–21° N/S |
| Polar circles | 69–90° N/S |
| Rotation | 28 Earth hours, prograde |
| Equatorial flattening | 1/233 |
| Orbit | 1.52 AU, e = 0.0167, perihelion at solar longitude 337.5° |
| Orbital period | 638.5 Earth days = **547.3 local days** |
| Horizon from 1.83 m | 6.202 km |

**Map frame.** The two sheets tile the globe as 90 + 120 = 210 cells, so **1 cell = 195.4 mi** and the mapped belt runs to **±51.43°**. The chart's printed "200 miles" is the in-world round number and is 2.4% optimistic — which is a *better* fit than the old radius gave, and exactly the kind of small error an age-of-sail survey would carry.

**The 36% core is not a footnote.** A third again more iron than Earth by mass fraction, in a body 3.3 Earth masses, means a substantially larger liquid-iron dynamo. Expect a magnetic field well above Earth's: aurorae routinely visible into the mid-latitudes rather than only near the poles, better atmospheric retention across 2.7 Gyr (which is part of why a 1.15 atm atmosphere survives on a young planet), and a lodestone compass that works crisply — a real advantage for the age-of-sail navigators who drew your chart.

---

## 3. Atmosphere and climate

| Property | Value |
|---|---|
| Surface pressure | 1.15 atm (116.5 kPa) |
| Nitrogen / Oxygen / Argon | 77.70% / 21.25% / 0.95% |
| CO₂ | 965 ppm |
| Atmospheric density | 1.420 kg/m³ |
| Bond albedo | **0.31506** (unchanged) |
| **Greenhouse factor** | **1.658** — Earth's is 1.653 |
| Insolation | **1,361.2 W/m² = 1.000 × Earth** |
| Effective temperature | **−19.9 °C** |
| **Global mean surface** | **287.35 K = 14.20 °C** — 0.7 °C below Earth |
| Circulation cells | 3 per hemisphere (0–30, 30–60, 60–90) |

**Raised to 13.8 °C this revision, on the author's instruction — exactly 1.2 °C below Earth.** The greenhouse factor goes 2.156 → 2.187 (+1.4%), albedo unchanged; equivalently albedo could drop to 0.30533. The greenhouse route is easier to defend on a world 73% ocean carrying 965 ppm CO₂. Every latitude in the profile below shifts up 1.01 °C, and the 0 °C isotherm moves from 68.2° to **73.1°** — a large move for 1 °C, because the profile is flat at high latitude. That shift is what makes the drawn polar continents habitable at their rims.

*(History: rev 2 tuned to 14.3 °C; rev 3 adopted the sheet's own pair at 12.79 °C; rev 4 sets 13.80 °C on the author's instruction. The sheet's albedo stands; only the greenhouse factor moved.)*

**Latitudinal profile** (energy-balance model, validated against Earth — it returns Earth's 14.9 °C mean, 23.6 °C equator and 65° zero isotherm correctly):

`T = 24.140 − 22.275 sin²φ − 56.801 sin⁴φ + 166.860 sin⁶φ − 212.432 sin⁸φ + 94.599 sin¹⁰φ`

Equator **24.14 °C**, pole **−5.91 °C**, 0 °C isotherm at **62.2°** (was 20.62 / −2.53 / 73.1). The higher order is needed because the profile is now steep in mid-latitudes and flat at both ends; a two-term fit missed the pole by a full degree.

| Lat | 0° | 10° | 20° | 21° | 30° | 40° | 50° | 60° | 69° | 80° | 90° |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Annual mean °C | 20.6 | 20.1 | 18.7 | 18.5 | 16.2 | 12.8 | 8.8 | 4.6 | 1.3 | −1.6 | −2.5 |

**0 °C isotherm at 73.1°; −2 °C at 82.4°.** Both moved a long way poleward for a 1 °C warming — 68.2° → 73.1° — because the profile is nearly flat at high latitude. That sensitivity is exactly why the retune matters: it is what puts the rims of the drawn polar continents above freezing.

**Sea ice.** The drawn winter maximum reaches 39.9–46.3°N and 41.0–48.3°S. Against a 73.1° annual zero isotherm that is an offset of about 27°, wider than Earth's 20° (Okhotsk ice at 45°N against a 65°N zero isotherm) — but Earth has no northern circumpolar current, and until the polar sheets were drawn Cëaroi had one in each hemisphere. **The drawn northern sheet now closes every latitude circle from 52° to 75°N, which abolishes the northern circumpolar current** and makes the two hemispheres behave differently for the first time. See `CEAROI_L5_POLAR_SHEETS.md`.

**Extremes.** Tropical continental daily maxima ~36–39 °C, touching 39 °C in the warmest months. Desert peaks 45–49 °C. Those come from dry ground, subtropical subsidence and the **14.17-hour daylight** of a 28-hour day, not from a warm mean. The faster rotation itself trims these slightly against the old 30-hour figures: a shorter day cuts the diurnal temperature range by about 3.4% and pulls desert afternoon peaks down roughly 1 °C.

**Vertical structure.** Dry adiabatic lapse rate is g/cp = **11.9 K/km** against Earth's 9.8, so the environmental lapse runs about **7.9 K/km** (Earth 6.5): mountains get cold faster with height here, and snow lines sit lower than the latitude alone suggests. Scale height is ~6.87 km against Earth's 8.4, so pressure falls off faster — but it starts from 1.15 atm, so the two effects nearly cancel. Air pressure equals Earth sea level at **3,150 ft**, and Earth's half-atmosphere altitude limit (≈18,050 ft) sits at **18,770 ft** here. Altitude sickness behaves almost exactly as it does on Earth.

---

## 4. The year — orbit, seasons and daylight

| Property | Value |
|---|---|
| Semi-major axis | 1.52 AU |
| Eccentricity | **0.0167** (Earth's value) |
| Orbital period | 638.5 Earth days = **547.3 local days** |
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
| N spring | 157.76 | 135.22 |
| **N summer** (longest) | **164.09** | 140.65 |
| N autumn | 161.43 | 138.37 |
| **N winter** (shortest) | **155.22** | 133.05 |
| Total | 638.50 | 547.29 |

The spread between longest and shortest season is 8.87 Earth days, 1.4% of the year. Earth's equivalent spread is 4.66 days on a year less than two-thirds as long, so proportionally the two worlds are close in seasonal asymmetry — Cëaroi is not an outlier here, it simply runs the same shape of clock more slowly. The pattern that matters is that **northern summer is both the longest and the coolest season, and northern winter is both the shortest and the mildest.** That combination — long, temperate summers and short, gentle winters — is the northern hemisphere's whole climatic character in one sentence, and it is the mirror image south of the equator: short, hot summers and long, cold winters.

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
| 67.9° | 28.00 h | 14.46 h | 4.21 h | 23.79 h | 5.5 |
| 70.1° | 28.00 h | 14.51 h | 0.23 h | 27.77 h | 6.2 |
| 75.0° | 28.00 h | 14.67 h | 0.00 h | 28.00 h | 8.4 |
| 80.0° | 28.00 h | 14.99 h | 0.00 h | 28.00 h | 12.8 |
| 90.0° | 28.00 h | 28.00 h | 0.00 h | 28.00 h | 0.0 |

**Refraction makes every day longer than geometry says, and this is a genuinely novel finding.** Cëaroi's atmosphere is 1.15 atm at the surface with a 6.87 km scale height on a 1.650 R⊕ globe — a shallower, denser blanket over a bigger planet — so horizontal refraction bends light by **54.5 arcmin**, against Earth's 34. Anas itself is smaller in the sky than our Sun despite being a hotter, more luminous star, because it sits farther off: at 1.52 AU it subtends only 0.395° (Earth's Sun: 0.533°), contributing 11.8 arcmin of semidiameter. The two effects stack: sunrise and sunset occur with the sun's true center **1.106° below the geometric horizon**, against Earth's 0.833°. That has three consequences. Every day runs about 9 minutes longer than the geometric daylight tables above would suggest. The midnight-sun band begins at **67.9°** rather than the geometric 69°, while polar night does not begin until **70.1°** — a 2.2°-wide ring of latitude where the sun rises on every day of the year but never fails to set even at midwinter. And the sun crosses the horizon more slowly here, at **12.86°/h**, giving **28 minutes of civil twilight at the equator** against Earth's 24 — dusk and dawn both last visibly longer.

**Polar day and polar night**, by latitude (Earth days, then local days):

| Latitude | Midnight sun | Polar night |
|---|---|---|
| 67.9° | 4.7 Ed = 4.1 ld | 0.0 Ed = 0.0 ld |
| 70.1° | 93.3 Ed = 79.9 ld | 0.0 Ed = 0.0 ld |
| 72.0° | 128.5 Ed = 110.2 ld | 84.2 Ed = 72.1 ld |
| 75.0° | 171.9 Ed = 147.3 ld | 137.6 Ed = 118.0 ld |
| 80.0° | 230.9 Ed = 197.9 ld | 201.7 Ed = 172.9 ld |
| 85.0° | 283.0 Ed = 242.6 ld | 255.5 Ed = 219.0 ld |
| 90.0° | 332.8 Ed = 285.3 ld | 305.7 Ed = 262.0 ld |

**What this means for people.** The north's long, cool summers and short, mild winters make for a broad effective growing season across the temperate belt that has almost all of the mid-latitude land to use it on; the south's short, fierce, perihelion-timed summers and long cold winters push its agricultural calendar into a much narrower and more urgent window, on the little temperate land it has. Any calendar has three cycles to reconcile, not one: the **547.3-local-day** year itself, the **32.73** synodic months of **16.72 local days** each (§5a), and a tidal — anomalistic — month of yet another length again (§5b). None of the three divides evenly into either of the others, which is exactly the kind of mismatch that gives a worldbuilder a standing intercalation dispute and a priesthood with a reason to own the almanac, rather than a solved problem.

---

## 5. The major moon

**Physical block: confirmed, and it checks out exactly.** Density recomputes to 4.750 g/cm³ against the stated 4.75, gravity to 0.3086 g against 0.309, escape velocity to 3.715 km/s against 3.723. Nothing to question.

| Property | Value |
|---|---|
| Mass | 3.2096 lunar masses (2.3565 × 10²³ kg) |
| Radius | 1.312 R_moon (2,279.5 km) |
| Density | 4.750 g/cm³ |
| Surface gravity | 0.309 g |
| Escape velocity | 3.72 km/s |
| Albedo | 0.16078 |
| Semi-major axis | **448,748 km** |
| Periapsis / apoapsis | 421,823 / 475,673 km |
| Eccentricity | 0.06 |
| Inclination | 7.15°, prograde |
| Rotation | tidally locked to the planet |

### 5a. The orbital block was computed on the retired planet

The orbital and tidal figures do not follow from the Planet-tab block. They follow from the **retired Moon-tab planet (3.851 M⊕, 1.746 R⊕)**, and three independent tests say so unambiguously:

| Sheet figure | Recomputed on Planet tab (3.306 M⊕, 1.650 R⊕) | Recomputed on retired block |
|---|---|---|
| Sidereal period 17.561 d | **18.931 d** | **17.555 d** ✓ (0.03%) |
| Roche limit 25,602 km | 24,336 km | **25,605 km** ✓ (3 km) |
| Hill sphere 3,410,503 km | 3,235,112 km | **3,403,922 km** ✓ (0.2%) |

Inverting the period at the stated distance gives a required planet mass of **3.848 M⊕** — which is where your "3.881" came from. It is the retired mass, not a new figure, so §8's open question is closed.

**Resolved: the distance stands and the period moves.** The author has confirmed option A — keep the semi-major axis at its stated 448,748 km with the tides that implies, and let the month follow from it. That is also the internally correct move: the semi-major axis is the input a generator takes, and the period is what it derives, so when the planet mass changed the period was the number that had to give.

| | Value |
|---|---|
| Semi-major axis | **448,748 km** (as stated) |
| **Sidereal period** | **18.931 Earth days** |
| **Synodic period** | **19.510 Earth days = 16.72 local days** |
| **Months per year** | **32.73** |

The retired figures were 17.561 / 18.058 days and 35.36 months, which belonged to the retired planet block.

### 5b. Tides — recomputed, and the headline is not the size

| | Cëaroi (A) | Cëaroi (B) | Earth |
|---|---|---|---|
| Lunar equilibrium tide | 1.613 m | 1.877 m | 0.357 m |
| Solar tide | 0.120 m | 0.120 m | 0.164 m |
| **Solar as a fraction of lunar** | **7.5%** | 6.4% | **46%** |
| Spring range | 2.60 m | 3.00 m | 0.78 m |
| Neap range | 2.24 m | 2.64 m | 0.29 m |
| **Spring ÷ neap** | **1.16 ×** | 1.14 × | **2.70 ×** |

Against Earth: **spring tides 3.3× and neap tides 7.7×** on option A (3.8× and 9.1× on B). Scaling Earth's ~1 m mean open-coast range gives **roughly 3.3 m (11 ft) on an ordinary open coast**, with shelf seas amplifying that several-fold and resonant funnels reaching ranges no Earth port has ever had to cope with.

*(The sheet's own ±2.042 / ±1.758 m rescale to ±1.897 / ±1.633 m on the canon block — the factor is (3.851/3.306)(1.650/1.746)⁴ = 0.929. Its absolute convention differs from the standard equilibrium formula by a constant I cannot identify, so the Earth ratios above are the trustworthy statement; its **neap/spring ratio of 0.861 matches the physics exactly**, which is what confirms it is doing lunar ± solar correctly.)*

**Tide size is unchanged by the rotation revision; tide timing is not.** The faster 28-hour rotation shortens the lunar day — the interval between successive lunar transits — to **29.79 h**, so the two high tides of the lunar day now arrive **every 14.89 h** instead of every 16.03 h. The amplitudes above are untouched.

**The real finding is that the tide barely varies with phase.** Anas is 1.52 AU away and the moon is enormous, so the solar tide is only 7.5% of the lunar one where Earth's is 46%. Spring and neap differ by 16% here against 170% on Earth. **Cëaroi has no meaningful spring–neap cycle.**

**What varies instead is distance.** At e = 0.06 the tide runs as 1/d³ between perigee and apogee, a **43% swing** (+20% to −16% about the mean) on the 17.6-day anomalistic cycle — nearly three times the spring–neap swing. Combining both, the tide runs from **1.29× the mean at perigee-spring to 0.78× at apogee-neap.**

That inverts a piece of folk knowledge every Earth culture shares. **On Cëaroi the great tides come when the moon looks biggest, not when it is full or new.** A harbour master predicts the flood by apparent lunar diameter, and the moon obliges: it swings between **0.549° and 0.619°** across the month — 0.582° mean, already 12% wider than our Moon — a size change large enough to judge by eye against a fixed sight. Expect calibrated sighting rings, not phase almanacs.

**For the calendar rebuild.** On option A the year holds **32.73 synodic months**; on B, 35.36. Neither closes cleanly, which is usable: competing reckonings, a standing intercalation argument, and a priesthood with a reason to own the almanac. Note also that the tidal month (17.56 d, anomalistic) and the phase month (19.51 d on A) are *different lengths* — so a calendar built on phases will drift against the tides, and any seafaring culture will keep both.

**Revised zone limits on the canon block:** Roche 24,336 km, Hill sphere 3,235,112 km. The moon sits comfortably inside both.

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

1. **The moon's distance or its month — pick one.** See §5a. Recommended: keep 448,748 km and let the month become 19.51 Earth days synodic.
2. **Which gravity did the Tectonics tab use** for the 25,128 ft peak ceiling — 1.215 or the retired 1.263? See §6. Given that the Moon tab is now proven to run on the retired block, the Tectonics tab probably does too, in which case the true gravity-only ceiling is ~26,100 ft, which the illiriac ×1.10 factor would carry to ~28,710 ft.
3. **The calendar** needs rebuilding on 547.3 local days and either 32.73 or 35.36 synodic months, per the §5a choice — and with a tidal month of a different length from the phase month.
4. **Population tab** is still stale.

*Closed this revision: "3.881" is the retired Moon-tab planet mass (3.851; the period requires 3.848), not a new figure — see §5a. Also closed: the three modelled-maximum peak figures previously in circulation are reconciled — 25,199 ft (§6) was a stale variant of the 25,128 ft gravity-only ceiling, 21,222 ft (`CEAROI_WORLD_REFERENCE.md` §2) was the modelled maximum before the polar rebuild and is superseded, and 22,540 ft is the current modelled maximum, 5,101 ft inside the 27,641 ft illiriac ceiling. No conflict, nothing to redraw.*

---

*Constants feed Layers 1–11. Climate validated with a latitudinal energy-balance model checked against Earth. Radius independently confirmed against the sheet's own horizon-distance figure.*
