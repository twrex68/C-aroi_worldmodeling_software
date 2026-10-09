"""Cëaroi render engine v2 — drainage for rendering, and the L8 hydrology contract.

Two modes, chosen automatically:
  "l8"          a future L8 script has written modeling/hydrology/l8_render_contract.npz (spec below).
                The renderer then draws L8's rivers/lakes and incises valleys along them. Nothing
                hydrological is invented.
  "provisional" no L8 yet: depression fill + D8 + accumulation on the render DEM, weighted by L6
                annual precipitation (runoff proxy). Captions and _meta say PROVISIONAL.

L8 RENDER CONTRACT  (npz; every key optional except _meta and frame)
  frame           str   "v3eq:LAT_TOP=84.375:LAT_SPAN=168.75"   global equirectangular grids, row 0 = north
  _meta           str   what produced it (script, version, parameters)
  rivers_lonlat   object array of (n_i, 2) float arrays [lon_deg, lat_deg], ordered UPSTREAM -> DOWNSTREAM
  rivers_q        float array (len = n rivers) or object array of per-vertex arrays: discharge m3/s
                  (or upstream area km2 if rivers_q_units == "km2")
  rivers_q_units  str   "m3s" (default) | "km2"
  lake_mask       bool grid   lakes L8 adds or confirms (drawn lakes are canon and are always kept)
  lake_level_m    float grid  surface elevation where lake_mask (NaN elsewhere)
  runoff_mm       float grid  annual runoff; used as routing weights if rivers are not supplied
  flowdir_d8      int grid    pysheds D8 codes (N=64 NE=128 E=1 SE=2 S=4 SW=8 W=16 NW=32; 0/-1 = outlet/sink)
  discharge_m3s   float grid  with flowdir_d8: channels are vectorised from the grid (Budyko–Fu discharge)
  acc_km2         float grid  alternative to discharge_m3s (upstream area)
  strahler        int grid    optional; carried into river strength ordering
  playa_mask      bool grid   endorheic terminal pans (styles may tint)
  wetland_mask    bool grid   (styles may tint)
  endorheic_mask  bool grid   basins with no outlet: renderer allows interior sinks there
Priority: rivers_lonlat (vectors) > flowdir_d8 + discharge/acc (grid, vectorised here) > runoff_mm (routing weights).
"""
import os, time
import numpy as np, cv2
from core import CONFIG, log, sample, smoothstep, LAT_TOP, LAT_SPAN

FRAME = "v3eq:LAT_TOP=84.375:LAT_SPAN=168.75"

# ------------------------------------------------------------------------------------- contract
def load_l8(P):
    p = P["l8"]
    if not os.path.exists(p):
        return None
    z = np.load(p, allow_pickle=True)
    keys = set(z.files)
    if "frame" not in keys or str(z["frame"]) != FRAME:
        raise ValueError(f"L8 contract {p}: missing/unknown frame (expected {FRAME})")
    if "_meta" not in keys:
        raise ValueError(f"L8 contract {p}: _meta is required")
    out = {k: z[k] for k in keys}
    log("L8 hydrology contract found:", sorted(keys))
    return out

def write_l8_contract_template(path):
    """Writes an EMPTY, clearly-labelled example so the L8 author sees the exact format."""
    np.savez(path, frame=np.array(FRAME), _meta=np.array("TEMPLATE ONLY — not hydrology output"),
             rivers_lonlat=np.array([np.array([[60.0, 40.0], [60.5, 39.5]], np.float32)], dtype=object),
             rivers_q=np.array([120.0], np.float32), rivers_q_units=np.array("m3s"))

# ------------------------------------------------------------------------------------- fill
class FillBudget(Exception):
    pass

def _erode(Wf, wrap):
    k = np.ones((3, 3), np.uint8)
    if not wrap:
        return cv2.erode(Wf, k, borderType=cv2.BORDER_REPLICATE)
    p = np.concatenate([Wf[:, -1:], Wf, Wf[:, :1]], 1)
    return cv2.erode(p, k, borderType=cv2.BORDER_REPLICATE)[:, 1:-1]

def _pd_iterate(E, W0, outlet, eps, max_iter, wrap=False, deadline=None, ckpt=None):
    Wf = W0
    for it in range(max_iter):
        Wn = np.maximum(E, np.minimum(Wf, _erode(Wf, wrap) + eps))
        Wn[outlet] = E[outlet]
        if it % 8 == 7:
            if np.array_equal(Wn, Wf):
                return Wn, it + 1
            if deadline is not None and time.time() > deadline and ckpt is not None:
                np.save(ckpt + ".tmp.npy", Wn); os.replace(ckpt + ".tmp.npy", ckpt)
                raise FillBudget(f"fill checkpointed after {it + 1} iterations")
        Wf = Wn
    return Wf, max_iter

