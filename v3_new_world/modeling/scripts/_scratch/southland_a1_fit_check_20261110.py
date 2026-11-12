"""Read-only: compare Southland 5 km blocks with the qualified A1 references' blocks."""
import json, sys, time
from pathlib import Path
import numpy as np

ev = Path(sys.argv[1])
t0 = time.perf_counter()
grids = {
    "nebraska_loess": ev / "trio_widened_readback_20261109/nebraska_loess.npz",
    "kansas_west": ev / "trio_widened_readback_20261109/kansas_west.npz",
    "georgia_plain": ev / "trio_widened_readback_20261109/georgia_plain.npz",
    "iowa_till": ev / "iowa_grid_readback_20261109/iowa_till.npz",
    "nz_southland_downs": ev / "linz_grid_readback_20261110_r4/out/nz_southland_downs_50km.npz",
}
STEP = 25.0
B = 200  # 200 cells x 25 m = 5 km


def load(p):
    with np.load(p) as f:
        keys = list(f.keys())
        z = f["height_m"] if "height_m" in keys else f[keys[0]]
        return np.asarray(z, dtype="float64"), keys


def blocks(z):
    ny, nx = z.shape[0] // B, z.shape[1] // B
    rel = np.full((ny, nx), np.nan); srms = np.full((ny, nx), np.nan); mean = np.full((ny, nx), np.nan)
    for i in range(ny):
        for j in range(nx):
            b = z[i * B:(i + 1) * B, j * B:(j + 1) * B]
            if not np.isfinite(b).all():
                continue
            rel[i, j] = np.percentile(b, 98) - np.percentile(b, 2)
            gx = np.diff(b, axis=1) / STEP; gy = np.diff(b, axis=0) / STEP
            srms[i, j] = np.sqrt(np.mean(gx ** 2) + np.mean(gy ** 2))
            mean[i, j] = b.mean()
    return rel, srms, mean


res = {}
for k, p in grids.items():
    z, keys = load(p)
    rel, srms, mean = blocks(z)
    res[k] = dict(shape=list(z.shape), keys=keys, rel=rel, srms=srms, mean=mean)
    print(f"{k:20s} shape={z.shape} keys={keys} block relief p5/p50/p95="
          f"{np.nanpercentile(rel,5):.1f}/{np.nanpercentile(rel,50):.1f}/{np.nanpercentile(rel,95):.1f} m  "
          f"slope-rms p5/p50/p95={np.nanpercentile(srms,5):.3f}/{np.nanpercentile(srms,50):.3f}/{np.nanpercentile(srms,95):.3f}")

refs = [k for k in grids if k != "nz_southland_downs"]
R = np.concatenate([res[k]["rel"].ravel() for k in refs]); S = np.concatenate([res[k]["srms"].ravel() for k in refs])
R = R[np.isfinite(R)]; S = S[np.isfinite(S)]
env = dict(relief_m=[float(np.percentile(R, 2.5)), float(np.percentile(R, 97.5))],
           slope_rms=[float(np.percentile(S, 2.5)), float(np.percentile(S, 97.5))])
print("\nA1 envelope (central 95% of reference blocks):", json.dumps(env))

s = res["nz_southland_downs"]
inside = ((s["rel"] >= env["relief_m"][0]) & (s["rel"] <= env["relief_m"][1]) &
          (s["srms"] >= env["slope_rms"][0]) & (s["srms"] <= env["slope_rms"][1]))
too_rough = (s["rel"] > env["relief_m"][1]) | (s["srms"] > env["slope_rms"][1])
too_flat = (~inside) & (~too_rough)
print(f"\nSouthland blocks: {inside.size}; inside envelope {int(inside.sum())}; rougher {int(too_rough.sum())}; flatter {int(too_flat.sum())}")
print("Map (north row first; '.' inside A1 envelope, '#' rougher, '_' flatter):")
# grids are stored north-up if row 0 is north; report as stored and say so
for i in range(inside.shape[0]):
    print("   " + "".join("." if inside[i, j] else ("#" if too_rough[i, j] else "_") for j in range(inside.shape[1])))
# best k x k sub-window (blocks) by fraction inside, k = 4..10
best = []
n = inside.shape[0]
for k in range(4, n + 1):
    top = None
    for i in range(n - k + 1):
        for j in range(n - k + 1):
            f = inside[i:i + k, j:j + k].mean()
            if top is None or f > top[0]:
                top = (f, i, j)
    best.append(dict(k_blocks=k, km=k * 5, frac_inside=round(float(top[0]), 3), row0=top[1], col0=top[2]))
print("\nBest square sub-windows:")
for b in best:
    print("  ", b)
print(f"\nelapsed {time.perf_counter()-t0:.1f} s")
json.dump(dict(envelope=env, southland_inside=int(inside.sum()), southland_rough=int(too_rough.sum()),
               southland_flat=int(too_flat.sum()), best=best,
               inside_map=inside.astype(int).tolist(), rough_map=too_rough.astype(int).tolist(),
               southland_rel=np.round(s["rel"], 1).tolist(), southland_mean=np.round(s["mean"], 1).tolist()),
          open(sys.argv[2], "w"), indent=1)
