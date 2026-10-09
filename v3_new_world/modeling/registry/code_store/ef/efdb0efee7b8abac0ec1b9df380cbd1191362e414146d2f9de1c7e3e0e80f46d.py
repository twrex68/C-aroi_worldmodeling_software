from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_l4_air2d_v1.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70])
    s = s.replace(a, b)


R('c1_l4_air2d_v1.py  --  R66-6 physics item 3', 'c1_l4_air2d_v2.py  --  R66-6 physics item 3')
R('Run:  python c1_l4_air2d_v1.py\n"""', '''v2 CORRECTS TWO PORT ERRORS in v1, both a S3a miss -- the legacy had already
fixed them AFTER ebm_2d_v20, in its L7 v24 VERSION_LOG entry, and v1 ported the
pre-fix values:
  1. C_land = 2.0e7 FAILS THE EARTH BENCHMARK (legacy check_land_amplitude:
     71.6 C polar range on Earth vs an observed 30-35). The legacy adopted
     6.0e7. v1 gave Cearoi coasts a 43-54 C annual range (Bergen: 15). v2 uses
     6.0e7 AND reproduces the Earth benchmark in-script on THIS operator, so the
     constant is checked here rather than copied.
  2. The lapse belongs on the LAND LOCAL EQUILIBRIUM, before advection (legacy
     L7 v24: "applies to the land side of the local equilibrium in ebm_2d"),
     so air descending from a plateau carries its cold with it.

Run:  python c1_l4_air2d_v2.py
"""''')
R('GEN = RF / "l4_air2d_20260922_v1"', 'GEN = RF / "l4_air2d_20260922_v2"')
R('C_OCEAN, C_LAND = 1027.0 * 3990.0 * 75.0, 2.0e7', 'C_OCEAN, C_LAND = 1027.0 * 3990.0 * 75.0, 6.0e7    # legacy L7 v24 (Earth-benchmarked)')
R('''def insolation_series(nt):
    """Daily-mean insolation shape q(x, t) on the EBM grid, t from perihelion,
    normalised so its annual global mean is 1 (as EBM.annual_insolation)."""
    ecc, peri, obl = EBM.ECC, EBM.PERI, EBM.OBL''', '''def insolation_series(nt, obl=None, ecc=None, peri=None):
    """Daily-mean insolation shape q(x, t) on the EBM grid, t from perihelion,
    normalised so its annual global mean is 1 (as EBM.annual_insolation)."""
    obl = EBM.OBL if obl is None else obl
    ecc = EBM.ECC if ecc is None else ecc
    peri = EBM.PERI if peri is None else peri''')
R('''def seasonal(C, alb, A, Qx, nt):
    """Implicit periodic seasonal solve on the EBM operator; returns T(x, t)."""
    Minv, _ = EBM._operator(EBM.OBL, True, None)
    Mx = np.linalg.inv(Minv)                      # B*I + diffusion, as assembled
    dt = YEAR_S / nt
    step = np.linalg.inv(np.eye(EBM.NX) + (dt / C) * Mx)
    q, lam = insolation_series(nt)
    F = EBM.S0_CEAROI * q * (1 - alb)[:, None] / 4.0 - A + Qx[:, None]''', '''def seasonal(C, alb, A, Qx, nt, S0=None, year_s=YEAR_S, obl=None, ecc=None, peri=None):
    """Implicit periodic seasonal solve on the EBM operator; returns T(x, t)."""
    Minv, _ = EBM._operator(EBM.OBL, True, None)
    Mx = np.linalg.inv(Minv)                      # B*I + diffusion, as assembled
    dt = year_s / nt
    step = np.linalg.inv(np.eye(EBM.NX) + (dt / C) * Mx)
    q, lam = insolation_series(nt, obl, ecc, peri)
    S0 = EBM.S0_CEAROI if S0 is None else S0
    F = S0 * q * (1 - alb)[:, None] / 4.0 - A + Qx[:, None]''')
