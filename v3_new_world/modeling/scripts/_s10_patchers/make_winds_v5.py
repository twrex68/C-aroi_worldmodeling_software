from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_l5_winds_v4.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70])
    s = s.replace(a, b)


R('c1_l5_winds_v4.py  --  F09/D02: the 2-D, 16-phase wind and stress field, WITH THE',
  'c1_l5_winds_v5.py  --  v4 + OCEANIC SUBTROPICAL ANTICYCLONES (R70-12, author: "build in\n'
  'subtropical highs ... then re run"). ONE CHANGE from v4:\n'
  '  p_H = A_H(t, hemisphere) * exp(-((|lat| - phi_H(t)) / SIG_H)^2) * (O - <O>_row)\n'
  '  * O = the ocean mask smoothed at basin scale (L_BASIN = 1000 km), so the high sits over\n'
  '    ocean basins and falls away toward coasts; the ROW MEAN IS REMOVED, so the zonal belts\n'
  '    (R51-3, carried unchanged) are not double counted -- the term only moves pressure\n'
  '    from land to ocean at the subtropical latitude.\n'
  '  * phi_H = 25.3 deg (build spec: "subtropical high 25.3 deg") + 0.4 x the lagged\n'
  '    circulation shift (+/-6 deg); SIG_H = 10 deg.\n'
  '  * A_H = 1000 Pa x (1 + 0.4 x the hemisphere\'s lagged season), i.e. ~6-14 hPa, Earth-\n'
  '    analog (Pacific/Azores highs run 1020-1030 hPa against ~1012), strongest in summer.\n'
  '  It enters the same geostrophic + Ekman-turning + friction construction as the thermal\n'
  '  pressure field. Geostrophy then gives EQUATORWARD flow on each high\'s eastern flank\n'
  '  (continent WEST coasts: upwelling, dry summers) and POLEWARD flow on its western flank\n'
  '  (continent EAST coasts: warm, moist) -- the asymmetry v4 lacks.\n\n'
  'c1_l5_winds_v4.py  --  F09/D02: the 2-D, 16-phase wind and stress field, WITH THE')
R('GEN = RF / "l5_winds_20260922_v4"', 'GEN = RF / "l5_winds_20260922_v5"\n'
  'STH = dict(phi_deg=25.3, sig_deg=10.0, amp_Pa=1000.0, season_frac=0.4, migrate_frac=0.4,\n'
  '           basin_km=1000.0)')
R('''    lam_land = np.array([ls_at(t - LAG_LAND) for t in tk])''', '''    lam_land = np.array([ls_at(t - LAG_LAND) for t in tk])
    # ---- v5: the basin-scale ocean weight, once ------------------------------
    ocean_f = (~land).astype(float)
    Ob = np.empty_like(ocean_f)
    for r_ in range(H):
        sx_ = min(STH["basin_km"] * 1000.0 / max(float(dlon_m[r_]) if np.ndim(dlon_m) else float(dlon_m), 1.0), W / 4)
        Ob[r_] = ndimage.gaussian_filter1d(ocean_f[r_], sx_, mode="wrap")
    Ob = ndimage.gaussian_filter1d(Ob, STH["basin_km"] * 1000.0 / float(dlat_m), axis=0, mode="nearest")
    O_anom = Ob - Ob.mean(axis=1, keepdims=True)
    PH_rec = np.zeros((N_PHASE, H, W))''')
R('''        P = -CONT["dP_per_K"] * dT''', '''        P = -CONT["dP_per_K"] * dT
        # ---- v5: oceanic subtropical highs ------------------------------------
        seas_h = np.sign(LA) * math.sin(lam_circ[k])          # + in each hemisphere's summer
        phi_h = STH["phi_deg"] + STH["migrate_frac"] * np.sign(LA) * shift
        A_h = STH["amp_Pa"] * (1.0 + STH["season_frac"] * seas_h)
        pH = A_h * np.exp(-((np.abs(LA) - phi_h) / STH["sig_deg"]) ** 2) * O_anom
        pH = pH - pH.mean(axis=1, keepdims=True)
        PH_rec[k] = pH
        P = P + pH''')
R('''        GEN / "l5_winds_v4.npz",''', '''        GEN / "l5_winds_v5.npz",''')
R('''        lag_circ_frac=np.float64(LAG_CIRC), lag_land_frac=np.float64(LAG_LAND),
    )''', '''        lag_circ_frac=np.float64(LAG_CIRC), lag_land_frac=np.float64(LAG_LAND),
        p_subtropical_high_phases=PH_rec.astype(np.float32),
    )''')
R('''        producer="c1_l5_winds_v4.py", date=str(date.today()),''', '''        producer="c1_l5_winds_v5.py", date=str(date.today()),
        v5_change=dict(subtropical_highs=STH, authority="R70-12",
                       pH_max_Pa=float(np.abs(PH_rec).max())),''')
R('''    print(f"\\nwrote {GEN.name}/l5_winds_v4.npz")''', '''    print(f"  v5 subtropical highs: max |p_H| {np.abs(PH_rec).max():.0f} Pa")
    print(f"\\nwrote {GEN.name}/l5_winds_v5.npz")''')
(D / "c1_l5_winds_v5.py").write_text(s, encoding="utf-8")
print("wrote c1_l5_winds_v5.py")
