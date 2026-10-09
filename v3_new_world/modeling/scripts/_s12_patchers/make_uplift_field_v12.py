"""Patcher (S12, R99 review beside the Colorado Plateau ETOPO window, 2026-09-25): l3_uplift_field_v11 -> v12.
Beside the Earth window at equal scale the v11 canyon systems still read as ISOLATED tablelands in the plains ("a
circular raised pedestal", spec point 11). Their trunk river was a thin line without the Grand Canyon's hallmark, a
deep, sinuous, entrenched gorge.
 (1) REGIONAL SWELL: a quarter of the plateau height rises as a broad swell out to 1.8 R. The plateau sits on a
     regional upland that blends into the plains; the escarpments carry the other three quarters.
 (2) SOFTER ESCARPMENTS: the rim widths run from 0.12 R (was 0.08 R) up to 0.5 R on the backslope.
 (3) ENTRENCHED MEANDERS: the trunk's sinuosity amplitudes are 8% / 3.5% / 1.5% of its length (was 5.5 / 2.5 /
     1.2), with 4-7 waves.
 (4) THE INNER GORGE: the pre-carve plateau is cut along the trunk to its floor within a corridor (6 km half-width for
     the large system, 4 km for the medium), with a stepped wall. The landscape model starts from a canyon and carves
     its side canyons and benches.
Null path: without --canyons nothing changes (v10/v11)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_uplift_field_v11.py").read_text(encoding="utf-8")
assert p.count('"""' + NL + 'l3_uplift_field_v11.py --') == 1
p = p.replace('"""' + NL + 'l3_uplift_field_v11.py --',
              '"""' + NL + 'l3_uplift_field_v12.py -- v11 with the R99 canyon plateaus on a regional swell, softer escarpments, entrenched' + NL
              + 'meanders and a pre-cut inner gorge along the antecedent trunk.' + NL + NL
              + 'l3_uplift_field_v11.py --', 1)
R = []
R.append(("            w_rim = R_km * (0.08 + 0.42 * np.clip(face, 0.0, 1.0) ** 2)",
          "            w_rim = R_km * (0.12 + 0.38 * np.clip(face, 0.0, 1.0) ** 2)   # v12: softer escarpments"))
R.append(("            plat = H_p * rim * tilt * (1.0 + 0.03 * nm_)",
          "            swell = smoothstep((1.8 * R_km - dw_) / (0.8 * R_km))          # v12: the regional swell (a quarter of the height, out to 1.8 R)" + NL
          + "            plat = H_p * (0.25 * swell + 0.75 * rim) * tilt * (1.0 + 0.03 * nm_)"))
R.append(("            amp_ = Lpx * np.array([0.055, 0.025, 0.012]) * rngC.uniform(0.7, 1.3, 3)",
          "            amp_ = Lpx * np.array([0.08, 0.035, 0.015]) * rngC.uniform(0.7, 1.3, 3)   # v12: entrenched meanders"))
R.append(("            waves = float(rngC.uniform(3.0, 5.5)); phs = rngC.uniform(0, 2 * np.pi, 3)",
          "            waves = float(rngC.uniform(4.0, 7.0)); phs = rngC.uniform(0, 2 * np.pi, 3)"))
R.append(("                plat = plat * (1.0 - 0.12 * np.exp(-d_tr / (0.45 * R_km)))" + NL,
          "                plat = plat * (1.0 - 0.12 * np.exp(-d_tr / (0.45 * R_km)))" + NL
          + "                # v12: the INNER GORGE, cut to the trunk floor within a corridor, a stepped wall (4 benches)" + NL
          + "                w_g = 6.0 if kind == 'large' else 4.0" + NL
          + "                tg_ = np.clip(d_tr / w_g, 0.0, 1.0) * 4.0" + NL
          + "                flg_ = np.floor(tg_); frg_ = tg_ - flg_" + NL
          + "                stp_ = (flg_ + smoothstep((frg_ - 0.5) / 0.5)) / 4.0" + NL
          + "                plat = np.where(d_tr < w_g, plat * stp_, plat)" + NL))
R.append(("            cells = sub_ok & (plat > 5.0)" + NL + "            # the trunk:",
          "            cells = sub_ok & (plat > 5.0)" + NL + "            # the trunk:"))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
out = S / "l3_uplift_field_v12.py"
assert not out.exists(), "REFUSED: v12 exists"
out.write_text(p, encoding="utf-8")
print("wrote", out)
