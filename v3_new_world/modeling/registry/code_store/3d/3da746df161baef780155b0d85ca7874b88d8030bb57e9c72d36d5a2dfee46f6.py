"""Cëaroi high-detail relief rendering engine — CORE (terrain stage).

Dependencies: numpy, opencv-python, Pillow ONLY (runs on the author's machine with no installs).

Pipeline (all deterministic, seeded):
  1. Window      output grid in an equidistant-cylindrical window (lon0..lon1, lat0..lat1, lat_ts)
  2. Sample      L3 DEM (1024x481) sampled bicubic with longitude wrap; land and ocean sampled
                 from separately-filled copies so the coast does not bleed.
  3. Coast       crisp drawn coastline from the 8192x3848 world map (B-R>15 = water), so the
                 render coast is the author's line, not the 40-mile DEM mask.
  4. Macro       stipple-free land macro-relief (DEM low-passed at ~1.2 DEM cells) + a peak
                 envelope (dilated DEM) that fixes how high the synthesized crests may reach.
  5. Detail      sphere-consistent 3-D gradient-noise fBm, ridged multifractal for ranges,
                 slope-oriented gully (erosion-filter) octaves for spurs and ravines.
                 Detail is sub-grid licence (master prompt §3); the DEM is honoured at >= ~2
                 DEM cells (~80 mi) and the peak envelope keeps range heights at DEM values.
  6. Drainage    PROVISIONAL (not L8): depression fill (Planchon-Darboux via cv2.erode),
                 D8 receivers, Kahn-peel flow accumulation, valley incision along the network,
                 river polylines drawn anti-aliased at output resolution.
  7. Ocean       near-coast shelf rebuilt from true distance-to-coast, blended into DEM
                 bathymetry beyond ~160 km; abyssal-hill and slope-canyon texture.
Result cached to <cache>/terrain_<region>_<W>.npz with a _meta string.

Full method, constants, limitations: v3_new_world/modeling/derivations/10_render_engine.md
"""
import os, json, time
import numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

COAST_SMOOTH_PX = 3.5                # drawn-coast wiggle smoothing, world-map px (~15 mi) — author ruling 2026-09-16: 'somewhere between'
COAST_NOISE_AMP = 30.0               # fractal coast amplitude (B-R units), reduced with the lighter smoothing
R_KM = 10509.0                      # v3 radius 6,530 mi
LAT_TOP, LAT_SPAN = 84.375, 168.75  # v3 map frame

def log(*a):
    try:
        import resource; rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    except Exception: rss = -1
    print(f"[{time.strftime('%H:%M:%S')}] (peak {rss:.0f} MB)", *a, flush=True)

# ----------------------------------------------------------------------------------- paths
def find_root(root=None):
    cands = [root, os.environ.get("CEAROI_ROOT"),
             os.path.expanduser("~/mnt/Cëaroi Worldbuilding"),
             "/mnt/user-data/uploads/Cëaroi Worldbuilding"]
    for c in cands:
        if c and os.path.isdir(os.path.join(c, "v3_new_world")):
            return c
    raise SystemExit("Cëaroi project root not found; pass --root")

def paths(root):
    v3 = os.path.join(root, "v3_new_world")
    return dict(
        dem=os.path.join(v3, "modeling/intermediates/l3_elevation_hires.npy"),
        land=os.path.join(v3, "modeling/intermediates/l3_land_mask_hires.npy"),
        lake=os.path.join(v3, "modeling/intermediates/l3_lake_mask_hires.npy"),
        feat=os.path.join(v3, "modeling/intermediates/global_feature_hires.npy"),
        polmask=os.path.join(v3, "modeling/intermediates/polnaria_hires_mask.npy"),
        koppen=os.path.join(v3, "modeling/climate/l7_koppen.npy"),
        T2d=os.path.join(v3, "modeling/climate/l45b_T2d.npy"),
        precip=os.path.join(v3, "modeling/climate/l6_precip_annual.npy"),
        worldmap=os.path.join(root, "Review/Cëaroi New World Map flat no grid.png"),
        cache=os.path.join(v3, "modeling/render/cache"),
        out=os.path.join(v3, "layers/renders/hires"),
    )

