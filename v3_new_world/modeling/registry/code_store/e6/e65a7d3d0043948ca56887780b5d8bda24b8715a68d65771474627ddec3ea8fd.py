"""Patcher (S12, 2026-09-26): l3_uplift_field_v13 -> v14.
 (1) A CAP FOR ISLANDS WITHOUT DRAWN MOUNTAINS. v13 scales the rolling / hilly / rugged island peaks with size (x up to
     2.2). On LP that lifted island 32 (110,322 km2, "rugged", no mountain stamps) from 1,977 m to 4,284 m, and islands 2,
     4 and 17 to 2,100-2,800 m. The author asked for "variety in height and terrain even where mountains don't exist"
     (R98): hills and highlands, not major peaks where none is drawn. An island with no mountain stamps now peaks at most
     ISL_PEAK_CAP_NOSTAMP = 2,000 m (the top of v11's rugged range); islands with stamps keep 0.6 x the stamp top.
     ET is unchanged (its highest stamp-less island peak is 1,878 m).
Null path: --island-uplands off, or no island above the cap (= v13)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_uplift_field_v13.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_uplift_field_v13.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_uplift_field_v14.py -- v13 with a 2,000 m cap on the peaks of islands that carry no drawn mountain stamps.' + NL + NL
              + 'l3_uplift_field_v13.py --', 1)
R = []
R.append(("            if stamp_top is not None:" + NL + "                peak = max(20.0, min(peak, 0.6 * stamp_top))" + NL,
          "            if stamp_top is not None:" + NL + "                peak = max(20.0, min(peak, 0.6 * stamp_top))" + NL
          + "            else:                 # v14: no drawn mountains -> hills and highlands, not major peaks (R98)" + NL
          + "                peak = min(peak, ISL_PEAK_CAP_NOSTAMP)" + NL))
L0 = "LC_MEAN_FRAC, LC_PEAK_FRAC = 0.25, 0.45   # R95: of the way from the plain base to the local lone summits" + NL
R.append((L0, L0 + "ISL_PEAK_CAP_NOSTAMP = 2000.0   # v14: the island peak cap where no mountain is drawn" + NL))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
out = S / "l3_uplift_field_v14.py"
assert not out.exists(), "v14 exists: never regenerate a producer in use"
out.write_text(p, encoding="utf-8")
print("wrote", out)
