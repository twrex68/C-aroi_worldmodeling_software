from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
dst = D / "c1_l6_precip_v10.py"
assert not dst.exists()
s = (D / "c1_l6_precip_v9.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


R('#!/usr/bin/env python3\n"""\nc1_l6_precip_v9.py', '#!/usr/bin/env python3\n"""\nc1_l6_precip_v10.py -- v9 + --land-et (pass-2 lever B, R81): LAND EVAPORATION from L8 replaces the fixed 40% land\n'
  'recycling. With --land-et <stage A water_balance_v1.npz>, each land (non-lake) cell is a moisture SOURCE\n'
  'esat(T) x beta_k x (1 - f_lake), with beta_k = AET_k / PET_k per phase from the L8 water balance (0 on snow). Oceans\n'
  '(esat) and lakes (esat x f_lake) are unchanged. The land sink loses its recycling discount: lambda = 1/tau (+ the\n'
  'orographic term), because recycling is now explicit. Without --land-et it is v9.\n\n'
  'c1_l6_precip_v9.py')
R('    GEN = RF / f"l6_precip_20260924_v9_{a.tag}"', '    GEN = RF / f"l6_precip_20260924_v10_{a.tag}"')
R('''    ap.add_argument("--lake-field", default=None, help="L8 lake field npz (lever A); default: physics mask (= v8)")''',
  '''    ap.add_argument("--lake-field", default=None, help="L8 lake field npz (lever A); default: physics mask (= v8)")
    ap.add_argument("--land-et", default=None, help="L8 stage A water_balance_v1.npz (lever B); default: fixed recycling (= v9)")''')
R('''    lake = f_lake > 0.3''', '''    lake = f_lake > 0.3
    beta_ph = None
    if a.land_et:
        wbz = np.load(a.land_et)
        aet_, pet_ = wbz["aet_phases"].astype(float), wbz["pet_phases"].astype(float)
        assert aet_.shape == (N_PHASE, MR, MC), aet_.shape
        beta_ph = np.where(pet_ > 1e-6, np.clip(aet_ / np.maximum(pet_, 1e-6), 0.0, 1.0), 0.0)
        beta_ph = np.where(land[None] & (f_lake[None] < 1.0), beta_ph, 0.0)
        wl = land & (f_lake < 0.5)
        print(f"  LEVER B: land evaporation source from {Path(a.land_et).parent.name}; annual-mean beta over land "
              f"{float((beta_ph.mean(0) * AR)[wl].sum() / AR[wl].sum()):.3f}; land recycling discount removed")''')
R('''        lam = np.where(land, 1.0 - RECYCLE, 1.0) / TAU_RAIN_S + np.maximum(w_up, 0.0) / H_Q_M
        E = esat(np.clip(T_ph[k], -2.0, 40.0)) * (ocean.astype(float) + f_lake)''', '''        if beta_ph is None:
            lam = np.where(land, 1.0 - RECYCLE, 1.0) / TAU_RAIN_S + np.maximum(w_up, 0.0) / H_Q_M
            E = esat(np.clip(T_ph[k], -2.0, 40.0)) * (ocean.astype(float) + f_lake)
        else:                                               # lever B: explicit land evaporation, no recycling discount
            lam = 1.0 / TAU_RAIN_S + np.maximum(w_up, 0.0) / H_Q_M
            E = esat(np.clip(T_ph[k], -2.0, 40.0)) * (ocean.astype(float) + f_lake + beta_ph[k] * (1.0 - f_lake) * land)''')
R('    CK = RF / f"_ckpt_l6_precip_20260922_v8_{a.tag}"', '    CK = RF / f"_ckpt_l6_precip_20260924_v10_{a.tag}"')
R('producer=Path(__file__).name, lake_field=a.lake_field, change_from_v7=', 'producer=Path(__file__).name, lake_field=a.lake_field, land_et=a.land_et, change_from_v7=')
dst.write_text(s, encoding="utf-8")
print("wrote c1_l6_precip_v10.py")
