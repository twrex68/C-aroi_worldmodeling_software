# REUSE CHECK: native ownership in existing collapse; see make_sea_cliff_collapse_v2.py.
#!/usr/bin/env python3
"""
l3_sea_cliff_collapse_v1.py (2026-10-01, agent_L) -- the illiriac SEA-CLIFF LIMIT applied as COLLAPSE: a post-model coastal pass
after Stage F (`heights_v17_<tag>_<slug>/<slug>_elev_v17.npy`) and before the drainage-integrity pass.

Authority: R107-7 (the author: "Illiriac rocks should allow for a maximum of 1100m sea cliffs before crumbling occurs"; a new
world constant), R108-1 (ADQ-151 (a): "agreed with limit collapse"; the pass lowers the shore cell to no more than 1,100 m above
the water and lays a talus slope at the angle of repose back to the original ground; sea coasts, fjord sides AND lake shores).
The measure that found it: c1_sea_cliff_check_v1 (audit F70).

    python l3_sea_cliff_collapse_v1.py --slug ela_tarem --heights <Stage F npy> --partition <rf1 partition folder or path>
           --out <new dir> [--limit-m 1100] [--talus-deg 35] [--exempt-sea] [--exempt-fjord] [--exempt-lake]
           [--scope collapse|all] [--field <Stage C dir>] [--site-plates 3] [--threads 8]

THE ALGORITHM
1. WATER and LAND exactly as c1_sea_cliff_check_v1 / c1_island_areas_v1: land = not class 0/1/2/3 and lake_id == 0. Water
   kinds: SEA = class 0, FJORD = class 1 (both at level 0 m), LAKE = class 2 or lake_id > 0 (its own surface, the cell's
   height; a sealed body has one level), CHANNEL = class 3 (its own surface). Channels go with the lake kind (inland water:
   one flag, --exempt-lake) and are reported as their own row. Water cells are never written.
2. THE METRIC is the sheet's own: at land cell p the native frame A_p of the S12 sheet-geometry adapter
   (cearoi_s12_sheet_geom_v2.kernel_params, with the formulas of l3_drainage_integrity_v4._step_m: the affine frame
   col_y = (ns J00, ew J10), col_x = (ns J01, ew J11), ew = ew_eq cos(lat(p)); Polnaria's azimuthal-equidistant radial /
   tangential frame). The physical distance from p to the cell at index offset o is |A_p o| (km): exact for the anisotropic
   AND skewed cells of the rotated sheets (Maris 0.255 x 0.634 km at 105 deg mid-sheet; Sironia ~132 deg; Kal Torith ~55 deg),
   where an axis-sampled EDT is not.
3. THE TALUS SURFACE. The CLIFF TOPS are the coastal ring: every land cell 8-adjacent to non-exempt water, at the level L_c of
   the lowest such adjacent water (sea / fjord 0 m). The ceiling of a land cell p is the lower envelope of the talus cones
   rising from the cliff tops:  ceiling(p) = min over cliff tops c of  L_c + limit + tan(talus) * |A_p (c - p)|.
   This is the requested form "limit + tan(talus) * max(0, d - d_adj)" with d - d_adj taken EXACTLY as the distance from p to
   the cliff top (d to the water less the coastal cell's own offset): every cell 8-adjacent to the water (a cliff top, run 0)
   gets exactly the limit; the talus starts at the cliff top (no bench of cells held at the limit); and the surface is
   1-Lipschitz in the physical distance, so the talus never exceeds the angle of repose between any two cells. (Two cruder
   offsets were tried on Ela Tarem in scratch: d_adj = d / n gave neighbour slopes to 43 deg; a per-cell d_adj = the longest
   8-step leaves a bench.) The envelope is continuous, so it opens no step where two waters' reaches meet; with one water
   level in reach it is "the nearest water's level + limit + tan(talus) * the run". The search is exact: every cliff top whose
   cone can lie below z(p) is within R = (z(p) - L_min - limit) / tan(talus), and the scan covers the bounding box of that
   ellipse (+ the longest 8-step, for the nearest water) in index space (box half-sides capped at BOX_MAX; the cap is a gate).
4. WHAT COLLAPSES (--scope collapse, the default). The SEEDS are the coastal land cells the check flags: 8-adjacent to sea /
   fjord with z > limit, or to a lake with z > (the highest adjacent lake surface) + limit (the check's own definition), or
   to a channel likewise (an extension: the check does not measure channel banks), for the non-exempt kinds. The collapse
   ZONE is every 8-connected group of land cells standing above the talus surface that holds a seed: the failure spreads
   inland from a failed cliff while the ground stands above the talus and stops where the talus meets the original ground.
   Ground above the talus surface with no failed cliff in front (a steep flank behind a low shore) is NOT touched; it is
   counted (`not_collapsed_above_talus`). --scope all lowers every land cell above the talus surface (that reading's measure).
5. LOWERING. A zone cell becomes z' = min(z, max(ceiling, floor)) -- never raised -- rounded DOWN to float32, so z' <= ceiling
   holds in float64 (the check compares in float64). floor = (the higher of the nearest water's level and the highest
   8-adjacent water level) + 1 m: land stays at least 1 m above its water. A cell whose floor exceeds its ceiling (two waters
   more than the limit apart in level within the talus reach) is held at the floor and reported.
6. A sheet with nothing to lower is written as a BYTE-IDENTICAL COPY of its input (shutil.copyfile; the sha256 is checked).

GATES (collapse.json "gates"): after_check_ok (no coastal land cell of a non-exempt kind above the limit + 0.5 m under the
check's exact definition, channel banks included), only_lowering, water_bitexact, land_above_water (every changed cell >= its
floor - 1 mm), changed_within_talus_reach (every changed cell stood above its cone -- its cliff top within the run bound -- and
the kernel's ceilings re-derived by an independent numpy scan on a seeded sample), changed_only_in_zones,
seeds_all_above_talus, no_box_cap, null_copy_identical (when nothing changes).

REPORT: per kind (sea, fjord, lake, channel = the water under the cliff top that sets the ceiling): cells and km2 lowered,
lowering p50 / p90 / max, the talus run (from the cliff top) p50 / max and the reach (distance to the nearest water) p50 / max,
the volume; the seeds per kind; the lone stamps (class 5, 8-connected, the driver's numbering) touched and those whose summit
is lowered (old / new top); the range-stamp cells (class 4) lowered; the pass cells (classes 7 / 9, by corridor id; the Stage C
pass_col cells with --field) touched; floor-held cells; zone cells whose cliff-top water differs in level from the nearest
water (where the literal "nearest water" reading would differ); the slope between lowered 8-neighbours; NEW CLOSED
DEPRESSIONS (a priority flood before and after on windows round the changes; the integrity pass resolves them, they are
counted here).

Outputs (one new folder): <slug>_elev_collapsed.npy (the input's dtype); <slug>_collapse_cells.npz (flat index, z_old, z_new,
ceiling, floor, kind, run_km, reach_km, the cliff-top and nearest-water offsets, seed, for every zone cell); collapse.json;
<slug>_collapse_plate.png (the sheet: lowered cells red, flagged cells left unlowered yellow); <slug>_collapse_sites.png (the
worst sites before / after: fixed-light hillshade, north up, native cells drawn at physical proportions, and a profile from
the nearest water through the site).
"""
import argparse
import hashlib
import json
import shutil
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_erosion_v4 as E4                      # fill_epsilon (the depression count)
import cearoi_s12_sheet_geom_v2 as SG               # the sheet geometry (the eleven sheets == v1; the world-island frames)

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
LIMIT_M, TALUS_DEG = 1100.0, 35.0
GATE_TOL_M = 0.5
FLOOR_M = 1.0
BOX_MAX = 4096
K_SEA, K_FJORD, K_LAKE, K_CHAN = 1, 2, 3, 4
KNAME = {K_SEA: "sea", K_FJORD: "fjord", K_LAKE: "lake", K_CHAN: "channel"}
RANGE_CLS, LONE_CLS, PASS_CLS = 4, 5, (7, 9)
S8 = np.ones((3, 3), bool)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------------------------------
# kernels
# ------------------------------------------------------------------------------------------------------------------------
@njit(cache=True)
def _frame(y, x, geo):
    """(a00, a01, a10, a11): the native frame at sheet cell (y, x), km: a native step (dy, dx) is the vector
    (a00 dy + a01 dx, a10 dy + a11 dx). The formulas of l3_drainage_integrity_v4._step_m (affine: (south, east) components;
    azeq: (radial, tangential))."""
    if geo.shape[0] > 11 and geo[11] == 1.0:
        py = (y + geo[9]) - geo[1]
        px = (x + geo[10]) - geo[0]
        r = max(np.sqrt(py * py + px * px), 1e-9)
        uy = py / r
        ux = px / r
        c = np.radians(r / geo[2])
        s = np.sin(c) / c if c > 1e-12 else 1.0
        R = geo[3]
        return R * uy, R * ux, -R * s * ux, R * s * uy
    lat = geo[6] + geo[7] * (y + geo[9]) + geo[8] * (x + geo[10])
    ew = geo[5] * np.cos(np.radians(lat))
    return geo[4] * geo[0], geo[4] * geo[1], ew * geo[2], ew * geo[3]


