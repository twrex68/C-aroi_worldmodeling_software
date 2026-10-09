"""test_cearoi_s12_sheet_geom_v2.py -- the proofs for the adapter v2 (Agent K, 2026-10-01).

T1 (null path): on all ELEVEN sheets v2 returns v1's own class and every method gives byte-identical output to v1:
   describe, mean_step_km, step_at (a grid of points), geom_grid (a 37 x 41 window, all five arrays: values, dtype,
   shape), geom_rows (affine: one column; azeq: with xs), geom_point, kernel_params, latlon, area_km2.
T2 (LatLonSheet): for every frame record under --frames: the class is LatLonSheet, kind 'affine'; latlon at the corners,
   the centre and 200 random cells equals the frame definition (lat_n - (y + .5) dlat, lon_w + (x + .5) dlon) to
   < 1e-12 deg; the Jacobian is diagonal; step_at = (1 km, cos(lat)/cos(phi_c) km) to < 1e-9; area_km2 equals
   step_y x step_x and the exact spherical cell area R^2 dlon (sin(lat_top) - sin(lat_bot)) to < 1e-6 relative;
   geom_grid's frame is orthogonal with |det| = area; kernel_params is mode 0.
    python test_cearoi_s12_sheet_geom_v2.py --frames <frames dir> [--json out.json]
"""
import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROJECT = Path(os.environ.get("CEAROI_PROJECT", str(Path(__file__).resolve().parents[3])))
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
sys.path.insert(0, str(HERE))
import cearoi_metric_v1 as M  # noqa: E402
import cearoi_s12_sheet_geom_v1 as V1  # noqa: E402
import cearoi_s12_sheet_geom_v2 as V2  # noqa: E402

ELEVEN = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith", "kal_ushar", "karas_guran", "kethara", "lp",
          "maris", "sironia", "polnaria"]


