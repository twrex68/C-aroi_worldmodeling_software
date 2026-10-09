from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
dst = D / "c1_l6_recycling_diag_v1.py"
assert not dst.exists()
s = (D / "c1_l6_precip_v10.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


R('#!/usr/bin/env python3\n"""\nc1_l6_precip_v10.py', '#!/usr/bin/env python3\n"""\nc1_l6_recycling_diag_v1.py -- DIAGNOSTIC (R81 lever B Earth check): the LAND-RECYCLING RATIO of an L6 v10 run.\n'
  'Rebuilds the exact v10 transport operator per phase and solves it with the LAND sources only (the ocean and lake\n'
  'sources set to zero). By linearity M_land / M_total is the share of the column moisture that evaporated from land;\n'
  'weighting by the run\'s precipitation gives the share of land precipitation recycled from land (Earth ~40%,\n'
  'van der Ent et al. 2010). Same arguments as the v10 run being checked, plus --check <its generation folder>.\n'
  'Writes rf1/l6_recycling_diag_20260924_v1_<tag>/ (report.json, recycling_v1.npz). Produces no climate field.\n\n'
  'Built from c1_l6_precip_v10.py')
R('    ap.add_argument("--land-et", default=None, help="L8 stage A water_balance_v1.npz (lever B); default: fixed recycling (= v9)")',
  '    ap.add_argument("--land-et", required=True, help="the L8 stage A water_balance_v1.npz the checked run used")\n'
  '    ap.add_argument("--check", required=True, help="the L6 v10 generation folder name being checked")')
R('    GEN = RF / f"l6_precip_20260924_v10_{a.tag}"', '    GEN = RF / f"l6_recycling_diag_20260924_v1_{a.tag}"\n    CHK = np.load(RF / a.check / "l6_precip_v1.npz")')
R('    CK = RF / f"_ckpt_l6_precip_20260924_v10_{a.tag}"', '    CK = RF / f"_ckpt_l6_recycling_diag_20260924_v1_{a.tag}"')
R('        b = (E / TAU_RAIN_S).ravel()', '''        E_tot = E
        E = esat(np.clip(T_ph[k], -2.0, 40.0)) * (beta_ph[k] * (1.0 - f_lake) * land)   # land sources ONLY
        b = (E / TAU_RAIN_S).ravel()''')
R('''        Mx = np.load(mk)
        res = float(np.abs(Aop @ Mx - b).max() / np.abs(b).max()); resids.append(res)''', '''        Mx = np.load(mk)
        res = float(np.abs(Aop @ Mx - b).max() / np.abs(b).max()); resids.append(res)
        Mt = CHK["moisture_phases"][k].astype(float)
        # guard: the checked run's moisture must satisfy this operator with the full sources
        res_t = float(np.abs(Aop @ Mt.ravel() - (E_tot / TAU_RAIN_S).ravel()).max() / np.abs(E_tot / TAU_RAIN_S).max())
        assert res_t < 1e-4, f"phase {k}: operator does not reproduce the checked run (residual {res_t:.2e})"
        rho = np.clip(Mx.reshape(MR, MC) / np.maximum(Mt, 1e-30), 0.0, 1.0)
        RHO_ph.append(rho)
        Pk = CHK["P_rate_phases"][k].astype(float)
        wl_ = land & (f_lake < 0.5)
        print(f"  phase {k:2d}: land recycling (P-weighted) {float((rho * Pk * AR)[wl_].sum() / (Pk * AR)[wl_].sum()):.3f}"
              f" | residual {res:.1e} | checked-run residual {res_t:.1e}", flush=True)
        continue''')
R('    M_REF, resids = None, []', '    M_REF, resids, RHO_ph = None, [], []')
# after the loop: report and stop (insert before the annual rate block)
R('''    rate = P_ph.mean(0)                                    # mm per 360 Earth days (Koppen basis)''', '''    RHO = np.array(RHO_ph, np.float32)
    Pp = CHK["P_rate_phases"].astype(float)
    wl_ = land & (f_lake < 0.5)
    tot = float((RHO * Pp * AR[None])[:, wl_].sum() / (Pp * AR[None])[:, wl_].sum())
    bands = {}
    for lo_, hi_ in ((0, 10), (10, 25), (25, 40), (40, 55), (55, 70), (70, 90)):
        mb = wl_ & (np.abs(LAT)[:, None] >= lo_) & (np.abs(LAT)[:, None] < hi_)
        bands[f"{lo_}-{hi_}"] = round(float((RHO * Pp * AR[None])[:, mb].sum() / max((Pp * AR[None])[:, mb].sum(), 1e-30)), 3)
    print(f"  LAND RECYCLING RATIO (share of land P from land evaporation): {tot:.3f}  (Earth ~0.40; v9 implicit 0.40)")
    for kb, vb in bands.items():
        print(f"    |lat| {kb:6s} {vb:.3f}")
    np.savez_compressed(GEN / "recycling_v1.npz", rho_phases=RHO, rho_annual_Pw=(RHO * Pp).sum(0) / np.maximum(Pp.sum(0), 1e-30))
    (GEN / "report.json").write_text(json.dumps(dict(producer=Path(__file__).name, checked=a.check, land_et=a.land_et,
        land_recycling_ratio=round(tot, 4), by_abs_lat=bands, earth_reference="~0.40 (van der Ent et al. 2010)",
        residual_max=max(resids), date=str(date.today())), indent=1), encoding="utf-8")
    print(f"wrote {GEN.relative_to(PROJECT)}")
    return
    rate = P_ph.mean(0)                                    # mm per 360 Earth days (Koppen basis)''')
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name)
