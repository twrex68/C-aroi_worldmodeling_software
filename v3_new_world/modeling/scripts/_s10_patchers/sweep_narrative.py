import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
p = 'canon_final/01_planet_and_system_NARRATIVE.md'
s = io.open(p, encoding='utf-8').read()

R = []

R.append((
"Cëaroi orbits a white star called Anas — an F3V dwarf, hotter, larger and more luminous than the Sun. It runs at about 6,706 K against the Sun's 5,772, carries 2.310 times the Sun's luminosity, 1.233 solar masses, and 1.126 solar radii, and it is 2.700 billion years old. Its habitable zone runs from 1.450 to 2.088 AU, and its frost line sits far out at 7.373 AU.",
"Cëaroi orbits a white star called Anas — an **F5.6V** dwarf, hotter, larger and more luminous than the Sun. It runs at about **6,658 K** against the Sun's 5,772, carries **2.215** times the Sun's luminosity, **1.220** solar masses, and **1.120** solar radii, and it is **3.200 billion years old**. Its habitable zone runs from **1.419 to 2.044 AU**, and its frost line sits far out at 7.373 AU. *(**R54-1, 2026-09-22**. Superseded: F3V, 6,706 K, 2.310 L☉, 1.233 M☉, 1.126 R☉, 2.700 Gyr, HZ 1.450–2.088. The earlier brightening to 2.310 was made to rescue a reef band that the **far fainter F7.4V** star had killed; that case was re-tested at R54-2, and the fainter F5.6V — only 4% below Earth-normal insolation, against F7.4V's 25% deficit — keeps the reefs comfortably.)*"))

R.append((
"Cëaroi is a large, dense, high-gravity world — 3.306 Earth masses, but only 1.650 Earth radii (6,532 miles, 10,512 km), so its surface gravity is 1.215 g. Its density is 4.057 g/cm³, its escape velocity 15.84 km/s. Its circumference is 41,042 miles, its surface area 536.2 million square miles — 2.72 times Earth's — and a single degree of latitude spans 114.01 miles, against Earth's 69.",
"Cëaroi is a large, high-gravity world — **3.261** Earth masses at 1.650 Earth radii (**6,531.9 miles, 10,512.07 km**), so its surface gravity is **1.198 g**. Its density is **4.000 g/cm³**, its escape velocity **15.73 km/s**. Its circumference is **41,041 miles**, its surface area 536.2 million square miles — 2.72 times Earth's — and a single degree of latitude spans **114.003 miles**, against Earth's 69. *(**R53-1, 2026-09-22**. Superseded: 3.306 M⊕, 1.215 g, 4.057 g/cm³, 15.84 km/s.)*\n\nThat density is the world's one deliberate departure from hard physics, and it is worth naming plainly so that nobody later mistakes it for an arithmetic slip. A rocky planet of 3.261 Earth masses ought to be *compressed*, and therefore **denser** than Earth, not lighter than Mars; the standard relation puts its radius near 1.374 R⊕, and the radius canon uses implies a negative core fraction — which is to say that no rocky solution exists at any composition. The authored explanation is that Cëaroi is **metal-poor by proportion rather than in absolute terms**: a world this size holds as much metal as Earth or more, but a smaller *fraction* of it, and proportionally more of what it has sits in the core rather than the crust. That partition buys a **magnetic field about 1.2 times Earth's** and correspondingly fiercer aurorae, and it leaves the crust poor enough in workable metal to shape the whole history of metallurgy on the surface. Illiriac isotopes, for their part, never sink below the upper mantle and are absent from the core entirely. The honest accounting: metal depletion explains rather more than a third of the radius gap, and the remainder is licence — this is the seam where the harder science fiction gives way to the softer science fantasy, and it runs through the bulk density alone."))

