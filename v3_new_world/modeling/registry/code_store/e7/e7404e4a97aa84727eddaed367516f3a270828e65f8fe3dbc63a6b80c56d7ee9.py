"""Patcher (S12; the ET prototype review of 2026-09-25): l3_plains_stage_v3 -> v4.
 (1) CANYONS move to Stage C v11 / driver v12 (canyon plateaus carved by the landscape model around an antecedent
     trunk). The v3 stamp (a lobed disc and rasterised grooves; "a circular raised pedestal crossed by a decorative
     groove", spec point 11) now runs only with --stamp-canyons (legacy). Its `hw` no longer shadows the window height:
     that shadowing broke the v3 report on the ET prototype.
 (2) PLAINS VARIETY NOISE is domain-warped. The lattice value noise's level sets run along the raster axes, and the
     terraced v3 variety drew straight N-S / E-W escarpments.
 (3) ANTECEDENT CARVE. The variety field (R98) is a deliberate height change, but on the ET prototype its lows made
     closed basins up to 154,000 km2 that no local breach could drain. The plains' trunk channels on the PRE-variety
     surface (>= ANT_ACC_KM2) keep their courses: walking them downstream, each receiver is lowered to fall below its
     donor (compiled kernel, cut <= ANT_MAX_CUT_M, unheld plain cells only). This is antecedent drainage: the rivers were
     there before the swells rose. The dissection then widens those lines into valleys.
 (5) CLIFF SHARES by physical coastline length (D10), mainland and islands separately.
 (4) SUPER RIVERS (R97) traced on this surface (blocks/plains_v4_super_rivers.txt). v3's L8 record path was a
     straight D8 line: a canal ending in a circular bowl. v4 has a smoothed valley centreline, quasi-periodic meanders
     of about 11 widths, oxbow scars at the bend apices, a lobate fan delta and wandering distributaries.
Null path: without --plains-variety / --super-rivers v4 equals v3 (the canyon stamp needs --stamp-canyons)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_plains_stage_v3.py").read_text(encoding="utf-8")
blk_sr = (Path(__file__).resolve().parent / "blocks" / "plains_v4_super_rivers.txt").read_text(encoding="utf-8")
assert p.count('"""' + NL + 'l3_plains_stage_v3.py --') == 1
p = p.replace('"""' + NL + 'l3_plains_stage_v3.py --',
              '"""' + NL + 'l3_plains_stage_v4.py -- v3 with canyons moved to Stage C v11 / driver v12 (the stamp is legacy, --stamp-canyons),' + NL
              + 'domain-warped plains-variety noise, the antecedent carve of the pre-variety trunks, and super rivers traced on this surface' + NL
              + 'with width-scaled meanders, bend-apex oxbows and a lobate fan delta.' + NL + NL
              + 'l3_plains_stage_v3.py --', 1)
R = []
R.append(("import numpy as np" + NL, "import numpy as np" + NL + "from numba import njit" + NL))
R.append(("SUPER_STEM_FRAC, SUPER_MIN_KM = 0.05, 800.0   # R97" + NL,
          "SUPER_STEM_FRAC, SUPER_MIN_KM = 0.05, 800.0   # R97" + NL
          + "ANT_ACC_KM2, ANT_MAX_CUT_M, ANT_EPS_PER_KM, ANT_SPREAD_PX = 1000.0, 350.0, 0.05, 2.0   # v4: antecedent carve of the pre-variety trunks" + NL
          + "SUPER_TRACE_MIN_FRAC = 0.6                 # v4: a super river needs a main stem of at least 0.6 x SUPER_MIN_KM on this surface" + NL
          + NL + NL
          + "@njit(cache=True)" + NL
          + "def antecedent_carve(order_desc, recv, z, chan, free, dist_m, eps_per_m, max_cut):" + NL
          + "    '''v4: walk the pre-variety channel cells downstream; lower each free receiver below its donor (cut capped).'''" + NL
          + "    n = 0" + NL
          + "    for i in range(order_desc.size):" + NL
          + "        c = order_desc[i]" + NL
          + "        if not chan[c]:" + NL
          + "            continue" + NL
          + "        r = recv[c]" + NL
          + "        if r < 0 or not free[r]:" + NL
          + "            continue" + NL
          + "        lim = z[c] - eps_per_m * dist_m[c]" + NL
          + "        if z[r] > lim:" + NL
          + "            new = lim" + NL
          + "            if z[r] - new > max_cut:" + NL
          + "                new = z[r] - max_cut" + NL
          + "            z[r] = new" + NL
          + "            n += 1" + NL
          + "    return n" + NL))