@njit(cache=True)
def _step_lengths(ys, xs, dy, dx, geo, out):
    """km length of the native step (dy, dx) at each cell (ys[i], xs[i])."""
    for i in range(ys.shape[0]):
        a00, a01, a10, a11 = _frame(float(ys[i]), float(xs[i]), geo)
        vy = a00 * dy + a01 * dx
        vx = a10 * dy + a11 * dx
        out[i] = np.sqrt(vy * vy + vx * vx)


@njit(parallel=True, cache=True)
def _evaluate(cys, cxs, z, wk, wl, srcL, srcK, geo, limit, tn, lmin, boxmax,
              ceil, bk, brun, bl, soy, sox, dno, noy, nox, lnear, adjmax, dmx, capped):
    """For each candidate land cell p: the lowest talus cone over the cliff tops in reach (ceil, m) with the kind, run (km),
    level and index offset of the cliff top that sets it; the nearest water (distance km, offset, level; any kind); the
    highest 8-adjacent water level; the longest 8-step (km); whether the scan box was capped."""
    H, W = z.shape
    n = cys.shape[0]
    for i in prange(n):
        y = cys[i]
        x = cxs[i]
        a00, a01, a10, a11 = _frame(float(y), float(x), geo)
        l1 = np.sqrt(a00 * a00 + a10 * a10)
        l2 = np.sqrt(a01 * a01 + a11 * a11)
        l3 = np.sqrt((a00 + a01) ** 2 + (a10 + a11) ** 2)
        l4 = np.sqrt((a00 - a01) ** 2 + (a10 - a11) ** 2)
        dm = max(max(l1, l2), max(l3, l4))
        zp = float(z[y, x])
        R = (zp - lmin - limit) / tn / 1000.0                  # the run bound (km)
        Rw = 1.001 * (R + dm) + 1e-9                           # + one 8-step: the nearest water of a cliff top in reach
        det = abs(a00 * a11 - a01 * a10)
        by = int(Rw * np.sqrt(a11 * a11 + a01 * a01) / det) + 1
        bx = int(Rw * np.sqrt(a10 * a10 + a00 * a00) / det) + 1
        cap = 0
        if by > boxmax:
            by = boxmax
            cap = 1
        if bx > boxmax:
            bx = boxmax
            cap = 1
        best = np.inf
        bkk = 0
        brr = 0.0
        bll = 0.0
        boy = 0
        box = 0
        dn = np.inf
        ln = -np.inf
        ny_ = 0
        nx_ = 0
        for oy in range(-by, by + 1):
            yy = y + oy
            if yy < 0 or yy >= H:
                continue
            for ox in range(-bx, bx + 1):
                xx = x + ox
                if xx < 0 or xx >= W:
                    continue
                k = wk[yy, xx]
                if k > 0:
                    vy = a00 * oy + a01 * ox
                    vx = a10 * oy + a11 * ox
                    d = np.sqrt(vy * vy + vx * vx)
                    L = float(wl[yy, xx])
                    if d < dn or (d == dn and L > ln):
                        dn = d
                        ln = L
                        ny_ = oy
                        nx_ = ox
                    continue
                sL = srcL[yy, xx]
                if sL < np.inf:
                    vy = a00 * oy + a01 * ox
                    vx = a10 * oy + a11 * ox
                    d = np.sqrt(vy * vy + vx * vx)
                    cone = float(sL) + limit + tn * d * 1000.0
                    if cone < best or (cone == best and d < brr):  # a tie: the nearer cliff top reports the run
                        best = cone
                        bkk = srcK[yy, xx]
                        brr = d
                        bll = float(sL)
                        boy = oy
                        box = ox
        am = -np.inf
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if dy == 0 and dx == 0:
                    continue
                yy = y + dy
                xx = x + dx
                if yy >= 0 and yy < H and xx >= 0 and xx < W and wk[yy, xx] > 0:
                    am = max(am, float(wl[yy, xx]))
        ceil[i] = best
        bk[i] = bkk
        brun[i] = brr
        bl[i] = bll
        soy[i] = boy
        sox[i] = box
        dno[i] = dn
        noy[i] = ny_
        nox[i] = nx_
        lnear[i] = ln
        adjmax[i] = am
        dmx[i] = dm
        capped[i] = cap


def ceil_numpy(y, x, z, srcL, geo, limit, tn, lmin):
    """The same ceiling by an independent numpy scan (the gate's re-derivation on a sample)."""
    H, W = z.shape
    a00, a01, a10, a11 = _frame(float(y), float(x), geo)
    A = np.array([[a00, a01], [a10, a11]])
    R = (float(z[y, x]) - lmin - limit) / tn / 1000.0
    Ai = np.linalg.inv(A)
    by = int(R * np.hypot(Ai[0, 0], Ai[0, 1])) + 2
    bx = int(R * np.hypot(Ai[1, 0], Ai[1, 1])) + 2
    y0, y1, x0, x1 = max(0, y - by), min(H, y + by + 1), max(0, x - bx), min(W, x + bx + 1)
    oy, ox = np.mgrid[y0 - y:y1 - y, x0 - x:x1 - x]
    s = srcL[y0:y1, x0:x1]
    m = np.isfinite(s)
    if not m.any():
        return np.inf
    d = np.hypot(a00 * oy[m] + a01 * ox[m], a10 * oy[m] + a11 * ox[m])
    return float((s[m].astype(np.float64) + limit + tn * d * 1000.0).min())