def fill_depressions(E, outlet, eps, min_cells=200_000, max_iter=50000, wrap=False, deadline=None, ckpt=None, _depth=0):
    """Planchon–Darboux fill with epsilon gradient, multiresolution-initialised.
    The coarse level fills a max-pooled surface (outlets = any-outlet, eps x4.5, +2 coarse-eps margin), which
    bounds the fine solution from above, so the fine P&D only lowers toward it. Any upper bound is a valid
    start, so a saved checkpoint (ckpt) resumes exactly. wrap=True joins the left/right columns (360° windows)."""
    E = np.asarray(E, np.float32); H, W = E.shape
    epsa = np.ascontiguousarray(np.broadcast_to(np.asarray(eps, np.float32), E.shape))
    if ckpt is not None and _depth == 0 and os.path.exists(ckpt):
        W0 = np.maximum(np.load(ckpt).astype(np.float32), E)
        log("fill: resuming from checkpoint")
    elif H * W > min_cells * 4 and min(H, W) >= 64:
        ph, pw = H % 2, W % 2
        Ep = cv2.copyMakeBorder(E, 0, ph, 0, pw, cv2.BORDER_REPLICATE)
        Op = cv2.copyMakeBorder(outlet.astype(np.uint8), 0, ph, 0, pw, cv2.BORDER_REPLICATE).astype(bool)
        ep = cv2.copyMakeBorder(epsa, 0, ph, 0, pw, cv2.BORDER_REPLICATE)
        h2, w2 = Ep.shape[0] // 2, Ep.shape[1] // 2
        Ec = Ep.reshape(h2, 2, w2, 2).max((1, 3))
        Oc = Op.reshape(h2, 2, w2, 2).any((1, 3))
        ec = ep.reshape(h2, 2, w2, 2).max((1, 3)) * 4.5
        Fc, _ = fill_depressions(Ec, Oc, ec, min_cells, max_iter, wrap and pw == 0, None, None, _depth + 1)
        W0 = np.repeat(np.repeat(Fc + 2.0 * ec, 2, 0), 2, 1)[:H, :W]
        W0 = np.maximum(W0, E).astype(np.float32)
    else:
        W0 = np.full(E.shape, 1e7, np.float32)
    W0[outlet] = E[outlet]
    F, it = _pd_iterate(E, W0, outlet, epsa, max_iter, wrap, deadline if _depth == 0 else None, ckpt if _depth == 0 else None)
    if _depth == 0:
        log(f"fill: {H}x{W}, fine P&D iterations {it}")
    return F, it

# ------------------------------------------------------------------------------------- routing
def d8_receivers(F, outlet, wrap=False):
    """Steepest-descent receiver index per cell (int32; -1 = outlet/sink). wrap joins left/right columns."""
    H, W = F.shape
    Fp = np.pad(F, 1, mode="edge")
    if wrap:
        Fp[1:-1, 0] = F[:, -1]; Fp[1:-1, -1] = F[:, 0]
    best = np.zeros((H, W), np.float32); rdy = np.zeros((H, W), np.int8); rdx = np.zeros((H, W), np.int8)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy == 0 and dx == 0:
                continue
            s = (F - Fp[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx]) / (1.41421356 if (dy and dx) else 1.0)
            m = s > best
            best[m] = s[m]; rdy[m] = dy; rdx[m] = dx
    ry = np.clip(np.arange(H, dtype=np.int32)[:, None] + rdy, 0, H - 1)
    rx = np.arange(W, dtype=np.int32)[None, :] + rdx
    rx = (rx % W) if wrap else np.clip(rx, 0, W - 1)
    rec = (ry * W + rx).astype(np.int32).ravel()
    none = ((rdy == 0) & (rdx == 0)).ravel() | outlet.ravel()
    rec[none] = -1
    return rec

def flow_accumulation(rec, weight):
    """Exact D8 accumulation by Kahn peeling; work ∝ N log(frontier)."""
    N = rec.size
    acc = np.asarray(weight, np.float64).ravel().copy()
    valid = rec >= 0
    indeg = np.bincount(rec[valid], minlength=N).astype(np.int32)
    frontier = np.flatnonzero(indeg == 0)
    while frontier.size:
        r = rec[frontier]; m = r >= 0
        f, r = frontier[m], r[m]
        if r.size == 0:
            break
        u, inv = np.unique(r, return_inverse=True)
        acc[u] += np.bincount(inv, weights=acc[f])
        indeg[u] -= np.bincount(inv).astype(np.int32)
        frontier = u[indeg[u] == 0]
    if (indeg > 0).any():
        log("WARNING flow_accumulation: cycle detected; cells left:", int((indeg > 0).sum()))
    return acc.reshape(np.shape(weight))

