"""Scratch probe 4: reproduce the lone striping on REAL Stage C inputs (one LP lone), then try fixes."""
import sys
sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import numpy as np
from scipy import ndimage
from PIL import Image
import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
from pathlib import Path

SP = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\31d7423c-c4ff-481c-9b79-35b6f854226e\scratchpad")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
F = np.load(SP / "ufv6_lp_test/lp_uplift_field.npz")
Y0, X0, H, W = 1000 + 166 + 60, 3300 + 1481 + 230, 160, 180
sl = (slice(Y0, Y0 + H), slice(X0, X0 + W))
u = F["u_shape"][sl].astype(np.float64); zs = F["z_start"][sl]; km = F["k_mult"][sl].astype(np.float64)
accf = F["acc_crit_km2"][sl].astype(np.float64); dmf = F["d_mult"][sl].astype(np.float64); prot0 = F["protect"][sl]
cls = np.load(RF / "partition_20260924_v17d_lp/lp_partition.npz")["cls"][sl]
dom = ~prot0 & (u > 0) & np.isin(cls, (4, 5, 6, 11))
lone = dom & (cls == 5)
outl = np.isin(cls, (0, 1, 2)); outl[0] = outl[-1] = outl[:, 0] = outl[:, -1] = True
nt = G.NativeTransform.from_json(RF / "c1/refit_drymatched_20260918/lp/candidate_transform.json")
c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
lat = c0 + np.add.outer(cy * np.arange(Y0, Y0 + H, dtype=np.float64), cx * np.arange(X0, X0 + W, dtype=np.float64))
g = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
gxx, gyy = float(np.asarray(g["gxx"]).mean()), float(np.asarray(g["gyy"]).mean())
iso = (gxx / gyy) ** 2
print("lone px", int(lone.sum()), "gxx", round(gxx, 3), "gyy", round(gyy, 3))


def run(tag, acc_l, D=0.3, zstart=None, steps=150, u_=None):
    a = accf.copy(); a[lone] = acc_l
    z, rep = E5.erode((zs if zstart is None else zstart).astype(np.float32), geom=g, protect=(~dom).astype(np.uint8), outlets=outl,
                      params=dict(K=1.25e-3 * km, D=D * dmf, n_steps=steps, dt=1e5), fill_mode="drain",
                      uplift=6e-4 * (u if u_ is None else u_), acc_crit_km2=a)
    z = z.astype(np.float64)
    hh = z - ndimage.gaussian_filter(z, 2); gy2, gx2 = np.gradient(hh)
    mi = ndimage.binary_erosion(lone, iterations=2)
    comb = float((gx2[mi] ** 2).mean() / (gy2[mi] ** 2).mean()) / iso
    gy, gx = np.gradient(z, gyy * 1000, gxx * 1000); a_, h_ = np.radians(315), np.radians(45)
    s = (np.sin(h_) + np.cos(h_) * (gx * np.cos(a_) - gy * np.sin(a_))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    print(f"{tag}: comb {comb:.2f} (1 = isotropic), relief {z[lone].max() - zs[lone].min():.0f}")
    return (np.clip(s, 0, 1) * 255).astype(np.uint8)


ims = [run("acc0 (as run)", 0.0), run("acc4", 4.0), run("acc8", 8.0),
       run("acc0, smooth start", 0.0, zstart=np.where(lone, ndimage.gaussian_filter(zs.astype(np.float64), 3), zs)),
       run("acc0, D x3", 0.0, D=0.9), run("acc0 isotropic-noise start", 0.0, zstart=zs + np.where(lone, 20 * np.random.default_rng(3).standard_normal(zs.shape), 0))]
cv = np.full((2 * (H + 8), 3 * (W + 8)), 240, np.uint8)
for i, im in enumerate(ims):
    r, c = divmod(i, 3); cv[r * (H + 8):r * (H + 8) + H, c * (W + 8):c * (W + 8) + W] = im
Image.fromarray(cv).resize((cv.shape[1] * 2, cv.shape[0] * 2), Image.NEAREST).save(SP / "stripe_probe4.png")
