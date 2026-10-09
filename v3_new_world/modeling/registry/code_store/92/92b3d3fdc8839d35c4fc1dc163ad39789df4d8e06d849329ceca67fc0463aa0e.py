from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_l4_ocean_ebm_couple_v2.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70])
    s = s.replace(a, b)


R('v2 (R66-6, D08) = v1 + --core / --freeze / --purpose, so each experiment',
  'v3 (R70-9, D-UPW, author: "Build it now") = v2 + COASTAL EKMAN UPWELLING (--upwelling):\n'
  '  offshore Ekman transport M = (tau x z)/(rho f) from the ANNUAL stress (winds v4),\n'
  '  projected on the offshore coast normal; where it is offshore it lifts water from\n'
  '  Z_UP = 100 m (a typical Earth source depth) over a coastal band of width L_R = 50 km:\n'
  '      w = M_off * exp(-d/L_R) / L_R,   mu = w / H_mix\n'
  '      u.grad(theta) + lambda theta + mu (theta - T_sub) = lambda T_env\n'
  '      T_sub = T_abyss + (T_env - T_abyss) exp(-Z_UP / h)     (h: core v2 thermocline)\n'
  '  An extra positive diagonal and a bounded source: the operator stays an M-matrix, so the\n'
  '  SST stays between T_sub and T_env. |lat| < 5 deg excluded (f -> 0; equatorial\n'
  '  upwelling is a different mechanism). Earth benchmark reported, not fitted: eastern-\n'
  '  boundary coastal SST anomalies of -4 to -6 K (California, Benguela, Humboldt).\n'
  '  With --upwelling off, v3 is v2 exactly.\n\n'
  'v2 (R66-6, D08) = v1 + --core / --freeze / --purpose, so each experiment')
R('''    def __init__(self, usable, u, v, G):
        MR, MC = usable.shape
        self.usable = usable''', '''    def __init__(self, usable, u, v, G, mu=None):
        MR, MC = usable.shape
        self.usable = usable
        self.mu = np.zeros((MR, MC)) if mu is None else mu''')
R('''            k = idx[i, j]; diag = LAMBDA
            uu, vv = u[i, j], v[i, j]''', '''            k = idx[i, j]; diag = LAMBDA + self.mu[i, j]
            uu, vv = u[i, j], v[i, j]''')
R('''    def sst(self, T_env):
        b = LAMBDA * T_env[self.usable]''', '''    def sst(self, T_env, T_sub=None):
        b = LAMBDA * T_env[self.usable]
        if T_sub is not None:
            b = b + (self.mu * T_sub)[self.usable]''')
R('''    ap.add_argument("--s0-scale", type=float, default=1.0,''', '''    ap.add_argument("--upwelling", action="store_true", help="R70-9: coastal Ekman upwelling")
    ap.add_argument("--s0-scale", type=float, default=1.0,''')
R('''    GEN = RF / f"l4_ocean_ebm_couple_20260922_v2_{a.tag}"''', '''    GEN = RF / f"l4_ocean_ebm_couple_20260922_v3_{a.tag}"''')
R('''    C = Core(usable, u, v, G)
    SST0, _, r0 = C.sst(Tenv0)''', '''    # ---- R70-9: coastal Ekman upwelling -------------------------------------
    mu_up = np.zeros((MR, MC)); up_rep = dict(enabled=bool(a.upwelling))
    h_core = core["h"].astype(float)
    Z_UP, L_R_KM = 100.0, 50.0
    def T_sub_of(T_env):
        T_abyss = float(T_env[ocean].min())
        return T_abyss + (T_env - T_abyss) * np.exp(-Z_UP / np.maximum(h_core, 50.0))
    if a.upwelling:
        Wd, wdm = CL.load("winds", purpose=a.purpose, freeze_path=FZ, expect_keys=["taux", "tauy", "lat"])
        lat_w = Wd["lat"]; lon_s = np.arange(MC) * 360.0 / MC
        def rg(f2):
            Hs, Ws = f2.shape; src = np.arange(Ws) * 360.0 / Ws
            inl = np.array([np.interp(lon_s, src, f2[r], period=360.0) for r in range(Hs)])
            return np.array([np.interp(LAT, lat_w[::-1], inl[::-1, c]) for c in range(MC)]).T
        tx, ty = rg(Wd["taux"].astype(float)), rg(Wd["tauy"].astype(float))
        f_c = 2 * (2 * np.pi / (27.947 * 3600)) * np.sin(np.radians(LAT))[:, None]
        okf = (np.abs(LAT) >= 5.0)[:, None]
        f_s = np.where(okf, f_c, 1.0)
        Mx, My = ty / (OV.RHO_W * f_s), -tx / (OV.RHO_W * f_s)          # Ekman transport, m2/s
        from scipy import ndimage as _nd
        Lf = _nd.gaussian_filter(land.astype(float), 1.5, mode=("nearest", "wrap"))
        gyL = np.zeros_like(Lf); gyL[1:-1] = (Lf[:-2] - Lf[2:]) / (2 * G.dy)       # north +
        gxL = (np.roll(Lf, -1, 1) - np.roll(Lf, 1, 1)) / (2 * G.dx[:, None])
        nrm = np.hypot(gxL, gyL) + 1e-30
        nx, ny = -gxL / nrm, -gyL / nrm                                             # offshore
        d_km = _nd.distance_transform_edt(~land) * (G.dy / 1000.0)
        band = usable & (d_km <= 3 * L_R_KM) & okf & (nrm > 1e-9)
        M_off = np.where(band, Mx * nx + My * ny, 0.0)
        w_up = np.where(band & (M_off > 0), M_off * np.exp(-d_km / L_R_KM) / (L_R_KM * 1000.0), 0.0)
        mu_up = w_up / OV.H_MIX
        upc = w_up > 0
        up_rep.update(winds=wdm["version"], z_up_m=Z_UP, L_R_km=L_R_KM,
                      band_cells=int(band.sum()), upwelling_cells=int(upc.sum()),
                      w_m_per_day_p50=float(np.median(w_up[upc]) * 86400) if upc.any() else 0.0,
                      w_m_per_day_p95=float(np.percentile(w_up[upc], 95) * 86400) if upc.any() else 0.0,
                      mu_over_lambda_p50=float(np.median(mu_up[upc]) / LAMBDA) if upc.any() else 0.0)
        print(f"  R70-9 UPWELLING: {upc.sum():,} coastal cells upwelling; w p50 "
              f"{up_rep['w_m_per_day_p50']:.2f} p95 {up_rep['w_m_per_day_p95']:.2f} m/day "
              f"(Earth coastal ~1-10); mu/lambda p50 {up_rep['mu_over_lambda_p50']:.1f}")
    C = Core(usable, u, v, G, mu=mu_up)
    SST0, _, r0 = C.sst(Tenv0, T_sub_of(Tenv0) if a.upwelling else None)''')
R('''        SSTc, _, rc = C.sst(T_env)''', '''        SSTc, _, rc = C.sst(T_env, T_sub_of(T_env) if a.upwelling else None)''')
R('''producer="c1_l4_ocean_ebm_couple_v2.py", core=str(CORE_P)''', '''producer="c1_l4_ocean_ebm_couple_v3.py", core=str(CORE_P), upwelling=up_rep''')
(D / "c1_l4_ocean_ebm_couple_v3.py").write_text(s, encoding="utf-8")
print("wrote c1_l4_ocean_ebm_couple_v3.py")