# ----------------------------------------------------------------------------------- window
class Window:
    """Equidistant cylindrical window with standard parallel lat_ts (true scale E-W at lat_ts)."""
    def __init__(self, lon0, lon1, lat0, lat1, width, lat_ts=None):
        self.lon0, self.lon1, self.lat0, self.lat1 = lon0, lon1, lat0, lat1
        self.lat_ts = 0.5 * (lat0 + lat1) if lat_ts is None else lat_ts
        c = np.cos(np.radians(self.lat_ts))
        wkm = R_KM * np.radians(lon1 - lon0) * c
        hkm = R_KM * np.radians(lat1 - lat0)
        self.W = int(width)
        self.H = int(round(width * hkm / wkm))
        self.km = wkm / self.W                          # km per pixel (true N-S everywhere)
        lon = lon0 + (np.arange(self.W) + 0.5) / self.W * (lon1 - lon0)
        lat = lat1 - (np.arange(self.H) + 0.5) / self.H * (lat1 - lat0)
        self.lon, self.lat = lon.astype(np.float32), lat.astype(np.float32)
        # E-W metric correction per row (scale error of eqc away from lat_ts)
        self.xscale = (np.cos(np.radians(lat)) / c).astype(np.float32)

    def src_maps(self, shape, pad):
        """cv2.remap maps into a global lat/lon grid of `shape` (rows=lat from LAT_TOP down) padded by `pad`."""
        h, w = shape
        x = ((self.lon % 360.0) / 360.0 * w - 0.5 + pad).astype(np.float32)
        y = ((LAT_TOP - self.lat) / LAT_SPAN * h - 0.5 + pad).astype(np.float32)
        mx = np.broadcast_to(x[None, :], (self.H, self.W)).copy()
        my = np.broadcast_to(y[:, None], (self.H, self.W)).copy()
        return mx, my

def sample(grid, win, interp=cv2.INTER_CUBIC, pad=4):
    g = np.asarray(grid, np.float32)
    g = np.concatenate([g[:, -pad:], g, g[:, :pad]], 1)            # longitude wrap
    g = np.concatenate([np.repeat(g[:1], pad, 0), g, np.repeat(g[-1:], pad, 0)], 0)
    mx, my = win.src_maps(np.asarray(grid).shape[:2], pad)
    return cv2.remap(g, mx, my, interp, borderMode=cv2.BORDER_REPLICATE)

# ----------------------------------------------------------------------------------- noise
_GRAD = np.array([[1,1,0],[-1,1,0],[1,-1,0],[-1,-1,0],[1,0,1],[-1,0,1],[1,0,-1],[-1,0,-1],
                  [0,1,1],[0,-1,1],[0,1,-1],[0,-1,-1]], np.float32)

