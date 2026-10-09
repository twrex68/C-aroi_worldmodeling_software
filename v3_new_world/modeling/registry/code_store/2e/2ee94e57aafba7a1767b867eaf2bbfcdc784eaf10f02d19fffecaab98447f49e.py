import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")

def apply(path, reps):
    s = io.open(path, encoding='utf-8').read()
    n = 0
    for a, b in reps:
        if a in s:
            s = s.replace(a, b, 1); n += 1
        else:
            print(f'  NOT FOUND in {path}: {a[:65]}')
    io.open(path, 'w', encoding='utf-8').write(s)
    print(f'{path}: {n}/{len(reps)}')

# ---------- D12: the planetary reference -------------------------------------
apply('reference/CEAROI_PLANETARY_REFERENCE.md', [
("| Class | **F3V** |\n| Mass | **1.233 M☉** |\n| Radius | **1.126 R☉** |\n| Luminosity | **2.310 L☉** |\n| Temperature | **6,706 K** |\n| Age | 2.700 Gyr (main sequence ~5.9 Gyr; see the lifespan note in §1a) |\n| Habitable zone | **1.450 – 2.088 AU** |",
 "| Class | **F5.6V** *(superseded: F3V)* |\n| Mass | **1.220 M☉** *(superseded: 1.233)* |\n| Radius | **1.120 R☉** *(superseded: 1.126)* |\n| Luminosity | **2.215 L☉** *(superseded: 2.310)* |\n| Temperature | **6,658 K** *(superseded: 6,706)* |\n| Age | **3.200 Gyr** (naive main sequence 10 × M/L = **5.507 Gyr**; with rotational mixing and metal-rich opacity **6.94–7.57 Gyr**, reproducing the 7.4–7.7 in §1a) *(superseded: 2.700 Gyr / ~5.9)* |\n| Habitable zone | **1.419 – 2.044 AU** *(superseded: 1.450 – 2.088)* |"),
("| Mass | **3.306 M⊕** |\n| Core mass fraction | **36%** |\n| Density | 4.057 g/cm³ |\n| Radius | **1.650 R⊕** = 10,512 km = **6,532 mi** |\n| Surface gravity | **1.215 g** (11.92 m/s²) |\n| Escape velocity | 1.416 v⊕ (15.84 km/s) |\n| Circumference | **41,042 mi** |\n| Surface area | **536.2 M sq mi** (2.72 × Earth) |\n| 1° of latitude | **114.01 mi** |\n| Axial tilt | 21° |",
 "| Mass | **3.261 M⊕** *(superseded: 3.306)* |\n| Core mass fraction | **36%** |\n| Density | **4.000 g/cm³** *(superseded: 4.057)* |\n| Radius | **1.650 R⊕** = **10,512.07 km** = **6,531.9 mi** *(superseded: \"10,512 km = 6,532 mi\"; the 6,530 mi rounding in the constants doc caused debt D3)* |\n| Surface gravity | **1.198 g** (11.751 m/s²) *(superseded: 1.215 / 11.92)* |\n| Escape velocity | **1.406 v⊕ (15.73 km/s)** *(superseded: 1.416 / 15.84)* |\n| Circumference | **41,041 mi** |\n| Surface area | **536.2 M sq mi** (2.72 × Earth) |\n| 1° of latitude | **114.003 mi** |\n| Axial tilt | **24°** *(superseded: 21°)* |"),
("| CO₂ | 965 ppm |","| CO₂ | **565 ppm** *(superseded: 965)* |"),
("| Nitrogen / Oxygen / Argon | 77.70% / 21.25% / 0.95% |",
 "| Nitrogen / Oxygen / Argon | **77.7435% / 21.25% / 0.95%** (with CO₂ 0.0565%, summing to exactly 100%) |"),
("| Bond albedo | **0.31506** (unchanged) |",
 "| Bond albedo | **0.31** — an AUTHORED SCENARIO INPUT (R53-4), declared not fitted; the cascade also computes its own and reports both. *(superseded: 0.31506.)* Expect the realized value to FALL — 0.31506 was solved with a Polnaria three times larger. |"),
("| **Greenhouse factor** | **1.658** — Earth's is 1.653 |",
 "| **Greenhouse** | **1.15 × Earth's** (R53-8). ⚠ *Superseded: \"1.658 — Earth's is 1.653\", which is a **flux ratio** and amounts to 1.003× Earth — Earth's greenhouse to three figures, contradicting both the authored intent and canon's own raised CO₂. **Two conventions are in play:** the calculator gives a **multiple of Earth's**, older canon a **flux ratio**.* |"),
("**Anas was brightened this revision, on the author's ruling.**",
 "⚠ **THE BRIGHTENING IS RETIRED — R54-1, 2026-09-22.** The paragraph below is preserved as the record of why it was done, and it was sound for the star it addressed: the **F7.4V** star was **25% below** Earth-normal insolation and needed a greenhouse 55 W/m² stronger than Earth's, which flattened the profile until the tropics capped at 23 °C. **That reasoning does not extend to F5.6V, which is only 4% below.** The reef case was re-run at R54-2 on an EBM validated four ways — including reproducing this very F7.4V failure (tropics 22.28 °C) — and the adopted star gives tropics **24.55 °C** and max SST **28.31 °C**, inside the 23–29 reef band. Evidence: `rf1/star_reef_test_20260922_v1/`.\n\n*(Superseded rationale follows.)* **Anas was brightened this revision, on the author's ruling.**"),
])

