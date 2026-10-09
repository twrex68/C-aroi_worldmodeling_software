# Cëaroi v3 — Planetary Constants Reference

**Created 2026-09-16.** This document is the single source of truth for all
physical constants used in the v3 pipeline. Every derived value traces back
to the seven authoritative inputs below.

**Supersedes:** all v2-era constants (radius 6,912 mi / 1.263 g / 30-hr day /
638.5 Earth-day year). Those are retired.

---

## Authoritative inputs

| Constant | Value | Source |
|---|---|---|
| Equatorial radius | **6,531.9 mi (10,512.07 km)** | R53-3 (D3) — *superseded: "6,530 mi (10,509.0 km)", a rounding of 6,531.9 that propagated into `cearoi_metric_v1.py` and made every build distance 0.029% short* |
| Surface gravity | 1.215 g (11.915 m/s²) | PROJECT_AND_GOALS.md |
| Sidereal day | 28 hours (100,800 s) | PROJECT_AND_GOALS.md |
| Orbital period | 620 Earth days (5.357 × 10⁷ s) | PROJECT_AND_GOALS.md |
| Local days per year | 531 sidereal / ~530.4 solar | PROJECT_AND_GOALS.md |
| Sea-level air density | 1.435 kg/m³ (1.171× Earth) | Worldsmith canon sheet ⚠ |
| Surface pressure | 1.15 atm | Worldsmith canon sheet |
| Greenhouse factor | 1.05 | Worldsmith canon sheet |
| Atmospheric composition | N₂ 77.74% / O₂ 21.25% / Ar 0.95% / CO₂ 0.0565% | Worldsmith canon sheet |
| Star Anas | F5.6V, 1.220 M☉, 1.120 R☉, **2.2194 L☉** (R69, +0.2%; was 2.215), 6658 K | Worldsmith canon sheet (2026-09-16); R69 |
| Star age | 3.200 Gyr (max 5.507 Gyr) | Worldsmith canon sheet |

> ✅ **RESOLVED 2026-09-16 (Tyler).** The Worldsmith canon sheet is authoritative:
> air density **1.435 kg/m³ (1.171×)** at 1.15 atm. The PROJECT_AND_GOALS.md
> "1.5× dense" description is superseded. Downstream physics (wind stress, drag,
> scale height) uses 1.435 kg/m³.

> **Star superseded.** The old figures (F7.4V, 1.149 M☉, 1.743 L☉) gave
> insolation 0.785× Earth — the error Tyler caught. The revised star gives
> 0.958× Earth. Stefan–Boltzmann cross-check on the new star: R²(T/T☉)⁴ =
> 2.221 L☉ vs stated 2.215 — consistent.

## Derived: planetary body

| Quantity | Value | Derivation |
|---|---|---|
| Circumference | **41,041 mi (66,049.3 km)** | 2πR — *superseded: 41,029 mi (66,030 km)* |
| Degrees to distance (equator) | **114.003 mi/° (183.470 km/°)** | C / 360 — *superseded: 113.97 mi/° (183.42 km/°)* |
| Surface area | 1.388 × 10⁹ km² (2.72× Earth) | 4πR² |
| Mass | 3.306× Earth | g·R² / (g_E·R_E²) |
| Mean density | 4,062 kg/m³ (0.74× Earth) | M / V |
| Escape velocity | ~16.5 km/s | √(2gR) |

## Derived: rotation

| Quantity | Value | Notes |
|---|---|---|
| Angular velocity Ω | 6.233 × 10⁻⁵ rad/s | 0.855× Earth |
| Equatorial surface speed | 655 m/s (2,358 km/h) | ΩR |
| Solar day | 28.053 hr (1,683.2 min) | year / (N_sidereal − 1) |
| Coriolis f at 30° | 6.23 × 10⁻⁵ rad/s | 0.855× Earth at all latitudes |
| Coriolis f at 60° | 1.08 × 10⁻⁴ rad/s | weather systems ~17% broader |

## Derived: orbit and insolation

| Quantity | Value | Derivation |
|---|---|---|
| Semi-major axis | 1.520 AU (2.275 × 10⁸ km) | Kepler III: a³ = M★·T², M★ = 1.220 |
| Insolation | **1,306.55 W/m² (0.960× Earth)** (R69; was 1,304) | L★ / a², L★ = 2.2194 |
| Equilibrium temperature | 251.9 K (−21.3 °C) | (S(1−A) / 4σ)^¼, A = 0.30, pre-greenhouse |
| Equilibrium T × GH 1.05 | 264.5 K (−8.7 °C) | rough; true mean falls out of the EBM |
| Rough habitable zone | 1.42 – 2.04 AU | planet sits inside |

## Derived: atmosphere

| Quantity | Value | Notes |
|---|---|---|
| Sea-level pressure | 1.15 atm | canon Worldsmith sheet |
| Sea-level density | 1.435 kg/m³ (1.171× Earth) | canon; see conflict flag above |
| Scale height | ~6,815 m (Earth: 8,500 m) | P / (ρ·g) |
| Drag at same speed | 1.17× Earth | F_drag ∝ ρ |

## Map frame (v3)

