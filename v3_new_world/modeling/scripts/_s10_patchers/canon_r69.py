from pathlib import Path

P = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
TAG = "**R69, 2026-09-22**"


def edit(rel, reps):
    p = P / rel
    s = p.read_text(encoding="utf-8")
    for a, b in reps:
        assert s.count(a) == 1, (rel, s.count(a), a[:80])
        s = s.replace(a, b)
    p.write_text(s, encoding="utf-8")
    print("edited", rel)


edit("canon_final/01_planet_and_system_REFRESHER.md", [
    ("- **F5.6V, 6,658 K, 2.215 L☉, 1.220 M☉, 1.120 R☉, age 3.200 Gyr**, abs mag 3.90 — **R54-1, 2026-09-22**, the calculator's star tab adopted;",
     "- **F5.6V, 6,658 K, 2.2194 L☉, 1.220 M☉, 1.120 R☉, age 3.200 Gyr**, abs mag 3.90 — **R54-1, 2026-09-22**, the calculator's star tab adopted; luminosity **brightened +0.2% (2.215 → 2.2194 L☉) at " + TAG + "** for a modest global warming. *Superseded: 2.215 L☉.* The planet-calculator sheet is to be regenerated at 2.2194; its T_eff and radius move below the stated precision, and HZ 1.420–2.046 AU.;"),
    ("- **Greenhouse: 1.05 × Earth's — LOCKED (R55-1, 2026-09-22).**",
     "- **Greenhouse: 1.065 × Earth's — LOCKED (" + TAG + "; superseding R55-1's 1.05).**"),
    ("Design global mean **13.77 °C** = airless −21.3 °C + 35.07 K. *Superseded:",
     "Design global mean **14.40 °C** = airless −21.17 °C (recomputed for the brightened star) + 1.065 × 33.4 = 35.57 K; solved through the full ocean-coupled chain at 14.40 °C (derivation 37). *Superseded: **1.05**, design mean 13.77 °C (R55-1);"),
    ("- Insolation **1,303.9 W/m² = 0.958× Earth** — **R54-1**; *superseded: 1,361.2 = 1.000×, computed at the retired 2.310 L☉ and a = 1.52*. Effective T **−20.0 °C** at albedo 0.31; *superseded −19.9*.",
     "- Insolation **1,306.55 W/m² = 0.960× Earth** — " + TAG + " (2.2194 L☉ at 1.5205 AU); *superseded: 1,303.9 = 0.958× (R54-1, 2.215 L☉); and 1,361.2 = 1.000×, computed at the retired 2.310 L☉ and a = 1.52*. Effective T **−19.9 °C** at albedo 0.31 (+0.13 K); *superseded −20.0, and before that −19.9*."),
])

edit("canon_final/01_planet_and_system_NARRATIVE.md", [
    ("carries **2.215** times the Sun's luminosity,",
     "carries **2.2194** times the Sun's luminosity *(R69: brightened +0.2% from 2.215 for a modest global warming)*,"),
    ("Its habitable zone runs from **1.419 to 2.044 AU**,",
     "Its habitable zone runs from **1.420 to 2.046 AU** *(R69; superseded 1.419–2.044)*,"),
    ("The greenhouse runs at **1.05 times Earth's**",
     "The greenhouse runs at **1.065 times Earth's** *(R69; superseded 1.05)*"),
    ("and insolation at **0.958× Earth's**. Together those give a design global mean of **13.77 °C",
     "and insolation at **0.960× Earth's** *(R69; superseded 0.958×)*. Together those give a design global mean of **14.40 °C** *(R69, solved through the ocean-coupled chain; superseded 13.77 °C)* — **13.77 °C"),
])

edit("reference/CEAROI_PLANETARY_REFERENCE.md", [
    ("| Luminosity | **2.215 L☉** *(superseded: 2.310)* |",
     "| Luminosity | **2.2194 L☉** *(R69, +0.2%; superseded: 2.215, 2.310)* |"),
])

edit("v3_new_world/CEAROI_V3_CONSTANTS.md", [
    ("| Star Anas | F5.6V, 1.220 M☉, 1.120 R☉, 2.215 L☉, 6658 K | Worldsmith canon sheet (2026-09-16) |",
     "| Star Anas | F5.6V, 1.220 M☉, 1.120 R☉, **2.2194 L☉** (R69, +0.2%; was 2.215), 6658 K | Worldsmith canon sheet (2026-09-16); R69 |"),
    ("| Insolation | 1,304 W/m² (0.958× Earth) | L★ / a², L★ = 2.215 |",
     "| Insolation | **1,306.55 W/m² (0.960× Earth)** (R69; was 1,304) | L★ / a², L★ = 2.2194 |"),
])

p = P / "canon_final/CEAROI_STAR_AND_CLIMATE_v13.md"
s = p.read_text(encoding="utf-8")
lines = s.split("\n")
lines.insert(1, "\n> **R69 (2026-09-22):** luminosity is now **2.2194 L☉** (+0.2%) and the greenhouse "
                "multiple is **1.065**; see `canon_final/01` and derivation 37. The 2.215 L☉ / 1.05 "
                "figures below are superseded and kept as the record.\n")
p.write_text("\n".join(lines), encoding="utf-8")
print("noted STAR_AND_CLIMATE_v13")
