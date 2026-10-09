"""make_winds_v9.py -- build c1_l5_winds_v9.py from c1_l5_winds_v8.py by exact-match replacement (R82-5;
v8 has produced generations and is never edited in place). Also derives test_c1_l5_winds_v9.py.

v9 = v8 + THREE things, each off-able so the nulls hold:
  1. --thermal-smooth-km S (default 500): the thermal pressure anomaly from air2d is smoothed at the
     atmospheric deformation-radius scale before it drives the wind. A heating anomaly on a 50-km grid has
     coastal temperature steps; the pressure response the atmosphere can sustain is on the scale
     L_R = N H / f ~ 500-1000 km (mid-latitudes; larger in the tropics). Without it the 10 m/s cap bound on
     31% of land cells in some phase (v8 p3a report) -- the clamp was the result, so it gets a physical bound.
     S = 0 reproduces v8 bit-for-bit.
  2. --thermal-frame {sealevel,surface} (default sealevel = v8): sensitivity on the plateau convention.
  3. an orographic-uplift diagnostic per rung (mean over phases of max(U.grad h_100km, 0), cos-weighted sums
     over mountain / upland / lowland), so the forcing L6's orography will see is visible on the ladder.
"""
import re
import sys
from pathlib import Path

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
src = (SCRIPTS / "c1_l5_winds_v8.py").read_text(encoding="utf-8")
dst = SCRIPTS / "c1_l5_winds_v9.py"
if dst.exists():
    raise SystemExit("REFUSED: c1_l5_winds_v9.py exists")


def rep(s, old, new, count=1):
    assert s.count(old) == count, (old[:60], s.count(old))
    return s.replace(old, new)


s = src
s = rep(s, '"""\nc1_l5_winds_v8.py  --  R82-5 (2026-09-24): the WIND-MODEL REPAIRS, "repair first, then carve".',
        '"""\nc1_l5_winds_v9.py  --  v8 + (1) the thermal pressure anomaly SMOOTHED at the deformation-radius scale\n'
        '(--thermal-smooth-km, default 500 km; 0 = v8 bit-for-bit): the air2d field has coastal temperature steps\n'
        'that the atmosphere\'s pressure response cannot carry (L_R = N H / f ~ 500-1000 km); with them the 10 m/s\n'
        'cap bound on 31% of land in some phase (v8 p3a). (2) --thermal-frame {sealevel,surface}, a declared\n'
        'sensitivity on the plateau convention (v8 = sealevel). (3) an orographic-uplift diagnostic per rung, the\n'
        'forcing L6\'s orography term will see. Everything else is v8 (and --legacy is still v7).\n\n'
        'c1_l5_winds_v8.py  --  R82-5 (2026-09-24): the WIND-MODEL REPAIRS, "repair first, then carve".')
# argparse
s = rep(s, '    ap.add_argument("--record", default="V6", help="which rung is the field of record (default V6)")\n',
        '    ap.add_argument("--record", default="V6", help="which rung is the field of record (default V6)")\n'
        '    ap.add_argument("--thermal-smooth-km", type=float, default=500.0,\n'
        '                    help="v9: deformation-radius smoothing of the thermal anomaly (0 = v8)")\n'
        '    ap.add_argument("--thermal-frame", default="sealevel", choices=["sealevel", "surface"],\n'
        '                    help="v9: plateau convention for the air2d anomaly (sealevel = v8)")\n')
s = rep(s, '    GEN = RF / f"l5_winds_20260924_v8_{a.tag}"', '    GEN = RF / f"l5_winds_20260924_v9_{a.tag}"')
# thermal anomaly: frame + smoothing (guarded so 0 is bit-exact with v8)
s = rep(s, '        for k in range(N_PHASE):\n            tsl = Ts[k] + lap                                  # sea-level reduced\n'
           '            dT_air[k] = regrid_centres(tsl - tsl.mean(axis=1, keepdims=True), lat_s, Ws, lat, lon)\n',
        '        for k in range(N_PHASE):\n'
        '            tsl = (Ts[k] + lap) if a.thermal_frame == "sealevel" else Ts[k]     # v9 frame option\n'
        '            dT_air[k] = regrid_centres(tsl - tsl.mean(axis=1, keepdims=True), lat_s, Ws, lat, lon)\n'
        '            if a.thermal_smooth_km > 0:                                        # v9: L_R smoothing\n'
        '                sm = dT_air[k].copy()\n'
        '                for r_ in range(H):\n'
        '                    sx_ = min(a.thermal_smooth_km * 1000.0 / max(float(dlon_m[r_, 0]), 1.0), W / 4)\n'
        '                    sm[r_] = ndimage.gaussian_filter1d(sm[r_], sx_, mode="wrap")\n'
        '                sm = ndimage.gaussian_filter1d(sm, a.thermal_smooth_km * 1000.0 / float(dlat_m), axis=0, mode="nearest")\n'
        '                dT_air[k] = sm\n')