def round_down_f32(v64):
    v = v64.astype(np.float32)
    up = v.astype(np.float64) > v64
    v[up] = np.nextafter(v[up], np.float32(-np.inf))
    return v


# ------------------------------------------------------------------------------------------------------------------------
# the check's measure (c1_sea_cliff_check_v1's definition) + the channel banks; the cliff tops
# ------------------------------------------------------------------------------------------------------------------------
def coastal_classes(cls, lake_id, z, explicit_water=None):
    ocean, fjord = cls == 0, cls == 1
    lake = (cls == 2) | (lake_id > 0)
    chan = (cls == 3) & (lake_id == 0)
    land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
    if explicit_water is not None:
        chan |= explicit_water & ~ocean & ~fjord & ~lake
        land &= ~explicit_water
    near_ocean = land & ndimage.binary_dilation(ocean, S8)
    near_fjord = land & ndimage.binary_dilation(fjord, S8) & ~near_ocean
    lake_lvl = ndimage.maximum_filter(np.where(lake, z, -1e9).astype(np.float32), size=3)
    near_lake = land & (lake_lvl > -1e8) & ~near_ocean & ~near_fjord
    chan_lvl = ndimage.maximum_filter(np.where(chan, z, -1e9).astype(np.float32), size=3)
    near_chan = land & (chan_lvl > -1e8) & ~near_ocean & ~near_fjord & ~near_lake
    return land, dict(sea=(near_ocean, None), fjord=(near_fjord, None), lake=(near_lake, lake_lvl), channel=(near_chan, chan_lvl))


def check_measure(z, kinds, limit):
    """Per kind: coastal cells, cells over the limit, over the limit + GATE_TOL_M, the drop max (float64, as the check)."""
    out, over_masks = {}, {}
    for k, (m, lvl) in kinds.items():
        ys, xs = np.nonzero(m)
        drop = z[ys, xs].astype(np.float64) - (0.0 if lvl is None else lvl[ys, xs])
        ov = drop > limit
        mm = np.zeros(m.shape, bool)
        mm[ys[ov], xs[ov]] = True
        over_masks[k] = mm
        out[k] = dict(cells=int(m.sum()), over_limit=int(ov.sum()), over_limit_plus_tol=int((drop > limit + GATE_TOL_M).sum()),
                      drop_max_m=round(float(drop.max()), 2) if drop.size else None)
    return out, over_masks


def cliff_tops(land, wk, wl, ex):
    """The coastal ring of the non-exempt water: (level, kind) of the lowest 8-adjacent non-exempt water; +inf elsewhere."""
    H, W = wk.shape
    srcL = np.full((H, W), np.inf, np.float32)
    srcK = np.zeros((H, W), np.uint8)
    for k in (K_SEA, K_FJORD, K_LAKE, K_CHAN):
        if ex[k] or not (wk == k).any():
            continue
        mk = ndimage.minimum_filter(np.where(wk == k, wl, np.float32(np.inf)).astype(np.float32), size=3, mode="constant", cval=np.inf)
        better = land & (mk < srcL)
        srcL[better] = mk[better]
        srcK[better] = k
        del mk, better
    return srcL, srcK


# ------------------------------------------------------------------------------------------------------------------------
# new closed depressions (windows round the changes)
# ------------------------------------------------------------------------------------------------------------------------
def depression_delta(z_old, z_new, water, changed, area_at, block=128, margin_blocks=2, thr=0.05):
    """Priority-flood (epsilon) fill before and after on the bounding windows of the changed blocks (+ margin); window edge
    and water are outlets. NEW = an after-depression (> thr) holding no before-depression cell; REMOVED the reverse; DEEPER =
    an existing one deepened by > 1 m."""
    H, W = z_old.shape
    nby, nbx = -(-H // block), -(-W // block)
    ys, xs = np.nonzero(changed)
    rep = dict(windows=0, window_cells=0, new_depressions=0, new_cells=0, new_km2=0.0, new_max_depth_m=0.0,
               removed_depressions=0, removed_cells=0, deeper_existing=0, new_largest=[])
    if ys.size == 0:
        return rep
    bm = np.zeros((nby, nbx), bool)
    bm[ys // block, xs // block] = True
    bm = ndimage.binary_dilation(bm, S8, iterations=margin_blocks)
    lab, n = ndimage.label(bm, S8)
    ones8 = np.ones(8, np.float64)
    for sl in ndimage.find_objects(lab):
        y0, y1 = sl[0].start * block, min(H, sl[0].stop * block)
        x0, x1 = sl[1].start * block, min(W, sl[1].stop * block)
        zo = np.ascontiguousarray(z_old[y0:y1, x0:x1], np.float64)
        zn = np.ascontiguousarray(z_new[y0:y1, x0:x1], np.float64)
        wa = water[y0:y1, x0:x1]
        seeds = np.ascontiguousarray(wa.copy())
        seeds[0, :] = seeds[-1, :] = seeds[:, 0] = seeds[:, -1] = True
        h, w = zo.shape
        do = np.asarray(E4.fill_epsilon(zo, seeds, 1e-4, ones8, False)).reshape(h, w) - zo
        dn = np.asarray(E4.fill_epsilon(zn, seeds, 1e-4, ones8, False)).reshape(h, w) - zn
        Do = (do > thr) & ~wa
        Dn = (dn > thr) & ~wa
        rep["windows"] += 1
        rep["window_cells"] += int(h * w)
        ln_, nn_ = ndimage.label(Dn, S8)
        if nn_:
            idx = np.arange(1, nn_ + 1)
            has_old = np.asarray(ndimage.maximum(Do, ln_, idx)) > 0
            mxn = np.asarray(ndimage.maximum(dn, ln_, idx))
            mxo = np.asarray(ndimage.maximum(np.where(Do, do, 0.0), ln_, idx))
            cnt = np.bincount(ln_.ravel(), minlength=nn_ + 1)[1:]
            new = ~has_old
            rep["new_depressions"] += int(new.sum())
            rep["new_cells"] += int(cnt[new].sum())
            rep["deeper_existing"] += int((has_old & (mxn > mxo + 1.0)).sum())
            if new.any():
                rep["new_max_depth_m"] = max(rep["new_max_depth_m"], round(float(mxn[new].max()), 2))
                jn = np.flatnonzero(new)
                com = ndimage.center_of_mass(Dn, ln_, idx[jn])
                for j, (cy, cx) in zip(jn, com):
                    cyy, cxx = int(round(cy)) + y0, int(round(cx)) + x0
                    km2 = float(cnt[j]) * float(np.asarray(area_at(np.array([float(cyy)]), np.array([float(cxx)]))).ravel()[0])
                    rep["new_km2"] += km2
                    rep["new_largest"].append(dict(y=cyy, x=cxx, cells=int(cnt[j]), km2=round(km2, 2), max_depth_m=round(float(mxn[j]), 2)))
        lo_, no_ = ndimage.label(Do, S8)
        if no_:
            idx = np.arange(1, no_ + 1)
            has_new = np.asarray(ndimage.maximum(Dn, lo_, idx)) > 0
            cnt = np.bincount(lo_.ravel(), minlength=no_ + 1)[1:]
            rep["removed_depressions"] += int((~has_new).sum())
            rep["removed_cells"] += int(cnt[~has_new].sum())
    rep["new_km2"] = round(rep["new_km2"], 2)
    rep["new_largest"] = sorted(rep["new_largest"], key=lambda r: -r["max_depth_m"])[:20]
    return rep


# ------------------------------------------------------------------------------------------------------------------------
# plates
# ------------------------------------------------------------------------------------------------------------------------
def _font(sz):
    for name in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def sheet_plate(z_new, water, lowered, seeds_left, path, title):
    """The whole sheet (native grid, every f-th cell): hillshade, water blue, lowered cells red, unlowered seeds yellow."""
    H, W = z_new.shape
    f = max(1, int(np.ceil(max(H, W) / 1400)))
    zz = np.asarray(z_new[::f, ::f], np.float64)
    gy_, gx_ = np.gradient(zz, 1000.0 * f, 1000.0 * f)
    s_ = np.clip((0.7071 + 0.7071 * (gx_ * 0.7071 + gy_ * 0.7071)) / np.sqrt(1 + gx_ ** 2 + gy_ ** 2), 0, 1)
    rgb = (np.stack([s_] * 3, -1) * 225).astype(np.uint8)
    rgb[water[::f, ::f]] = (150, 180, 215)
    hh, ww = rgb.shape[:2]

    def pool(m):
        mp = np.zeros((hh * f, ww * f), bool)
        mp[:H, :W] = m
        return ndimage.maximum_filter(mp.reshape(hh, f, ww, f).any(axis=(1, 3)).astype(np.uint8), size=3) > 0
    pl = pool(lowered)
    rgb[pl] = (230, 30, 30)
    rgb[pool(seeds_left) & ~pl] = (240, 200, 0)
    im = Image.fromarray(rgb)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width, 22], fill=(0, 0, 0))
    d.text((6, 4), title, fill=(255, 255, 0), font=_font(13))
    im.save(path)