# ---------- 00 index ----------------------------------------------------------
apply('canon_final/00_INDEX_AND_REVIEW.md', [
("- Planet 3.306 M⊕, 1.650 R⊕, 1.215 g, 36% core; O₂ partial pressure 1.17× Earth.",
 "- Planet **3.261 M⊕, 1.650 R⊕, 1.198 g**, 36% core; O₂ partial pressure 1.17× Earth. *(R53-1, 2026-09-22; superseded: 3.306 M⊕, 1.215 g.)*"),
])

# ---------- 01 narrative calendar --------------------------------------------
apply('canon_final/01_planet_and_system_NARRATIVE.md', [
("the 26.131 synodic months", "the 25.948 synodic months"),
])

# ---------- 05 biology: the physical envelope --------------------------------
apply('canon_final/05_biology_and_ecosystems_REFRESHER.md', [
("## Physical envelope (gravity 1.215 g, air ×1.16 density, O₂ ×1.17)",
 "## Physical envelope (gravity **1.198 g**, air ×1.16 density, O₂ ×1.17)"),
("- **Flight:** airspeed ×1.024 (≈ unchanged), power ×1.244. Flight common; largest fliers somewhat below Earth ceiling. 1.215 g does NOT forbid great fliers.",
 "- **Flight:** airspeed **×1.016** (≈ unchanged), power **×1.218**. Flight common; largest fliers somewhat below Earth ceiling. **1.198 g** does NOT forbid great fliers. *(R53-1, 2026-09-22: gravity 1.215 → 1.198 g, so flight gets marginally EASIER — v ∝ √(g/ρ), power ∝ g^1.5/√ρ. Superseded: ×1.024 / ×1.244.)*"),
])

# ---------- 06 peoples: the calendar cycles ----------------------------------
apply('canon_final/06_peoples_and_cultures_REFRESHER.md', [
("year 531.43 ld / synodic month 20.337 ld, 26.131 per year",
 "year 531.43 ld / synodic month **20.480 ld, 25.948 per year**"),
])
s = io.open('canon_final/06_peoples_and_cultures_NARRATIVE.md', encoding='utf-8').read()
for a, b in (("20.337", "20.480"), ("26.131", "25.948")):
    if a in s:
        s = s.replace(a, b)
io.open('canon_final/06_peoples_and_cultures_NARRATIVE.md', 'w', encoding='utf-8').write(s)
print('canon_final/06_peoples_and_cultures_NARRATIVE.md: calendar figures swept')
