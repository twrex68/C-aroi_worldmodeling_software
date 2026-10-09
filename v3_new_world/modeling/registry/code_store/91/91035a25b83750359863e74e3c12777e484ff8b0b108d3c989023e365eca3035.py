"""Patcher (S12, the critical review of chain N4, 2026-09-26; R99 and the fidelity specification point 11): l3_uplift_field_v11
-> v13 (v12 was the rejected canyon attempt F26 and is skipped).

At the sheet's own scale (1.9 km/px, beside the Colorado Plateau ETOPO resampled to it) the v11 canyon systems read as
raised tablelands ("cookies") on the plains, with side canyons but no trunk canyon: the trunk was a gently waving line
(bends of 110-340 km) one cell wide. v13 (blocks/uplift_v13_canyons.txt) keeps v11's sites, plateau heights, caprock and
trunk grading, and changes:
 - the trunk COURSE: an entrenched-meander course (band-passed direction noise around a 35-70 km bend length on two slow
   large bends, no self-crossing, exactly inflow to outflow); the driver (v13) cuts the inner gorge along it;
 - the OUTLINE: more lobes and a stronger warp; the escarpment width varies along the rim (0.5-1.5 x);
 - the START: a seeded multi-scale relief (12/6/3 km, 2.5% of the plateau height), so the ramps do not carry straight D8
   consequents (the F26 / F19 smooth-ramp failure);
 - the CAPROCK: erodibility x exp(0.35 n) (16/8/4 km), so the side canyons are uneven.
And the R98 ISLANDS (the review found the large islands low smooth domes: island 6, 100,000 km2, 'hilly', peaked at
556 m; Iceland, Ireland, Britain, Hokkaido and Tasmania peak at 1.0-2.5 km): the peak range of the rolling, hilly and
rugged characters scales with size, x clip((area / 5,000 km2)^0.25, 1, 2.2); and 1-5 seeded HIGHLAND CENTRES (radius
20-45% of the island's, amplitude 0.55-1.0) stand over a lowered coastal dome (0.55 x), so islands carry highlands,
lowlands and basins instead of one dome. The flat character is unchanged.
And the R95 LONE-CLUSTER UPLANDS (the review found them narrow skirts of ~25-50 km around each lone group, with the plain
left flat between the groups, and barely carved: 16% of the cells cut > 100 m): --lc-sigma-km (the membership scale;
default 25 = v11) lets the upland span the gaps between a cluster's lones and to the near range, and --lc-k (the
upland erodibility; default 1.5 = v11) lets the driver carve it (window tests lc_tests: T 30 Myr with erodibility x3
cut 55% of the cells > 300 m).
Null path: without --canyons the canyon block changes nothing; without --island-uplands the island change is inert;
--lc-sigma-km 25 --lc-k 1.5 is v11's lone-cluster upland."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
B = Path(__file__).resolve().parent / "blocks"
p = (S / "l3_uplift_field_v11.py").read_text(encoding="utf-8")
old_block = (B / "uplift_v11_canyons.txt").read_text(encoding="utf-8")
new_block = (B / "uplift_v13_canyons.txt").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_uplift_field_v11.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_uplift_field_v13.py -- v11 with the R99 canyon systems rebuilt for the review: an entrenched-meander trunk' + NL
              + 'course (the driver cuts the gorge), a more organic outline and escarpment, a rough start and a varied caprock; and' + NL
              + 'R98 islands with size-scaled peaks and seeded highland centres.' + NL + NL
              + 'l3_uplift_field_v11.py --', 1)
assert p.count(old_block) == 1, "the v11 canyon block is not verbatim in v11"
p = p.replace(old_block, new_block)
R_isl = []
R_isl.append(("            peak = float(rng_i.uniform(lo_, hi_))" + NL,
              "            peak = float(rng_i.uniform(lo_, hi_))" + NL
              + "            if name != 'flat':   # v13: larger islands stand higher (Iceland, Britain, Hokkaido, Tasmania: 1-2.5 km peaks)" + NL
              + "                peak *= float(np.clip((sizes[i] / 5000.0) ** 0.25, 1.0, 2.2))" + NL))
R_isl.append(("            u_i = (0.7 * dn_ + 0.3 * ridge) * (0.75 + 0.25 * n3)" + NL,
              "            u_i = (0.7 * dn_ + 0.3 * ridge) * (0.75 + 0.25 * n3)" + NL
              + "            if name != 'flat' and m.sum() >= 60:   # v13: 1-5 seeded HIGHLAND CENTRES over a lowered coastal dome (R98 variety)" + NL
              + "                R_is = float(np.sqrt(sizes[i] / np.pi))" + NL
              + "                n_c = int(min(5, 1 + sizes[i] // 20000.0))" + NL
              + "                inner = np.argwhere(m & (dn_ > 0.35))" + NL
              + "                if inner.size:" + NL
              + "                    Yb_, Xb_ = np.mgrid[0:m.shape[0], 0:m.shape[1]]" + NL
              + "                    bumps = np.zeros(m.shape, np.float64)" + NL
              + "                    for _c in range(n_c):" + NL
              + "                        cy_b, cx_b = inner[int(rng_i.integers(len(inner)))]" + NL
              + "                        rc_b = float(rng_i.uniform(0.2, 0.45)) * R_is" + NL
              + "                        ac_b = float(rng_i.uniform(0.55, 1.0))" + NL
              + "                        d2_b = ((Yb_ - cy_b) * dy) ** 2 + ((Xb_ - cx_b) * dx) ** 2" + NL
              + "                        bumps = np.maximum(bumps, ac_b * np.exp(-0.5 * d2_b / rc_b ** 2))" + NL
              + "                    u_i = np.maximum(0.55 * u_i, bumps * (0.8 + 0.2 * n3) * np.clip(dn_ / 0.15, 0.0, 1.0))" + NL
              + "                    del Yb_, Xb_, bumps, d2_b" + NL))
R_isl.append(('    ap.add_argument("--canyons", default="", help="v11: R99 canyon plateaus, e.g. large,medium")' + NL,
              '    ap.add_argument("--canyons", default="", help="v11: R99 canyon plateaus, e.g. large,medium")' + NL
              + '    ap.add_argument("--lc-sigma-km", type=float, default=LC_SIGMA_KM, help="v13: R95 lone-cluster membership scale (km; v11 25)")' + NL
              + '    ap.add_argument("--lc-k", type=float, default=1.5, help="v13: R95 lone-cluster upland erodibility (v11 1.5)")' + NL))
R_isl.append(('        mem = ndimage.gaussian_filter(seed_m.astype(np.float32), LC_SIGMA_KM / px)' + NL,
              '        mem = ndimage.gaussian_filter(seed_m.astype(np.float32), a.lc_sigma_km / px)   # v13: --lc-sigma-km' + NL))
R_isl.append(('            u[lc] = u_l[lc]; k[lc] = 1.5 * (1.0 + 0.15 * n2[lc]); acc[lc] = LC_ACC; dm[lc] = 1.0' + NL,
              '            u[lc] = u_l[lc]; k[lc] = a.lc_k * (1.0 + 0.15 * n2[lc]); acc[lc] = LC_ACC; dm[lc] = 1.0   # v13: --lc-k' + NL))
R_isl.append(('upl_rep["lone_cluster"] = dict(px=int(lc.sum()), clusters=int(ok_ids.size), sigma_km=LC_SIGMA_KM,',
              'upl_rep["lone_cluster"] = dict(px=int(lc.sum()), clusters=int(ok_ids.size), sigma_km=a.lc_sigma_km, k=a.lc_k,'))
for o_, n_ in R_isl:
    assert p.count(o_) == 1, o_[:70]
    p = p.replace(o_, n_)
out = S / "l3_uplift_field_v13.py"
assert not out.exists(), "v13 exists: never regenerate a producer in use"
out.write_text(p, encoding="utf-8")
print("wrote", out)