s = rep(s, '        print(f"thermal anomaly from {a.thermal_entry} {t2m[\'version\']}: |dT| p99 "\n'
           '              f"{np.percentile(np.abs(dT_air), 99):.2f} K, max {np.abs(dT_air).max():.2f} K")\n',
        '        print(f"thermal anomaly from {a.thermal_entry} {t2m[\'version\']} (frame {a.thermal_frame}, smooth "\n'
        '              f"{a.thermal_smooth_km:.0f} km): |dT| p99 {np.percentile(np.abs(dT_air), 99):.2f} K, max "\n'
        '              f"{np.abs(dT_air).max():.2f} K")\n')
# terrain gradient always available (diagnostic only; the legacy wind path never reads it)
s = rep(s, '        es, gx, gy = smoothed_terrain_gradient(elev, land, dlat_m, dlon_m, BLOCK["smooth_km"])\n\n'
           '    # ---- boundary-layer parameters',
        '    es, gx, gy = smoothed_terrain_gradient(elev, land, dlat_m, dlon_m, BLOCK["smooth_km"])   # v9: always (diag)\n\n'
        '    # ---- boundary-layer parameters')
# uplift diagnostic in run_rung
s = rep(s, '    mountain = land & (elev > 1500.0)\n',
        '    mountain = land & (elev > 1500.0)\n'
        '    upland = land & (elev > 500.0) & (elev <= 1500.0)\n'
        '    lowland = land & (elev <= 500.0)\n')
s = rep(s, '        pth_swing = PTH.max(axis=0) - PTH.min(axis=0)\n',
        '        pth_swing = PTH.max(axis=0) - PTH.min(axis=0)\n'
        '        uplift = np.maximum(U2 * gx[None] + V2 * gy[None], 0.0).mean(axis=0)     # v9 diag: what L6 sees\n')
s = rep(s, '            blocked_frac_gt_0p5_of_mountain=',
        '            uplift_proxy_sum_mountain=round(float((uplift * w)[mountain].sum()), 3),\n'
        '            uplift_proxy_sum_upland=round(float((uplift * w)[upland].sum()), 3),\n'
        '            uplift_proxy_sum_lowland=round(float((uplift * w)[lowland].sum()), 3),\n'
        '            blocked_frac_gt_0p5_of_mountain=')
# outputs / report
s = rep(s, '    np.savez_compressed(GEN / "l5_winds_v8.npz", **out)', '    np.savez_compressed(GEN / "l5_winds_v9.npz", **out)')
s = rep(s, '        producer="c1_l5_winds_v8.py", date=str(date.today()), tag=a.tag, legacy=bool(a.legacy),',
        '        producer="c1_l5_winds_v9.py", date=str(date.today()), tag=a.tag, legacy=bool(a.legacy),\n'
        '        thermal_smooth_km=(None if a.legacy else a.thermal_smooth_km), thermal_frame=(None if a.legacy else a.thermal_frame),')
s = rep(s, '        supersedes="l5_winds_20260922_v7_* (G01: land thermal terms zero; G02: NH turning up-gradient)",',
        '        supersedes="l5_winds_20260924_v8_p3a (unsmoothed thermal anomaly: cap bound on 31% of land); "\n'
        '                   "l5_winds_20260922_v7_* (G01: land thermal terms zero; G02: NH turning up-gradient)",')
s = rep(s, '    print(f"\\nwrote {GEN.name}/l5_winds_v8.npz  (record {a.record})")', '    print(f"\\nwrote {GEN.name}/l5_winds_v9.npz  (record {a.record})")')
s = rep(s, '            "regrids use cell centres on both grids (audit OA-11);',
        '            "v9: the deformation-radius smoothing scale (500 km) is DECLARED, uniform in latitude (L_R grows toward "\n'
        '            "the equator; a latitude-dependent scale is a refinement, not adopted)",\n'
        '            "regrids use cell centres on both grids (audit OA-11);')
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name, len(s.splitlines()), "lines")

# the fixture suite, re-pointed at v9 (the pure functions are unchanged; the suite proves the copy imports and passes)
t = (SCRIPTS / "test_c1_l5_winds_v8.py").read_text(encoding="utf-8")
t = t.replace("Fixture suite for c1_l5_winds_v8", "Fixture suite for c1_l5_winds_v9 (same proofs as v8; the pure functions are unchanged)")
t = t.replace("import c1_l5_winds_v8 as W8", "import c1_l5_winds_v9 as W8")
t = t.replace("python test_c1_l5_winds_v8.py", "python test_c1_l5_winds_v9.py")
(SCRIPTS / "test_c1_l5_winds_v9.py").write_text(t, encoding="utf-8")
print("wrote test_c1_l5_winds_v9.py")
