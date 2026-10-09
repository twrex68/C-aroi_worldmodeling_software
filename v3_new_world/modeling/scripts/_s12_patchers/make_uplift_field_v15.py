"""Patcher (S12, the critical review of ET v3, 2026-09-26): l3_uplift_field_v14 -> v15.
 (1) A REGIONAL APRON for the R99 canyon plateaus (defect D21, ADQ-106 (b)): at the sheet's scale the systems still stood
     as tablelands on flat plains, where the author asked for canyons "in the northern plains". --canyon-apron F raises
     the plain around each plateau to F x its height at the escarpment foot, fading over CANYON_APRON_W x R beyond the rim
     (the plains rise gently into canyon country; the escarpment still rises above the apron). The apron is rough like
     the plateau (12/6/3 km, 2.5% of the plateau height) so its drainage is dendritic -- F26's smooth apron drew straight
     D8 channels -- and softer than the caprock (erodibility >= 1.0). Default 0 = v14.
 (2) ENCLOSED MARGIN VALLEYS (defect D22): an R91 margin patch ringed only by a range but larger than the 1,000 km2 hole
     limit kept the low foothill uplift inside a range dome that treated it as an edge, so the range drained into it
     along straight radial lines (the ET v3 "starburst", margin component 943 px ~2,400 km2, uplift 0.27 in a 0.66 range).
     --hole-max-margin-km2 A lets components that are >= 90% margin join the enclosed holes up to A km2 (0.85 x the
     range's smoothed uplift, the funnel filled). Plain holes keep the 1,000 km2 limit. Default 1000 = v14.
Null path: --canyon-apron 0 --hole-max-margin-km2 1000 (= v14)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_uplift_field_v14.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_uplift_field_v14.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_uplift_field_v15.py -- v14 with a regional apron around the canyon plateaus (--canyon-apron) and enclosed' + NL
              + 'margin valleys up to --hole-max-margin-km2 joining the enclosed holes (no radial starbursts).' + NL + NL
              + 'l3_uplift_field_v14.py --', 1)
R = []
L0 = "ISL_PEAK_CAP_NOSTAMP = 2000.0   # v14: the island peak cap where no mountain is drawn" + NL
R.append((L0, L0 + "CANYON_APRON_W = 0.6               # v15: the canyon apron fades over this x R beyond the rim" + NL))
R.append(('    ap.add_argument("--canyons", default="", help="v11: R99 canyon plateaus, e.g. large,medium")' + NL,
          '    ap.add_argument("--canyons", default="", help="v11: R99 canyon plateaus, e.g. large,medium")' + NL
          + '    ap.add_argument("--canyon-apron", type=float, default=0.0, help="v15: regional apron at the escarpment foot, share of the plateau height (0 = v14)")' + NL
          + '    ap.add_argument("--hole-max-margin-km2", type=float, default=1000.0, help="v15: enclosed margin valleys up to this size join the enclosed holes (1000 = v14)")' + NL))
# (2) enclosed margin valleys
R.append(("    enc_ids = np.setdiff1d(np.arange(1, nh + 1)[sizes_h <= HOLE_MAX_KM2], touch_ids)" + NL,
          "    frac11_ = np.asarray(ndimage.mean((cls == 11).astype(np.float32), labh, np.arange(1, nh + 1))) if nh else np.zeros(0)   # v15" + NL
          + "    ok_size_ = (sizes_h <= HOLE_MAX_KM2) | ((sizes_h <= a.hole_max_margin_km2) & (frac11_ >= 0.9))" + NL
          + "    enc_ids = np.setdiff1d(np.arange(1, nh + 1)[ok_size_], touch_ids)" + NL))
# (1) the apron
R.append(("            plat = plat + 0.025 * H_p * rim * unit_multi(dkm.shape, (12.0, 6.0, 3.0), \"canyon_rough\", kind)" + NL,
          "            plat = plat + 0.025 * H_p * rim * unit_multi(dkm.shape, (12.0, 6.0, 3.0), \"canyon_rough\", kind)" + NL
          + "            apron_zone = np.zeros(dkm.shape, bool)" + NL
          + "            if a.canyon_apron > 0:   # v15: the plains rise gently into the plateau's foot (D21), rough like the plateau" + NL
          + "                d_out = np.maximum(dw_ - R_eff, 0.0)" + NL
          + "                ap_ = a.canyon_apron * H_p * (1.0 - smoothstep(d_out / (CANYON_APRON_W * R_km))) * (1.0 - rim) * (1.0 + 0.10 * nm_)" + NL
          + "                ap_ = ap_ + 0.025 * H_p * (1.0 - rim) * (ap_ > 1.0) * unit_multi(dkm.shape, (12.0, 6.0, 3.0), \"canyon_apron\", kind)" + NL
          + "                apron_zone = (ap_ > plat) & (ap_ > 5.0)" + NL
          + "                plat = np.maximum(plat, ap_)" + NL))
R.append(("            kc_ = kc_ * kvar" + NL,
          "            kc_ = kc_ * kvar" + NL
          + "            if apron_zone.any():   # v15: the apron is softer than the caprock" + NL
          + "                sub_k_ = kc_[ya:yb, xa:xb]" + NL
          + "                sub_k_[apron_zone] = np.maximum(sub_k_[apron_zone], kvar[ya:yb, xa:xb][apron_zone])" + NL))
R.append(("                                   course_sinuosity=sinu, backslope_toward_deg=",
          "                                   course_sinuosity=sinu, apron_px=int(apron_zone.sum()), apron_frac=a.canyon_apron, backslope_toward_deg="))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
out = S / "l3_uplift_field_v15.py"
assert not out.exists(), "v15 exists: never regenerate a producer in use"
out.write_text(p, encoding="utf-8")
print("wrote", out)
