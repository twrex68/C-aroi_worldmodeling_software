"""Cëaroi render engine v2 — shared core: config, paths, window, sampling, noise, filters, cache I/O.

Dependencies: numpy, opencv-python, Pillow only.
Method, constants, limitations: v3_new_world/modeling/derivations/10_render_engine.md
"""
import os, json, time, hashlib
import numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

ENGINE_VERSION = "2.1.0"
R_KM = 10509.0                      # v3 radius 6,530 mi (CEAROI_V3_CONSTANTS)
LAT_TOP, LAT_SPAN = 84.375, 168.75  # v3 map frame (256x120 cells, 1.40625 deg)
ALIGN = 64                          # strip boundaries/margins are multiples of this (seam-free pooled blurs)

# Every tunable lives here; the cache key hashes this dict, so changing a value invalidates caches.
CONFIG = dict(
    seed=7,
    # coast (author ruling 2026-09-16: "somewhere between")
    coast_smooth_px=3.5, coast_noise_amp=30.0, speck_km=160.0,
    # macro relief from L3
    macro_sigma_cells=1.25, env_sigma_cells=1.0,
    # land detail
    ridged_base_km=420.0, ridged_octaves=9, ridged_gain=0.52, ridged_exp=1.35,
    mtn_amp=1.25, mtn_bias=0.12, mtn_texture=0.06, foothill_floor=0.45,
    roll_base_km=300.0, fine_base_km=25.0, warp_km=900.0, warp_amp_km=260.0,
    gully_base_km=26.0, gully_octaves=5, gully_amp=0.028,
    # passes (canon: drawn range gaps are high cols above flanking lowland; col height from L3)
    pass_core_km=22.0, pass_flank_m_per_km=55.0, pass_floor_m=150.0, pass_influence_km=90.0,
    pass_sharpen_cells=2.0, pass_flank_check_cells=2.5,
    # drainage
    hydro_ds=2, river_thr_km2=2500.0, river_thr_px2=450.0, runoff_from_precip=True,
    runoff_min_mm=60.0, carve_small=(2.0, 10.0, 0.05), carve_big=(3.3, 30.0, 0.16),
    # ocean
    shelf_km=160.0, shelf_depth_m=170.0, shelf_blend_km=(60.0, 220.0), ocean_sigma_cells=1.8,
    shelf_cap_only_above_m=-1500.0, abyss_amp=(140.0, 70.0), canyon_amp=60.0, canyon_km=45.0,
    # execution
    strip_rows=768, strip_margin=64,
)

def log(*a):
    try:
        import resource; rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    except Exception:
        rss = -1
    print(f"[{time.strftime('%H:%M:%S')}] (peak {rss:.0f} MB)", *a, flush=True)

# ------------------------------------------------------------------------------------- paths
def find_root(root=None):
    for c in [root, os.environ.get("CEAROI_ROOT"), os.path.expanduser("~/mnt/Cëaroi Worldbuilding"),
              "/mnt/user-data/uploads/Cëaroi Worldbuilding"]:
        if c and os.path.isdir(os.path.join(c, "v3_new_world")):
            return c
    raise SystemExit("Cëaroi project root not found; pass --root or set CEAROI_ROOT")

def paths(root, cache=None, out=None):
    v3 = os.path.join(root, "v3_new_world")
    mi = os.path.join(v3, "modeling/intermediates"); cl = os.path.join(v3, "modeling/climate")
    return dict(
        dem=os.path.join(mi, "l3_elevation_hires.npy"), land=os.path.join(mi, "l3_land_mask_hires.npy"),
        lake=os.path.join(mi, "l3_lake_mask_hires.npy"), feat=os.path.join(mi, "global_feature_hires.npy"),
        passes=os.path.join(mi, "global_passes_hires.npy"), polmask=os.path.join(mi, "polnaria_hires_mask.npy"),
        koppen=os.path.join(cl, "l7_koppen.npy"), T2d=os.path.join(cl, "l45b_T2d.npy"),
        precip=os.path.join(cl, "l6_precip_annual.npy"),
        worldmap=os.path.join(root, "Review/Cëaroi New World Map flat no grid.png"),
        # hydrology contract (written by a future L8 script; optional)
        l8=os.path.join(v3, "modeling/hydrology/l8_render_contract.npz"),
        cache=cache or os.path.join(v3, "modeling/render/cache"),
        out=out or os.path.join(v3, "layers/renders/hires"),
        exports=os.path.join(v3, "modeling/render/exports"),
    )

