"""Channel network: extraction, R25-4 meanders, and monotone profiles — S7-02 repair.

v12 graded all channels by graph distance from one falls seed with a global cumulative
minimum and assigned lake levels afterwards: 44.97% of LP channel pixels landed at
exactly 60 m and the Saral->Carrand channel ends 25 m BELOW the receiving lake (audit
S7-02). This module replaces that with a body/reach representation:

1. `extract_network` — per drawn channel component: which water bodies it touches
   (dilated contact), an ordered centerline path BETWEEN its attachment points (BFS
   inside the drawn ink), width estimate, and fragment classification. Measured LP
   structure (2026-09-19): four real channels, all simple paths (Saral->Carrand;
   lakes 2/4/5 -> sea); the 24 small no-contact fragments are PAIRED duplicates of
   drawn stream stamps (constant ~5,128 px x-offset) = R15-7 drainage marks.
2. `meander_course` — R25-4: the drawn path is a GENERAL DIRECTION, not a centerline.
   The realized course keeps the drawn endpoints and corridor but bends in natural
   S-curves (seeded sinusoid mixture on the local normal, cearoi_seeds_v1 stable
   seeds) and responds to terrain (relaxation toward lower ground inside the
   corridor). Sinuosity/amplitude are implementation values judged at the R25-2
   diff-plate review.
3. `solve_profile` — the water-surface staircase (R12) along the realized course:
   starts AT the source body's surface, follows min(terrain - incision, running min)
   monotonically down, and ends EXACTLY at the receiving surface — no uphill step
   into the receiving lake, no global cross-branch coupling. Falls sites take their
   authored drop. Lake levels come first (R21 shore constraint, computed by the
   caller); channels adapt to them, never the reverse.
4. `rasterize_channel` — paints the realized course at drawn width with per-pixel
   surface elevation.

Fragments (drainage marks) get `extend_downhill`: continue from the mark's low end
along steepest descent with meanders until water is reached (below-map-scale overlay
rule: the mark shows direction; topography carries it). Presented on the diff plate.

The heights v13 build consumes this module; `test_cearoi_channels_v1.py` holds the
synthetic fixtures including the Saral->Carrand acceptance shape.
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage

import cearoi_seeds_v1 as SS

S8 = np.ones((3, 3), bool)
FRAGMENT_MAX_PX = 300          # below this and touching no water: a drainage mark


# ---------------------------------------------------------------------------------
# network extraction
# ---------------------------------------------------------------------------------

def _bfs_path(comp, starts, goals):
    """Ordered 8-connected shortest pixel path inside `comp` from starts to goals."""
    H, W = comp.shape
    dist = np.full((H, W), -1, np.int32)
    parent = np.full((H, W), -1, np.int64)
    sy, sx = np.nonzero(starts & comp)
    if len(sy) == 0 or not (goals & comp).any():
        return None
    from collections import deque
    q = deque()
    for y, x in zip(sy.tolist(), sx.tolist()):
        dist[y, x] = 0
        q.append((y, x))
    goal = None
    while q:
        y, x = q.popleft()
        if goals[y, x]:
            goal = (y, x)
            break
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = y + dy, x + dx
                if 0 <= ny < H and 0 <= nx < W and comp[ny, nx] and dist[ny, nx] < 0:
                    dist[ny, nx] = dist[y, x] + 1
                    parent[ny, nx] = y * W + x
                    q.append((ny, nx))
    if goal is None:
        return None
    path = [goal]
    while parent[path[-1]] >= 0:
        p = int(parent[path[-1]])
        path.append((p // W, p % W))
    return np.array(path[::-1], np.float64)


def _farthest_pair_path(comp):
    """Double-BFS diameter path for a component with no water attachments."""
    ys, xs = np.nonzero(comp)
    seed = np.zeros_like(comp)
    seed[ys[0], xs[0]] = True
    d1 = _bfs_dist(comp, seed)
    a = np.unravel_index(np.argmax(np.where(comp, d1, -1)), comp.shape)
    seed[:] = False
    seed[a] = True
    d2 = _bfs_dist(comp, seed)
    b = np.unravel_index(np.argmax(np.where(comp, d2, -1)), comp.shape)
    goal = np.zeros_like(comp)
    goal[b] = True
    return _bfs_path(comp, seed, goal)


def _bfs_dist(comp, starts):
    from collections import deque
    H, W = comp.shape
    dist = np.full((H, W), -1, np.int32)
    q = deque()
    for y, x in zip(*np.nonzero(starts & comp)):
        dist[y, x] = 0
        q.append((int(y), int(x)))
    while q:
        y, x = q.popleft()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = y + dy, x + dx
                if 0 <= ny < H and 0 <= nx < W and comp[ny, nx] and dist[ny, nx] < 0:
                    dist[ny, nx] = dist[y, x] + 1
                    q.append((ny, nx))
    return dist


def extract_network(chan_mask, lake_id, marine):
    """Per-component records for every drawn channel component.

    Returns a list of dicts: {comp_id, n_px, lakes, sea, kind, path, width_px}.
    kind: 'channel' (touches >=2 bodies or lake+sea), 'stub' (one body),
    'fragment' (no body, small = drainage mark), path ordered from first body
    (or arbitrary end for fragments).
    """
    lab, n = ndimage.label(chan_mask, S8)
    slices = ndimage.find_objects(lab)
    out = []
    for i in range(1, n + 1):
        sl = slices[i - 1]
        pad = 4
        y0 = max(0, sl[0].start - pad); y1 = min(chan_mask.shape[0], sl[0].stop + pad)
        x0 = max(0, sl[1].start - pad); x1 = min(chan_mask.shape[1], sl[1].stop + pad)
        comp = lab[y0:y1, x0:x1] == i
        lk = lake_id[y0:y1, x0:x1]
        mar = marine[y0:y1, x0:x1]
        npx = int(comp.sum())
        cont = ndimage.binary_dilation(comp, S8, 2)
        lakes = sorted(set(int(v) for v in np.unique(lk[cont]) if v > 0))
        sea = bool((cont & mar).any())
        bodies = [("lake", k) for k in lakes] + ([("sea", 0)] if sea else [])
        if len(bodies) >= 2:
            kind = "channel"
            near0 = (lk == bodies[0][1]) if bodies[0][0] == "lake" else mar
            starts = ndimage.binary_dilation(near0, S8, 3) & comp
            near1 = (lk == bodies[-1][1]) if bodies[-1][0] == "lake" else mar
            goals = ndimage.binary_dilation(near1, S8, 3) & comp
            path = _bfs_path(comp, starts, goals)
        elif len(bodies) == 1:
            kind = "stub"
            path = _farthest_pair_path(comp)
        else:
            kind = "fragment" if npx <= FRAGMENT_MAX_PX else "orphan"
            path = _farthest_pair_path(comp)
        if path is not None:
            path = path + np.array([y0, x0], np.float64)
        width = npx / max(1.0, len(path)) if path is not None else float("nan")
        out.append(dict(comp_id=i, n_px=npx, lakes=lakes, sea=sea, kind=kind,
                        path=path, width_px=float(width)))
    return out


# ---------------------------------------------------------------------------------
# R25-4 meanders
# ---------------------------------------------------------------------------------

def _resample(path, h):
    seg = np.hypot(*np.diff(path, axis=0).T)
    s = np.concatenate([[0.0], np.cumsum(seg)])
    L = s[-1]
    if L < 2 * h:
        return path.copy(), s[-1]
    t = np.arange(0.0, L, h)
    if L - t[-1] > 1e-9:
        t = np.append(t, L)               # always keep the exact endpoint
    return np.column_stack([np.interp(t, s, path[:, 0]),
                            np.interp(t, s, path[:, 1])]), L


def meander_course(path, project_seed, feature_keys, corridor_px, width_px,
                   terrain=None, valid=None, h=6.0, n_waves=6,
                   terrain_gain=0.35, terrain_iters=3):
    """R25-4 realized course: drawn path -> natural S-curved polyline.

    path: ordered (y, x) drawn course. corridor_px: max normal offset. terrain:
    optional elevation field the bends respond to (lower ground attracts). valid:
    optional bool mask the course must stay inside (land minus other water);
    offsets shrink toward the drawn course where they would leave it. Endpoints
    are pinned (taper over 10% of length each side). Deterministic via
    cearoi_seeds_v1 under `feature_keys`.
    """
    base, L = _resample(np.asarray(path, np.float64), h)
    m = len(base)
    if m < 5 or corridor_px <= 0:
        return base
    # short channels meander less (steeper, less room): cap amplitude by length
    corridor_px = min(corridor_px, L / 8.0)
    # smooth the blocky drawn course before offsetting
    sig = max(2.0, 2.0 * width_px / h)
    sm = np.column_stack([ndimage.gaussian_filter1d(base[:, k], sig, mode="nearest")
                          for k in (0, 1)])
    sm[0], sm[-1] = base[0], base[-1]
    # local unit normals
    d = np.gradient(sm, axis=0)
    nrm = np.hypot(d[:, 0], d[:, 1])
    nrm[nrm == 0] = 1.0
    normal = np.column_stack([-d[:, 1] / nrm, d[:, 0] / nrm])
    # seeded sinusoid mixture on the normal
    r = SS.rng(project_seed, *feature_keys)
    s = np.arange(m) * h
    # R25-4 addendum (author): raised amplitude/short-wave content — the first
    # preview's sinuosity 1.08-1.18 read too gentle. Values judged at R25-2 plates.
    # wavelength floor 1.5x corridor keeps bends broader than their amplitude
    # (short-wave offsets at map scale read as jitter, not meanders)
    lam_min = max(5.0 * width_px, 1.5 * corridor_px, 4 * h)
    lam_max = max(L / 3.0, lam_min * 2.0)
    off = np.zeros(m)
    for k in range(n_waves):
        lam = float(np.exp(r.uniform(np.log(lam_min), np.log(lam_max))))
        amp = float(r.uniform(0.45, 1.0)) / np.sqrt(k + 1)
        off += amp * np.sin(2 * np.pi * s / lam + r.uniform(0, 2 * np.pi))
    peak = np.abs(off).max()
    if peak > 0:
        off *= 0.95 * corridor_px / peak
    # endpoint taper (pin the drawn attachment points)
    tl = max(3, int(0.1 * m))
    taper = np.ones(m)
    ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, tl))
    taper[:tl] = ramp
    taper[-tl:] = ramp[::-1]
    off *= taper
    course = sm + off[:, None] * normal

    # terrain response: relax toward lower ground across the normal, inside corridor
    if terrain is not None:
        Ht, Wt = terrain.shape
        probe = np.linspace(-corridor_px, corridor_px, 9)
        for _ in range(terrain_iters):
            cur_off = np.einsum("ij,ij->i", course - sm, normal)
            best = cur_off.copy()
            for p in probe:
                cand = sm + p * normal
                yy = np.clip(np.rint(cand[:, 0]).astype(np.int64), 0, Ht - 1)
                xx = np.clip(np.rint(cand[:, 1]).astype(np.int64), 0, Wt - 1)
                cy = np.clip(np.rint((sm + best[:, None] * normal)[:, 0]).astype(np.int64), 0, Ht - 1)
                cx = np.clip(np.rint((sm + best[:, None] * normal)[:, 1]).astype(np.int64), 0, Wt - 1)
                better = terrain[yy, xx] < terrain[cy, cx]
                best = np.where(better, p, best)
            target = ndimage.gaussian_filter1d(best, sig, mode="nearest") * taper
            new_off = cur_off + terrain_gain * (target - cur_off)
            course = sm + new_off[:, None] * normal
    # validity: shrink offsets that leave the allowed mask
    if valid is not None:
        Hv, Wv = valid.shape
        for frac in (1.0, 0.66, 0.4, 0.15, 0.0):
            yy = np.clip(np.rint(course[:, 0]).astype(np.int64), 0, Hv - 1)
            xx = np.clip(np.rint(course[:, 1]).astype(np.int64), 0, Wv - 1)
            bad = ~valid[yy, xx]
            bad[[0, -1]] = False               # attachment points may touch water
            if not bad.any():
                break
            course[bad] = sm[bad] + frac * (course[bad] - sm[bad])
    return course


# ---------------------------------------------------------------------------------
# profiles and rasterization
# ---------------------------------------------------------------------------------

def solve_profile(course, terrain, src_level, dst_level, incision=30.0,
                  falls=None, min_slope=0.02):
    """Water-surface staircase along the realized course (R12, S7-02 contract).

    Starts at src_level, non-increasing, ends EXACTLY at dst_level. The surface
    is the running minimum of min(graded ramp, terrain - incision): where the
    terrain runs HIGH the river INCISES along the graded ramp from source to
    receiving level (the R12/R15 staircase; ADQ-4 records 134 m mean / 476 m max
    cuts) instead of flat-lining at the source surface; where the terrain dips
    below the ramp the surface follows terrain - incision and never rises again.
    Reaches where the receiving-level floor binds (coastal lowlands, backwater)
    are lifted onto a strictly decreasing ramp of `min_slope` m per sample so no
    long exact-flat run exists (V9 contract). `falls`: optional (index, drop_m)
    forcing a sharp step at a site. Requires src_level >= dst_level (the caller
    orders bodies by level).
    """
    if src_level < dst_level:
        raise ValueError("source below destination: flow direction is wrong")
    yy = np.rint(course[:, 0]).astype(np.int64)
    xx = np.rint(course[:, 1]).astype(np.int64)
    yy = np.clip(yy, 0, terrain.shape[0] - 1)
    xx = np.clip(xx, 0, terrain.shape[1] - 1)
    lin = np.linspace(src_level, dst_level, len(yy))
    raw = np.minimum(terrain[yy, xx] - incision, lin)
    raw[0] = src_level
    prof = np.minimum.accumulate(raw)
    if falls is not None:
        fi, drop = falls
        prof[fi:] = np.minimum(prof[fi:], prof[max(fi - 1, 0)] - drop)
        prof = np.minimum.accumulate(prof)
    n = len(prof)
    ramp = dst_level + min_slope * np.arange(n - 1, -1, -1, dtype=np.float64)
    prof = np.maximum(prof, np.minimum(ramp, src_level))
    prof = np.minimum.accumulate(prof)
    prof[-1] = dst_level
    return prof


def rasterize_channel(shape, course, prof, width_px):
    """Paint the course with a round brush; returns (mask, elev) sparse arrays."""
    H, W = shape
    mask = np.zeros(shape, bool)
    elev = np.full(shape, np.inf, np.float32)
    rad = max(0.5, width_px / 2.0)
    ir = int(np.ceil(rad))
    dy, dx = np.mgrid[-ir:ir + 1, -ir:ir + 1]
    brush = (dy ** 2 + dx ** 2) <= rad ** 2
    by, bx = np.nonzero(brush)
    by = by - ir; bx = bx - ir
    for (y, x), p in zip(course, prof):
        cy, cx = int(round(y)), int(round(x))
        yy = cy + by; xx = cx + bx
        ok = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
        mask[yy[ok], xx[ok]] = True
        np.minimum.at(elev, (yy[ok], xx[ok]), np.float32(p))
    elev[~mask] = 0.0
    return mask, elev


# ---------------------------------------------------------------------------------
# fragment chaining (multi-stroke drawn rivers)
# ---------------------------------------------------------------------------------

def chain_fragments(fragments, link_px=80.0):
    """Merge multi-stroke drawn marks into single watercourses.

    The LP drainage marks arrive as clusters of small collinear strokes (one drawn
    river, ink gaps between pen strokes). Greedy endpoint linking: repeatedly join
    the two chains whose endpoints are closest (below link_px), orienting each so
    the polyline runs end-to-end; gaps are bridged straight and later smoothed by
    the meander resample. Returns a list of chains, each
    {comp_ids, path, n_px, width_px}.
    """
    chains = [dict(comp_ids=[f["comp_id"]], path=np.asarray(f["path"], np.float64),
                   n_px=f["n_px"], width_px=f["width_px"])
              for f in fragments if f["path"] is not None and len(f["path"]) >= 2]
    while True:
        best = None
        for i in range(len(chains)):
            for j in range(i + 1, len(chains)):
                for ei, pi in ((0, chains[i]["path"][0]), (1, chains[i]["path"][-1])):
                    for ej, pj in ((0, chains[j]["path"][0]),
                                   (1, chains[j]["path"][-1])):
                        d = float(np.hypot(*(pi - pj)))
                        if d < link_px and (best is None or d < best[0]):
                            best = (d, i, j, ei, ej)
        if best is None:
            break
        _, i, j, ei, ej = best
        a, b = chains[i]["path"], chains[j]["path"]
        if ei == 0:
            a = a[::-1]                    # a now ends at the junction
        if ej == 1:
            b = b[::-1]                    # b now starts at the junction
        merged = dict(comp_ids=chains[i]["comp_ids"] + chains[j]["comp_ids"],
                      path=np.vstack([a, b]),
                      n_px=chains[i]["n_px"] + chains[j]["n_px"],
                      width_px=max(chains[i]["width_px"], chains[j]["width_px"]))
        chains = [c for k, c in enumerate(chains) if k not in (i, j)] + [merged]
    return chains


# ---------------------------------------------------------------------------------
# drainage-mark extension (fragments)
# ---------------------------------------------------------------------------------

def extend_downhill(head_yx, terrain, water, project_seed, feature_keys,
                    max_steps=20000, step=2.0, momentum=0.75):
    """Continue a drainage mark downhill until water (below-map-scale overlay rule).

    Steepest-descent walk with momentum on the terrain, small seeded lateral
    wander; stops at the first water pixel (or max_steps). Returns the (y, x)
    polyline INCLUDING the head. The caller then meanders+rasterizes the whole
    mark+extension course.
    """
    H, W = terrain.shape
    r = SS.rng(project_seed, *feature_keys)
    y, x = float(head_yx[0]), float(head_yx[1])
    vy = vx = 0.0
    pts = [(y, x)]
    best_elev = np.inf
    best_at = 0
    for it in range(max_steps):
        # pit detection by elevation progress: no new minimum for 200 steps means
        # the walk is circling an endorheic sink — terminate AT the lowest point
        # visited (the caller treats it as an inland terminus; v13 may fill-spill)
        iy0 = max(0, min(terrain.shape[0] - 1, int(round(y))))
        ix0 = max(0, min(terrain.shape[1] - 1, int(round(x))))
        e = float(terrain[iy0, ix0])
        if e < best_elev - 1e-6:
            best_elev = e
            best_at = len(pts) - 1
        elif it - best_at > 200:
            pts = pts[:best_at + 1]
            break
        iy, ix = int(round(y)), int(round(x))
        if water[max(0, min(H - 1, iy)), max(0, min(W - 1, ix))]:
            break
        y0, y1 = max(0, iy - 2), min(H, iy + 3)
        x0, x1 = max(0, ix - 2), min(W, ix + 3)
        win = terrain[y0:y1, x0:x1]
        gy, gx = np.gradient(win.astype(np.float64))
        cy, cx = iy - y0, ix - x0
        gyc, gxc = gy[cy, cx], gx[cy, cx]
        n = np.hypot(gyc, gxc)
        if n < 1e-9:                      # flat: keep heading with wander
            ang = np.arctan2(vy, vx) if (vy or vx) else r.uniform(0, 2 * np.pi)
            dy_, dx_ = np.sin(ang), np.cos(ang)
        else:
            dy_, dx_ = -gyc / n, -gxc / n
        wob = r.normal(0.0, 0.35)
        ca, sa = np.cos(wob), np.sin(wob)
        dy_, dx_ = dy_ * ca - dx_ * sa, dy_ * sa + dx_ * ca
        vy = momentum * vy + (1 - momentum) * dy_
        vx = momentum * vx + (1 - momentum) * dx_
        vn = np.hypot(vy, vx) or 1.0
        y += step * vy / vn
        x += step * vx / vn
        if not (0 <= y < H and 0 <= x < W):
            pts.append((min(max(y, 0), H - 1), min(max(x, 0), W - 1)))
            break
        pts.append((y, x))
    return np.array(pts, np.float64)