# ------------------------------------------------------------------------------------- rivers
def river_segments_provisional(rec, acc_km2, solid_h, cn_h, cn2_h, thr_km2, smooth_passes=4):
    """River node pairs (half-res px coords, float) from the D8 network, meander-jittered and Chaikin-smoothed."""
    hh, wh = acc_km2.shape
    accv = acc_km2.ravel()
    ids = np.flatnonzero((accv > thr_km2) & (rec >= 0) & solid_h.ravel()).astype(np.int64)
    if ids.size == 0:
        return np.zeros((0, 4), np.float32), np.zeros(0, np.float32)
    rid = rec[ids].astype(np.int64)
    allr = np.unique(np.concatenate([ids, rid]))
    ay, ax = np.divmod(allr, wh)
    px = np.zeros(allr.size, np.float32); py = np.zeros(allr.size, np.float32)
    px[:] = ax + 0.5 + cn_h.ravel()[allr] * 0.9; py[:] = ay + 0.5 + cn2_h.ravel()[allr] * 0.9
    li = np.searchsorted(allr, ids); lr = np.searchsorted(allr, rid)
    # main donor per receiver (largest accumulation)
    donor = np.full(allr.size, -1, np.int64)
    o = np.argsort(accv[ids]); donor[lr[o]] = li[o]
    for _ in range(smooth_passes):
        d = donor[li]; hasd = d >= 0
        dx = np.where(hasd, px[np.maximum(d, 0)], px[li]); dy = np.where(hasd, py[np.maximum(d, 0)], py[li])
        nx = 0.25 * dx + 0.5 * px[li] + 0.25 * px[lr]; ny = 0.25 * dy + 0.5 * py[li] + 0.25 * py[lr]
        px[li] = nx; py[li] = ny
    seg = np.stack([px[li], py[li], px[lr], py[lr]], 1).astype(np.float32)
    keep = np.abs(seg[:, 0] - seg[:, 2]) < wh / 2                     # drop seam-crossing links (360° windows)
    return seg[keep], np.log10(accv[ids]).astype(np.float32)[keep]

D8_CODES = {64: (-1, 0), 128: (-1, 1), 1: (0, 1), 2: (1, 1), 4: (1, 0), 8: (1, -1), 16: (0, -1), 32: (-1, -1)}

def l8_grid_to_polylines(l8, win, thr_km2):
    """Vectorise an L8 D8 grid (global frame) inside the window: every channel cell (upstream strength above
    threshold) becomes a 2-vertex polyline to its receiver, in lon/lat. Discharge is converted to an
    area-equivalent strength at 10 L/s/km2 for display width only."""
    fd = np.asarray(l8["flowdir_d8"]); gh, gw = fd.shape
    if "discharge_m3s" in l8:
        area = np.asarray(l8["discharge_m3s"], np.float64) / 0.01
    else:
        area = np.asarray(l8["acc_km2"], np.float64)
    lon0, lon1, lat0, lat1 = win.bounds
    rows = np.arange(gh); lat = LAT_TOP - (rows + 0.5) / gh * LAT_SPAN
    rsel = np.where((lat >= lat0 - 1) & (lat <= lat1 + 1))[0]
    cols = np.arange(gw); lon = (cols + 0.5) / gw * 360.0
    if (lon1 - lon0) >= 360.0 - 1e-6:
        csel = cols
    else:
        lw = (lon - lon0) % 360.0
        csel = np.where(lw <= (lon1 - lon0) + 1.0)[0]
    sub = np.ix_(rsel, csel)
    cand = (area[sub] > thr_km2) & (fd[sub] > 0)
    ys, xs = np.nonzero(cand)
    y = rsel[ys]; x = csel[xs]
    code = fd[y, x].astype(np.int64)
    lut_dy = np.zeros(129, np.int64); lut_dx = np.zeros(129, np.int64); valid = np.zeros(129, bool)
    for k, (dy, dx) in D8_CODES.items():
        lut_dy[k], lut_dx[k], valid[k] = dy, dx, True
    code = np.clip(code, 0, 128); ok = valid[code]
    y, x, code = y[ok], x[ok], code[ok]
    y2 = y + lut_dy[code]; ok = (y2 >= 0) & (y2 < gh)
    y, x, y2, code = y[ok], x[ok], y2[ok], code[ok]
    dxs = lut_dx[code]
    pts = np.stack([np.stack([lon[x], lat[y]], 1), np.stack([lon[x] + dxs * 360.0 / gw, lat[y2]], 1)], 1).astype(np.float32)
    lines = [p for p in pts]
    return lines, area[y, x]