def input_fingerprint(P, keys):
    """size+mtime of every input: a changed upstream layer invalidates the cache (no inherited fields)."""
    fp = {}
    for k in keys:
        p = P[k]
        fp[k] = [os.path.getsize(p), int(os.path.getmtime(p))] if os.path.exists(p) else None
    return fp

def code_fingerprint(files=("core.py", "terrain.py", "hydrology.py")):
    """Hash of the terrain-stage source: editing the engine invalidates old caches automatically."""
    h = hashlib.sha1()
    d = os.path.dirname(os.path.abspath(__file__))
    for f in files:
        p = os.path.join(d, f)
        if os.path.exists(p):
            h.update(open(p, "rb").read())
    return h.hexdigest()[:10]

def cache_key(region_bounds, width, lat_ts, P, keys, extra=None):
    blob = json.dumps(dict(v=ENGINE_VERSION, code=code_fingerprint(), cfg=CONFIG, b=list(map(float, region_bounds)), w=int(width),
                           lat_ts=float(lat_ts), inputs=input_fingerprint(P, keys), extra=extra), sort_keys=True)
    return hashlib.sha1(blob.encode()).hexdigest()[:12]

# ------------------------------------------------------------------------------------- window
class Window:
    """Equidistant-cylindrical window; true scale E-W at lat_ts. `rows(a,b)` returns a row sub-window."""
    def __init__(self, lon0, lon1, lat0, lat1, width, lat_ts=None, height=None):
        self.bounds = (float(lon0), float(lon1), float(lat0), float(lat1))
        self.lat_ts = 0.5 * (lat0 + lat1) if lat_ts is None else float(lat_ts)
        c = np.cos(np.radians(self.lat_ts))
        wkm = R_KM * np.radians(lon1 - lon0) * c
        hkm = R_KM * np.radians(lat1 - lat0)
        self.W = int(width); self.H = int(height) if height else int(round(width * hkm / wkm))
        self.km = float(wkm / self.W)
        self.lon = (lon0 + (np.arange(self.W) + 0.5) / self.W * (lon1 - lon0)).astype(np.float32)
        self.lat_full = (lat1 - (np.arange(self.H) + 0.5) / self.H * (lat1 - lat0)).astype(np.float32)
        self.r0, self.r1 = 0, self.H
        self._c = c

    @property
    def lat(self): return self.lat_full[self.r0:self.r1]
    @property
    def h(self): return self.r1 - self.r0
    @property
    def xscale(self): return (np.cos(np.radians(self.lat)) / self._c).astype(np.float32)

    @property
    def wraps(self): return (self.bounds[1] - self.bounds[0]) >= 360.0 - 1e-6

    def rows(self, a, b):
        s = object.__new__(Window); s.__dict__.update(self.__dict__)
        s.r0, s.r1 = max(0, a), min(self.H, b)
        return s

    def pad_cols(self, m):
        """Copy with m extra longitude columns each side (for wrap-padded filtering of 360° windows)."""
        s = object.__new__(Window); s.__dict__.update(self.__dict__)
        d = float(self.lon[1] - self.lon[0])
        s.lon = np.concatenate([self.lon[0] - d * np.arange(m, 0, -1), self.lon, self.lon[-1] + d * np.arange(1, m + 1)]).astype(np.float32)
        s.W = self.W + 2 * m
        return s

    def src_maps(self, shape, pad):
        h, w = shape
        x = ((self.lon % 360.0) / 360.0 * w - 0.5 + pad).astype(np.float32)
        y = ((LAT_TOP - self.lat) / LAT_SPAN * h - 0.5 + pad).astype(np.float32)
        return (np.broadcast_to(x[None, :], (self.h, self.W)).copy(),
                np.broadcast_to(y[:, None], (self.h, self.W)).copy())

