"""Patcher (S12): l3_uplift_field_v6 -> v7. The LP sheet run (uplift_field_20260925_v6_lp -> heights_v17_20260925_v1_lp)
showed straight parallel E-W channels ("comb") on the R91 foothill band at range fronts: the foothill uplift is a
perfectly planar exponential ramp and the channel-initiation area (6 km2) is dense, so D8 draws consequent parallels at
~1-2 px spacing. v7:
 (1) the foothill and hinterland uplift carry seeded, mean-one multiplicative noise (keys slug, 'uplift_field_v7',
     'margin'; ~12 km wavelength, 3 octaves; x(1 + 0.50 n) foothills, x(1 + 0.30 n) hinterland, n clipped to +-2);
 (2) 15 m of seeded start roughness on the margin cells (keys slug, 'uplift_field_v7', 'margin_start'; ~6 km) so
     low-relief flow meanders instead of running straight;
 (3) the foothill channel-initiation area 6 -> 12 km2 (R91 candidate value, judged on the plates).
Enclosed holes are unchanged (they continue the range)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_uplift_field_v6.py").read_text(encoding="utf-8")
p = p.replace('"""' + NL + 'l3_uplift_field_v6.py --',
              '"""' + NL + 'l3_uplift_field_v7.py -- v6 with seeded noise on the foothill/hinterland uplift ramps, start roughness on the' + NL
              + 'margins and the foothill channel area 12 km2 (the v6 LP sheet run combed the planar foothill ramps into parallel E-W' + NL
              + 'channels).' + NL + NL + 'l3_uplift_field_v6.py --', 1)
a = "        uu = np.where(dmf == 13, 0.5 * uu, uu)" + NL
assert p.count(a) == 1
ins = [
    "        nzm = NZ.value_noise((H, W), 12.0 / px, slug, 'uplift_field_v7', 'margin', octaves=3).astype(np.float32)",
    "        nzm = (nzm - nzm.mean()) / max(float(nzm.std()), 1e-9)",
    "        nm_ = np.clip(nzm[my, mx], -2, 2)",
    "        del nzm",
    "        nz6 = NZ.value_noise((H, W), 6.0 / px, slug, 'uplift_field_v7', 'margin_start', octaves=2).astype(np.float32)",
    "        nz6 = (nz6 - nz6.mean()) / max(float(nz6.std()), 1e-9)",
    "        uu = uu * np.where(hint, 1.0 + 0.30 * nm_, 1.0 + 0.50 * nm_)   # v7: break the planar ramps",
    "        uu = np.clip(uu, 0.0, None)",
]
p = p.replace(a, a + NL.join(ins) + NL, 1)
c3 = "        zs[my, mx] = (base_m + noise5[my, mx]).astype(np.float32)" + NL
assert p.count(c3) == 1
p = p.replace(c3, "        zs[my, mx] = (base_m + noise5[my, mx] + 15.0 * np.clip(nz6[my, mx], -2, 2)).astype(np.float32)   # v7: start roughness" + NL, 1)
b = "acc[my, mx] = np.where(hint, 16.0, 6.0)"
assert p.count(b) == 1
p = p.replace(b, "acc[my, mx] = np.where(hint, 16.0, 12.0)", 1)
(S / "l3_uplift_field_v7.py").write_text(p, encoding="utf-8"); print("v7 written")
