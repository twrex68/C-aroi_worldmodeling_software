"""Patcher (S12): l3_mountain_lem_v7 -> v8. Lone identity (R22, architecture D step 4: ONE summit per lone at its tier
cap). The Ela Tarem sheet run (mountain_lem_20260925_v2_ela_tarem) grew one lone with twin raw peaks 1.9 m apart that
rescaled to 0.5 m apart 43 km from each other (gate one_summit_per_lone red). v8: after each lone's rescale, cells
within SUMMIT_BAND_M (1.0 m) of the lone's top and more than SUMMIT_SEP_KM (5 km, the gate's radius) from its highest
cell are lowered to top - SUMMIT_BAND_M (a <= ~1.5 m change on the secondary peaks; the landform is kept)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_mountain_lem_v7.py").read_text(encoding="utf-8")
p = p.replace('"""' + NL + 'l3_mountain_lem_v7.py --',
              '"""' + NL + 'l3_mountain_lem_v8.py -- v7 with lone identity enforced: secondary tops within 1 m of a lone\'s summit and > 5 km' + NL
              + 'from it are lowered to summit - 1 m (a twin-peaked Ela Tarem lone broke the one-summit gate).' + NL + NL + 'l3_mountain_lem_v7.py --', 1)
a = "            zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * rl + np.minimum(zi[m] - bl, 0.0)" + NL
assert p.count(a) == 1
add = [
    "            # v8: one summit per lone (R22): secondary tops within SUMMIT_BAND_M of the top and > SUMMIT_SEP_KM away are lowered",
    "            t_ = float(zi[m].max())",
    "            iy_, ix_ = np.unravel_index(np.argmax(np.where(m, zi, -np.inf)), zi.shape)",
    "            yy_, xx_ = np.nonzero(m & (zi >= t_ - SUMMIT_BAND_M))",
    "            far_ = np.hypot(yy_ - iy_, xx_ - ix_) * step > SUMMIT_SEP_KM",
    "            if far_.any():",
    "                zi[yy_[far_], xx_[far_]] = t_ - SUMMIT_BAND_M",
    "                n_sec += int(far_.sum())",
]
p = p.replace(a, a + NL.join(add) + NL, 1)
b = "    lobj = ndimage.find_objects(lab_l)" + NL
assert p.count(b) == 1
p = p.replace(b, b + "    n_sec = 0" + NL, 1)
c = "HILL_CLIP = (0.002, 5.0)"
assert p.count(c) == 1
p = p.replace(c, "SUMMIT_BAND_M, SUMMIT_SEP_KM = 1.0, 5.0   # v8: lone identity" + NL + c, 1)
d = "hill_at_cap_share=g_hill_atc,"
assert p.count(d) == 1
p = p.replace(d, "hill_at_cap_share=g_hill_atc, lone_secondary_tops_lowered=n_sec,", 1)
(S / "l3_mountain_lem_v8.py").write_text(p, encoding="utf-8"); print("v8 written")
