"""Patcher (S12, R99; the fidelity specification point 11: "Show each plateau's organic perimeter, trunk outlet,
branching side canyons, benches and remnants, and its connection to the surrounding drainage. Avoid a circular
raised pedestal crossed by a decorative groove."): l3_uplift_field_v10 -> v11.

The Stage F v3 canyon block stamped a lobed disc of plateau and rasterised seeded sinuous lines into it with a stepped
profile. On the ET prototype (2026-09-25) it read as exactly the pedestal-and-groove the specification rules out,
with 1.7-2.0 km closed pits where the drawn floors did not connect.

v11 builds each canyon system as upland type 4 (blocks/uplift_v11_canyons.txt). It has an organic, asymmetric plateau
(a lobed and noise-warped outline; a gentle backslope on the inflow side and escarpments elsewhere; low mesa relief).
An antecedent trunk river crosses it from the higher plain to the lower, graded plain to plain, and is held as base
level (field canyon_trunk). The landscape model (driver v12) carves the side canyons into the plateau, and strata
benches follow there (fields canyon_base, canyon_h). --canyons large,medium; Stage F v4 no longer stamps canyons.
Null path: without --canyons nothing changes (v10)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_uplift_field_v10.py").read_text(encoding="utf-8")
block = (Path(__file__).resolve().parent / "blocks" / "uplift_v11_canyons.txt").read_text(encoding="utf-8")
assert p.count('"""' + NL + 'l3_uplift_field_v10.py --') == 1
p = p.replace('"""' + NL + 'l3_uplift_field_v10.py --',
              '"""' + NL + 'l3_uplift_field_v11.py -- v10 + the R99 CANYON PLATEAUS (upland type 4, --canyons large,medium): organic asymmetric' + NL
              + 'plateaus crossed by antecedent trunk rivers held as base level; the driver carves the side canyons (fields' + NL
              + 'canyon_trunk, canyon_base, canyon_h).' + NL + NL
              + 'l3_uplift_field_v10.py --', 1)
R = []
R.append(('    ap.add_argument("--release-upland-passes", action="store_true", help="v10: passes inside uplands become plateau cols")' + NL,
          '    ap.add_argument("--release-upland-passes", action="store_true", help="v10: passes inside uplands become plateau cols")' + NL
          + '    ap.add_argument("--canyons", default="", help="v11: R99 canyon plateaus, e.g. large,medium")' + NL))
R.append(("    # ---- v10: passes inside raised uplands become plateau cols (R94/R95 consequence; ADQ)" + NL,
          block + "    # ---- v10: passes inside raised uplands become plateau cols (R94/R95 consequence; ADQ)" + NL))
R.append(("lone_target=lone_target, pass_col=pass_col)",
          "lone_target=lone_target, pass_col=pass_col, canyon_trunk=canyon_trunk, canyon_base=canyon_base, canyon_h=canyon_h)"))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
out = S / "l3_uplift_field_v11.py"
assert not out.exists(), "REFUSED: v11 exists"
out.write_text(p, encoding="utf-8")
print("wrote", out)