def _hash3(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 73856093) ^ (iy.astype(np.int64) * 19349663) ^ (iz.astype(np.int64) * 83492791) ^ (seed * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177
    h = h ^ (h >> 16)
    return (h & 0x7fffffff)

def perlin3(P, seed):
    """3-D gradient noise, P = (...,3) float32 in lattice units. Returns ~[-1,1]."""
    f = np.floor(P); t = (P - f).astype(np.float32); i = f.astype(np.int64)
    u = t * t * t * (t * (t * 6 - 15) + 10)
    out = 0
    acc = {}
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                g = _GRAD[_hash3(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz, seed) % 12]
                d = (g[..., 0] * (t[..., 0] - dx) + g[..., 1] * (t[..., 1] - dy) + g[..., 2] * (t[..., 2] - dz))
                acc[(dx, dy, dz)] = d
    ux, uy, uz = u[..., 0], u[..., 1], u[..., 2]
    def L(a, b, s): return a + (b - a) * s
    x00 = L(acc[(0,0,0)], acc[(1,0,0)], ux); x10 = L(acc[(0,1,0)], acc[(1,1,0)], ux)
    x01 = L(acc[(0,0,1)], acc[(1,0,1)], ux); x11 = L(acc[(0,1,1)], acc[(1,1,1)], ux)
    return (L(L(x00, x10, uy), L(x01, x11, uy), uz) * 1.4).astype(np.float32)

def sphere_xyz(win):
    la = np.radians(win.lat)[:, None]; lo = np.radians(win.lon)[None, :]
    X = np.empty((win.H, win.W, 3), np.float32)
    X[..., 0] = R_KM * np.cos(la) * np.cos(lo)
    X[..., 1] = R_KM * np.cos(la) * np.sin(lo)
    X[..., 2] = R_KM * np.sin(la)
    return X

def fbm(X, base_km, octaves, seed, lac=2.03, gain=0.5, ridged=False, warp=None, min_km=0):
    tot = np.zeros(X.shape[:2], np.float32); amp = 1.0; norm = 0.0; L = base_km
    prev = None
    for o in range(octaves):
        if L < min_km: break
        n = np.empty(X.shape[:2], np.float32)
        for r0 in range(0, X.shape[0], 384):
            Pc = X[r0:r0 + 384] if warp is None else X[r0:r0 + 384] + warp[r0:r0 + 384]
            n[r0:r0 + 384] = perlin3(Pc / L, seed + 101 * o)
        if ridged:
            r = 1.0 - np.abs(n); r = r * r
            if prev is not None: r = r * np.clip(prev * 1.6, 0, 1)   # ridged multifractal weighting
            prev = r; n = r
        tot += amp * n; norm += amp; amp *= gain; L /= lac
    return tot / max(norm, 1e-6)

# ----------------------------------------------------------------------------------- helpers
def gblur(a, sigma_px):
    a = np.asarray(a, np.float32)
    if sigma_px <= 0.3: return a
    k = int(2 * round(3 * sigma_px) + 1)
    return cv2.GaussianBlur(a, (k, k), sigma_px, borderType=cv2.BORDER_REFLECT)

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def grad(E, win):
    E = np.asarray(E, np.float32)
    gx = cv2.Sobel(E, cv2.CV_32F, 1, 0, ksize=3) / (8.0 * win.km * 1000.0)
    gy = cv2.Sobel(E, cv2.CV_32F, 0, 1, ksize=3) / (8.0 * win.km * 1000.0)
    gx /= win.xscale[:, None]
    return gx, gy          # m per m, +x east, +y south (image rows)

def dist_km(mask, win):
    """Distance (km) from each pixel to the nearest True pixel of mask."""
    d = cv2.distanceTransform((~mask).astype(np.uint8), cv2.DIST_L2, 5)
    return d * win.km

# ----------------------------------------------------------------------------------- erosion filter
def gully_octave(X2, gx, gy, cell_px, seed, chunk=512):
    if X2.shape[0] > chunk:
        outs = [gully_octave(X2[r:r + chunk], gx[r:r + chunk], gy[r:r + chunk], cell_px, seed, chunk) for r in range(0, X2.shape[0], chunk)]
        return tuple(np.concatenate([o[i] for o in outs], 0) for i in range(3))
    return _gully_octave(X2, gx, gy, cell_px, seed)

def _gully_octave(X2, gx, gy, cell_px, seed):
    """Slope-aligned gully noise (after Johansen 2023 / C. John erosion filter).
    X2: (H,W,2) pixel coords. Stripes run DOWNHILL: wave normal is perpendicular to the gradient.
    Returns (h, dhx, dhy) in [-1,1] units with derivative in per-pixel units."""
    p = X2 / cell_px
    ip = np.floor(p); fp = p - ip
    gm = np.sqrt(gx * gx + gy * gy) + 1e-9
    dx, dy = -gy / gm, gx / gm                      # perpendicular to slope
    va = np.zeros(gx.shape, np.float32); vdx = np.zeros_like(va); vdy = np.zeros_like(va); wt = np.zeros_like(va)
    F = 2.0 * np.pi
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            cx = ip[..., 0] - ox; cy = ip[..., 1] - oy
            h = _hash3(cx.astype(np.int64), cy.astype(np.int64), np.zeros_like(cx, np.int64), seed)
            jx = (h & 1023) / 1023.0; jy = ((h >> 10) & 1023) / 1023.0      # feature point in cell
            ppx = fp[..., 0] + ox - jx; ppy = fp[..., 1] + oy - jy
            d2 = ppx * ppx + ppy * ppy
            w = np.exp(-d2 * 2.0).astype(np.float32)
            mag = ppx * dx + ppy * dy
            c = np.cos(mag * F); s = -np.sin(mag * F)
            va += c * w; vdx += s * dx * F * w; vdy += s * dy * F * w; wt += w
    wt += 1e-6
    return va / wt, vdx / wt / cell_px, vdy / wt / cell_px

# ----------------------------------------------------------------------------------- drainage
def fill_depressions(E, outlet, eps=0.02, max_iter=6000):
    # eps may be an array: noise-modulated epsilon makes flat-crossing paths wander instead of ruling straight lines
    """Planchon-Darboux fill with epsilon gradient; outlet cells fixed at E. Vectorised via cv2.erode."""
    INF = np.float32(1e7)
    Wf = np.where(outlet, E, INF).astype(np.float32)
    k = np.ones((3, 3), np.uint8)
    for it in range(max_iter):
        mn = cv2.erode(Wf, k, borderType=cv2.BORDER_REPLICATE) + eps
        Wn = np.maximum(E, np.minimum(Wf, mn))
        Wn[outlet] = E[outlet]
        if it % 25 == 0:
            if np.array_equal(Wn, Wf): break
        Wf = Wn
    return Wf, it

def d8_receivers(F, outlet):
    H, W = F.shape
    Fp = np.pad(F, 1, mode="edge")
    best = np.zeros((H, W), np.float32); rec_dy = np.zeros((H, W), np.int8); rec_dx = np.zeros((H, W), np.int8)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy == 0 and dx == 0: continue
            nb = Fp[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx]
            s = (F - nb) / (1.41421356 if dy and dx else 1.0)
            m = s > best
            best[m] = s[m]; rec_dy[m] = dy; rec_dx[m] = dx
    idx = np.arange(H * W, dtype=np.int64).reshape(H, W)
    yy, xx = np.divmod(idx, W)
    ry = np.clip(yy + rec_dy, 0, H - 1); rx = np.clip(xx + rec_dx, 0, W - 1)
    rec = (ry * W + rx).ravel()
    none = ((rec_dy == 0) & (rec_dx == 0)).ravel() | outlet.ravel()
    rec[none] = -1
    return rec

def flow_accumulation(rec, weight):
    """Kahn peel: exact D8 accumulation, O(N) total work."""
    N = rec.size
    acc = weight.ravel().astype(np.float64).copy()
    valid = rec >= 0
    indeg = np.bincount(rec[valid], minlength=N)
    frontier = np.where((indeg == 0))[0]
    while frontier.size:
        r = rec[frontier]; m = r >= 0
        f = frontier[m]; r = r[m]
        if r.size == 0: break
        np.add.at(acc, r, acc[f])
        dec = np.bincount(r, minlength=N)
        before = indeg[r] > 0
        indeg -= dec
        cand = np.unique(r)
        frontier = cand[indeg[cand] == 0]
    return acc.reshape(weight.shape)

# ----------------------------------------------------------------------------------- terrain stage
REGIONS = {
    # name: lon0, lon1, lat0, lat1 — samples chosen to show ranges, lakes, Riftlands, coast, shelf, islands, abyss
    "lp_heart":  (24.0, 94.0, 6.0, 62.0),
    "lp":        (8.0, 118.0, -14.0, 82.0),
    "lp_zoom":   (54.0, 76.0, 24.0, 42.0),
    "world":     (0.0, 360.0, -84.375, 84.375),
}

def build_terrain(root, region, width, seed=7, cache=True):
    P = paths(root)
    os.makedirs(P["cache"], exist_ok=True)
    cfile = os.path.join(P["cache"], f"terrain_{region}_{width}.npz")
    if cache and os.path.exists(cfile):
        log("terrain cache hit", cfile); return dict(np.load(cfile, allow_pickle=True))
    t0 = time.time()
    lon0, lon1, lat0, lat1 = REGIONS[region]
    win = Window(lon0, lon1, lat0, lat1, width, lat_ts=0.0 if region == "world" else None)
    H, W, km = win.H, win.W, win.km
    log(f"window {W}x{H}  {km:.2f} km/px")

    dem = np.load(P["dem"]).astype(np.float32)
    dl = np.load(P["land"]); lk = np.load(P["lake"]); ft = np.load(P["feat"])
    try: dl = dl | np.load(P["polmask"])
    except Exception: pass
    cell_km = R_KM * np.radians(LAT_SPAN / dem.shape[0])        # ~64 km DEM cell
    cpx = cell_km / km                                            # DEM cell in output px

    # --- crisp coastline from the drawn world map
    wm = np.asarray(Image.open(P["worldmap"]).convert("RGB"), np.float32)
    water = (wm[..., 2] - wm[..., 0])                             # B-R
    del wm
    water = gblur(water, COAST_SMOOTH_PX)          # partial scallop smoothing (author ruling)
    wat = sample(water, win, cv2.INTER_LINEAR, pad=2)
    del water
    X = sphere_xyz(win)
    # sub-pixel coast licence: perturb threshold with fine noise (<= ~1 map px wobble)
    cn = fbm(X, 90.0, 7, seed + 1, gain=0.6, min_km=km * 0.7)
    LANDmap = (wat + COAST_NOISE_AMP * cn) <= 15.0             # fractal coast within the ~65-mi licence
    # polar strip (Polnaria) from the model mask where the drawn map is a border band
    pm = sample(np.load(P["polmask"]).astype(np.float32), win, cv2.INTER_LINEAR) > 0.5 if os.path.exists(P["polmask"]) else np.zeros((H, W), bool)
    LAND = LANDmap | pm
    LAND = cv2.morphologyEx(LAND.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
    lakedem = sample(cv2.dilate(lk.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), win, cv2.INTER_LINEAR) > 0.2
    LAKE = np.zeros((H, W), bool)
    ncc, lab = cv2.connectedComponents((~LAND).astype(np.uint8), connectivity=4)
    if ncc > 1:
        area = np.bincount(lab.ravel(), minlength=ncc)
        edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        hit = np.bincount(lab.ravel(), weights=lakedem.ravel().astype(np.float64), minlength=ncc)
        islake = hit > 0.35 * area                                  # water body inside the model's lake footprint
        speck = (area < (160.0 / km) ** 2) & ~islake                  # stamp-shadow false water -> land
        speck[edge] = False
        islake[0] = False
        LAKE = islake[lab] & (~LAND)
        LAND = LAND | (speck[lab] & (~LAND))
    SOLID = LAND | LAKE                                           # ground surface (lakes are land for relief)
    OCEAN = ~SOLID
    log("coast done", f"land {SOLID.mean()*100:.1f}%  lakes {LAKE.mean()*100:.2f}%")

    # --- macro relief from DEM (land-filled, ocean-filled)
    # fill ocean cells with nearest land value using iterative dilation of mean
    fillL = np.where(dl, dem, 0).astype(np.float32); wL = dl.astype(np.float32)
    for s in (1, 2, 4, 8):
        b = gblur(fillL, s); bw = gblur(wL, s)
        fillL = np.where(wL > 0, fillL, np.where(bw > 1e-3, b / np.maximum(bw, 1e-3), fillL))
        wL = np.where(wL > 0, wL, (bw > 1e-3).astype(np.float32))
    fillL = np.where(dl, dem, np.maximum(fillL, 5.0))
    macro_c = gblur(fillL, 1.25)                                   # stipple-free at DEM scale
    env_c = gblur(cv2.dilate(fillL, np.ones((3, 3), np.uint8)), 1.0)   # peak envelope
    Emac = sample(macro_c, win); Eenv = np.maximum(sample(env_c, win), Emac)
    featR = sample(gblur((ft == 3).astype(np.float32), 0.9), win, cv2.INTER_LINEAR)
    featF = sample(gblur((ft == 2).astype(np.float32), 1.8), win, cv2.INTER_LINEAR)
    RIFTf = sample(gblur((ft == 5).astype(np.float32), 1.2), win, cv2.INTER_CUBIC)
    RIFT = (RIFTf + 0.12 * cn) > 0.5
    fo = np.where(~dl, dem, 0).astype(np.float32); wO = (~dl).astype(np.float32)
    for s in (1, 2, 4):
        b = gblur(fo, s); bw = gblur(wO, s)
        fo = np.where(wO > 0, fo, np.where(bw > 1e-3, b / np.maximum(bw, 1e-3), fo)); wO = np.where(wO > 0, wO, (bw > 1e-3).astype(np.float32))
    fo = np.where(~dl, dem, np.minimum(fo, -40.0))
    fo = gblur(fo, 1.8)                                         # suppress DEM shelf-halo stepping + blob noise
    Eoc = sample(fo, win)
    del fillL, fo
    log("macro sampled")

    d2sea = dist_km(OCEAN, win)          # km to ocean (for land pixels)
    d2land = dist_km(SOLID, win)         # km to land (for ocean pixels)

    # --- land detail synthesis
    warp = np.stack([fbm(X, 900.0, 3, seed + 11), fbm(X, 900.0, 3, seed + 12), fbm(X, 900.0, 3, seed + 13)], -1) * 260.0
    ranginess = np.clip(np.maximum(featR, smoothstep(600, 2500, Eenv)), 0, 1)
    amp_rel = np.clip(Eenv - Emac, 0, None) * (0.45 + 0.55 * ranginess)   # isolated foothill stamps stay low hills
    hill = np.clip(featF + smoothstep(250, 900, Emac) * 0.6, 0, 1)
    # base: coastal plain rises gently; macro keeps DEM
    base = np.maximum(Emac, 3.0 + 70.0 * (1 - np.exp(-d2sea / 90.0)))
    ridg = fbm(X, 420.0, 9, seed + 21, gain=0.52, ridged=True, warp=warp, min_km=km * 1.2)      # 0..~1
    roll = fbm(X, 300.0, 8, seed + 31, gain=0.55, warp=warp * 0.5, min_km=km * 1.2)               # ~[-.5,.5]
    fine = fbm(X, 25.0, 5, seed + 41, gain=0.55, min_km=km * 0.8)
    rn = (ridg - np.percentile(ridg[SOLID], 2)) / (np.percentile(ridg[SOLID], 99.5) - np.percentile(ridg[SOLID], 2) + 1e-6)
    rn = np.clip(rn, 0, 1.15)
    # mountains: macro + envelope-scaled ridged crests (crests reach ~envelope)
    # mean-preserving: the DEM macro is the mean surface; ridged crests rise toward the peak
    # envelope, valleys fall below it (so range blocks are not raised wholesale)
    rp = rn ** 1.35
    rmean = gblur(rp, cpx * 1.2)
    mtn = amp_rel * 1.25 * (rp - rmean) + amp_rel * 0.12 + (Emac * 0.06 + 120.0) * (rn - gblur(rn, cpx * 1.2))
    E = base + mtn * np.clip(ranginess * 1.0 + hill * 0.55, 0.0, 1.0)
    E = np.maximum(E, base * 0.55 + 20.0)
    # rolling uplands / plains relief proportional to elevation (plains stay low-relief, MJ: most land <500 ft)
    E += (25.0 + 0.22 * Emac) * roll * 2.0 + (8.0 + 0.03 * Emac) * fine
    E = E.astype(np.float32)
    del ridg, roll, fine, warp
    log("fbm detail done")

    # gully (erosion-filter) octaves along the slope, amplitude ∝ slope
    X2 = np.empty((H, W, 2), np.float32); X2[..., 0] = np.arange(W, dtype=np.float32)[None, :]; X2[..., 1] = np.arange(H, dtype=np.float32)[:, None]
    Eb = gblur(E, 1.0)
    gx, gy = grad(Eb, win)
    ga = np.zeros_like(E)
    cell_km_g = 26.0
    a = 1.0
    for o in range(5):
        cp = cell_km_g / km
        if cp < 2.2: break
        slope = np.sqrt(gx * gx + gy * gy)
        h, hdx, hdy = gully_octave(X2, gx, gy, cp, seed + 500 + o)
        strength = np.clip(slope * 9.0, 0, 1) * a
        ga += h * strength * (cell_km_g * 1000.0 * 0.028)       # gully relief ~2.8% of gully spacing
        gx = gx + hdx * strength * 0.35; gy = gy + hdy * strength * 0.35
        cell_km_g /= 2.0; a *= 0.55
    E += ga * np.clip(0.25 + ranginess + hill * 0.6, 0, 1.3)
    del ga, gx, gy, Eb
    E = np.minimum(E, np.maximum(Eenv * 1.02, 900.0))              # crest ceiling = DEM peak envelope
    E = np.minimum(E, 8424.0).astype(np.float32)
    log("gully detail done")

    # Riftlands: keep the model value (DEM) with low-relief texture
    if RIFT.any():
        E = np.where(RIFT, Emac + 12.0 * cn, E)

    # --- provisional drainage (half resolution)
    ds = 2 if W > 1400 else 1
    Eh = cv2.resize(E, (W // ds, H // ds), interpolation=cv2.INTER_AREA)
    solid_h = cv2.resize(SOLID.astype(np.uint8), (W // ds, H // ds), interpolation=cv2.INTER_NEAREST).astype(bool)
    lake_h = cv2.resize(LAKE.astype(np.uint8), (W // ds, H // ds), interpolation=cv2.INTER_NEAREST).astype(bool)
    outlet = ~solid_h | lake_h                                     # rivers terminate in lakes and the sea
    bd = np.zeros_like(outlet); bd[0, :] = bd[-1, :] = bd[:, 0] = bd[:, -1] = True
    outlet = outlet | (bd & solid_h)
    Eh = np.where(outlet & ~solid_h, -10.0, Eh).astype(np.float32)
    epsn = cv2.resize(cn, (W // ds, H // ds), interpolation=cv2.INTER_AREA)
    epsn2 = cv2.resize(fbm(X, 35.0, 3, seed + 81), (W // ds, H // ds), interpolation=cv2.INTER_AREA)
    eps_f = (0.004 + 0.03 * np.clip(0.5 + epsn + 1.2 * epsn2, 0, 1.5)).astype(np.float32)
    Fh, nit = fill_depressions(Eh, outlet, eps=eps_f)
    log("fill iters", nit)
    rec = d8_receivers(Fh, outlet)
    # precipitation-weighted runoff would come from L6; provisional uniform weight
    acc = flow_accumulation(rec, np.ones_like(Fh))
    acc_km2 = acc * (km * ds) ** 2
    log("accumulation done, max basin km2", f"{acc_km2.max():.0f}")
    # valley incision: depth grows with log area and local relief
    A = np.log10(np.maximum(acc_km2, 1.0))
    rel_h = cv2.resize(np.clip(amp_rel, 0, 4000), (W // ds, H // ds), interpolation=cv2.INTER_AREA)
    c_small = gblur(np.clip(A - 2.0, 0, None) * (10.0 + rel_h * 0.05), 0.7)            # ravines / small valleys
    c_big = gblur(np.clip(A - 3.3, 0, None) * (30.0 + rel_h * 0.16), 2.2 / ds * 2)     # broad trunk valleys
    carve = np.where(solid_h, c_small + c_big, 0).astype(np.float32)
    carve_u = cv2.resize(carve, (W, H), interpolation=cv2.INTER_CUBIC)
    E = np.where(SOLID & ~RIFT, E - carve_u * 1.0, E)
    E = np.where(SOLID & ~LAKE & ~RIFT, np.maximum(E, 1.0 + np.minimum(d2sea * 0.4, 5.0)), E)
    del carve_u, carve, Fh

    # river polylines (area threshold) -> anti-aliased mask at output res
    thr_km2 = max(2500.0, 450.0 * km * km)
    riv = np.zeros((H, W), np.float32)
    ids = np.where((acc_km2.ravel() > thr_km2) & (rec >= 0) & solid_h.ravel())[0]
    wh = W // ds
    sy, sx = np.divmod(ids, wh); ry, rx = np.divmod(rec[ids], wh)
    SH = 4; scale = ds * (1 << SH)
    N = rec.size
    px = np.full(N, np.nan, np.float32); py = np.full(N, np.nan, np.float32)
    allr = np.concatenate([ids, rec[ids]])
    yy_, xx_ = np.divmod(allr, wh)
    px[allr] = xx_ + 0.5; py[allr] = yy_ + 0.5
    # meander jitter (sub-cell) from sphere noise sampled at half res
    cnh = cv2.resize(cn, (wh, H // ds), interpolation=cv2.INTER_AREA).ravel()
    cnh2 = cv2.resize(np.roll(cn, 37, 1), (wh, H // ds), interpolation=cv2.INTER_AREA).ravel()
    px[allr] += cnh[allr] * 0.9; py[allr] += cnh2[allr] * 0.9
    # main donor per receiver (largest accumulation), then 2 Chaikin-style smoothing passes
    accv = acc_km2.ravel()
    donor = np.full(N, -1, np.int64)
    o_ = ids[np.argsort(accv[ids])]
    donor[rec[o_]] = o_
    for _ in range(4):
        d_ = donor[ids]; hasd = d_ >= 0
        dx_ = np.where(hasd, px[np.maximum(d_, 0)], px[ids]); dy_ = np.where(hasd, py[np.maximum(d_, 0)], py[ids])
        nx_ = 0.25 * dx_ + 0.5 * px[ids] + 0.25 * px[rec[ids]]
        ny_ = 0.25 * dy_ + 0.5 * py[ids] + 0.25 * py[rec[ids]]
        px[ids] = nx_; py[ids] = ny_
    x0 = (px[ids] * scale).astype(np.int64); y0 = (py[ids] * scale).astype(np.int64)
    x1 = (px[rec[ids]] * scale).astype(np.int64); y1 = (py[rec[ids]] * scale).astype(np.int64)
    a_ = np.log10(accv[ids])
    width_px = np.clip((a_ - np.log10(thr_km2)) * 0.9 + 0.7, 0.6, 4.5) * max(1.0, W / 3200.0)
    order = np.argsort(a_)
    for k in order:
        t = int(max(1, round(width_px[k])))
        v = float(min(1.0, 0.45 + 0.25 * (a_[k] - np.log10(thr_km2))))
        cv2.line(riv, (int(x0[k]), int(y0[k])), (int(x1[k]), int(y1[k])), v, t, cv2.LINE_AA, SH)
    lk_d = cv2.dilate(LAKE.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    riv = gblur(riv, 0.5) * SOLID * (~lk_d)
    log("rivers", ids.size)

    # lakes: flat surface at a low percentile of the lake's shoreline ground
    lake_level = np.zeros((H, W), np.float32)
    if LAKE.any():
        nl, ll = cv2.connectedComponents(LAKE.astype(np.uint8), connectivity=8)
        ring = cv2.dilate(LAKE.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~LAKE
        rl = cv2.dilate(ll.astype(np.float32), np.ones((5, 5), np.uint8)).astype(np.int32)
        for i in range(1, nl):
            m = ring & (rl == i)
            lev = float(np.percentile(E[m], 8)) if m.any() else 50.0
            lake_level[ll == i] = lev
        dlk = dist_km(~LAKE, win)
        E = np.where(LAKE, lake_level - np.clip(dlk * 3.0, 2, 250), E)

    # --- ocean
    shelfvar = 0.45 + 1.1 * np.clip(fbm(X, 1400.0, 4, seed + 71) + 0.5, 0, 1)   # shelf width varies by margin
    dl_eff = d2land / shelfvar
    shelf_prof = -(8.0 + 170.0 * (np.clip(dl_eff, 0, 160) / 160.0) ** 1.25)
    w = smoothstep(60.0, 220.0, dl_eff)
    Eo = (1 - w) * np.minimum(shelf_prof, np.maximum(Eoc, shelf_prof * 3.0)) + w * Eoc
    Eo = np.minimum(Eo, -3.0)
    depth = -Eo
    Eo = np.where(dl_eff < 160, np.maximum(Eo, -(8.0 + 170.0 * (np.clip(dl_eff, 0, 160) / 160.0) ** 1.25) * 1.6), Eo)
    abyss = fbm(X, 90.0, 6, seed + 61, gain=0.55, min_km=km * 1.2)
    ah = fbm(X, 18.0, 4, seed + 62, gain=0.6, min_km=km * 0.9)
    Eo += smoothstep(1500, 3500, depth) * (140.0 * abyss + 70.0 * ah)            # abyssal hills
    slopeband = smoothstep(150, 700, depth) * (1 - smoothstep(2500, 4200, depth))
    oc_gx, oc_gy = grad(gblur(Eo, 1.5), win)
    X2 = np.empty((H, W, 2), np.float32); X2[..., 0] = np.arange(W, dtype=np.float32)[None, :]; X2[..., 1] = np.arange(H, dtype=np.float32)[:, None]
    cn_h, _, _ = gully_octave(X2, oc_gx, oc_gy, max(3.0, 45.0 / km), seed + 700)
    Eo += slopeband * 60.0 * cn_h                                                # slope canyons
    Eo = np.minimum(Eo, -2.0)
    E = np.where(OCEAN, Eo, E).astype(np.float32)
    del X2, oc_gx, oc_gy, cn_h, abyss, ah

    # --- climate fields for styles (bilinear, climate grid 256x120)
    kop = np.load(P["koppen"]); T2d = np.load(P["T2d"]).astype(np.float32); Pr = np.load(P["precip"]).astype(np.float32)
    dem_c = cv2.resize(np.where(dl, np.maximum(dem, 0), 0).astype(np.float32), (kop.shape[1], kop.shape[0]), interpolation=cv2.INTER_AREA)
    T0 = sample(T2d, win, cv2.INTER_LINEAR) + 0.0065 * sample(dem_c, win, cv2.INTER_LINEAR)   # to sea level
    Tloc = T0 - 0.0065 * np.maximum(E, 0)
    Pann = sample(Pr, win, cv2.INTER_LINEAR)

    meta = (f"Cëaroi render-engine terrain v1 | region {region} {W}x{H} {km:.3f} km/px | "
            f"src L3 l3_elevation_hires (DEM honoured >= ~2 cells; sub-grid fBm+ridged+gully licence) | "
            f"coast: flat no-grid world map B-R>15 | drainage PROVISIONAL (not L8), thr {thr_km2:.0f} km2 | seed {seed}")
    out = dict(E=E.astype(np.float32), SOLID=SOLID, LAKE=LAKE, OCEAN=OCEAN, RIFT=RIFT, riv=riv.astype(np.float16),
               Tloc=Tloc.astype(np.float16), Pann=Pann.astype(np.float16), kop=kop, ranginess=ranginess.astype(np.float16),
               lat=win.lat, lon=win.lon, km=np.float32(km), xscale=win.xscale, region=region, _meta=meta,
               bounds=np.array(REGIONS[region], np.float32))
    if cache:
        np.savez_compressed(cfile, **out)
        log("saved", cfile)
    sl = SOLID & ~LAKE
    log(f"terrain built in {time.time()-t0:.0f}s | land max {E[sl].max():.0f} m, land mean {E[sl].mean():.0f} m, ocean min {E[OCEAN].min():.0f} m")
    return out
