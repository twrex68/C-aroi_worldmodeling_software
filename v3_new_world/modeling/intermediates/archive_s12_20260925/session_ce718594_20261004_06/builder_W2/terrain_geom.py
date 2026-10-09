"""S13 W2 round 4 (R131) -- terrain-guided geometry helpers: a least-cost path (for the two artifact fixes: extend a
trunk's drawn end to the coast, connect the orphan branch to its parent) and organic-bend sinuosity (for every
authored centreline). All [PROPOSED] -- no ruling fixes a path-cost formula or a bend algorithm.
"""
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra


def least_cost_path(zD, geom, start_yx, target_yx, pad=25, gamma=0.8, smooth_sigma_px=4.0):
    """A* / weighted-Dijkstra shortest path from start to target on a LOCAL cropped grid (bbox of start/target +
    pad), edge cost = physical_dist_km * (1 + gamma * normalized_elevation_of_the_higher_endpoint) -- a path that
    never costs less than the direct route, but is discouraged from crossing high ground, so it bends toward
    valleys without taking an unbounded detour. 8-connected, full local grid (every cell is a candidate, not just
    an existing mask) since this is building NEW connecting geometry, not following one.
    COST SURFACE IS GAUSSIAN-SMOOTHED (smooth_sigma_px) before normalizing: a first attempt costed the RAW zD and
    produced grossly inflated 'organic' paths (129-300 km for endpoints 50-90 km apart straight-line) because this
    Stage D baseline carries a known fine-scale comb/streak texture (F122/D40) that a strongly terrain-averse
    least-cost search chases pixel by pixel instead of following the broad descent; smoothing removes that texture
    from the COST function only (the carved geometry/output elevation is unaffected -- this is purely a routing
    decision) so the path tracks the large-scale downhill trend, not pixel noise. gamma lowered from an initial 4.0
    to 0.8 for the same reason (a gentler preference, not a hard avoidance). Returns the path as a list of (y, x)
    window-local points, start-to-target order."""
    y0 = int(min(start_yx[0], target_yx[0])) - pad
    y1 = int(max(start_yx[0], target_yx[0])) + pad
    x0 = int(min(start_yx[1], target_yx[1])) - pad
    x1 = int(max(start_yx[1], target_yx[1])) + pad
    H, W = zD.shape
    y0 = max(y0, 0); x0 = max(x0, 0); y1 = min(y1, H); x1 = min(x1, W)
    z_raw = zD[y0:y1, x0:x1].astype(np.float64)
    z = ndimage.gaussian_filter(z_raw, sigma=smooth_sigma_px, mode="nearest")
    h, w = z.shape
    zmin, zmax = float(z.min()), float(z.max())
    znorm = (z - zmin) / max(zmax - zmin, 1e-6)
    gyy = geom.gyy(np.arange(y0, y1))[:, None] * np.ones((1, w))
    gxx = geom.gxx(np.arange(y0, y1))[:, None] * np.ones((1, w))

    idx = np.arange(h * w).reshape(h, w)
    rows, cols, weights = [], [], []
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
        ys = slice(max(0, -dy), h - max(0, dy)); xs = slice(max(0, -dx), w - max(0, dx))
        ys2 = slice(max(0, dy), h - max(0, -dy)); xs2 = slice(max(0, dx), w - max(0, -dx))
        dkm = np.hypot(dy * gyy[ys, xs], dx * gxx[ys, xs])
        pen = 1.0 + gamma * np.maximum(znorm[ys, xs], znorm[ys2, xs2])
        w_ = (dkm * pen).ravel()
        rows.append(idx[ys, xs].ravel()); cols.append(idx[ys2, xs2].ravel()); weights.append(w_)
    rows = np.concatenate(rows); cols = np.concatenate(cols); weights = np.concatenate(weights)
    graph = coo_matrix((weights, (rows, cols)), shape=(h * w, h * w)).tocsr()

    sy, sx = int(round(start_yx[0])) - y0, int(round(start_yx[1])) - x0
    ty, tx = int(round(target_yx[0])) - y0, int(round(target_yx[1])) - x0
    sy = min(max(sy, 0), h - 1); sx = min(max(sx, 0), w - 1)
    ty = min(max(ty, 0), h - 1); tx = min(max(tx, 0), w - 1)
    s_idx = sy * w + sx; t_idx = ty * w + tx
    dist, pred = dijkstra(graph, indices=s_idx, directed=False, return_predecessors=True)
    path_idx = [t_idx]
    cur = t_idx
    while cur != s_idx and pred[cur] >= 0:
        cur = pred[cur]
        path_idx.append(cur)
    path_idx.reverse()
    pts = [(p // w + y0, p % w + x0) for p in path_idx]
    return pts


def organic_bend(verts_yx, zD, geom, land_district, corridor_km=4.0, wavelength_mult=5.0, width_at_frac_fn=None,
                  seed=0, n_offsets=17, dense_step_km=0.5):
    """verts_yx: list of (y,x) window-local control points (already smoothed, e.g. L2-a1's 7-vertex centreline).
    Densifies, for each dense point samples a cross-section along the local normal within +-corridor_km, finds the
    offset of the lowest pre-carve (outD_b) elevation, smooths that offset profile along arc-length at a window
    ~ wavelength_mult x the local valley width (from width_at_frac_fn, a frac->width_km callable), applies a
    sin(pi*frac) amplitude taper (0 at both ends, so a mouth/junction/head connection point never moves), and
    returns the new, bent dense path (y, x) plus the achieved deviation (km) per dense point vs the PRE-bend path
    (for the required deviation-stats report)."""
    import ws_common as C
    arr = np.array(verts_yx, dtype=np.float64)
    ys, xs, frac, total_km = C.densify_polyline([tuple(p) for p in arr], geom, step_km=dense_step_km)
    n = len(ys)
    if n < 5 or total_km < 2.0:
        return list(zip(ys.tolist(), xs.tolist())), frac.tolist(), [0.0] * n
    # tangent via central differences on the DENSE path (in local px, fine since geom handles anisotropy for offset conversion)
    dy = np.gradient(ys); dx = np.gradient(xs)
    tnorm = np.hypot(dy, dx); tnorm[tnorm < 1e-9] = 1.0
    ty, tx = dy / tnorm, dx / tnorm
    ny, nx = -tx, ty   # unit normal (px-space; converted to physical km per-point via local geom below)

    rng = np.random.default_rng(seed)
    offsets_km = np.linspace(-corridor_km, corridor_km, n_offsets)
    d_star = np.zeros(n)
    H, W = zD.shape
    for i in range(n):
        gyy_i = geom.gyy(np.array([ys[i]]))[0]; gxx_i = geom.gxx(np.array([ys[i]]))[0]
        # px-per-km along the normal direction (normal has both y,x components; convert each offset_km to px using
        # the LOCAL anisotropic step along that particular direction)
        py = ys[i] + offsets_km * ny[i] / gyy_i
        px = xs[i] + offsets_km * nx[i] / gxx_i
        py_c = np.clip(py, 0, H - 1); px_c = np.clip(px, 0, W - 1)
        zvals = ndimage.map_coordinates(zD, [py_c, px_c], order=1, mode="nearest")
        land_vals = ndimage.map_coordinates(land_district.astype(np.float32), [py_c, px_c], order=0, mode="nearest")
        zvals_masked = np.where(land_vals > 0.5, zvals, np.inf)
        if np.all(~np.isfinite(zvals_masked)):
            d_star[i] = 0.0
        else:
            d_star[i] = offsets_km[int(np.argmin(zvals_masked))]
    # smoothing window: wavelength_mult x local valley width, in DENSE-POINT units (dense_step_km per point)
    if width_at_frac_fn is not None:
        w_km = np.array([width_at_frac_fn(f) for f in frac])
    else:
        w_km = np.full(n, 3.0)
    win_km = np.clip(wavelength_mult * w_km, 2.0, total_km)
    d_smooth = np.zeros(n)
    for i in range(n):
        halfwin = max(1, int(round(win_km[i] / dense_step_km / 2)))
        lo, hi = max(0, i - halfwin), min(n, i + halfwin + 1)
        d_smooth[i] = np.mean(d_star[lo:hi])
    envelope = np.sin(np.pi * np.clip(frac, 0, 1))
    final_offset_km = np.clip(envelope * d_smooth, -corridor_km, corridor_km)

    new_ys = np.empty(n); new_xs = np.empty(n)
    dev_km = np.empty(n)
    for i in range(n):
        gyy_i = geom.gyy(np.array([ys[i]]))[0]; gxx_i = geom.gxx(np.array([ys[i]]))[0]
        new_ys[i] = ys[i] + final_offset_km[i] * ny[i] / gyy_i
        new_xs[i] = xs[i] + final_offset_km[i] * nx[i] / gxx_i
        dev_km[i] = abs(final_offset_km[i])
    new_ys = np.clip(new_ys, 0, H - 1); new_xs = np.clip(new_xs, 0, W - 1)
    return list(zip(new_ys.tolist(), new_xs.tolist())), frac.tolist(), dev_km.tolist()