def _hillshade_window(z, y0, y1, x0, x1, A):
    """Fixed-light hillshade (sun from the NW at 45 deg, true vertical scale) of a native window; gradients in physical
    units through the frame A (rows (south, east) km per native (y, x) step): grad_phys = A^-T grad_native."""
    zz = np.asarray(z[y0:y1, x0:x1], np.float64)
    gy, gx = np.gradient(zz)                               # m per native step
    Ai = np.linalg.inv(A)
    g_s = (Ai[0, 0] * gy + Ai[1, 0] * gx) / 1000.0         # dz / d(south), m/m
    g_e = (Ai[0, 1] * gy + Ai[1, 1] * gx) / 1000.0         # dz / d(east)
    g_n = -g_s
    nrm = np.sqrt(1 + g_e ** 2 + g_n ** 2)
    return np.clip((0.5 * g_e - 0.5 * g_n + 0.70710678) / nrm, 0, 1)


def site_panel(z, water, lowered_m, y, x, A, hs_km, npx, line=None):
    """A north-up physical crop (2 hs_km square) round (y, x): each output pixel maps through A^-1 to its native cell
    (nearest), so the native cells show at their physical shape."""
    H, W = z.shape
    Ai = np.linalg.inv(A)
    rad = int(np.ceil(hs_km * 1.5 * max(np.hypot(Ai[0, 0], Ai[0, 1]), np.hypot(Ai[1, 0], Ai[1, 1])))) + 3
    y0, y1, x0, x1 = max(0, y - rad), min(H, y + rad + 1), max(0, x - rad), min(W, x + rad + 1)
    shade = _hillshade_window(z, y0, y1, x0, x1, A)
    px = 2.0 * hs_km / npx
    cc = (np.arange(npx) + 0.5) * px - hs_km
    north = -cc[:, None] * np.ones((1, npx))
    east = np.ones((npx, 1)) * cc[None, :]
    v_s, v_e = -north, east
    oy = Ai[0, 0] * v_s + Ai[0, 1] * v_e
    ox = Ai[1, 0] * v_s + Ai[1, 1] * v_e
    yy = np.rint(y + oy).astype(np.int64)
    xx = np.rint(x + ox).astype(np.int64)
    inb = (yy >= y0) & (yy < y1) & (xx >= x0) & (xx < x1)
    yyc, xxc = np.clip(yy, y0, y1 - 1), np.clip(xx, x0, x1 - 1)
    s = shade[yyc - y0, xxc - x0]
    rgb = np.stack([s * 225, s * 225, s * 225], -1)
    wat = water[yyc, xxc]
    rgb[wat] = (150, 180, 215)
    if lowered_m is not None:
        lw = lowered_m[yyc, xxc] & ~wat
        rgb[lw] = rgb[lw] * 0.6 + np.array([255, 40, 40]) * 0.4
    rgb[~inb] = (60, 60, 60)
    im = Image.fromarray(rgb.astype(np.uint8))
    d = ImageDraw.Draw(im)
    if line is not None:
        pts = []
        for (ly, lx) in line:
            dv = A @ np.array([ly - y, lx - x])             # (south, east) km
            pts.append(((dv[1] + hs_km) / px, (dv[0] + hs_km) / px))
        d.line(pts, fill=(255, 220, 0), width=2)
    d.line([(10, npx - 12), (10 + 5.0 / px, npx - 12)], fill=(255, 255, 255), width=3)
    d.text((12, npx - 28), "5 km", fill=(255, 255, 255), font=_font(11))
    return im


