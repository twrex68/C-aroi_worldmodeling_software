"""agent_J: the adapter's affine path against the producers' own expressions (bitwise), on the ten sheets; the azeq path
against l3_detail_sheets_v1.geom_from_azeq (the S8 frame) and PolnariaAzeq (step lengths, areas)."""
import sys
from pathlib import Path

import numpy as np

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_s12_sheet_geom_v1 as SG

RF = S.parent / "intermediates/rf1"
TEN = ["lp", "ela_tarem", "alturasia", "arisca_ulthwain", "kal_torith", "kal_ushar", "karas_guran", "kethara", "maris", "sironia"]


def same(a, b):
    if isinstance(a, dict):
        return all(same(a[k], b[k]) for k in ("gyy", "gxy", "gyx", "gxx", "area_km2"))
    a = np.asarray(a); b = np.asarray(b)
    return a.dtype == b.dtype and a.shape == b.shape and np.array_equal(a, b)


bad = 0
for slug in TEN:
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    g = SG.sheet_geom(slug)
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape; J = nt.jacobian()
    dlat_km, dlon_km = (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG
    H, W = (int(v) for v in nt.source)
    res = {}
    # mean step
    res["mean_step"] = nt.mean_step_km() == g.mean_step_km()
    # point step (driver pass_geometry / lp_step / ts31 / hh coherence)
    ok = True
    for (y, x) in ((0.0, 0.0), (H / 2.0 + 0.5, W / 3.0), (H - 1.0, W - 1.0), (1234.5, 4321.0)):
        lat_ = float(np.asarray(nt.latlon(y, x)[0])); ref = tuple(float(v) for v in nt.step_km(lat_))
        ok &= ref == g.step_at(y, x)
    res["step_at"] = ok
    # grid frame on a window (driver tile / glacial / plains / QA / integrity / plates / seam)
    y0w, x0w = 1111, 777
    ys = np.arange(200 + y0w, 520 + y0w, dtype=np.float64); xs = np.arange(50 + x0w, 400 + x0w, dtype=np.float64)
    lat = c0 + np.add.outer(cy * ys, cx * xs)
    res["geom_grid"] = same(E5.geom_from_affine(J, dlat_km, dlon_km, lat), g.geom_grid(ys, xs))
    # glacial / plains style (inline jacobian and constants)
    lat = c0 + np.add.outer(cy * np.arange(y0w, y0w + 300, dtype=np.float64), cx * np.arange(x0w, x0w + 280, dtype=np.float64))
    ref = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
    res["geom_grid_inline"] = same(ref, g.geom_grid(np.arange(y0w, y0w + 300, dtype=np.float64), np.arange(x0w, x0w + 280, dtype=np.float64)))
    # resampled rows (driver iso tiles)
    yc_n = (np.arange(137) + 0.5) / 1.37 - 0.5
    lat_c = c0 + np.add.outer(cy * (yc_n + 40 + y0w), cx * np.arange(10 + x0w, 90 + x0w, dtype=np.float64))
    res["geom_grid_resampled"] = same(E5.geom_from_affine(J, dlat_km, dlon_km, lat_c), g.geom_grid(yc_n + 40 + y0w, np.arange(10 + x0w, 90 + x0w, dtype=np.float64)))
    # rows frame (Stage C l.513-516: rows arange(H) float64 at W/2)
    lat_r9 = c0 + cy * np.arange(H, dtype=np.float64) + cx * (W / 2.0)
    g_r9 = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat_r9[:, None])
    gyy9 = np.hypot(np.asarray(g_r9["gyy"], np.float64), np.asarray(g_r9["gxy"], np.float64))[:, 0]
    gxx9 = np.hypot(np.asarray(g_r9["gyx"], np.float64), np.asarray(g_r9["gxx"], np.float64))[:, 0]
    ly, lx = SG.lengths(g.geom_rows(np.arange(H, dtype=np.float64), W / 2.0, None))
    res["rows_stageC"] = same(gyy9[:, None], ly) and same(gxx9[:, None], lx) and ly.shape == (H, 1)
    # rows frame (driver l.1624: int rows + y0w at x0w + W/2)
    Hw, Ww = 500, 500
    lat_r = c0 + cy * (np.arange(Hw) + y0w) + cx * (x0w + Ww / 2.0)
    g_r = E5.geom_from_affine(J, dlat_km, dlon_km, lat_r[:, None])
    sy_ = np.hypot(np.asarray(g_r['gyy'], np.float64), np.asarray(g_r['gxy'], np.float64))[:, 0]
    ly, lx = SG.lengths(g.geom_rows(np.arange(Hw) + y0w, x0w + Ww / 2.0, np.arange(x0w, x0w + Ww)))
    res["rows_driver"] = same(sy_[:, None], ly)
    # point frame (plates_review_v1 l.85-89)
    yy0, xx0, s0, s1 = 3000, 2000, 420, 420
    latp = c0 + cy * (yy0 + 0 + s0 / 2) + cx * (xx0 + 0 + s1 / 2)
    gp = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, np.array([[latp]]))
    res["point"] = same(gp, g.geom_point(yy0 + 0 + s0 / 2, xx0 + 0 + s1 / 2))
    # integrity kernel vector
    geo = np.array([J[0, 0], J[0, 1], J[1, 0], J[1, 1], (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG,
                    c0, cy, cx, float(y0w), float(x0w)], np.float64)
    res["kernel_params"] = same(geo, g.kernel_params(y0w, x0w)[:11]) and g.kernel_params(y0w, x0w)[11] == 0.0
    fails = [k for k, v in res.items() if not v]
    bad += len(fails)
    print(f"{slug:16s} {'ALL BITWISE EQUAL' if not fails else 'FAIL ' + str(fails)} ({len(res)} patterns)", flush=True)

# ---- azeq
sys.path.insert(0, str(S))
import l3_detail_sheets_v1 as DS
az = G.PolnariaAzeq.from_json(RF / "polnaria_20260918_v4/fit2/polnaria_fit.json")
g = SG.sheet_geom("polnaria", 8192, 8192)
print("polnaria", g.describe())
ref = DS.geom_from_azeq(az, 8192, 8192)
mine = g.geom_grid(np.arange(8192, dtype=np.float64), np.arange(8192, dtype=np.float64))
eq = same(ref, mine)
print("azeq geom_grid(full) == l3_detail_sheets_v1.geom_from_azeq bitwise:", eq)
bad += 0 if eq else 1
ly, lx = SG.lengths(mine)
yy, xx = np.mgrid[0:8192:64, 0:8192:64]
sy, sx = az.step_km(yy.astype(np.float64), xx.astype(np.float64))
print("azeq lengths vs PolnariaAzeq.step_km (float32 frame): max rel err y %.2e x %.2e" % (
    float(np.max(np.abs(ly[::64, ::64] - sy) / sy)), float(np.max(np.abs(lx[::64, ::64] - sx) / sx))))
ar = az.cell_area_km2(yy.astype(np.float64), xx.astype(np.float64))
print("azeq area vs PolnariaAzeq.cell_area_km2: max rel err %.2e" % float(np.max(np.abs(mine["area_km2"][::64, ::64] - ar) / ar)))
print("azeq step_at(4097.5+2000, 4032) =", g.step_at(6097.5, 4032.0), " step_at(4097.5, 6032) =", g.step_at(4097.5, 6032.0))
P = np.load(RF / "partition_20260925_v17e_polnaria/polnaria_partition.npz")
land = ~np.isin(P["cls"], (0, 1, 2, 3)) & (P["lake_id"] == 0)
print("azeq land cells: len_y p1/p50/p99 %s  len_x %s  aspect(len_y/len_x) min/max %.4f/%.4f" % (
    np.round(np.percentile(ly[land], (1, 50, 99)), 4).tolist(), np.round(np.percentile(lx[land], (1, 50, 99)), 4).tolist(),
    float((ly[land] / lx[land]).min()), float((ly[land] / lx[land]).max())))
la, lo = g.latlon(np.array([4097.5, 4097.5 + 149 * 27.487]), np.array([4032.0, 4032.0]))
print("latlon: centre", la[0], "rim (straight down)", la[1], lo[1])
print("TOTAL FAILS", bad)
