"""make_winds_v10.py -- build c1_l5_winds_v10.py from c1_l5_winds_v9.py by exact-match replacement (R82-5;
v9 has produced generations and is never edited in place). Also derives test_c1_l5_winds_v10.py.

v10 = v9 + FOUR things:
  1. the wet/lake factors are applied BEFORE the deformation-radius smoothing (a surface property damps the
     local heating; the pressure response is the smoothed field). v9 smoothed first and multiplied after, which
     put a pressure step at every great-lake shore (the seasonal-reversal maximum doubled at V5, 0.27 -> 0.56,
     and its top cells sat on lake edges).
  2. --lake-damp D (default 0.5; 1.0 = v8/v9): the land anomaly is damped by (1 - D f_lake) rather than zeroed.
     A deep great lake damps the seasonal air-temperature range over it to roughly half the surrounding land's
     (Great Lakes lake-effect moderation), not to the zonal mean.
  3. u_free_phases / v_free_phases: the TOTAL wind BEFORE orographic blocking. Orographic precipitation comes
     from the air that flows OVER the crest (above the dividing streamline), so L6's uplift term must read the
     free wind; the blocked surface wind (u_phases/v_phases) is for L4 stress and surface weather. The uplift
     diagnostic is reported for both.
  4. --dp-per-k (default 55.0 = legacy), so the author's thermal-coefficient decision (ADQ) can be run as a
     sweep without another version.
Nulls: --legacy = v7; --thermal-smooth-km 0 --lake-damp 1.0 = v8 p3a (all v8 keys bit-identical; the free-wind
keys are extra).
"""
from pathlib import Path

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
src = (SCRIPTS / "c1_l5_winds_v9.py").read_text(encoding="utf-8")
dst = SCRIPTS / "c1_l5_winds_v10.py"
if dst.exists():
    raise SystemExit("REFUSED: c1_l5_winds_v10.py exists")


def rep(s, old, new, count=1):
    assert s.count(old) == count, (old[:70], s.count(old))
    return s.replace(old, new)


s = src
s = rep(s, '"""\nc1_l5_winds_v9.py  --  v8 + (1) the thermal pressure anomaly SMOOTHED',
        '"""\nc1_l5_winds_v10.py  --  v9 + (1) wet/lake factors applied BEFORE the deformation-radius smoothing (v9 put a\n'
        'pressure step at every great-lake shore); (2) --lake-damp D (default 0.5; 1.0 = v9): land anomaly x (1 - D f_lake)\n'
        'instead of zeroed over lakes (a deep lake damps the seasonal air range over it to ~half the land\'s, not to the\n'
        'zonal mean); (3) u_free_phases / v_free_phases, the total wind BEFORE blocking, for L6\'s orographic uplift (the\n'
        'air that rains out flows OVER the crest; the blocked surface wind is for L4 stress and surface weather);\n'
        '(4) --dp-per-k (default 55 = legacy) so the thermal-coefficient decision can be swept. Nulls: --legacy = v7;\n'
        '--thermal-smooth-km 0 --lake-damp 1.0 = v8 p3a on the v8 keys.\n\n'
        'c1_l5_winds_v9.py  --  v8 + (1) the thermal pressure anomaly SMOOTHED')
# argparse additions
s = rep(s, '    ap.add_argument("--thermal-frame", default="sealevel", choices=["sealevel", "surface"],\n'
           '                    help="v9: plateau convention for the air2d anomaly (sealevel = v8)")\n',
        '    ap.add_argument("--thermal-frame", default="sealevel", choices=["sealevel", "surface"],\n'
        '                    help="v9: plateau convention for the air2d anomaly (sealevel = v8)")\n'
        '    ap.add_argument("--lake-damp", type=float, default=0.5, help="v10: land anomaly x (1 - D f_lake); 1.0 = v9")\n'
        '    ap.add_argument("--dp-per-k", type=float, default=CONT["dP_per_K"], help="v10: thermal pressure coefficient, Pa/K (55 = legacy)")\n')
