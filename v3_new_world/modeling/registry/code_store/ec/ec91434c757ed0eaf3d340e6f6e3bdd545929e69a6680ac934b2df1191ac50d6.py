import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")

p = 'v3_new_world/modeling/scripts/cearoi_metric_v1.py'
s = io.open(p, encoding='utf-8').read()

old_doc = """Constants come from `v3_new_world/CEAROI_V3_CONSTANTS.md` (v3, author-locked):
radius 10,509.0 km, circumference 66,030 km, world frame ±84.375° over 360°."""
new_doc = """Constants: radius 10,512.07 km, circumference 66,049.3 km, world frame +/-84.375
over 360 degrees.

RADIUS CORRECTED 2026-09-22 (R53-3, debt D3). This module carried
RADIUS_KM = 10509.0, taken from `CEAROI_V3_CONSTANTS.md`'s "6,530 mi". But the
radius of record is 1.650 R_earth = 10,512.07 km, which is 6,531.9 mi -- the
constants document rounded 6,531.9 DOWN to 6,530 and this module inherited it.
Every distance derived here was therefore 0.029% short.

The corrected value is confirmed twice, independently:
  * canon's own derived geometry -- circumference 41,041 mi, surface area
    536.2 M sq mi, 1 deg latitude 114.003 mi, all reproducing at 10,512.07;
  * the planet calculator's horizon distance -- sqrt(2*R*h) at h = 1.83 m gives
    6.2028 km against its printed 6.203, from a completely different formula.

Downstream effect is 0.029% on every length: below every tolerance in the
project, but it was a known-wrong constant in the one library everything else
imports, so it is fixed at source rather than carried."""
assert old_doc in s
s = s.replace(old_doc, new_doc, 1)

old_c = """RADIUS_KM = 10509.0                          # the single source of truth (constants doc)
CIRC_KM = 2.0 * np.pi * RADIUS_KM            # 66,029.98 (doc rounds to 66,030)
KM_PER_DEG = CIRC_KM / 360.0                 # 183.4166 (doc rounds to 183.42)
# Everything is DERIVED from the radius so arc distances and per-degree scales are
# mutually consistent; the doc's rounded 66,030 / 183.42 agree to <0.05 km."""
new_c = """RADIUS_KM = 10512.07                         # the single source of truth (R53-3)
RADIUS_KM_SUPERSEDED = 10509.0               # pre-2026-09-22; a rounding artifact, see above
CIRC_KM = 2.0 * np.pi * RADIUS_KM            # 66,049.29
KM_PER_DEG = CIRC_KM / 360.0                 # 183.4703
# Everything is DERIVED from the radius so arc distances and per-degree scales are
# mutually consistent."""
assert old_c in s
s = s.replace(old_c, new_c, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('cearoi_metric_v1.py: RADIUS_KM 10509.0 -> 10512.07')

# the constants document that caused it
p2 = 'v3_new_world/CEAROI_V3_CONSTANTS.md'
if os.path.exists(p2):
    s2 = io.open(p2, encoding='utf-8').read()
    hits = [ln for ln in s2.split('\n') if '6,530' in ln or '10,509' in ln or '66,030' in ln]
    for ln in hits:
        print('  CONSTANTS DOC:', ln.strip()[:150])
