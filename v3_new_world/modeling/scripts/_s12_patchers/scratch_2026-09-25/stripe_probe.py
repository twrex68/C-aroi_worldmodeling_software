"""Scratch probe: does engine v6 stripe a lone dome, and why? Synthetic cone, LP metric vs isotropic metric, acc 0 vs 10."""
import sys
sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import numpy as np
from scipy import ndimage
import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
from pathlib import Path

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
N = 160
yy, xx = np.mgrid[0:N, 0:N]
r = np.hypot(yy - N / 2, xx - N / 2) / (N * 0.3)
u = np.clip(1 - r, 0, 1) ** 1.0
rng = np.random.default_rng(1)
z0 = 200 + 5 * rng.standard_normal((N, N))
outl = np.zeros((N, N), bool); outl[0] = outl[-1] = outl[:, 0] = outl[:, -1] = True
prot = np.zeros((N, N), np.uint8)
nt = G.NativeTransform.from_json(RF / "c1/refit_drymatched_20260918/lp/candidate_transform.json")
c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
lat = c0 + np.add.outer(cy * np.arange(1600, 1600 + N, dtype=np.float64), cx * np.arange(4000, 4000 + N, dtype=np.float64))
g_lp = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
print("J", nt.jacobian(), "g sample", {k: float(np.asarray(v).ravel()[0]) for k, v in g_lp.items()})
g_iso = dict(gyy=np.full((N, N), 2.0, np.float32), gxy=np.zeros((N, N), np.float32), gyx=np.zeros((N, N), np.float32),
             gxx=np.full((N, N), 2.0, np.float32), area_km2=np.full((N, N), 4.0))


def ratio(z, m):
    h = z - ndimage.gaussian_filter(z, 3)
    gy, gx = np.gradient(h)
    return round(float((gx[m] ** 2).mean() / (gy[m] ** 2).mean()), 2)


m = u > 0.2
for gname, g in (("LP metric", g_lp), ("isotropic", g_iso)):
    for acc in (0.0, 10.0):
        z, rep = E5.erode(z0.astype(np.float32), geom=g, protect=prot, outlets=outl,
                          params=dict(K=1.25e-3, D=0.3, n_steps=250, dt=1e5), fill_mode="drain",
                          uplift=6e-4 * u, acc_crit_km2=acc)
        print(gname, "acc", acc, "x/y hp energy", ratio(z.astype(np.float64), m), "relief", round(float(z.max() - z.min())))
