import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")

# --- 1. document the radius change on the polar-fill anchor -------------------
p = 'v3_new_world/modeling/scripts/test_cearoi_metric_v1.py'
s = io.open(p, encoding='utf-8').read()
old = '''    """Reproduce the audit's spherical polar-fill mean (polar_fill_metric.json) exactly:
    great-circle nearest ocean cell center for the 2,625 world-wins cells, plains formula,
    mean == 151.5433 m. This is the F08 regression anchor."""'''
new = '''    """Reproduce the audit's spherical polar-fill mean (polar_fill_metric.json):
    great-circle nearest ocean cell center for the 2,625 world-wins cells, plains formula.
    This is the F08 regression anchor.

    RADIUS NOTE (R53-3, 2026-09-22). The stored anchor 151.5433 m was measured at the
    superseded R = 10,509.0 km and is reproduced EXACTLY at that radius. At the corrected
    R = 10,512.07 km the same computation gives 151.5563 m, a delta of +0.013 m -- well
    inside the 0.05 m tolerance, so the anchor still holds and is deliberately NOT
    restated. The 0.029% radius correction is visible here and harmless."""'''
assert old in s
io.open(p, 'w', encoding='utf-8').write(s.replace(old, new, 1))
print('t07 documented')

# --- 2. fix the constants document that caused D3 ----------------------------
p = 'v3_new_world/CEAROI_V3_CONSTANTS.md'
s = io.open(p, encoding='utf-8').read()
R = [
("| Equatorial radius | 6,530 mi (10,509.0 km) | PROJECT_AND_GOALS.md |",
 "| Equatorial radius | **6,531.9 mi (10,512.07 km)** | R53-3 (D3) — *superseded: \"6,530 mi (10,509.0 km)\", a rounding of 6,531.9 that propagated into `cearoi_metric_v1.py` and made every build distance 0.029% short* |"),
("| Circumference | 41,029 mi (66,030 km) | 2πR |",
 "| Circumference | **41,041 mi (66,049.3 km)** | 2πR — *superseded: 41,029 mi (66,030 km)* |"),
("| Degrees to distance (equator) | 113.97 mi/° (183.42 km/°) | C / 360 |",
 "| Degrees to distance (equator) | **114.003 mi/° (183.470 km/°)** | C / 360 — *superseded: 113.97 mi/° (183.42 km/°)* |"),
("| Radius | 6,371 km | 10,509 km | 1.650× |",
 "| Radius | 6,371 km | **10,512.07 km** | 1.650× |"),
("| Circumference | 40,030 km | 66,030 km | 1.650× |",
 "| Circumference | 40,030 km | **66,049.3 km** | 1.650× |"),
]
n = 0
for a, b in R:
    if a in s:
        s = s.replace(a, b, 1); n += 1
    else:
        print('CONSTANTS NOT FOUND:', a[:60])

NOTE = """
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
"""
if 'Radius correction, 2026-09-22' not in s:
    s = s + NOTE
io.open(p, 'w', encoding='utf-8').write(s)
print(f'constants doc: {n}/{len(R)} rows corrected, note appended')