R('''    # ---- seasonal EBM on the locked calibration ------------------------------
    EBM.D_MID = D_MID; EBM._CACHE.clear()
''', '''    # ---- EARTH BENCHMARK of the land column (legacy check_land_amplitude) ----
    EBM.D_MID = D_MID; EBM._CACHE.clear()
    Minv_, _ = EBM._operator(EBM.OBL, True, None)
    Mx_ = np.linalg.inv(Minv_)
    qE, _ = insolation_series(720, 23.44, 0.0167, 0.0)
    fE = 1361.0 * qE.mean(1) * (1 - 0.30) / 4.0
    lo_, hi_ = 100.0, 300.0                        # bisect A so Earth's mean is 14.9 C
    for _ in range(70):
        mid = 0.5 * (lo_ + hi_)
        if np.linalg.solve(Mx_, fE - mid).mean() > 14.9:
            lo_ = mid
        else:
            hi_ = mid
    A_E = 0.5 * (lo_ + hi_)
    OBS = {(25, 40): "18-22", (40, 55): "25-30", (55, 70): "30-35", (70, 90): "30-35"}
    bench = {}
    print("  EARTH BENCHMARK, land column (same operator, Earth orbit, albedo 0.30):")
    for CL_ in (2.0e7, 6.0e7):
        recE, _ = seasonal(CL_, np.full(EBM.NX, 0.30), A_E, np.zeros(EBM.NX), 720,
                           S0=1361.0, year_s=365.25 * 86400.0, obl=23.44, ecc=0.0167, peri=0.0)
        row = {}
        for (a_, b_), ob in OBS.items():
            m = (np.abs(EBM._lat) >= a_) & (np.abs(EBM._lat) < b_)
            row[f"{a_}-{b_}"] = float((recE[m].max(1) - recE[m].min(1)).mean())
        bench[f"{CL_:.1e}"] = row
        print(f"    C_land {CL_:.1e}: " + "  ".join(
            f"{k} {v:5.1f} (obs {OBS[tuple(map(int, k.split('-')))]})" for k, v in row.items()))
    if bench["6.0e+07"]["55-70"] > 45.0:
        raise SystemExit("C_land 6.0e7 fails the Earth benchmark on this operator")

    # ---- seasonal EBM on the locked calibration ------------------------------
''')
R('''    for k in range(N_PHASE):
        u, v = regrid(w["u_phases"][k]), regrid(w["v_phases"][k])''', '''    lapse_land = np.where(land, LAPSE * elev, 0.0)
    for k in range(N_PHASE):
        u, v = regrid(w["u_phases"][k]), regrid(w["v_phases"][k])''')
R('''        Tl = np.where(ocean, SST + seas_oc(k), z2g(ph_ld[:, k])[:, None])''',
  '''        # v2: the lapse is on the land LOCAL EQUILIBRIUM, before advection
        Tl = np.where(ocean, SST + seas_oc(k), z2g(ph_ld[:, k])[:, None] - lapse_land)''')
R('''    T_srf = T_sl - np.where(land, LAPSE * elev, 0.0)[None].astype(np.float32)''',
  '''    # v2: T_sl already carries the lapse (it entered T_local). The pin puts the
    # rows back on the EBM's zonal blend, so the lapse redistributes around each
    # latitude circle -- plateaus colder, lowlands warmer -- and the global mean
    # stays on the locked target (the legacy's ordering, L7 v24).
    T_srf = T_sl''')
R('''    CKPT = RF / "_ckpt_l4_air2d_20260922_v1"''', '''    CKPT = RF / "_ckpt_l4_air2d_20260922_v2"''')
R('''        producer="c1_l4_air2d_v1.py", date=str(date.today()),''', '''        producer="c1_l4_air2d_v2.py", date=str(date.today()),
        earth_benchmark_land_range=bench, earth_A=A_E,''')
(D / "c1_l4_air2d_v2.py").write_text(s, encoding="utf-8")
print("wrote c1_l4_air2d_v2.py")
