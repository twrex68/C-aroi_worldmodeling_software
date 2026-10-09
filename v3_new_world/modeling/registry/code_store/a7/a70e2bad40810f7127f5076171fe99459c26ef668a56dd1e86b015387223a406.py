"""Scratch (agent_I, v3): the input's rivers near the graded seams of a v2 run -- distance along the normal (outward) to
the first channel cell (drainage area >= A) that does not flow outward, per unit, for several A; and whether the seam
stayed extreme after v2.  usage: explore_rivers.py <slug> <lem folder> <v2 run dir> <part> [units...]"""
import sys, json, time
from pathlib import Path
import numpy as np
PROJ = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling")
sys.path.insert(0, str(PROJ / "scripts"))
import l3_seam_grade_v3 as SG
RF = PROJ / "intermediates/rf1"
slug, lem, run, part = sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4]
units = [int(u) for u in sys.argv[5:]]
z = np.load(RF / lem / f"{slug}_lem.npy")
P = np.load(RF / part / f"{slug}_partition.npz")
water = np.isin(P["cls"], (0, 1, 2, 3)) | (P["lake_id"] > 0)
land = ~water
r = json.loads((run / "seam_grade_report.json").read_text(encoding="utf-8"))
dy, dx = r["cell_km"]
t0 = time.perf_counter()
acc, rec = SG.input_drainage(z, land, water, dy, dx)
print("drainage", round(time.perf_counter() - t0, 1), "s; max acc", float(acc.max()))
H, W = z.shape
np.save(Path(__file__).with_name(f"acc_{slug}.npy"), acc)
ry, rx = np.divmod(np.arange(H * W, dtype=np.int64), W)
T = np.load(run / f"{slug}_seam_cells.npz")
for u in units:
    m = np.nonzero((T["unit"] == u) & T["graded"])[0]
    print(f"unit {u}: graded {m.size}, extreme after {int(T['extreme_after'][m].sum())}")
    for A in (50, 100, 250, 500, 1000):
        dist = np.full(m.size, np.inf)
        for s in np.arange(0.0, 60.0, 0.5):
            py = np.clip(np.rint(T["ys"][m] + s * T["ny"][m] / dy), 0, H - 1).astype(np.int64)
            px = np.clip(np.rint(T["xs"][m] + s * T["nx"][m] / dx), 0, W - 1).astype(np.int64)
            ch = acc[py, px] >= A
            rc = rec[py * W + px]
            fy = np.where(rc >= 0, rc // W - py, 0) * dy; fx = np.where(rc >= 0, rc % W - px, 0) * dx
            fn = np.maximum(np.hypot(fy, fx), 1e-9)
            cosf = (fy * T["ny"][m] + fx * T["nx"][m]) / fn
            hit = ch & (cosf < 0.5) & ~np.isfinite(dist)
            dist[hit] = s
        w = T["w_asked_km"][m]
        reach = (2.0 / 3.0 + 0.15) * w * 1.35
        dam = dist < reach
        ext = T["extreme_after"][m]
        print(f"   A>={A:4d} km2: river within the outward reach {dam.mean():.2f} (dist p50 {np.nanmedian(np.where(np.isfinite(dist), dist, np.nan)) if np.isfinite(dist).any() else None}); "
              f"extreme-after share with river {ext[dam].mean() if dam.any() else None}, without {ext[~dam].mean() if (~dam).any() else None}")
