"""Scratch (agent_I): the 2 km half-disc step statistic on the ETOPO Colorado Plateau and Norway windows."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage
from PIL import Image

SCR = Path(__file__).resolve().parent
EW = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1/etopo2022_windows_20260924_v1")
R_KM = 2.0


def half_disc_offsets(R, nr=4, na=7):
    # polar grid over the half disc s in (0, R], angle in (-90, 90) deg; equal-area radii
    rr = R * np.sqrt((np.arange(nr) + 0.5) / nr)
    aa = np.radians(np.linspace(-90, 90, na + 2)[1:-1])
    s = (rr[:, None] * np.cos(aa)[None]).ravel(); t = (rr[:, None] * np.sin(aa)[None]).ravel()
    return s, t


def load(name):
    d = np.load(EW / f"{name}.npz")
    z = d["z"].astype(np.float64); lat = d["lat"]
    dy = (1 / 120) * 111.195
    dx = dy * np.cos(np.radians(lat.mean()))
    return z, dy, dx


def resample(z, dy, dx, dyt, dxt):
    fy, fx = dyt / dy, dxt / dx
    if fy <= 1.0 and fx <= 1.0:
        return z, dy, dx
    fy, fx = max(fy, 1.0), max(fx, 1.0)
    zs = ndimage.gaussian_filter(z, (0.45 * fy, 0.45 * fx), mode="nearest")
    H, W = z.shape
    Hn, Wn = int(H / fy), int(W / fx)
    yy = (np.arange(Hn) + 0.5) * fy - 0.5; xx = (np.arange(Wn) + 0.5) * fx - 0.5
    Y, X = np.meshgrid(yy, xx, indexing="ij")
    return ndimage.map_coordinates(zs, [Y, X], order=1, mode="nearest"), dy * fy, dx * fx


def step_field(z, dy, dx, R=R_KM, water=None):
    H, W = z.shape
    sg = (max(0.5, 0.5 * R / dy), max(0.5, 0.5 * R / dx))
    zsm = ndimage.gaussian_filter(z, sg, mode="nearest")
    gy, gx = np.gradient(zsm, dy, dx)
    gm = np.hypot(gy, gx) + 1e-12
    ny, nx = gy / gm, gx / gm          # uphill unit vector in km space
    s, t = half_disc_offsets(R)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float64)
    up = np.zeros((H, W)); dn = np.zeros((H, W)); wet = np.zeros((H, W), bool)
    for si, ti in zip(s, t):
        oy = (si * ny - ti * nx) / dy; ox = (si * nx + ti * ny) / dx
        up += ndimage.map_coordinates(z, [Y + oy, X + ox], order=1, mode="nearest")
        dn += ndimage.map_coordinates(z, [Y - oy, X - ox], order=1, mode="nearest")
        if water is not None:
            wet |= ndimage.map_coordinates(water.astype(np.float64), [Y - oy, X - ox], order=0, mode="nearest") > 0.5
            wet |= ndimage.map_coordinates(water.astype(np.float64), [Y + oy, X + ox], order=0, mode="nearest") > 0.5
    st = (up - dn) / len(s)
    return st, ny, nx, wet


def nms(st, ny, nx, dy, dx):
    H, W = st.shape
    Y, X = np.mgrid[0:H, 0:W].astype(np.float64)
    a = ndimage.map_coordinates(st, [Y + ny, X + nx], order=1, mode="nearest")
    b = ndimage.map_coordinates(st, [Y - ny, X - nx], order=1, mode="nearest")
    return (st >= a) & (st >= b)


def profiles(z, ys, xs, ny, nx, dy, dx, L=15.0, ds=0.5):
    ss = np.arange(-L, L + 1e-9, ds)
    Py = ys[:, None] + ss[None] * ny[:, None] / dy
    Px = xs[:, None] + ss[None] * nx[:, None] / dx
    return ss, ndimage.map_coordinates(z, [Py, Px], order=1, mode="nearest")


def grade_from_profiles(ss, pr):
    top = np.median(pr[:, ss >= 8], axis=1); foot = np.median(pr[:, ss <= -8], axis=1)
    D = top - foot
    out = []
    for i in range(pr.shape[0]):
        p = pr[i]; lo = foot[i] + 0.1 * D[i]; hi = foot[i] + 0.9 * D[i]
        if D[i] <= 0:
            out.append(np.nan); continue
        # outermost crossings around the centre: last s<0 index below lo ... first s>0 index above hi
        c = len(ss) // 2
        below = np.nonzero(p[:c + 1] <= lo)[0]
        above = np.nonzero(p[c:] >= hi)[0]
        if below.size == 0 or above.size == 0:
            out.append(np.nan); continue
        w = ss[c + above[0]] - ss[below[-1]]
        out.append(w)
    w = np.array(out)
    return D, w, top, foot


res = {}
for name in ("colorado_plateau", "norway_fjords"):
    z0, dy0, dx0 = load(name)
    for tgt in ((dy0, dx0), (0.55, 0.55), (1.0, 1.0), (1.93, 1.6), (2.25, 1.84)):
        z, dy, dx = resample(z0, dy0, dx0, *tgt)
        water = z <= 0.5 if name == "norway_fjords" else None
        st, ny, nx, wet = step_field(z, dy, dx, water=water)
        land = (z > 0.5)
        edge_all = nms(st, ny, nx, dy, dx) & land & ~wet
        # plateau-edge filter: the top keeps level beyond the edge (not a peak flank)
        H, W = z.shape
        Y, X = np.mgrid[0:H, 0:W].astype(np.float64)
        far = np.zeros((H, W)); nfar = 0
        for s_ in (4.0, 5.0, 6.0, 7.0, 8.0):
            far += ndimage.map_coordinates(z, [Y + s_ * ny / dy, X + s_ * nx / dx], order=1, mode="nearest"); nfar += 1
        far /= nfar
        near_up = z + 0.0
        row = {}
        for smin in (100.0, 150.0, 200.0):
            e = edge_all & (st >= smin)
            e2 = e & ((far - (z + 0.5 * st)) <= 0.75 * st)   # beyond the edge the ground rises < 0.75 x the step: a plateau top, not a peak
            ys, xs = np.nonzero(e2)
            r = dict(n=int(e.sum()), p50=float(np.percentile(st[e], 50)) if e.any() else None, p90=float(np.percentile(st[e], 90)) if e.any() else None,
                     n_plateau=int(e2.sum()), p50_plateau=float(np.percentile(st[e2], 50)) if e2.any() else None,
                     p75_plateau=float(np.percentile(st[e2], 75)) if e2.any() else None,
                     p90_plateau=float(np.percentile(st[e2], 90)) if e2.any() else None,
                     p95_plateau=float(np.percentile(st[e2], 95)) if e2.any() else None)
            if smin == 150.0 and ys.size:
                rng = np.random.default_rng(0)
                pick = rng.choice(ys.size, min(4000, ys.size), replace=False)
                ss, pr = profiles(z, ys[pick].astype(float), xs[pick].astype(float), ny[ys[pick], xs[pick]], nx[ys[pick], xs[pick]], dy, dx)
                D, w, top, foot = grade_from_profiles(ss, pr)
                ok = np.isfinite(w) & (D >= 300) & (w > 0)
                G = D[ok] / w[ok]
                r["grade_n"] = int(ok.sum())
                r["G_p25_p50_p75"] = [float(np.percentile(G, q)) for q in (25, 50, 75)] if ok.any() else None
                r["drop_p50"] = float(np.median(D[ok])) if ok.any() else None
                r["width_km_p50"] = float(np.median(w[ok])) if ok.any() else None
            row[str(int(smin))] = r
        res[f"{name}@{dy:.2f}x{dx:.2f}"] = row
        print(name, round(dy, 3), round(dx, 3), json.dumps(row["150"]))
        if tgt == (dy0, dx0):
            e = edge_all & (st >= 150)
            im = np.clip((z - z[land].min()) / (np.ptp(z[land]) + 1e-9), 0, 1)
            rgb = np.stack([im, im, im], -1)
            rgb[e] = (1, 0, 0)
            Image.fromarray((rgb[::-1] * 255).astype(np.uint8)).save(SCR / f"etopo_edges_{name}.png")
(SCR / "etopo_calib_explore.json").write_text(json.dumps(res, indent=1))
