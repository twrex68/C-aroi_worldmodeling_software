"""Patcher (S12, R102 follow-up, 2026-09-26): l3_uplift_field_v16 -> v17.
 The region memberships come from c1_rough_regions_v2 instead of v1 (why: two defects of v1 found by the all-sheet
 bindings, agent C second task):
  (1) MEMORY: v1 stacks one bbox-sized float64 distance array per province before the minimum
      (c1_rough_regions_v1.py:215-222); Kethara's KE-2 (265 provinces, bbox 8,070 x 5,088) asked for 81.1 GiB and failed.
      v2 keeps a running minimum in each province's own sub-box (exact).
  (2) PINHOLES: v1 accepted a bilinear distance below 0.5 x the BIG sentinel (c1_rough_regions_v1.py:213-216), so a cell
      beside a 1/Q water block whose neighbour was unreachable got 625,000+ km and membership 0 (KU-1c 0.83 -> 0 at
      y586 x4005; ALT-4 0.39 -> 0 at y1773 x5766). v2 uses the bilinear value only where every weighted neighbour is
      finite, else the nearest block's value.
 On Ela Tarem and LP every membership, kind-fraction, tilt and core array of v2 equals v1's bit-for-bit (scratch
 test_regions_v2_vs_v1.py), so v17 = v16 there. Null path: no --regions (= v16 = v15)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_uplift_field_v16.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_uplift_field_v16.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_uplift_field_v17.py -- v16 with the region memberships from c1_rough_regions_v2 (a running minimum: any number of' + NL
              + 'provinces; no sentinel pinholes beside water blocks). Identical to v16 on ET and LP.' + NL + NL
              + 'l3_uplift_field_v16.py --', 1)
R = []
R.append(("        import c1_rough_regions_v1 as RR16" + NL, "        import c1_rough_regions_v2 as RR16   # v17" + NL))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
out = S / "l3_uplift_field_v17.py"
assert not out.exists(), "v17 exists: never regenerate a producer in use"
out.write_text(p, encoding="utf-8")
print("wrote", out)