R.append(('    ap.add_argument("--canyons", default="")' + NL,
          '    ap.add_argument("--canyons", default="")' + NL
          + '    ap.add_argument("--stamp-canyons", action="store_true", help="v4: the legacy v3 canyon stamp (canyons are Stage C v11 / driver v12)")' + NL))
# (2) warped noise
R.append(("    def unit_noise_f(scale_km, *k_, octaves=3):" + NL
          + "        f_ = NZ.value_noise((H, W), max(2.0, scale_km / step), *keys, \"v3\", *k_, octaves=octaves).astype(np.float32)" + NL
          + "        return np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5)" + NL,
          "    def unit_noise_f(scale_km, *k_, octaves=3):" + NL
          + "        # v4: DOMAIN-WARPED value noise (the lattice noise's level sets run along the raster axes)" + NL
          + "        s_px = max(2.0, scale_km / step)" + NL
          + "        f_ = NZ.value_noise((H, W), s_px, *keys, \"v3\", *k_, octaves=octaves).astype(np.float32)" + NL
          + "        w1 = NZ.value_noise((H, W), 1.7 * s_px, *keys, \"v4w1\", *k_, octaves=2).astype(np.float32)" + NL
          + "        w2 = NZ.value_noise((H, W), 1.7 * s_px, *keys, \"v4w2\", *k_, octaves=2).astype(np.float32)" + NL
          + "        Yg, Xg = np.mgrid[0:H, 0:W].astype(np.float32)" + NL
          + "        Yg += np.float32(0.6 * s_px) * w1; Xg += np.float32(0.6 * s_px) * w2" + NL
          + "        del w1, w2" + NL
          + "        f_ = ndimage.map_coordinates(f_, [Yg, Xg], order=1, mode=\"nearest\").astype(np.float32)" + NL
          + "        del Yg, Xg" + NL
          + "        return np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5)" + NL))
# (1) the canyon stamp is legacy; its hw no longer shadows the window height
R.append(("    if a.canyons:" + NL + "        kinds_ = [k_.strip() for k_ in a.canyons.split(\",\") if k_.strip()]" + NL,
          "    if a.canyons and not a.stamp_canyons:" + NL
          + "        rep[\"canyons_R99\"] = dict(note=\"built as Stage C v11 / driver v12 canyon plateaus (landscape-model carving); the v3 stamp is legacy (--stamp-canyons)\")" + NL
          + "    if a.canyons and a.stamp_canyons:" + NL + "        kinds_ = [k_.strip() for k_ in a.canyons.split(\",\") if k_.strip()]" + NL))
R.append(("                hw = np.maximum(kw * depth_km, 2.0 * min(dy, dx))" + NL + "                t_c = dl / hw" + NL,
          "                hw_c = np.maximum(kw * depth_km, 2.0 * min(dy, dx))" + NL + "                t_c = dl / hw_c" + NL))
