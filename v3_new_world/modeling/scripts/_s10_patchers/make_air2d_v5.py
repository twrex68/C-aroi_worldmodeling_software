from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
dst = D / "c1_l4_air2d_v5.py"
assert not dst.exists()
s = (D / "c1_l4_air2d_v4.py").read_text(encoding="utf-8")


def R(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)


R('"""\nc1_l4_air2d_v4.py', '''"""
c1_l4_air2d_v5.py  --  v4 + R81 LEVER C, SEASONAL SNOW ALBEDO on the LAND column (author, entry 55: "Seasonal only").
With --snow-wb <L8 stage A generation>, the land column's planetary albedo is no longer held at the annual ramp value;
it carries the L8 snow anomaly around it:
    alpha_land(lat, t) = ramp(T_ebm) + (ALB_ICE - ALB_WARM) * (f_snow(lat, t) - <f_snow>_q(lat))
    f_snow = zonal land-area share of snow cover, cover = clip(SWE / SWE_FULL, 0, 1), SWE_FULL = 40 mm w.e. (declared)
    <f_snow>_q = the insolation-weighted annual mean of f_snow at that latitude
so the ANNUAL absorbed shortwave per latitude is the ramp's EXACTLY. The system stays linear; the seasonal
time-mean still reproduces the annual solve (the v4 regression guard now also proves the lever energy-neutral), and
the R71-2 calibration stands. Snow reshapes the seasons only: brighter when snow lies, darker when it has gone.
The ocean column, the 2-D advection, the pin and the lapse are unchanged. Without --snow-wb it is v4.
Scoping: c1_l4_snow_albedo_scope_v1 (l4_snow_albedo_scope_20260924_v1_p2b): seasonal range +1.8 to +2.4 C at 35-75.

c1_l4_air2d_v4.py''')
R('''    F = S0 * q * (1 - alb)[:, None] / 4.0 - A + Qx[:, None]''',
  '''    F = S0 * q * (1 - (alb if alb.ndim == 2 else alb[:, None])) / 4.0 - A + Qx[:, None]      # v5: alb may be (NX, nt)''')
R('''    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    a = ap.parse_args()''', '''    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    ap.add_argument("--snow-wb", default=None, help="L8 stage A generation (swe_phases) -- lever C; default: v4")
    ap.add_argument("--swe-full", type=float, default=40.0, help="SWE (mm w.e.) at full snow cover")
    a = ap.parse_args()''')
R('    GEN = RF / f"l4_air2d_20260922_v4_{a.tag}"', '    GEN = RF / f"l4_air2d_20260924_v5_{a.tag}"')
R('    CKPT = RF / f"_ckpt_l4_air2d_20260922_v4_{a.tag}"', '    CKPT = RF / f"_ckpt_l4_air2d_20260924_v5_{a.tag}"')
R('''    alb = EBM.albedo(T_ebm)
    nt = N_PHASE * STEPS_PER_PHASE
    rec_oc, lam = seasonal(C_OCEAN, alb, A, Qx, nt)
    rec_ld, _ = seasonal(C_LAND, alb, A, Qx, nt)''', '''    alb = EBM.albedo(T_ebm)
    nt = N_PHASE * STEPS_PER_PHASE
    alb_land = alb
    snow_meta = None
    if a.snow_wb:                                   # v5: lever C, the seasonal snow anomaly on the land column
        wbz = np.load(RF / a.snow_wb / "water_balance_v1.npz")
        swe, lnd, lat_w8 = wbz["swe_phases"].astype(float), wbz["land"] & ~wbz["open_water"], wbz["lat"]
        cov = np.clip(swe / a.swe_full, 0.0, 1.0)
        nl = lnd.sum(1)
        f_row = (cov * lnd[None]).sum(2) / np.maximum(nl, 1)[None]
        o_ = np.argsort(lat_w8)
        f_ebm = np.array([np.interp(EBM._lat, lat_w8[o_], f_row[k][o_]) for k in range(N_PHASE)])     # (16, NX)
        has_land = np.interp(EBM._lat, lat_w8[o_], (nl[o_] > 0).astype(float)) > 0.5
        q_, _ = insolation_series(nt)
        fk = np.repeat(f_ebm.T, STEPS_PER_PHASE, axis=1)                                             # (NX, nt)
        f_q = (q_ * fk).mean(1) / q_.mean(1)
        dA = EBM.ALB_ICE - EBM.ALB_WARM
        alb_land = np.where(has_land[:, None], alb[:, None] + dA * (fk - f_q[:, None]), alb[:, None])
        neut = float(np.abs((q_ * (1 - alb_land)).mean(1) - q_.mean(1) * (1 - alb)).max())
        print(f"  LEVER C: seasonal snow albedo on the land column from {a.snow_wb} (SWE_FULL {a.swe_full:.0f} mm); "
              f"albedo range {alb_land.min():.3f}..{alb_land.max():.3f}; annual absorbed-shortwave change max {neut:.1e}")
        assert neut < 1e-9, "lever C is not energy-neutral"
        snow_meta = dict(snow_wb=a.snow_wb, swe_full_mm=a.swe_full, energy_neutral_max=neut,
                         albedo_min=float(alb_land.min()), albedo_max=float(alb_land.max()))
    rec_oc, lam = seasonal(C_OCEAN, alb, A, Qx, nt)
    rec_ld, _ = seasonal(C_LAND, alb_land, A, Qx, nt)''')
R('''        producer="c1_l4_air2d_v4.py", date=str(date.today()), tag=a.tag,''',
  '''        producer=Path(__file__).name, date=str(date.today()), tag=a.tag, lever_c_snow_albedo=snow_meta,''')
R('''        declared=["albedo held at the coupled annual solution (no seasonal ice feedback)",''',
  '''        declared=["albedo held at the coupled annual solution (no seasonal ice feedback)" if snow_meta is None else
                  "land column: seasonal L8 snow anomaly around the annual ramp, annual absorbed shortwave held (R81 lever C, "
                  "energy-neutral); ocean column held at the annual solution; zonal (no local 2-D snow term)",''')
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name)
