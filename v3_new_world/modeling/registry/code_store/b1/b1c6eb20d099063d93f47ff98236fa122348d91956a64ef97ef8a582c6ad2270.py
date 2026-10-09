from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_l8_route_sheet_v6.py").read_text(encoding="utf-8")


def R(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)


R('"""\nc1_l8_route_sheet_v6.py -- v5 + R75-1',
  '"""\nc1_l8_route_sheet_v7.py -- v6 + MOUNTAIN VALLEYS ARE BREACHED, NOT FILLED (the author on the p6\n'
  'plate: "dont fill mountain valleys with water ... almost all of which should have drainage paths\n'
  'through passes and down slopes. You\'ve filled every mountain valley because the scale of terrain is\n'
  'incorrectly reading them as closed since pixel resolution is still multiple kilometers").\n'
  '  * A significant depression whose RIM (2-px band) or FLOOR is >= 50% mountain classes (range 4,\n'
  '    lone 5, hill 6, pass_authored 7, valley 8, pass_corridor 9; NOT rift 10) is BREACHED: its\n'
  '    sub-pixel outlet is taken as real, so it drains through its lowest pass (forced through-flow,\n'
  '    never endorheic, never flagged).\n'
  '  * It keeps a small VALLEY LAKE on its floor (pixels within TARN_M = 20 m of its lowest point).\n'
  '    Only that holds water and evaporates; the rest of the valley floor is land.\n'
  '  * Lowland/plains depressions are still judged by water balance (R74-3); ruled lakes, rules\n'
  '    unchanged.\n\n'
  'c1_l8_route_sheet_v6.py -- v5 + R75-1')
R('GEN = RF / f"l8_routing_20260923_v6_{a.tag}"', 'GEN = RF / f"l8_routing_20260923_v7_{a.tag}"')
R('A_SIG_KM2 = 100.0\n', 'A_SIG_KM2 = 100.0\nMTN_CLS = (4, 5, 6, 7, 8, 9)\nMTN_FRAC = 0.5\nTARN_M = 20.0\n')
# ---- classify breached depressions right after the reservoir summary print
R('''    print(f"  reservoirs: {nres:,} ({int(res_rule.sum())} holding ruled lakes); "''',
  '''    # ---- mountain valleys: breach, not fill ------------------------------------------------
    clsP = Pz["cls"]
    is_mtn = np.isin(clsP, MTN_CLS)
    dep_lab = np.where(res_rule[np.maximum(lab - 1, 0)] == 0, lab, 0) * (lab > 0)
    rim = ndimage.binary_dilation(dep_lab > 0, iterations=2) & (dep_lab == 0) & land
    lab_d = ndimage.maximum_filter(dep_lab, size=5)
    rl = lab_d[rim]
    rim_n = np.bincount(rl, minlength=nres + 1)[1:]
    rim_m = np.bincount(rl, weights=is_mtn[rim].astype(float), minlength=nres + 1)[1:]
    fl = dep_lab[dep_lab > 0]
    fl_n = np.bincount(fl, minlength=nres + 1)[1:]
    fl_m = np.bincount(fl, weights=is_mtn[dep_lab > 0].astype(float), minlength=nres + 1)[1:]
    rim_f = rim_m / np.maximum(rim_n, 1)
    fl_f = fl_m / np.maximum(fl_n, 1)
    res_breach = (res_rule == 0) & ((rim_f >= MTN_FRAC) | (fl_f >= MTN_FRAC))
    zmin = np.full(nres + 1, np.inf)
    np.minimum.at(zmin, labf[labf > 0], zc.ravel()[labf > 0])
    tarn_full = (labf > 0) & res_breach[np.maximum(labf - 1, 0)] & (zc.ravel() <= zmin[labf] + TARN_M)
    res_rule[res_breach] = 1                                  # forced through-flow via the pass
    print(f"  mountain valleys BREACHED: {int(res_breach.sum()):,} of {int((res_rule == 1).sum() - len(lake_res)):,} forced; "
          f"valley-lake px {int(tarn_full.sum()):,}")
    print(f"  reservoirs: {nres:,} ({int(res_rule.sum())} holding ruled lakes); "''')
# ---- water-holding mask
R('''    in_res = labf[ly * Ww + lx] > 0''',
  '''    in_res = labf[ly * Ww + lx] > 0
    _br = res_breach[np.maximum(labf[ly * Ww + lx] - 1, 0)] & in_res
    in_wat = in_res & (~_br | tarn_full[ly * Ww + lx])        # breached valleys: only the valley lake holds water''')
R('''    lp_ph[in_res] = P_px[in_res]''', '''    lp_ph[in_wat] = P_px[in_wat]''')
R('''        res_loss_ph[:, k] = np.bincount(resid_px[in_res], weights=(E_w[in_res, k] * m3[in_res]), minlength=nres)[:nres]''',
  '''        res_loss_ph[:, k] = np.bincount(resid_px[in_wat], weights=(E_w[in_wat, k] * m3[in_wat]), minlength=nres)[:nres]''')
R('''    e_in = np.isin(resid_px, endo) & in_res''', '''    e_in = np.isin(resid_px, endo) & in_wat''')
R('''    lp2[in_res & ~e_in] = P_px[in_res & ~e_in]''', '''    lp2[in_wat & ~e_in] = P_px[in_wat & ~e_in]''')
# ---- lakes table: only ruled lakes (breached valleys also have res_rule 1 now)
R('''        if res_rule[r_]:
            lakes_tab.append''', '''        if res_lakes[r_]:
            lakes_tab.append''')
# ---- outputs
R('''                        F_filled=Ff.astype(np.float32))''', '''                        F_filled=Ff.astype(np.float32), valley_lake=tarn_full.reshape(Hh, Ww),
                        breached=(res_breach[np.maximum(lab - 1, 0)] & (lab > 0)))''')
R('''               ruled_lakes=lakes_tab, rivers_top=rivers, meander_noise=noise_stats, sinuosity=sin_stats,''',
  '''               ruled_lakes=lakes_tab, rivers_top=rivers, meander_noise=noise_stats, sinuosity=sin_stats,
               mountain_breach=dict(rule="author on p6 plate; rim or floor >= 50% mountain classes", mtn_classes=MTN_CLS,
                                    frac=MTN_FRAC, tarn_m=TARN_M, breached=int(res_breach.sum()),
                                    valley_lake_px=int(tarn_full.sum())),''')
(D / "c1_l8_route_sheet_v7.py").write_text(s, encoding="utf-8")
print("wrote c1_l8_route_sheet_v7.py")