def river_segments_l8(l8, win, ds, thr_km2=2500.0):
    if "rivers_lonlat" not in l8 and "flowdir_d8" in l8 and ("discharge_m3s" in l8 or "acc_km2" in l8):
        lines, area = l8_grid_to_polylines(l8, win, thr_km2)
        l8 = dict(rivers_lonlat=np.array(lines, dtype=object) if lines else [], rivers_q=area, rivers_q_units="km2")
    return _river_segments_vectors(l8, win, ds)

def _river_segments_vectors(l8, win, ds):
    """Project L8 polylines into half-res px segments. Returns (seg, log10 strength)."""
    lines = l8.get("rivers_lonlat")
    if lines is None:
        return None
    q = l8.get("rivers_q"); units = str(l8.get("rivers_q_units", "m3s"))
    segs, vals = [], []
    lon0, lon1, lat0, lat1 = win.bounds
    for i, ln in enumerate(lines):
        ln = np.asarray(ln, np.float64)
        if ln.shape[0] < 2:
            continue
        lon = np.unwrap(np.radians(ln[:, 0])); lon = np.degrees(lon)          # bug-list #1: wrap before densify
        shift = np.round((0.5 * (lon0 + lon1) - lon.mean()) / 360.0) * 360.0
        x = (lon + shift - lon0) / (lon1 - lon0) * win.W / ds
        y = (lat1 - ln[:, 1]) / (lat1 - lat0) * win.H / ds
        if q is None:
            v = np.full(ln.shape[0] - 1, 2.0)
        else:
            qi = q[i]
            qv = np.asarray(qi, np.float64)
            qv = np.full(ln.shape[0], float(qv)) if qv.ndim == 0 else qv
            # discharge -> area-equivalent strength at a nominal specific runoff of 10 L/s/km2 (display only)
            area = qv if units == "km2" else np.maximum(qv, 1e-3) / 0.01
            v = np.log10(np.maximum(0.5 * (area[:-1] + area[1:]), 1.0))
        segs.append(np.stack([x[:-1], y[:-1], x[1:], y[1:]], 1)); vals.append(v)
    if not segs:
        return np.zeros((0, 4), np.float32), np.zeros(0, np.float32)
    return np.concatenate(segs).astype(np.float32), np.concatenate(vals).astype(np.float32)

def draw_rivers(shape_full, seg_half, strength, ds, thr_km2, km_per_px_full):
    """Anti-aliased river raster (uint8 0..255) at full output resolution."""
    H, W = shape_full
    canvas = np.zeros((H, W), np.uint8)
    if seg_half.shape[0] == 0:
        return canvas
    SH = 4; sc = ds * (1 << SH)
    lthr = np.log10(thr_km2)
    wscale = max(1.0, W / 3200.0) * np.clip(3.33 / km_per_px_full, 0.6, 1.6) ** 0.3
    width = np.clip((strength - lthr) * 0.9 + 0.7, 0.6, 4.5) * wscale
    val = np.clip(115 + 64 * (strength - lthr), 115, 255).astype(np.int32)
    x0 = (seg_half[:, 0] * sc).astype(np.int64); y0 = (seg_half[:, 1] * sc).astype(np.int64)
    x1 = (seg_half[:, 2] * sc).astype(np.int64); y1 = (seg_half[:, 3] * sc).astype(np.int64)
    for k in np.argsort(strength):
        cv2.line(canvas, (int(x0[k]), int(y0[k])), (int(x1[k]), int(y1[k])), int(val[k]),
                 int(max(1, round(width[k]))), cv2.LINE_AA, SH)
    return canvas

def strength_raster_half(shape_half, seg_half, strength):
    """Half-res raster of log10 strength along rivers (for valley incision in L8 mode)."""
    r = np.zeros(shape_half, np.float32)
    SH = 4; sc = 1 << SH
    for k in np.argsort(strength):
        s = seg_half[k] * sc
        cv2.line(r, (int(s[0]), int(s[1])), (int(s[2]), int(s[3])), float(strength[k]), 1, cv2.LINE_8, SH)
    return r