R.append((
"The atmosphere is a little denser than Earth's — 1.15 atmospheres at the surface, 1.420 kg/m³, with a nearly-Earthlike mix (77.70% nitrogen, 21.25% oxygen, 0.95% argon, 965 ppm CO₂). Because oxygen is a larger share of a denser atmosphere, the oxygen partial pressure runs 1.17 times Earth's — a fact the biology leans on heavily. The greenhouse factor is 1.658, almost exactly Earth's own, and with 1.000× Earth insolation the global mean temperature is 14.20 °C, just 0.7 °C below Earth. (The mean was 13.8 °C in an older draft built on the fainter star; that pairing is retired.)",
"The atmosphere is a little denser than Earth's — 1.15 atmospheres at the surface, 1.420 kg/m³, with a nearly-Earthlike mix (**77.7435% nitrogen, 21.25% oxygen, 0.95% argon, 565 ppm CO₂**). Because oxygen is a larger share of a denser atmosphere, the oxygen partial pressure runs 1.17 times Earth's — a fact the biology leans on heavily. The greenhouse runs at about **1.15 times Earth's**, and insolation at **0.958× Earth's**. *(**R53-8 / R54-1, 2026-09-22**. Superseded: 965 ppm CO₂, and \"greenhouse factor 1.658\", which was a **flux** ratio and amounted to Earth's greenhouse almost exactly — it contradicted both the authored intent of a slightly strengthened greenhouse and canon's own raised CO₂. Beware: the calculator states greenhouse as a **multiple of Earth's**, older canon as a **flux ratio**; they are different quantities.)*\n\n⚠ **The global mean temperature is currently UNKNOWN, and no figure should be quoted.** The old 14.20 °C was solved on the pre-redraw map *and* on the retired star. What stands is the authored tuning target rather than a number: a world about a degree cooler than Earth, with a temperature gradient flattened slightly but not wildly — cooler, less extreme tropics and deserts, broad subtropical, continental, temperate and oceanic belts, and a large Scandinavian climate across the north of L/P."))

R.append((
"This is a recent correction worth flagging: when Anas was brightened, its mass rose from 1.149 to 1.233 solar masses, and orbital period goes as one over the square root of stellar mass, so the year shortened from the 638.5 Earth days (547.3 local days) that older documents carry.",
"The year has been held at 620.0 through several revisions of the star beneath it, and none of the superseded figures were errors — each was Kepler-exact on the configuration of its day. On the **adopted 1.220 M☉** star the semi-major axis is **1.5205 AU** (**R54-1**); the calculator prints 1.52, which would give 619.69 Ed, so the axis carries the rounding and the year stays exactly 620.0 — which the Köppen classification basis requires."))

R.append(("| **Cëaroi** | **1.526 AU** | |", "| **Cëaroi** | **1.5205 AU** | |"))

R.append((
"Settled and current: the star (F3V, brightened), the planet's bulk properties and 28-hour day, the 616.5-day year, the atmosphere and 14.20 °C climate, the moon at 508,748 km, the system layout, and the two-mode magic frame with its illirogen fuel.",
"Settled and current: the star (**F5.6V**, the brightening retired at R54-1), the planet's bulk properties and 28-hour day, the **620.0-day year**, the atmosphere, the moon at 508,748 km, the system layout, and the two-mode magic frame with its illirogen fuel. **The climate is NOT settled** — every temperature and rainfall figure was solved on the old map and the retired star, and the cascade has not yet been re-run."))

R.append((
"- **Which gravity value produced the mountain-height ceiling** — 1.215 g or a retired 1.263 g. If the latter, the gravity-only ceiling rises from 25,128 ft to about 26,100, and the illiriac ceiling from 27,641 to about 28,710. Still under Everest either way. This is the one remaining number-level question on the physical planet. (See the geology document.)",
"- ~~**Which gravity value produced the mountain-height ceiling**~~ — **CLOSED by R53-1.** Gravity is **1.198 g**, so the gravity-only ceiling is **25,475 ft** and the illiriac ceiling **28,022 ft**. Both *rose* with the lower gravity, so the approved terrain sits further below them and needs no re-run. Still under Everest either way. (See the geology document.)"))

n = 0
for a, b in R:
    if a in s:
        s = s.replace(a, b, 1); n += 1
    else:
        print("NOT FOUND:", a[:70])
io.open(p, 'w', encoding='utf-8').write(s)
print(f"{n}/{len(R)} applied")