| Quantity | Value |
|---|---|
| Projection | Equirectangular (single sheet) |
| Grid cells | 256 wide × 120 tall |
| Degrees per cell | 1.40625° |
| Longitude coverage | 360° (full wrap) |
| Latitude coverage | 168.75° (±84.375°) |
| Cell at equator | 160.3 × 160.3 mi (257.9 × 257.9 km) |
| Cell at 30° | 138.8 × 160.3 mi |
| Cell at 60° | 80.1 × 160.3 mi |
| Cell at 84° | 16.8 × 160.3 mi |

## Axial tilt

| Quantity | Value | Status |
|---|---|---|
| Axial tilt (obliquity) | **24° (provisional)** | Tyler approved 2026-09-16 |
| Tropics | 0–24° | at provisional tilt |
| Polar circles | 66–90° | at provisional tilt |

> Provisional 24° is used for tilt-independent layers (tectonics, topography).
> The value will be **locked empirically** at the climate stage: run ~22°/24°/26°
> through the EBM + precipitation model and choose the one that maximizes
> comfortable-temperate land and minimizes true-desert fraction. (v2 was 21°.)

## Seasons and calendar

| Quantity | Value |
|---|---|
| Sidereal days per year | 531.43 |
| Solar days per year | 530.43 |
| Season (quarter-year) | 155 Earth days ≈ 132.6 local days |
| Modeling month (convention) | 30 local days = 840 hr ≈ 35.0 Earth days |
| Modeling months per year | ~17.7 |
| Equinox daylight | 14 hours (half of 28-hr day) |

## Illiriac scaling (carried forward from canon)

| Property | Value |
|---|---|
| Material strength peak | 1.10× above what gravity alone allows |
| Max tree height | 1.5× Earth equivalent |
| Net effect | structures and trees taller despite 1.215 g |

## Relief ceiling (v3 — REFRESHER basis, author-locked 2026-09-16)

h_max ∝ σ/(ρg); illirium raises the strength ceiling to 1.10× the gravity-only
limit. Basis: the tectonic-tab gravity-only ceiling of 25,128 ft @ 1.215 g
(REFRESHER canon), not the Everest practical-ceiling scaling used in the earlier draft.
**Author ruling 2026-09-16: lock the REFRESHER illiriac ceiling of 8,424 m** — this
supersedes the earlier 8,011 m Everest-basis figure.

| Quantity | Value |
|---|---|
| Gravity-only ceiling @ 1.215 g | 7,659 m (25,128 ft) |
| **Max sustainable peak (with illirium 1.10×)** | **8,424 m (27,641 ft)** |
| Prior (superseded) Everest-basis figure | 8,011 m (26,286 ft) |

Relief bands for L3 height assignment (fraction of the 8,424 m ceiling; relative
magnitude placed by the stamp-density field, ordering per author where automated
stamp-size is ambiguous):

| Class | Height |
|---|---|
| Major collision-range crest | ~8,424 m (27,640 ft) |
| Collision range, typical | ~6,740 m (22,100 ft) |
| Secondary range | ~4,640 m (15,200 ft) |
| Dissected upland / northern fjord ranges | ~2,950 m (9,700 ft) |
| Foothills / rough country | ~1,680 m (5,500 ft) |

## Earth comparison (validation table)

| Parameter | Earth | Cëaroi | Ratio |
|---|---|---|---|
| Radius | 6,371 km | **10,512.07 km** | 1.650× |
| Surface gravity | 9.807 m/s² | 11.915 m/s² | 1.215× |
| Day length | 23.93 hr | 28.00 hr | 1.170× |
| Year length | 365.25 d | 620.00 d | 1.697× |
| Air density (SL) | 1.225 kg/m³ | 1.435 kg/m³ | 1.171× |
| Surface pressure | 1.000 atm | 1.150 atm | 1.150× |
| Circumference | 40,030 km | **66,049.3 km** | 1.650× |
| Ω | 7.29 × 10⁻⁵ | 6.23 × 10⁻⁵ | 0.855× |
| Insolation | 1,361 W/m² | 1,304 W/m² | 0.958× |

---

*This document is scaffolding, not canon. Update it only when authoritative
inputs change.*

---

## Radius correction, 2026-09-22 (R53-3, debt D3)

This document was the origin of a 0.029% error that ran through the entire build.

It carried the equatorial radius as **"6,530 mi (10,509.0 km)"**. But the radius
of record is **1.650 R_earth = 10,512.07 km**, which is **6,531.9 mi** — 6,530
was a rounding, and `cearoi_metric_v1.py` took 10,509.0 from it as
`RADIUS_KM`, so every distance, cell scale and degree-length derived in the
build was **0.029% short**.

Corrected here and at source. The corrected value is confirmed twice,
independently:

- **canon's own derived geometry** — circumference 41,041 mi, surface area
  536.2 M sq mi and 1° latitude 114.003 mi all reproduce at 10,512.07;
- **the planet calculator's horizon distance** — √(2Rh) at an observer height of
  1.83 m gives 6.2028 km against its printed 6.203, by a completely different
  formula.

**Impact: below every tolerance in the project.** The `cearoi_metric_v1` fixture
suite is all green after the change, including the byte-level polar-fill anchor
(151.5433 m at the old radius → 151.5563 m at the new, inside its 0.05 m
tolerance). Nothing needs regenerating; the constant is fixed so it stops
propagating.