def profile_panel(prof, w, h, title, limit, tn, ve=2.0):
    """The profile (before grey, after red), the water, the limit line and the talus line from the cliff top; the vertical
    scale is ve x the horizontal (the axes are scaled to that ratio)."""
    im = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    fnt = _font(12)
    t, zo, zn, wat = prof["t"], prof["z_old"], prof["z_new"], prof["water"]
    ml, mr, mt, mb = 52, 10, 22, 40
    tw = float(t[-1] - t[0])
    pxkm = (w - ml - mr) / tw
    span_m = (h - mt - mb) / pxkm * 1000.0 / ve
    zlo = min(float(np.min(zo)), prof["L"]) - 100.0
    zmin, zmax = zlo, zlo + span_m

    def X(v):
        return ml + (v - t[0]) * pxkm

    def Y(v):
        return h - mb - (v - zmin) / (zmax - zmin) * (h - mt - mb)
    d.text((ml, 3), title, fill=(0, 0, 0), font=fnt)
    for zt in np.arange(np.ceil(zmin / 500) * 500, zmax, 500):
        d.line([(ml, Y(zt)), (w - mr, Y(zt))], fill=(228, 228, 228))
        d.text((4, Y(zt) - 7), f"{int(zt)}", fill=(80, 80, 80), font=fnt)
    stp = 1.0 if tw < 16 else (2.0 if tw < 40 else 5.0)
    for tt in np.arange(np.ceil(t[0] / stp) * stp, t[-1], stp):
        d.line([(X(tt), h - mb), (X(tt), h - mb + 4)], fill=(80, 80, 80))
        d.text((X(tt) - 6, h - mb + 6), f"{tt:g}", fill=(80, 80, 80), font=fnt)
    for i in range(len(t) - 1):
        if wat[i]:
            d.rectangle([X(t[i]), Y(prof["L"]), X(t[i + 1]), h - mb], fill=(190, 210, 235))
    tc = prof["t_coast"]
    d.line([(X(t[0]), Y(prof["L"] + limit)), (X(t[-1]), Y(prof["L"] + limit))], fill=(120, 120, 255))
    d.line([(X(tc), Y(prof["L"] + limit)), (X(t[-1]), Y(prof["L"] + limit + tn * (t[-1] - tc) * 1000.0))], fill=(0, 160, 0))
    d.line([(X(a), Y(b)) for a, b in zip(t, zo)], fill=(90, 90, 90), width=2)
    d.line([(X(a), Y(b)) for a, b in zip(t, zn)], fill=(220, 30, 30), width=2)
    for a_, b_ in zip(t, zn):
        d.ellipse([X(a_) - 2, Y(b_) - 2, X(a_) + 2, Y(b_) + 2], fill=(220, 30, 30))
    d.text((ml, h - 16), f"km from the water cell (dots = native cell centres); grey before, red after; blue = water + limit; green = talus; V.E. {ve:g}",
           fill=(0, 0, 0), font=fnt)
    return im


def sample_profile(z_old, z_new, wk, wl, y, x, wy, wx, A, ext_km, step_km):
    """The line from the water cell (wy, wx) through (y, x), from 2 km seaward to ext_km inland: the native cells it crosses
    (nearest cell per fine step), each plotted ONCE at its centre's projection on the line, so the profile's slopes are the
    real slopes between cell centres."""
    H, W = z_old.shape
    v = A @ np.array([y - wy, x - wx], np.float64)
    dd = float(np.hypot(*v))
    u = v / max(dd, 1e-9)
    Ai = np.linalg.inv(A)
    tt = np.arange(-2.0, ext_km + 1e-9, step_km)
    o = Ai @ (u[:, None] * tt[None, :])
    yy = np.clip(np.rint(wy + o[0]).astype(np.int64), 0, H - 1)
    xx = np.clip(np.rint(wx + o[1]).astype(np.int64), 0, W - 1)
    keep = np.ones(yy.size, bool)
    keep[1:] = (yy[1:] != yy[:-1]) | (xx[1:] != xx[:-1])
    yy, xx = yy[keep], xx[keep]
    tc_ = (A @ np.vstack([yy - wy, xx - wx]).astype(np.float64)).T @ u      # the cell centres projected on the line
    order = np.argsort(tc_, kind="stable")
    yy, xx, tc_ = yy[order], xx[order], tc_[order]
    wat = wk[yy, xx] > 0
    land_t = tc_[~wat & (tc_ > 0)]
    tc = float(land_t[0]) if land_t.size else 0.0
    ends = ((float(wy + o[0][0]), float(wx + o[1][0])), (float(wy + o[0][-1]), float(wx + o[1][-1])))
    return dict(t=tc_, z_old=z_old[yy, xx].astype(np.float64), z_new=z_new[yy, xx].astype(np.float64), water=wat,
                L=float(wl[wy, wx]), t_coast=tc), ends