def same(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes()


def t1():
    res = {}
    for slug in ELEVEN:
        g1, g2 = V1.sheet_geom(slug), V2.sheet_geom(slug)
        ok = dict(cls=type(g2) is type(g1) and type(g2) in (V1.AffineSheet, V1.AzeqSheet))
        ok["describe"] = g1.describe() == g2.describe()
        ok["mean_step_km"] = g1.mean_step_km() == g2.mean_step_km()
        pts = [(y, x) for y in (0.0, 123.0, 1777.5, 4001.0) for x in (0.0, 345.0, 2999.0, 6123.0)]
        ok["step_at"] = all(g1.step_at(y, x) == g2.step_at(y, x) for y, x in pts)
        ys = np.arange(100, 100 + 37 * 53, 53, dtype=np.float64)
        xs = np.arange(250, 250 + 41 * 61, 61, dtype=np.float64)
        a, b = g1.geom_grid(ys, xs), g2.geom_grid(ys, xs)
        ok["geom_grid"] = all(same(a[k], b[k]) for k in ("gyy", "gxy", "gyx", "gxx", "area_km2"))
        if g1.kind == "affine":
            a, b = g1.geom_rows(ys, 777.0), g2.geom_rows(ys, 777.0)
        else:
            a, b = g1.geom_rows(ys, 777.0, xs), g2.geom_rows(ys, 777.0, xs)
        ok["geom_rows"] = all(same(a[k], b[k]) for k in ("gyy", "gxy", "gyx", "gxx", "area_km2"))
        a, b = g1.geom_point(1500.0, 2500.0), g2.geom_point(1500.0, 2500.0)
        ok["geom_point"] = all(same(a[k], b[k]) for k in ("gyy", "gxy", "gyx", "gxx", "area_km2"))
        ok["kernel_params"] = same(g1.kernel_params(64, 128), g2.kernel_params(64, 128))
        YY, XX = np.meshgrid(ys, xs, indexing="ij")
        la1, lo1 = g1.latlon(YY, XX); la2, lo2 = g2.latlon(YY, XX)
        ok["latlon"] = same(la1, la2) and same(lo1, lo2)
        ok["area_km2"] = same(g1.area_km2(YY, XX), g2.area_km2(YY, XX))
        res[slug] = ok
        print(slug, g1.kind, "ALL BIT-EXACT" if all(ok.values()) else ok, flush=True)
    return res


def t2(frames_dir):
    os.environ[V2.FRAME_ENV] = str(frames_dir)
    res = {}
    rng = np.random.default_rng(0)
    for p in sorted(Path(frames_dir).glob("*/frame.json")):
        rec = json.loads(p.read_text(encoding="utf-8"))
        slug = rec["slug"]
        g = V2.sheet_geom(slug)
        H, W = rec["H"], rec["W"]
        ys = np.concatenate([[0, 0, H - 1, H - 1, (H - 1) / 2], rng.integers(0, H, 200)]).astype(np.float64)
        xs = np.concatenate([[0, W - 1, 0, W - 1, (W - 1) / 2], rng.integers(0, W, 200)]).astype(np.float64)
        la, lo = g.latlon(ys, xs)
        la0 = rec["lat_n"] - (ys + 0.5) * rec["dlat_deg"]
        lo0 = rec["lon_w"] + (xs + 0.5) * rec["dlon_deg"]
        e_lat = float(np.max(np.abs(la - la0)))
        e_lon = float(np.max(np.abs(((lo - lo0 + 180) % 360) - 180)))
        J = g.J
        steps = np.array([g.step_at(y, x) for y, x in zip(ys, xs)])
        cosc = np.cos(np.radians(rec["phi_c"]))
        e_sy = float(np.max(np.abs(steps[:, 0] - 1.0)))
        e_sx = float(np.max(np.abs(steps[:, 1] - np.cos(np.radians(la0)) / cosc)))
        ar = np.asarray(g.area_km2(ys, xs), np.float64)
        e_ar_steps = float(np.max(np.abs(ar - steps[:, 0] * steps[:, 1]) / ar))
        R = M.RADIUS_KM
        top, bot = np.radians(la0 + rec["dlat_deg"] / 2), np.radians(la0 - rec["dlat_deg"] / 2)
        exact = R * R * np.radians(rec["dlon_deg"]) * (np.sin(top) - np.sin(bot))
        e_ar_sph = float(np.max(np.abs(ar - exact) / exact))
        gg = g.geom_grid(ys[:20], xs[:20])
        det = np.abs(gg["gyy"].astype(np.float64) * gg["gxx"] - gg["gyx"].astype(np.float64) * gg["gxy"])
        e_det = float(np.max(np.abs(det - gg["area_km2"]) / gg["area_km2"]))
        kp = g.kernel_params(0, 0)
        ok = dict(cls=isinstance(g, V2.LatLonSheet) and g.kind == "affine", lat=e_lat < 1e-12, lon=e_lon < 1e-12,
                  jacobian_diagonal=bool(J[0, 1] == 0.0 and J[1, 0] == 0.0), step_y=e_sy < 1e-9, step_x=e_sx < 1e-9,
                  area_vs_steps=e_ar_steps < 1e-9, area_vs_sphere=e_ar_sph < 1e-6, geom_grid_det=e_det < 1e-5,
                  kernel_mode0=bool(kp[-1] == 0.0))
        res[slug] = dict(ok=ok, max_err=dict(lat_deg=e_lat, lon_deg=e_lon, step_y_km=e_sy, step_x_km=e_sx,
                                             area_vs_steps_rel=e_ar_steps, area_vs_sphere_rel=e_ar_sph, det_rel=e_det),
                         describe=g.describe())
        print(slug, "ALL OK" if all(ok.values()) else ok, res[slug]["max_err"], flush=True)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    ap.add_argument("--json")
    a = ap.parse_args()
    r1 = t1()
    r2 = t2(a.frames)
    allok = all(all(v.values()) for v in r1.values()) and all(all(v["ok"].values()) for v in r2.values())
    print("T1 eleven sheets bit-exact:", all(all(v.values()) for v in r1.values()), "| T2 frames ok:",
          all(all(v["ok"].values()) for v in r2.values()))
    if a.json:
        Path(a.json).write_text(json.dumps(dict(t1=r1, t2=r2, all_ok=allok), indent=1, default=str), encoding="utf-8")