def strips(H, rows=None, margin=None):
    """Yield (a, b, r0, r1): process rows [a,b) (with margin), keep rows [r0,r1). Boundaries aligned to ALIGN."""
    rows = rows or CONFIG["strip_rows"]; margin = margin if margin is not None else CONFIG["strip_margin"]
    rows = max(ALIGN, (rows // ALIGN) * ALIGN); margin = int(np.ceil(margin / ALIGN) * ALIGN)
    for r0 in range(0, H, rows):
        r1 = min(H, r0 + rows)
        yield max(0, r0 - margin), min(H, r1 + margin), r0, r1

def pad_wrap(grid, pad):
    """Longitude-wrapping (x) and edge-replicating (y) pad of a global grid."""
    g = np.asarray(grid, np.float32)
    g = np.concatenate([g[:, -pad:], g, g[:, :pad]], 1)
    return np.concatenate([np.repeat(g[:1], pad, 0), g, np.repeat(g[-1:], pad, 0)], 0)

def sample(grid, win, interp=cv2.INTER_CUBIC, pad=4, offset=None):
    """Sample a global LAT_TOP-framed lat/lon grid onto a window (longitude wraps).
    offset=(dx, dy) optional per-pixel displacement in source-grid pixels."""
    mx, my = win.src_maps(np.asarray(grid).shape[:2], pad)
    if offset is not None:
        mx = mx + offset[0]; my = my + offset[1]
    return cv2.remap(pad_wrap(grid, pad), mx, my, interp, borderMode=cv2.BORDER_REPLICATE)

def up_rows(lowres, H, W, a, b, interp=cv2.INTER_LINEAR):
    """Rows [a,b) of `lowres` resampled (pixel-centre aligned) to a full H x W grid, without building it."""
    h, w = lowres.shape[:2]
    x = ((np.arange(W) + 0.5) * w / W - 0.5).astype(np.float32)
    y = ((np.arange(a, b) + 0.5) * h / H - 0.5).astype(np.float32)
    mx = np.broadcast_to(x[None, :], (b - a, W)).copy(); my = np.broadcast_to(y[:, None], (b - a, W)).copy()
    return cv2.remap(np.asarray(lowres, np.float32), mx, my, interp, borderMode=cv2.BORDER_REPLICATE)

def down2_rows(full_strip):
    """2x2 area mean of an even-height strip."""
    h, w = full_strip.shape[:2]
    return cv2.resize(full_strip[:h - h % 2, :w - w % 2], (w // 2, h // 2), interpolation=cv2.INTER_AREA)

# ------------------------------------------------------------------------------------- filters
def gblur(a, sigma_px):
    """Gaussian blur; large sigmas go through a power-of-two pooled pyramid (exact block means, so
    strips aligned to ALIGN give identical interiors)."""
    a = np.asarray(a, np.float32)
    if sigma_px <= 0.3:
        return a
    if sigma_px > 12:
        f = int(min(16, 2 ** int(np.floor(np.log2(sigma_px / 4.0)))))
        if f >= 2 and a.shape[0] >= 2 * f and a.shape[1] >= 2 * f:
            h, w = a.shape
            ph, pw = (-h) % f, (-w) % f
            ap = cv2.copyMakeBorder(a, 0, ph, 0, pw, cv2.BORDER_REPLICATE) if (ph or pw) else a
            small = cv2.resize(ap, (ap.shape[1] // f, ap.shape[0] // f), interpolation=cv2.INTER_AREA)
            s2 = np.sqrt(max(sigma_px ** 2 - (f * 0.5) ** 2, 0.25)) / f
            k = int(2 * round(3 * s2) + 1)
            small = cv2.GaussianBlur(small, (k, k), s2, borderType=cv2.BORDER_REFLECT)
            return up_rows(small, ap.shape[0], ap.shape[1], 0, ap.shape[0])[:h, :w]
    k = int(2 * round(3 * sigma_px) + 1)
    return cv2.GaussianBlur(a, (k, k), sigma_px, borderType=cv2.BORDER_REFLECT)

def smoothstep(e0, e1, x):
    t = np.clip((np.asarray(x, np.float32) - e0) / (e1 - e0), 0, 1)
    return (t * t * (3 - 2 * t)).astype(np.float32)

def grad(E, win):
    E = np.asarray(E, np.float32)
    s = 8.0 * win.km * 1000.0
    gx = cv2.Sobel(E, cv2.CV_32F, 1, 0, ksize=3) / s / win.xscale[:, None]
    gy = cv2.Sobel(E, cv2.CV_32F, 0, 1, ksize=3) / s
    return gx, gy

def dist_px(mask_true_is_target):
    """Euclidean px distance to the nearest True pixel."""
    return cv2.distanceTransform((~np.asarray(mask_true_is_target, bool)).astype(np.uint8), cv2.DIST_L2, 5)

# ------------------------------------------------------------------------------------- noise
_GRAD = np.array([[1,1,0],[-1,1,0],[1,-1,0],[-1,-1,0],[1,0,1],[-1,0,1],[1,0,-1],[-1,0,-1],
                  [0,1,1],[0,-1,1],[0,1,-1],[0,-1,-1]], np.float32)

def _hash3(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 73856093) ^ (iy.astype(np.int64) * 19349663) ^ (iz.astype(np.int64) * 83492791) ^ (int(seed) * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177
    return (h ^ (h >> 16)) & 0x7fffffff

def perlin3(P, seed):
    """3-D gradient noise (quintic fade). P: (...,3) lattice units. Returns ~[-1,1] float32."""
    f = np.floor(P); t = (P - f).astype(np.float32); i = f.astype(np.int64)
    u = t * t * t * (t * (t * 6 - 15) + 10)
    c = {}
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                g = _GRAD[_hash3(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz, seed) % 12]
                c[dx, dy, dz] = g[..., 0] * (t[..., 0] - dx) + g[..., 1] * (t[..., 1] - dy) + g[..., 2] * (t[..., 2] - dz)
    L = lambda a, b, s: a + (b - a) * s
    ux, uy, uz = u[..., 0], u[..., 1], u[..., 2]
    return (L(L(L(c[0,0,0], c[1,0,0], ux), L(c[0,1,0], c[1,1,0], ux), uy),
              L(L(c[0,0,1], c[1,0,1], ux), L(c[0,1,1], c[1,1,1], ux), uy), uz) * 1.4).astype(np.float32)

def sphere_xyz(win):
    la = np.radians(win.lat)[:, None]; lo = np.radians(win.lon)[None, :]
    X = np.empty((win.h, win.W, 3), np.float32)
    X[..., 0] = R_KM * np.cos(la) * np.cos(lo); X[..., 1] = R_KM * np.cos(la) * np.sin(lo); X[..., 2] = R_KM * np.sin(la)
    return X

def fbm(X, base_km, octaves, seed, lac=2.03, gain=0.5, ridged=False, warp=None, min_km=0.0, chunk=384):
    """Sphere-consistent fBm (value depends only on 3-D position → identical across crops/strips)."""
    shp = X.shape[:-1]
    Xf = X.reshape(-1, 3); Wf = None if warp is None else warp.reshape(-1, 3)
    tot = np.zeros(Xf.shape[0], np.float32); norm = 0.0; amp = 1.0; L = base_km
    prev = None
    step = chunk * (shp[-1] if len(shp) > 1 else 1)
    for o in range(octaves):
        if L < min_km:
            break
        n = np.empty(Xf.shape[0], np.float32)
        for s0 in range(0, Xf.shape[0], step):
            Pc = Xf[s0:s0 + step] if Wf is None else Xf[s0:s0 + step] + Wf[s0:s0 + step]
            n[s0:s0 + step] = perlin3(Pc / L, seed + 101 * o)
        if ridged:
            r = 1.0 - np.abs(n); r = r * r
            if prev is not None:
                r = r * np.clip(prev * 1.6, 0, 1)
            prev = r; n = r
        tot += amp * n; norm += amp; amp *= gain; L /= lac
    return (tot / max(norm, 1e-6)).reshape(shp)

def random_sphere_points(n, seed):
    rng = np.random.default_rng(seed)
    v = rng.normal(size=(n, 3)).astype(np.float32); v /= np.linalg.norm(v, axis=1, keepdims=True)
    return v * R_KM

def gully_octave(xx, yy, gx, gy, cell_px, seed, wrap_cells=None):
    """Slope-aligned gully noise (after Johansen 2023 / C. John erosion filter).
    xx (W,), yy (h,): ABSOLUTE pixel coordinates (so strips agree). Stripes run downhill.
    Returns h, dh/dx, dh/dy (per px)."""
    gm = np.sqrt(gx * gx + gy * gy) + 1e-9
    dx, dy = -gy / gm, gx / gm
    px = (xx[None, :] / cell_px).astype(np.float32); py = (yy[:, None] / cell_px).astype(np.float32)
    ipx, ipy = np.floor(px), np.floor(py); fx, fy = px - ipx, py - ipy
    ipx = np.broadcast_to(ipx, gx.shape); ipy = np.broadcast_to(ipy, gx.shape)
    fx = np.broadcast_to(fx, gx.shape); fy = np.broadcast_to(fy, gx.shape)
    va = np.zeros(gx.shape, np.float32); vdx = np.zeros_like(va); vdy = np.zeros_like(va); wt = np.zeros_like(va)
    F = np.float32(2.0 * np.pi)
    zero = np.zeros(gx.shape, np.int64)
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            ix = (ipx - ox).astype(np.int64)
            if wrap_cells:
                ix = np.mod(ix, wrap_cells)
            h = _hash3(ix, (ipy - oy).astype(np.int64), zero, seed)
            jx = (h & 1023).astype(np.float32) / 1023.0; jy = ((h >> 10) & 1023).astype(np.float32) / 1023.0
            ppx = fx + ox - jx; ppy = fy + oy - jy
            w = np.exp(-(ppx * ppx + ppy * ppy) * 2.0).astype(np.float32)
            mag = ppx * dx + ppy * dy
            c = np.cos(mag * F); s = -np.sin(mag * F)
            va += c * w; vdx += s * dx * F * w; vdy += s * dy * F * w; wt += w
    wt += 1e-6
    return va / wt, vdx / wt / cell_px, vdy / wt / cell_px

# ------------------------------------------------------------------------------------- cache I/O
def save_cache(d, arrays, meta):
    os.makedirs(d, exist_ok=True)
    for k, v in arrays.items():
        tmp = os.path.join(d, f"{k}.tmp.npy"); np.save(tmp, v); os.replace(tmp, os.path.join(d, f"{k}.npy"))
    tmp = os.path.join(d, "meta.json.tmp"); json.dump(meta, open(tmp, "w"), indent=1); os.replace(tmp, os.path.join(d, "meta.json"))

def load_cache(d):
    meta = json.load(open(os.path.join(d, "meta.json")))
    arrs = {k: np.load(os.path.join(d, f"{k}.npy"), mmap_mode="r") for k in meta["arrays"]}
    return arrs, meta

def wrap_pad(a, m):
    """Pad columns by wrapping (last axis 1)."""
    return np.concatenate([a[:, -m:], a, a[:, :m]], 1) if m else a
