"""Scratch probe 2: lone settings on the LP metric -- combing (pixel-space hp x/y energy vs the isotropic expectation
(gxx/gyy)^2) and mesa-ness (share of the dome within 3% of the top after the linear rescale)."""
import sys
sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import numpy as np
from scipy import ndimage
import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
from pathlib import Path

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
N = 120
yy, xx = np.mgrid[0:N, 0:N].astype(float)
# a lone ~30 km across N-S: 13 px N-S, 28 px E-W on this metric (ellipse in pixel space)
r = np.hypot((yy - N / 2) / 7.0, (xx - N / 2) / 15.0)
u = np.clip(0.15 + 0.85 * np.clip(1 - r, 0, 1) ** 1.5, 0, 1) * (r < 1)
rng = np.random.default_rng(1)
z0 = 200 + 5 * rng.standard_normal((N, N))
outl = np.zeros((N, N), bool); outl[0] = outl[-1] = outl[:, 0] = outl[:, -1] = True
prot = (u == 0).astype(np.uint8)          # held plain around, like Stage D v6
nt = G.NativeTransform.from_json(RF / "c1/refit_drymatched_20260918/lp/candidate_transform.json")
c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
lat = c0 + np.add.outer(cy * np.arange(1600, 1600 + N, dtype=np.float64), cx * np.arange(4000, 4000 + N, dtype=np.float64))
g = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
iso = float((np.asarray(g["gxx"]).mean() / np.asarray(g["gyy"]).mean()) ** 2)
m = u > 0
mi = ndimage.binary_erosion(m, iterations=2)
print("isotropic expectation", round(iso, 3))
for acc in (0.0, 2.0, 4.0, 8.0):
    for D in (0.3, 1.0):
        hist = []

        def stop(s, zz, rec, hist=hist):
            hist.append(rec.get("crest_p99_m", 0.0))
            return s >= 20 and (hist[-1] - hist[-11]) / max(abs(hist[-11]), 1.0) / 10.0 < 1e-3
        z, rep = E5.erode(z0.astype(np.float32), geom=g, protect=prot, outlets=outl,
                          params=dict(K=1.25e-3, D=D, n_steps=600, dt=1e5), fill_mode="drain",
                          uplift=6e-4 * u, acc_crit_km2=np.where(m, acc, 0.0), stop=stop, track_mask=m)
        z = z.astype(np.float64)
        bl = 200.0; top = z[m].max()
        h = z - ndimage.gaussian_filter(z, 2)
        gy, gx = np.gradient(h)
        comb = float((gx[mi] ** 2).mean() / (gy[mi] ** 2).mean()) / iso
        flat = float((z[m] >= bl + 0.97 * (top - bl)).mean())
        print(f"acc {acc:4.1f} D {D}: steps {rep['lem']['steps_run']}, comb (1 = isotropic) {comb:.2f}, top-3% share {flat:.3f}, relief {top - bl:.0f}")