# (3) the antecedent carve, before the variety field is recorded
R.append(("    vfield = (zs - zs_before_v).astype(np.float32)" + NL,
          "    if a.plains_variety and qv.any():" + NL
          + "        # v4: ANTECEDENT CARVE: the pre-variety trunks keep their courses through the variety's rises" + NL
          + "        # the routing runs on the pre-variety surface ROUGHENED by seeded 2-6 km relief, so the trunks wander as rivers do" + NL
          + "        # (on the smooth base plains D8 draws straight lines; carved as they were, the QA alignment index rose from 2.0 to 5.2)" + NL
          + "        rough_ = 18.0 * unit_noise_f(6.0, \"ant_rough6\", octaves=2) + 8.0 * unit_noise_f(2.5, \"ant_rough2\", octaves=1)" + NL
          + "        zf0, rc0, ds0, ac0 = network(zs_before_v + rough_, geom, outlets, weights)" + NL
          + "        del rough_" + NL
          + "        ch0 = ((ac0 >= ANT_ACC_KM2) & qv).ravel()" + NL
          + "        ord0 = np.argsort(-np.asarray(zf0).ravel(), kind=\"stable\").astype(np.int64)" + NL
          + "        zfl = zs.astype(np.float64).ravel().copy()" + NL
          + "        n_ant = antecedent_carve(ord0, np.asarray(rc0).astype(np.int64).ravel(), zfl, ch0, qv.ravel().copy(), np.asarray(ds0, np.float64).ravel()," + NL
          + "                                 ANT_EPS_PER_KM / 1000.0, ANT_MAX_CUT_M)" + NL
          + "        cut_a = zs.astype(np.float64).ravel() - zfl" + NL
          + "        # the cut is a valley, not a slot: spread laterally (grey dilation with a Gaussian falloff); the channel keeps its full cut" + NL
          + "        c2_ = cut_a.reshape(H, W)" + NL
          + "        spread_ = c2_.copy()" + NL
          + "        for dd_ in range(1, int(3 * ANT_SPREAD_PX) + 1):" + NL
          + "            fct = float(np.exp(-0.5 * (dd_ / ANT_SPREAD_PX) ** 2))" + NL
          + "            spread_ = np.maximum(spread_, fct * ndimage.grey_dilation(c2_, size=(2 * dd_ + 1, 2 * dd_ + 1)))" + NL
          + "        zs = np.where(qv, zs.astype(np.float64) - spread_, zs.astype(np.float64)).astype(np.float32)" + NL
          + "        cut_a = spread_.ravel()" + NL
          + "        del c2_, spread_" + NL
          + "        rep[\"antecedent_carve_v4\"] = dict(channel_px=int(ch0.sum()), cells_lowered=int(n_ant), acc_km2=ANT_ACC_KM2, max_cut_m=ANT_MAX_CUT_M," + NL
          + "                                           cut_m_p50_p99_max=[round(float(np.percentile(cut_a[cut_a > 0.01], q_)), 1) for q_ in (50, 99)] + [round(float(cut_a.max()), 1)] if (cut_a > 0.01).any() else None)" + NL
          + "        say(f\"antecedent carve: {int(n_ant)} channel cells lowered through the variety rises\")" + NL
          + "        del zf0, rc0, ds0, ac0, ch0, ord0, zfl, cut_a" + NL
          + "    vfield = (zs - zs_before_v).astype(np.float32)" + NL))
# (5) D10: cliff shares by PHYSICAL coastline length (spec point 11), mainland and islands reported separately
R.append(("        island_cell = (lab_c > 0) & (lab_c != main_c) & (size_c[lab_c] < ISL_MAX_KM2)" + NL,
          "        island_cell = (lab_c > 0) & (lab_c != main_c) & (size_c[lab_c] < ISL_MAX_KM2)" + NL
          + "        # v4: each coast cell's coastline length: its edges shared with the sea (N/S edges are one E-W step long," + NL
          + "        # E/W edges one N-S step; per-cell metric), so shares are physical lengths, not pixel counts (D10)" + NL
          + "        ew_ = np.hypot(np.asarray(geom['gyx'], np.float64), np.asarray(geom['gxx'], np.float64))" + NL
          + "        ns_ = np.hypot(np.asarray(geom['gyy'], np.float64), np.asarray(geom['gxy'], np.float64))" + NL
          + "        sp_ = np.pad(seaC, 1, constant_values=False)" + NL
          + "        clen = np.where(landC, (sp_[:-2, 1:-1].astype(np.float64) + sp_[2:, 1:-1]) * ew_ + (sp_[1:-1, :-2].astype(np.float64) + sp_[1:-1, 2:]) * ns_, 0.0)" + NL
          + "        del sp_, ew_, ns_" + NL))
