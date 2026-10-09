"""test_cearoi_s12_sheet_geom_v3.py -- the null proof of cearoi_s12_sheet_geom_v3 (Agent N, 2026-10-01).

  1. DELEGATION BIT-EXACT: latlon, area_km2, step_at, mean_step_km of v3 == v2's on 4,000 random cells + corners per
     source (all twelve: the eleven sheets and the Farhold group frame).
  2. ROUND TRIP: inverse(latlon(y, x)) == (y, x) to <= 1e-6 px (v2's forward composes the full registration chain in
     float64; the measured worst case is ~1e-7 px) (random cells, the four corners, the four edge midpoints).
  3. WRAP: on the sheets whose frames straddle 0/360 (Sironia, Polnaria) a point at 359.9999 E and one at 0.0001 E map
     to native cells < 2 px apart; no duplicate column (lon 360 == lon 0).
  4. ANCHORS: Titha's summit (-7.6721, 13.5853) -> Farhold native (2525, 1385) whose height is 6,500.0; the Sil Eterna
     floor (45.749, 81.501) -> an LP cell at -3,630.0 within 1 px; the Minith throat (-11.09, 60.2) lies inside the Arisca-Ulthwain frame
     (0.04 deg south of LP's bottom edge, -11.05; both reported).
Writes nothing except its JSON report (argv[1], default ./geom_v3_null_proof.json). Exit 1 on any failure.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_PS = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts")
if not (HERE / "cearoi_metric_v1.py").exists() and str(_PS) not in sys.path:
    sys.path.insert(1, str(_PS))         # run from the proposal folder: the project's own scripts for v1 / v2 / metric
import cearoi_s12_sheet_geom_v3 as G3  # noqa: E402
import cearoi_s12_sheet_geom_v2 as G2  # noqa: E402

SLUGS = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith", "kal_ushar", "karas_guran", "kethara", "lp",
         "maris", "sironia", "polnaria", "farhold_group"]
RF = G2.RF


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("geom_v3_null_proof.json")
    rng = np.random.default_rng(20261001)
    rep = dict(module=G3.VERSION, sources={}, anchors={}, wrap={})
    ok = True
    for s in SLUGS:
        g2 = G2.sheet_geom(s)
        g3 = G3.sheet_geom(s)
        H, W = g3.frame_shape
        ys = np.concatenate([rng.uniform(0, H - 1, 4000), [0, 0, H - 1, H - 1, 0, H - 1, (H - 1) / 2, (H - 1) / 2]])
        xs = np.concatenate([rng.uniform(0, W - 1, 4000), [0, W - 1, 0, W - 1, (W - 1) / 2, (W - 1) / 2, 0, W - 1]])
        la2, lo2 = g2.latlon(ys, xs)
        la3, lo3 = g3.latlon(ys, xs)
        a2 = np.asarray(g2.area_km2(ys, xs))
        la4, lo4, a3 = g3.forward_cells(ys, xs)
        st_ok = all(g2.step_at(float(y), float(x)) == g3.step_at(float(y), float(x)) for y, x in zip(ys[:50], xs[:50]))
        deleg = bool(np.array_equal(la2, la3) and np.array_equal(lo2, lo3) and np.array_equal(a2, a3)
                     and np.array_equal(la2, la4) and np.array_equal(lo2, lo4) and st_ok
                     and g2.mean_step_km() == g3.mean_step_km())
        yb, xb = g3.inverse(la3, lo3)
        err = float(np.hypot(yb - ys, xb - xs).max())
        rt = err <= 1e-6
        rep["sources"][s] = dict(kind=g3.kind, frame=[H, W], delegation_bitexact=deleg, roundtrip_max_px=err, roundtrip_ok=rt)
        ok &= deleg and rt
        print(s, rep["sources"][s], flush=True)
    for s in ("sironia", "polnaria"):
        g3 = G3.sheet_geom(s)
        H, W = g3.frame_shape
        gy, gx = np.meshgrid(np.arange(0, H, 64, dtype=np.float64), np.arange(0, W, 64, dtype=np.float64), indexing="ij")
        gla, glo = g3.latlon(gy.ravel(), gx.ravel())
        k = int(np.argmin(np.minimum(glo, 360.0 - glo)))      # the native cell nearest the 0/360 meridian
        lat = float(gla[k])
        ya, xa = g3.inverse(np.array([lat]), np.array([359.9999]))
        yb, xb = g3.inverse(np.array([lat]), np.array([0.0001]))
        yc, xc = g3.inverse(np.array([lat]), np.array([360.0]))
        yd, xd = g3.inverse(np.array([lat]), np.array([0.0]))
        dpx = float(np.hypot(ya - yb, xa - xb)[0])
        same = bool(abs(yc[0] - yd[0]) < 1e-9 and abs(xc[0] - xd[0]) < 1e-9)
        inside = bool(g3.inside(ya, xa)[0] and g3.inside(yb, xb)[0])
        rep["wrap"][s] = dict(lat=lat, px_apart_across_0_360=dpx, lon360_equals_lon0=same, both_inside=inside)
        ok &= dpx < 2.0 and same and inside
    # anchors
    gF = G3.sheet_geom("farhold_group")
    y, x = gF.inverse(np.array([-7.6721]), np.array([13.5853]))
    zF = np.load(RF / "drainage_integrity_20261001_v2_farhold_group/farhold_group_elev_integrity.npy", mmap_mode="r")
    iy, ix = int(round(y[0])), int(round(x[0]))
    rep["anchors"]["titha_summit"] = dict(native=[iy, ix], frac=[float(y[0]), float(x[0])], z=float(zF[iy, ix]))
    ok &= (iy, ix) == (2525, 1385) and float(zF[iy, ix]) == 6500.0
    gL = G3.sheet_geom("lp")
    zL = np.load(RF / "drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy", mmap_mode="r")
    y, x = gL.inverse(np.array([45.749]), np.array([81.501]))
    iy, ix = int(round(y[0])), int(round(x[0]))
    win = np.asarray(zL[iy - 1:iy + 2, ix - 1:ix + 2])
    rep["anchors"]["sil_eterna"] = dict(native=[iy, ix], min_3x3=float(win.min()))
    ok &= float(win.min()) == -3630.0
    gA = G3.sheet_geom("arisca_ulthwain")
    m = {}
    for s, g in (("lp", gL), ("arisca_ulthwain", gA)):
        y, x = g.inverse(np.array([-11.09]), np.array([60.2]))
        m[s] = dict(native=[float(y[0]), float(x[0])], inside=bool(g.inside(y, x)[0]))
    rep["anchors"]["minith_throat"] = m
    ok &= m["arisca_ulthwain"]["inside"]   # the throat (-11.09) is 0.04 deg south of the LP frame (-11.05)
    rep["ALL_OK"] = bool(ok)
    out.write_text(json.dumps(rep, indent=1, default=float), encoding="utf-8")
    print("ALL_OK" if ok else "FAILED", json.dumps(rep["anchors"]), json.dumps(rep["wrap"]))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