def site_plates(slug, z, z_new, wk, wl, water, changed, ly, lx, dz, kind, run, reach, noy, nox, geo, limit, tn, nsites, path):
    """The worst sites (largest lowering; each at least 2.5 crop half-sizes from the others): before | after | profile."""
    order = np.argsort(-dz, kind="stable")
    picked = []
    for j in order:
        y, x = int(ly[j]), int(lx[j])
        a00, a01, a10, a11 = _frame(float(y), float(x), geo)
        A = np.array([[a00, a01], [a10, a11]])
        if any(np.hypot(*(A @ np.array([py - y, px_ - x], np.float64))) < 2.5 * hs_ for (py, px_, hs_, _) in picked):
            continue
        step = float(max(np.hypot(a00, a10), np.hypot(a01, a11)))
        hs = float(np.clip(2.2 * float(reach[j]) + 6.0 * step, 8.0, 40.0))
        picked.append((y, x, hs, j))
        if len(picked) >= nsites:
            break
    npx, pw = 380, 600
    rows, info = [], []
    for (y, x, hs, j) in picked:
        a00, a01, a10, a11 = _frame(float(y), float(x), geo)
        A = np.array([[a00, a01], [a10, a11]])
        wy, wx = y + int(noy[j]), x + int(nox[j])
        dw = float(np.hypot(*(A @ np.array([y - wy, x - wx], np.float64))))
        ext = float(min(2.0 * hs, max(6.0, 2.5 * dw + 6.0)))
        prof, ends = sample_profile(z, z_new, wk, wl, y, x, wy, wx, A, ext, float(min(np.hypot(a00, a10), np.hypot(a01, a11))) / 3.0)
        im_b = site_panel(z, water, None, y, x, A, hs, npx, ends)
        im_a = site_panel(z_new, water, changed, y, x, A, hs, npx, ends)
        title = (f"({y}, {x}): {z[y, x]:.0f} -> {z_new[y, x]:.0f} m; {KNAME.get(int(kind[j]), '?')} {reach[j]:.2f} km, run {run[j]:.2f} km")
        im_p = profile_panel(prof, pw, npx, title, limit, tn)
        row = Image.new("RGB", (npx * 2 + pw + 20, npx + 24), (255, 255, 255))
        row.paste(im_b, (0, 24))
        row.paste(im_a, (npx + 10, 24))
        row.paste(im_p, (2 * npx + 20, 24))
        d = ImageDraw.Draw(row)
        fnt = _font(13)
        d.text((4, 4), f"BEFORE (Stage F), {2 * hs:.0f} km square, north up", fill=(0, 0, 0), font=fnt)
        d.text((npx + 14, 4), "AFTER (red tint = lowered)", fill=(0, 0, 0), font=fnt)
        d.text((2 * npx + 24, 4), "profile along the yellow line", fill=(0, 0, 0), font=fnt)
        rows.append(row)
        info.append(dict(y=y, x=x, before_m=round(float(z[y, x]), 1), after_m=round(float(z_new[y, x]), 1),
                         water_kind=KNAME.get(int(kind[j]), "?"), water_yx=[wy, wx], reach_km=round(float(reach[j]), 3),
                         run_km=round(float(run[j]), 3), crop_km=round(2 * hs, 1)))
    if not rows:
        return []
    Wt = max(r.width for r in rows)
    head = 30
    im = Image.new("RGB", (Wt, head + sum(r.height for r in rows)), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((6, 6), f"{slug}: sea-cliff collapse v1, the {len(rows)} largest lowerings (limit {limit:g} m above the water, talus "
                   f"{np.degrees(np.arctan(tn)):.0f} deg); hillshade: fixed light from the NW at 45 deg, true vertical scale, "
                   f"native cells at physical proportions", fill=(0, 0, 0), font=_font(15))
    yo = head
    for r in rows:
        im.paste(r, (0, yo))
        yo += r.height
    im.save(path)
    return info


def pct(v, qs):
    return [round(float(x), 3) for x in np.percentile(v, qs)] + [round(float(v.max()), 3)] if v.size else None


# ------------------------------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--heights", required=True, help="the Stage F surface (heights_v17_<tag>_<slug>/<slug>_elev_v17.npy)")
    ap.add_argument("--partition", required=True, help="the rf1 partition folder (a name under rf1, or a path)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit-m", type=float, default=LIMIT_M)
    ap.add_argument("--talus-deg", type=float, default=TALUS_DEG)
    ap.add_argument("--exempt-sea", action="store_true", help="the sea coast keeps its cliffs (no cliff tops, no seeds)")
    ap.add_argument("--exempt-fjord", action="store_true", help="the fjord sides keep their cliffs")
    ap.add_argument("--exempt-lake", action="store_true", help="the lake shores and channel banks keep their cliffs")
    ap.add_argument("--scope", choices=("collapse", "all"), default="collapse")
    ap.add_argument("--field", default=None, help="Stage C dir: report the pass_col cells touched (report only)")
    ap.add_argument("--site-plates", type=int, default=3)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--verify-sample", type=int, default=400)
    ap.add_argument("--native-source", action="store_true")
    ap.add_argument("--lem")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    set_num_threads(max(1, a.threads))
    t0 = time.perf_counter()
    log = []

    def say(s_):
        print(s_, flush=True)
        log.append(f"{time.perf_counter() - t0:7.1f}s {s_}")

    slug = a.slug
    hp = Path(a.heights)
    pdir = Path(a.partition) if Path(a.partition).exists() else RF / a.partition
    z = np.load(hp)
    if z.dtype != np.float32 or z.ndim != 2:
        raise SystemExit(f"REFUSED: heights {z.dtype} {z.shape} (the Stage F surface is a 2-D float32 array)")
    z = np.ascontiguousarray(z)
    H, W = z.shape
    P = np.load(pdir / f"{slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    if cls.shape != (H, W):
        raise SystemExit(f"REFUSED: partition {cls.shape} != heights {(H, W)}")
    native=None
    if a.native_source:
        if not a.field or not a.lem:raise ValueError("Native collapse needs field and pass metadata")
        import l3_source_support_v15 as NATIVE
        with np.load(Path(a.field)/f"{slug}_uplift_field.npz") as field:
            native=NATIVE.native_downstream_field(field,np.s_[:,:],z)
        cls,lake_id=native["cls"],native["lake"]
        routes=Path(a.lem)/"pass_routes_v19.json"
        if routes.exists():
            for r in json.loads(routes.read_text(encoding="utf8")):native["held"][r["y"],r["x"]]=True
        frame=Path(a.lem)/"pass_frame_v19.npz"
        if frame.exists():
            with np.load(frame) as f:native["held"]|=f["crest"]|f["released"]
    limit, tn = float(a.limit_m), float(np.tan(np.radians(a.talus_deg)))
    ex = np.array([1, int(a.exempt_sea), int(a.exempt_fjord), int(a.exempt_lake), int(a.exempt_lake)], np.uint8)
    wk = np.zeros((H, W), np.uint8)
    wk[cls == 0] = K_SEA
    wk[cls == 1] = K_FJORD
    wk[(cls == 2) | (lake_id > 0)] = K_LAKE
    wk[(cls == 3) & (lake_id == 0)] = K_CHAN
    if native is not None:wk[native["wet"]&(wk==0)]=K_CHAN
    water = wk > 0
    wl = np.where((wk == K_LAKE) | (wk == K_CHAN), z, np.float32(0.0)).astype(np.float32)
    land, kinds = coastal_classes(cls, lake_id, z, native["wet"] if native is not None else None)
    if (land & water).any() or not bool((land | water).all()):
        raise SystemExit("REFUSED: land / water do not partition the sheet")
    g = SG.sheet_geom(slug, H, W)
    geo = np.ascontiguousarray(g.kernel_params(0, 0), np.float64)
    srcL, srcK = cliff_tops(land, wk, wl, ex)
    has_src = bool(np.isfinite(srcL).any())
    lmin = float(srcL[np.isfinite(srcL)].min()) if has_src else np.inf
    say(f"{slug} {H}x{W} ({g.kind}); limit {limit:g} m, talus {a.talus_deg:g} deg (tan {tn:.5f}); exempt "
        f"{[KNAME[k] for k in (1, 2, 3, 4) if ex[k]]}; cliff-top cells {int(np.isfinite(srcL).sum()):,}, lowest level {lmin:.1f} m; scope {a.scope}")
    # ---- before: the check's measure; the seeds
    before, over_b = check_measure(z, kinds, limit)
    seed_kinds = [k for k, kk in (("sea", K_SEA), ("fjord", K_FJORD), ("lake", K_LAKE), ("channel", K_CHAN)) if not ex[kk]]
    seeds = np.zeros((H, W), bool)
    for k in seed_kinds:
        seeds |= over_b[k]
    say("before (the check's definition): " + ", ".join(f"{k} {before[k]['over_limit']}/{before[k]['cells']} max {before[k]['drop_max_m']}" for k in before))
    # ---- the talus surface on the candidates (land above the lowest cliff-top level + the limit)
    cand = (land & (z > lmin + limit)) if has_src else np.zeros((H, W), bool)
    cys, cxs = np.nonzero(cand)
    del cand
    cys = cys.astype(np.int64)
    cxs = cxs.astype(np.int64)
    nc = cys.size
    ceil = np.empty(nc, np.float64)
    bk = np.empty(nc, np.uint8)
    brun = np.empty(nc, np.float64)
    bl = np.empty(nc, np.float64)
    soy = np.empty(nc, np.int32)
    sox = np.empty(nc, np.int32)
    dno = np.empty(nc, np.float64)
    noy = np.empty(nc, np.int32)
    nox = np.empty(nc, np.int32)
    lnear = np.empty(nc, np.float64)
    adjmax = np.empty(nc, np.float64)
    dmx = np.empty(nc, np.float64)
    capped = np.empty(nc, np.uint8)
    if nc:
        _evaluate(cys, cxs, z, wk, wl, srcL, srcK, geo, limit, tn, lmin, BOX_MAX,
                  ceil, bk, brun, bl, soy, sox, dno, noy, nox, lnear, adjmax, dmx, capped)
    zc = z[cys, cxs].astype(np.float64)
    over_c = zc > ceil
    say(f"candidates {nc:,}; above the talus surface {int(over_c.sum()):,}; box-capped {int(capped.sum())}")
    over = np.zeros((H, W), bool)
    over[cys[over_c], cxs[over_c]] = True
    seeds_not_over = int((seeds & ~over).sum())
    if a.scope == "collapse":
        lab, nl = ndimage.label(over, S8)
        keep = np.zeros(nl + 1, bool)
        keep[np.unique(lab[seeds])] = True
        keep[0] = False
        zone_c = keep[lab[cys, cxs]]
        n_zones = int(keep.sum())
        del lab, keep
    else:
        zone_c = over_c.copy()
        n_zones = None
    zone_c &= over_c
    floor_c = np.maximum(lnear, adjmax) + FLOOR_M
    if native is not None:
        zone_c &= ~native["held"][cys,cxs]
        floor_c = np.maximum(floor_c,native["minimum"][cys,cxs])
    target = np.maximum(ceil, floor_c)
    low_c = zone_c & (target < zc)
    floor_held = zone_c & (floor_c > ceil) & (floor_c < zc)
    ii = np.flatnonzero(low_c)
    newv = round_down_f32(target[ii])
    z_new = z.copy()
    ly, lx = cys[ii], cxs[ii]
    z_new[ly, lx] = newv
    native_gates=NATIVE.check_native_downstream(native,z,z_new) if native is not None else None
    changed = np.zeros((H, W), bool)
    changed[ly, lx] = True
    n_ch = int(ii.size)
    say(f"collapse zones {n_zones}; zone cells {int(zone_c.sum()):,}; lowered {n_ch:,}; seeds not above the talus {seeds_not_over}; "
        f"floor-held {int(floor_held.sum())}")
    after, _ = check_measure(z_new, kinds, limit)
    # ---- report
    dz = zc[ii] - newv.astype(np.float64)
    akm = np.asarray(g.area_km2(ly.astype(np.float64), lx.astype(np.float64)), np.float64) if n_ch else np.zeros(0)
    per_kind = {}
    for kk in (K_SEA, K_FJORD, K_LAKE, K_CHAN):
        m = bk[ii] == kk
        per_kind[KNAME[kk]] = dict(exempt=bool(ex[kk]), seeds=int(over_b[KNAME[kk]].sum()) if not ex[kk] else 0,
                                   cells_lowered=int(m.sum()), km2_lowered=round(float(akm[m].sum()), 2),
                                   lowering_p50_p90_max_m=pct(dz[m], (50, 90)),
                                   talus_run_p50_max_km=pct(brun[ii][m], (50,)), reach_to_water_p50_max_km=pct(dno[ii][m], (50,)),
                                   volume_km3=round(float((dz[m] * akm[m]).sum()) / 1e3, 4))
    zcls = cls[ly, lx]
    by_cls = {int(k): int(v) for k, v in zip(*np.unique(zcls, return_counts=True))}
    zi = np.flatnonzero(zone_c)
    nearest_differs = int((np.abs(bl[zi] - lnear[zi]) > 0.5).sum())
    # lone stamps (the driver's numbering: class 5, 8-connected, on the full sheet)
    lab_l, n_l = ndimage.label(cls == LONE_CLS, S8)
    lones = []
    lid_hit = np.unique(lab_l[ly, lx][zcls == LONE_CLS]) if n_ch else np.zeros(0, np.int64)
    if lid_hit.size:
        lobj = ndimage.find_objects(lab_l)
        for i_ in lid_hit:
            sl = lobj[i_ - 1]
            mm = lab_l[sl] == i_
            zo_s, zn_s = np.where(mm, z[sl], -np.inf), np.where(mm, z_new[sl], -np.inf)
            sy, sx = np.unravel_index(int(np.argmax(zo_s)), mm.shape)
            lones.append(dict(lone=int(i_), px=int(mm.sum()), cells_lowered=int((changed[sl] & mm).sum()),
                              top_old_m=round(float(zo_s.max()), 1), top_new_m=round(float(zn_s.max()), 1),
                              summit_lowered=bool(zn_s.max() < zo_s.max()), summit_yx=[int(sy + sl[0].start), int(sx + sl[1].start)]))
    lones.sort(key=lambda r: -(r["top_old_m"] - r["top_new_m"]))
    del lab_l
    rng_m = zcls == RANGE_CLS
    ranges = dict(cells_lowered=int(rng_m.sum()), km2=round(float(akm[rng_m].sum()), 2), lowering_p50_max_m=pct(dz[rng_m], (50,)))
    pm = np.isin(zcls, PASS_CLS)
    passes = dict(cells_lowered=int(pm.sum()), lowering_max_m=round(float(dz[pm].max()), 1) if pm.any() else 0.0, corridors={})
    if "corridor_id" in P.files and pm.any():
        cid = P["corridor_id"][ly[pm], lx[pm]]
        for c_ in np.unique(cid):
            mc = cid == c_
            passes["corridors"][str(int(c_))] = dict(cells=int(mc.sum()), lowering_max_m=round(float(dz[pm][mc].max()), 1))
    if a.field:
        F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")
        if "pass_col" in F.files:
            pc = F["pass_col"][ly, lx] if n_ch else np.zeros(0, bool)
            passes["field_pass_col_cells_lowered"] = int(pc.sum())
            passes["field_pass_col_lowering_max_m"] = round(float(dz[pc].max()), 1) if pc.any() else 0.0
        del F
    # the slope between lowered 8-neighbours that both sit on their ceiling (the talus)
    atc = np.zeros((H, W), bool)
    atc[ly, lx] = newv.astype(np.float64) >= ceil[ii] - 1e-3
    slopes = []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        xa, xb = max(0, -dx), W - max(0, dx)
        m1 = atc[0:H - dy, xa:xb] & atc[dy:H, xa + dx:xb + dx]
        if not m1.any():
            continue
        p1y, p1x = np.nonzero(m1)
        p1x = p1x + xa
        stp = np.empty(p1y.size)
        _step_lengths(p1y.astype(np.int64), p1x.astype(np.int64), float(dy), float(dx), geo, stp)
        dzz = np.abs(z_new[p1y, p1x].astype(np.float64) - z_new[p1y + dy, p1x + dx].astype(np.float64))
        slopes.append(np.degrees(np.arctan(dzz / (stp * 1000.0))))
    slopes = np.concatenate(slopes) if slopes else np.zeros(0)
    del atc
    nzc = over_c & ~zone_c
    not_collapsed = dict(cells=int(nzc.sum()),
                         km2=round(float(np.asarray(g.area_km2(cys[nzc].astype(np.float64), cxs[nzc].astype(np.float64))).sum()), 1) if nzc.any() else 0.0,
                         excess_p50_max_m=[round(float(np.median((zc - ceil)[nzc])), 1), round(float((zc - ceil)[nzc].max()), 1)] if nzc.any() else None)
    dep = depression_delta(z, z_new, water, changed, lambda yy, xx: g.area_km2(yy, xx))
    say(f"depressions: new {dep['new_depressions']} ({dep['new_cells']} cells, max {dep['new_max_depth_m']} m), removed "
        f"{dep['removed_depressions']}, deeper {dep['deeper_existing']}")
    # ---- gates
    rs = np.random.default_rng(20261001)
    samp = rs.choice(n_ch, size=min(a.verify_sample, n_ch), replace=False) if n_ch else np.zeros(0, np.int64)
    ver_err = 0.0
    for j_ in samp:
        c_np = ceil_numpy(int(ly[j_]), int(lx[j_]), z, srcL, geo, limit, tn, lmin)
        ver_err = max(ver_err, abs(c_np - ceil[ii[j_]]))
    gk = [k for k in ("sea", "fjord", "lake", "channel") if k in seed_kinds]
    run_bound = (zc[ii] - bl[ii] - limit) / tn / 1000.0
    gates = dict(
        after_check_ok=bool(all(after[k]["over_limit_plus_tol"] == 0 for k in gk)),
        only_lowering=bool(not (z_new > z).any()),
        water_bitexact=bool(np.array_equal(z_new.view(np.uint32)[water], z.view(np.uint32)[water])),
        land_above_water=bool(not (newv.astype(np.float64) < floor_c[ii] - 1e-3).any()),
        changed_within_talus_reach=bool(np.all(zc[ii] > ceil[ii]) and np.all(brun[ii] < run_bound + 1e-9)
                                        and np.all(dno[ii] <= run_bound + dmx[ii] + 1e-9) and ver_err < 1e-6),
        changed_only_in_zones=bool(int(changed.sum()) == n_ch and bool(zone_c[ii].all())),
        seeds_all_above_talus=bool(seeds_not_over == 0),
        no_box_cap=bool(int(capped.sum()) == 0),
    )
    gates["kernel_vs_numpy_max_abs_m"] = round(float(ver_err), 9)
    gates["after_over_limit_strict"] = {k: after[k]["over_limit"] for k in after}
    # ---- write
    out.mkdir(parents=True)
    zp = out / f"{slug}_elev_collapsed.npy"
    if n_ch == 0:
        shutil.copyfile(hp, zp)
        gates["null_copy_identical"] = bool(sha256(zp) == sha256(hp))
    else:
        np.save(zp, z_new)
        gates["null_copy_identical"] = None
    np.savez_compressed(out / f"{slug}_collapse_cells.npz", idx=(cys[zi] * W + cxs[zi]).astype(np.int64),
                        z_old=z[cys[zi], cxs[zi]], z_new=z_new[cys[zi], cxs[zi]], ceiling=ceil[zi], floor=floor_c[zi],
                        kind=bk[zi], run_km=brun[zi].astype(np.float32), reach_km=dno[zi].astype(np.float32),
                        top_dy=soy[zi], top_dx=sox[zi], water_dy=noy[zi], water_dx=nox[zi],
                        seed=seeds[cys[zi], cxs[zi]], shape=np.array([H, W], np.int64))
    rep = dict(producer=Path(__file__).name, slug=slug, date=str(date.today()),
               authority="R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: applied as collapse; sea coasts, fjord sides, lake shores)",
               heights=str(hp), heights_sha256=sha256(hp), partition=pdir.name, geometry=g.describe(),
               params=dict(limit_m=limit, talus_deg=a.talus_deg, tan_talus=round(tn, 6), floor_m=FLOOR_M, gate_tol_m=GATE_TOL_M,
                           scope=a.scope, exempt=[KNAME[k] for k in (1, 2, 3, 4) if ex[k]], box_max=BOX_MAX,
                           cliff_tops="land cells 8-adjacent to non-exempt water, at the lowest adjacent non-exempt water level",
                           ceiling="min over cliff tops c of L_c + limit + tan(talus) * |A_p (c - p)| (d - d_adj = the run from the cliff top; every 8-adjacent cell gets exactly the limit)",
                           zone="8-connected land above the talus surface holding a cell the check flags (scope collapse); every such cell (scope all)",
                           water_levels="sea and fjord 0 m; lakes and channels their own surface (the cell's height)",
                           cliff_top_level_min_m=round(lmin, 3) if has_src else None),
               before_check=before, after_check=after,
               candidates=int(nc), above_talus=int(over_c.sum()), collapse_zones=n_zones, zone_cells=int(zone_c.sum()),
               lowered=dict(cells=n_ch, km2=round(float(akm.sum()), 2), lowering_p50_p90_max_m=pct(dz, (50, 90)),
                            volume_km3=round(float((dz * akm).sum()) / 1e3, 4),
                            talus_run_max_km=round(float(brun[ii].max()), 3) if n_ch else None,
                            reach_to_water_max_km=round(float(dno[ii].max()), 3) if n_ch else None, by_class=by_cls),
               per_kind=per_kind,
               lones=dict(stamps_touched=len(lones), summits_lowered=int(sum(r["summit_lowered"] for r in lones)), rows=lones[:80]),
               range_cells=ranges, passes=passes, floor_held_cells=int(floor_held.sum()),
               zone_cells_cliff_top_level_differs_from_nearest_water=nearest_differs,
               talus_slope_deg_between_lowered_neighbours=dict(pairs=int(slopes.size), p50_p99_max=pct(slopes, (50, 99))),
               native_source_gates=native_gates, not_collapsed_above_talus=not_collapsed, depressions=dep, gates=gates,
               outputs=dict(elev=zp.name, elev_sha256=sha256(zp), cells=f"{slug}_collapse_cells.npz"),
               log=log)
    try:
        sheet_plate(z_new, water, changed, seeds & ~changed, out / f"{slug}_collapse_plate.png",
                    f"{slug} sea-cliff collapse v1 (limit {limit:g} m, talus {a.talus_deg:g} deg, scope {a.scope}): red = lowered "
                    f"({n_ch:,} cells, max {rep['lowered']['lowering_p50_p90_max_m'][2] if n_ch else 0} m); yellow = flagged, not lowered")
        if n_ch and a.site_plates > 0:
            rep["sites"] = site_plates(slug, z, z_new, wk, wl, water, changed, ly, lx, dz, bk[ii], brun[ii], dno[ii], noy[ii], nox[ii],
                                       geo, limit, tn, a.site_plates, out / f"{slug}_collapse_sites.png")
    except Exception as e_:                                  # a plate never blocks the surface; the failure is reported
        rep["plate_error"] = repr(e_)
    rep["seconds"] = round(time.perf_counter() - t0, 1)
    (out / "collapse.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(dict(gates=gates, lowered={k: rep["lowered"][k] for k in ("cells", "km2", "lowering_p50_p90_max_m", "talus_run_max_km", "reach_to_water_max_km")},
                          per_kind={k: (v["cells_lowered"], v["lowering_p50_p90_max_m"]) for k, v in per_kind.items()},
                          depressions={k: dep[k] for k in ("new_depressions", "new_cells", "new_max_depth_m")},
                          lone_summits_lowered=rep["lones"]["summits_lowered"], seconds=rep["seconds"])))


from l3_sea_cliff_collapse_v1 import _evaluate, _frame, _step_lengths

if __name__ == "__main__":
    main()