R.append(("            n_gc = int(gcoast.sum())" + NL + "            have = int((gcoast & cliff).sum())" + NL,
          "            n_gc = int(gcoast.sum())" + NL + "            have = int((gcoast & cliff).sum())" + NL
          + "            L_gc = float(clen[gcoast].sum()); L_have = float(clen[gcoast & cliff].sum())   # v4: km of coastline" + NL))
R.append(("                cliff_rep[grp] = dict(coast_px=n_gc, existing_share=round(have / max(n_gc, 1), 4), target_share=share, added_px=0)" + NL,
          "                cliff_rep[grp] = dict(coast_px=n_gc, coast_km=round(L_gc, 1), existing_share=round(have / max(n_gc, 1), 4)," + NL
          + "                                      existing_share_by_length=round(L_have / max(L_gc, 1e-9), 4), target_share=share, added_px=0)" + NL))
R.append(("            target = share * n_gc" + NL, "            target = share * L_gc                 # v4: by length" + NL))
R.append(("            covered = have; drops = []" + NL, "            covered = L_have; drops = []" + NL))
R.append(("                room = int(target - covered)" + NL,
          "                room_km = target - covered" + NL))
R.append(("                if new_px > room:" + NL
          + "                    d2 = (sy - (ay - sl_[0].start)) ** 2 + (sx - (ax - sl_[1].start)) ** 2" + NL
          + "                    keep = np.argsort(d2)[:max(room, 1)]" + NL
          + "                    sy, sx = sy[keep], sx[keep]" + NL,
          "                cl_ = clen[sl_][sy, sx]" + NL
          + "                if float(cl_.sum()) > room_km:" + NL
          + "                    d2 = (sy - (ay - sl_[0].start)) ** 2 + (sx - (ax - sl_[1].start)) ** 2" + NL
          + "                    o2_ = np.argsort(d2); cs_ = np.cumsum(cl_[o2_])" + NL
          + "                    keep = o2_[:max(int(np.searchsorted(cs_, room_km)) + 1, 1)]" + NL
          + "                    sy, sx = sy[keep], sx[keep]" + NL))
R.append(("                covered += int(segm.sum())" + NL,
          "                covered += float(clen[sl_][segm].sum())" + NL))
R.append(("            cliff_rep[grp] = dict(coast_px=n_gc, existing_share=round(have / max(n_gc, 1), 4), target_share=share," + NL
          + "                                  added_px=int((new_arcs & gmask).sum()), achieved_share=round(covered / max(n_gc, 1), 4)," + NL,
          "            cliff_rep[grp] = dict(coast_px=n_gc, coast_km=round(L_gc, 1), existing_share_by_length=round(L_have / max(L_gc, 1e-9), 4), target_share=share," + NL
          + "                                  added_px=int((new_arcs & gmask).sum()), achieved_share_by_length=round(covered / max(L_gc, 1e-9), 4)," + NL
          + "                                  achieved_share_px=round(int(((new_arcs | cliff) & gcoast).sum()) / max(n_gc, 1), 4)," + NL))
for o, n in R:
    assert p.count(o) == 1, o[:90]
    p = p.replace(o, n)
# (4) the super-river block
i0 = p.index("    # ---- v3: R97 SUPER RIVERS")
i1 = p.index('    rep["super_rivers_R97"] = super_rep' + NL) + len('    rep["super_rivers_R97"] = super_rep' + NL)
p = p[:i0] + blk_sr + p[i1:]
out = S / "l3_plains_stage_v4.py"
assert not out.exists(), "REFUSED: v4 exists"
out.write_text(p, encoding="utf-8")
print("wrote", out)