s = rep(s, '    GEN = RF / f"l5_winds_20260924_v9_{a.tag}"', '    GEN = RF / f"l5_winds_20260924_v10_{a.tag}"')
# (1) remove the load-time smoothing; keep the raw anomaly, smooth per rung after the factors
s = rep(s, '            if a.thermal_smooth_km > 0:                                        # v9: L_R smoothing\n'
           '                sm = dT_air[k].copy()\n'
           '                for r_ in range(H):\n'
           '                    sx_ = min(a.thermal_smooth_km * 1000.0 / max(float(dlon_m[r_, 0]), 1.0), W / 4)\n'
           '                    sm[r_] = ndimage.gaussian_filter1d(sm[r_], sx_, mode="wrap")\n'
           '                sm = ndimage.gaussian_filter1d(sm, a.thermal_smooth_km * 1000.0 / float(dlat_m), axis=0, mode="nearest")\n'
           '                dT_air[k] = sm\n',
        '        # v10: the L_R smoothing is applied per rung AFTER the wet/lake factors (see smooth_LR)\n')
# a smoothing helper placed before run_rung (insert before the "RUNGS = [" line)
s = rep(s, '    RUNGS = [\n',
        '    def smooth_LR(F):\n'
        '        """v10: deformation-radius smoothing of a thermal anomaly field (0 km = identity, bit-exact)."""\n'
        '        if a.thermal_smooth_km <= 0:\n'
        '            return F\n'
        '        sm = F.copy()\n'
        '        for r_ in range(H):\n'
        '            sx_ = min(a.thermal_smooth_km * 1000.0 / max(float(dlon_m[r_, 0]), 1.0), W / 4)\n'
        '            sm[r_] = ndimage.gaussian_filter1d(sm[r_], sx_, mode="wrap")\n'
        '        return ndimage.gaussian_filter1d(sm, a.thermal_smooth_km * 1000.0 / float(dlat_m), axis=0, mode="nearest")\n\n'
        '    RUNGS = [\n')
# (1)+(2) in the rung: factors then smoothing; lake damp parameter
s = rep(s, '                dT = dT_air[k].copy()\n'
           '                if cfg["wet_lake"]:\n'
           '                    fac = np.ones((H, W))\n'
           '                    if beta_w is not None:\n'
           '                        fac = fac * (1.0 - kappa_wet * beta_w[k])\n'
           '                    fac = fac * (1.0 - f_lake)\n'
           '                    dT = np.where(land, dT * fac, dT)\n'
           '            P = -CONT["dP_per_K"] * dT\n',
        '                dT = dT_air[k].copy()\n'
        '                if cfg["wet_lake"]:\n'
        '                    fac = np.ones((H, W))\n'
        '                    if beta_w is not None:\n'
        '                        fac = fac * (1.0 - kappa_wet * beta_w[k])\n'
        '                    fac = fac * (1.0 - a.lake_damp * f_lake)                 # v10: damped, not zeroed\n'
        '                    dT = np.where(land, dT * fac, dT)\n'
        '                dT = smooth_LR(dT)                                          # v10: after the factors\n'
        '            P = -(a.dp_per_k if cfg["thermal"] == "air2d" else CONT["dP_per_K"]) * dT\n')
# (3) free wind before blocking, recorded per phase; uplift diagnostic for both
s = rep(s, '            u = u_zonal + up\n            v = vp\n            if cfg["blocking"]:\n',
        '            u = u_zonal + up\n            v = vp\n            UF[k], VF[k] = u, v                                   # v10: free wind (pre-blocking)\n'
        '            if cfg["blocking"]:\n')
s = rep(s, '        BREC = np.zeros((H, W)); bind_frac = []\n',
        '        BREC = np.zeros((H, W)); bind_frac = []\n'
        '        UF = np.zeros((N_PHASE, H, W)); VF = np.zeros((N_PHASE, H, W))\n')
s = rep(s, '        uplift = np.maximum(U2 * gx[None] + V2 * gy[None], 0.0).mean(axis=0)     # v9 diag: what L6 sees\n',
        '        uplift = np.maximum(U2 * gx[None] + V2 * gy[None], 0.0).mean(axis=0)     # surface (blocked) wind\n'
        '        uplift_f = np.maximum(UF * gx[None] + VF * gy[None], 0.0).mean(axis=0)   # v10: FREE wind = what L6 reads\n')
s = rep(s, '            uplift_proxy_sum_mountain=round(float((uplift * w)[mountain].sum()), 3),\n'
           '            uplift_proxy_sum_upland=round(float((uplift * w)[upland].sum()), 3),\n'
           '            uplift_proxy_sum_lowland=round(float((uplift * w)[lowland].sum()), 3),\n',
        '            uplift_proxy_sum_mountain=round(float((uplift * w)[mountain].sum()), 3),\n'
        '            uplift_proxy_sum_upland=round(float((uplift * w)[upland].sum()), 3),\n'
        '            uplift_proxy_sum_lowland=round(float((uplift * w)[lowland].sum()), 3),\n'
        '            uplift_free_sum_mountain=round(float((uplift_f * w)[mountain].sum()), 3),\n'
        '            uplift_free_sum_upland=round(float((uplift_f * w)[upland].sum()), 3),\n'
        '            uplift_free_sum_lowland=round(float((uplift_f * w)[lowland].sum()), 3),\n')
s = rep(s, '        return dict(TAUX=TAUX, TAUY=TAUY, U2=U2, V2=V2, PTH=PTH, PH=PH_rec, B=BREC,\n',
        '        return dict(TAUX=TAUX, TAUY=TAUY, U2=U2, V2=V2, UF=UF, VF=VF, PTH=PTH, PH=PH_rec, B=BREC,\n')
s = rep(s, '                   blocked_frac_annual_max=R["B"].astype(np.float32),\n',
        '                   blocked_frac_annual_max=R["B"].astype(np.float32),\n'
        '                   u_free_phases=R["UF"].astype(np.float32), v_free_phases=R["VF"].astype(np.float32),\n')
# names / report
s = rep(s, '    np.savez_compressed(GEN / "l5_winds_v9.npz", **out)', '    np.savez_compressed(GEN / "l5_winds_v10.npz", **out)')
s = rep(s, '        producer="c1_l5_winds_v9.py", date=str(date.today()), tag=a.tag, legacy=bool(a.legacy),',
        '        producer="c1_l5_winds_v10.py", date=str(date.today()), tag=a.tag, legacy=bool(a.legacy),\n'
        '        lake_damp=(None if a.legacy else a.lake_damp), dp_per_k=(None if a.legacy else a.dp_per_k),')
s = rep(s, '        supersedes="l5_winds_20260924_v8_p3a (unsmoothed thermal anomaly: cap bound on 31% of land); "',
        '        supersedes="l5_winds_20260924_v9_p3b (lake factor after smoothing: shore pressure steps; no free wind for L6); "\n'
        '                   "l5_winds_20260924_v8_p3a (unsmoothed thermal anomaly: cap bound on 31% of land); "')
s = rep(s, '    print(f"\\nwrote {GEN.name}/l5_winds_v9.npz  (record {a.record})")', '    print(f"\\nwrote {GEN.name}/l5_winds_v10.npz  (record {a.record})")')
s = rep(s, '            "v9: the deformation-radius smoothing scale (500 km) is DECLARED,',
        '            "v10: L6 must read u_free_phases/v_free_phases for orographic uplift; u_phases/v_phases are the BLOCKED "\n'
        '            "surface wind for L4 stress and surface weather",\n'
        '            "v10: LAKE_DAMP 0.5 declared (Great Lakes: seasonal air range over a deep lake ~half the land\'s)",\n'
        '            "v9: the deformation-radius smoothing scale (500 km) is DECLARED,')
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name, len(s.splitlines()), "lines")

t = (SCRIPTS / "test_c1_l5_winds_v9.py").read_text(encoding="utf-8")
t = t.replace("c1_l5_winds_v9", "c1_l5_winds_v10")
(SCRIPTS / "test_c1_l5_winds_v10.py").write_text(t, encoding="utf-8")
print("wrote test_c1_l5_winds_v10.py")
