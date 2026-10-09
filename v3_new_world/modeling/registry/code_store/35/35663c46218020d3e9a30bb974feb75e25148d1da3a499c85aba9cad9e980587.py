#!/usr/bin/env python3
"""l3_world_island_layout_v3.py (Agent K, 2026-10-01; PROPOSED) -- v2 + three spec-gated fixes of Titha's plan (the
straight NW-SE line of the R111 final plate): `plateau_var_knee` (the plateau variance soft-clipped: no flat plates),
`plan_drain` (the plateau family's large closed basins filled to their spill: no large flat for the routing to cross in
straight D8 lines), `cone_edge_fade` (hill-ring cones fade with the ring edge). On spec v2 the output is v2's bit for bit.
    python l3_world_island_layout_v3.py --frame <frame.json> --outline <outline run dir> --spec <stageH_layout_spec_v3.json> --out <partition dir>

l3_world_island_layout_v2.py (Agent K, 2026-10-01; R111 / ADQ-160; PROPOSED) -- v1 + Titha's RIFT ZONES and its
SECOND, OLDER SHIELD joined to the main one by a ridgeline (a broad col), drawn where the spec's Titha entry carries
`rifts` / `second_shield` (stageH_layout_spec_v2), on their own seeded stream: on spec v1 the output is v1's bit for bit.
New zones 17 (the second shield) and 18 (a rift ridge beyond the main toe); `lines` bit 16 = a rift crest; the pit
craters along the crests are HELD (as the caldera). The 6,500 m datum stays the main summit's, exactly one cell.
    python l3_world_island_layout_v2.py --frame <frame.json> --outline <outline run dir> --spec <stageH_layout_spec_v2.json> --out <partition dir>

l3_world_island_layout_v1.py -- Stage H (R107): THE WORLD-ISLAND PARTITION AND PLAN SURFACE on a frame record, from a
feathered outline and the authored layout spec (Agent K, 2026-10-01; PROPOSED for `v3_new_world/modeling/scripts/`).

    python l3_world_island_layout_v1.py --frame <frame.json> --outline <outline run dir> --spec <stageH_layout_spec_v1.json>
        --out <partition dir> [--outline-key island_post] [--slug farhold_group]

The continent chain's partition (v17) is the drawn sheet's classes plus its record heights; here the "drawing" is the R107
plan. The outline is an INPUT (the outline producer's `island_post` / `lobe_post` / `foreign`), so a later outline (the
feather fix, ADQ-155 / ADQ-158) re-runs only this step, the field and Stage D. Per island, on the group frame, at 1 km:
  * the ZONES of the approved layouts re-realized on the feathered outline with the v1 proposal's parameters and anchors
    (Titha: the shield 90 km + caldera, the hill ring to 230 km, the 500 m plateau SE of boundary B, the 85 km graded edge,
    the N/W plains and the north lobe; the old shields: the central highs, cirques on the wet side, the radial canyon
    country solved for the uncut planeze share, valley-mouth plains, W-ISL-03's isthmus; Mon Alar: three massifs, seven
    gorges to the drawn notches, the high plateau / benches / margin bands solved for the R100-3 cover, the lowlands);
  * the PLAN SURFACE (written as `<slug>_elev_feathered.npy`, the record Stage D is held to / measured against): every
    zone at its R107-6 band -- Titha's summit 6,500 m exactly (one cell; the caldera and rim held), the R19 variance on
    the plateau, derivation 11's plains;
  * the CLIFF ARCS placed on the feathered coast (R96 / R107-7: 20% of each island's outer coast on the windward
    headlands, Titha's authored south tip at its plateau edge 450-650 m, the others 100-300 m; R106-4's graded patches;
    every cliff top <= the illiriac 1,100 m cap), and the graded coast elsewhere;
  * the record LINES the field reads (canyon courses, gorges and their graded floors, gullies) and the held cells.
Partition keys: cls (0 water, 12 island land), valley_id, corridor_id, lake_id (zeros), land_final, island_id, sub_id
(11 Titha's north lobe, 4 W-ISL-04), zone (the layout codes), foreign (land of other sheets in the frame: water here),
cliff (1 cliff coast, 2 graded patch on an arc), cliff_h (m, coast cells), cliff_w (0..1, the cliff weight of each land
cell's nearest coast), dcoast_km, lines (bits 1 primary canyon, 2 secondary canyon, 4 gorge, 8 gully), trunk + trunk_z
(Mon Alar's gorge floors), held (Titha's summit cells), cone (Titha's parasitic cones). No height is produced beyond the
plan; Stage D makes the terrain. Seeds: cearoi_seeds_v1 (20260918, spec seed_key, island id, purpose).
"""
import argparse
import json
import os
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

PROJECT = Path(os.environ["CEAROI_PROJECT"]) if os.environ.get("CEAROI_PROJECT") else Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_noise_v1 as NZ  # noqa: E402
import cearoi_s12_sheet_geom_v2 as SG2  # noqa: E402
import cearoi_seeds_v1 as SS  # noqa: E402

S8 = np.ones((3, 3), bool)
S4 = ndimage.generate_binary_structure(2, 1)
ZONE = {0: "water", 10: "shield (young flanks)", 11: "summit caldera", 12: "moderate hills on the plateau",
        13: "plateau (the 500 m base)", 14: "plateau edge easing into the plains (graded)", 15: "broad plains (N / W)",
        16: "north lobe: plains, low rise", 20: "central eroded high", 21: "cirque amphitheatre",
        22: "planeze (uncut shield surface)", 23: "canyon country", 24: "valley-mouth plain", 25: "isthmus plain",
        30: "central volcanic massif", 31: "high plateau (trap surface)", 32: "stepped benches",
        33: "plateau margin: escarpment + gorges", 34: "coastal lowland / embayment plain",
        17: "second, older shield (R111)", 18: "rift ridge beyond the main shield's toe (R111)"}
LINE_CANYON, LINE_CANYON2, LINE_GORGE, LINE_GULLY = 1, 2, 4, 8
LINE_RIFT = 16                          # v2 (R111): a rift-zone crest


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


class Frame:
    """The frame record's grid (local equirectangular), checked against the adapter."""

    def __init__(self, path, slug):
        self.rec = json.loads(Path(path).read_text(encoding="utf-8"))
        self.g = SG2.sheet_geom(slug, frame=path)
        r = self.rec
        self.H, self.W = int(r["H"]), int(r["W"])
        self.lat_n, self.lon_w, self.dlat, self.dlon = (float(r[k]) for k in ("lat_n", "lon_w", "dlat_deg", "dlon_deg"))
        self.lat_r = self.lat_n - self.dlat * (np.arange(self.H) + 0.5)
        self.lon_c = self.lon_w + self.dlon * (np.arange(self.W) + 0.5)
        la, lo = self.g.latlon(np.array([0.0, self.H - 1.0, 0.0]), np.array([0.0, self.W - 1.0, self.W - 1.0]))
        assert np.allclose(la, [self.lat_r[0], self.lat_r[-1], self.lat_r[0]], atol=1e-9), "frame latitude mismatch"
        assert np.allclose(lo, [self.lon_c[0], self.lon_c[-1], self.lon_c[-1]], atol=1e-9), "frame longitude mismatch"
        st = np.array([self.g.step_at(float(y), 0.0) for y in range(self.H)])
        self.dy_r, self.dx_r = st[:, 0], st[:, 1]
        self.area_r = np.asarray(self.g.area_km2(np.arange(self.H, dtype=np.float64), np.zeros(self.H)), np.float64)

    def rc(self, lat, lon):
        return (self.lat_n - lat) / self.dlat - 0.5, (lon - self.lon_w) / self.dlon - 0.5


class Win:
    """A window of the frame around one island: km coordinates, distances, full-frame noise slices."""

    def __init__(self, fr, mask_full, pad):
        ys, xs = np.nonzero(mask_full)
        self.y0, self.y1 = max(0, ys.min() - pad), min(fr.H, ys.max() + pad + 1)
        self.x0, self.x1 = max(0, xs.min() - pad), min(fr.W, xs.max() + pad + 1)
        self.sl = (slice(self.y0, self.y1), slice(self.x0, self.x1))
        self.fr = fr
        self.h, self.w = self.y1 - self.y0, self.x1 - self.x0
        self.Y = np.arange(self.h)[:, None].astype(np.float64)
        self.X = np.arange(self.w)[None, :].astype(np.float64)
        self.dy = float(np.mean(fr.dy_r[self.y0:self.y1]))
        self.dxr = fr.dx_r[self.y0:self.y1][:, None]          # per row (km)
        self.dx = float(np.mean(fr.dx_r[self.y0:self.y1]))
        self.LA = np.broadcast_to(fr.lat_r[self.y0:self.y1][:, None], (self.h, self.w))
        self.LO = np.broadcast_to(fr.lon_c[self.x0:self.x1][None, :], (self.h, self.w))
        self.area = np.broadcast_to(fr.area_r[self.y0:self.y1][:, None], (self.h, self.w))

    def rc(self, lat, lon):
        r, c = self.fr.rc(lat, lon)
        return r - self.y0, c - self.x0

    def dist_from(self, ry, cx):
        return np.hypot((self.Y - ry) * self.dy, (self.X - cx) * self.dxr)

    def ang_from(self, ry, cx):
        return np.arctan2((self.Y - ry) * self.dy, (self.X - cx) * self.dxr)

    def edt(self, mask_not, indices=False):
        return ndimage.distance_transform_edt(mask_not, sampling=(self.dy, self.dx), return_indices=indices)


def noise(fr, w, scale_km, keys, octaves=2):
    """full-frame seeded value noise (unit sd), sliced to the window: independent of the window's size."""
    f = NZ.value_noise((fr.H, fr.W), max(2.0, scale_km), *keys, octaves=octaves)
    return f[w.sl].astype(np.float64)


def unit01(v, m):
    """rank-normalise v on mask m to (0, 1)."""
    out = np.zeros_like(v)
    if m.any():
        r = np.argsort(np.argsort(v[m]))
        out[m] = (r + 0.5) / r.size
    return out


# ------------------------------------------------------------------------------------------------ lines and contours
DIRS = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]


def trace_outer(mask):
    """Moore-neighbour tracing of the outer boundary (8-connected land) -> ordered (r, c) (the v1 proposal's)."""
    m = np.pad(mask, 1)
    ys, xs = np.nonzero(m)
    k = np.lexsort((xs, ys))[0]
    start = (int(ys[k]), int(xs[k]))
    cur, b = start, 6
    out = [start]
    first_move = None
    for _ in range(4 * int(mask.sum()) + 100):
        found = False
        for i in range(8):
            d = (b + 1 + i) % 8
            ny, nx = cur[0] + DIRS[d][0], cur[1] + DIRS[d][1]
            if m[ny, nx]:
                prev = (b + i) % 8
                pb = (cur[0] + DIRS[prev][0] - ny, cur[1] + DIRS[prev][1] - nx)
                b = DIRS.index(pb) if pb in DIRS else (d + 4) % 8
                nxt = (ny, nx)
                found = True
                break
        if not found:
            break
        if first_move is None:
            first_move = nxt
        elif cur == start and nxt == first_move:
            break
        cur = nxt
        out.append(cur)
    return np.array(out[:-1] if len(out) > 1 and out[-1] == start else out) - 1


def contour_km(pts, w):
    d = np.diff(np.vstack([pts, pts[:1]]), axis=0).astype(float)
    dxr = w.fr.dx_r[np.clip(pts[:, 0] + w.y0, 0, w.fr.H - 1)]
    return np.hypot(d[:, 0] * w.dy, d[:, 1] * dxr)


def march(start, d0, body, centre, gy, gx, rng, step=1.5, w_away=0.25, w_coast=0.30, wig=0.20, max_km=2500, keep=0.62):
    """the v1 proposal's line march: persistence + away from the centre + toward the nearest coast + seeded wiggle (px)."""
    p = np.array(start, float)
    d = np.array(d0, float); d /= np.linalg.norm(d) + 1e-12
    pts = [p.copy()]
    H, W = body.shape
    for _ in range(int(max_km / step)):
        a = p - centre; a /= np.linalg.norm(a) + 1e-9
        iy, ix = int(round(p[0])), int(round(p[1]))
        g = np.array([gy[iy, ix], gx[iy, ix]]); g /= np.linalg.norm(g) + 1e-9
        d = keep * d + w_away * a + w_coast * g + wig * rng.normal(size=2)
        d /= np.linalg.norm(d) + 1e-12
        p = p + step * d
        iy, ix = int(round(p[0])), int(round(p[1]))
        pts.append(p.copy())
        if not (0 <= iy < H and 0 <= ix < W) or not body[iy, ix]:
            break
    return np.array(pts)


def raster_lines(lines, shape, order=False):
    """8-connected raster of polylines (px); order=True also returns each line's cells in order."""
    m = np.zeros(shape, bool)
    seqs = []
    for ln in lines:
        seq = []
        for i in range(len(ln) - 1):
            n = int(max(np.abs(ln[i + 1] - ln[i]).max() * 2, 1))
            for t in np.linspace(0, 1, n + 1):
                y, x = ln[i] * (1 - t) + ln[i + 1] * t
                iy, ix = int(round(y)), int(round(x))
                if 0 <= iy < shape[0] and 0 <= ix < shape[1]:
                    m[iy, ix] = True
                    if not seq or seq[-1] != (iy, ix):
                        seq.append((iy, ix))
        seqs.append(seq)
    return (m, seqs) if order else m


def in_poly(lat, lon, poly):
    inside = np.zeros(lat.shape, bool)
    n = len(poly)
    for i in range(n):
        y1, x1 = poly[i]; y2, x2 = poly[(i + 1) % n]
        cond = ((y1 > lat) != (y2 > lat)) & (lon < (x2 - x1) * (lat - y1) / (y2 - y1 + 1e-12) + x1)
        inside ^= cond
    return inside


def edt_grad(w, body):
    dist = w.edt(body)
    ds = ndimage.gaussian_filter(dist, 6.0)
    gy, gx = np.gradient(-ds)          # toward the nearest coast
    return dist, gy, gx


def pick_cliffs(seglen, score, target_km, rng, forced=(), arc_km=(40.0, 200.0), gap_km=25.0, gshare=((50.0, 0.05), (250.0, 0.10))):
    """the v1 proposal's arc picker (km on the contour), with R106-4's graded patches."""
    n = len(seglen)
    taken = np.zeros(n, bool)
    arcs = []
    cum = np.concatenate([[0], np.cumsum(np.tile(seglen, 2))])

    def arc_len(i0, i1):
        if i1 < i0:
            i1 += n
        return cum[i1] - cum[i0]
    for (i0, i1, kind) in forced:
        idx = np.arange(i0, i1 + (n if i1 < i0 else 0) + 1) % n
        taken[idx] = True
        arcs.append(dict(i0=int(i0), i1=int(i1), km=float(arc_len(i0, i1)), kind=kind))
    total = sum(a["km"] for a in arcs)
    for c in np.argsort(-score):
        if total >= target_km or score[c] <= 0:
            break
        if taken[c]:
            continue
        L = min(float(rng.uniform(*arc_km)), target_km - total + 15.0)
        half = L / 2
        i0, acc = c, 0.0
        while acc < half and not taken[(i0 - 1) % n] and score[(i0 - 1) % n] > 0:
            i0 = (i0 - 1) % n; acc += seglen[i0]
        i1, acc2 = c, 0.0
        while acc2 < L - acc and not taken[(i1 + 1) % n] and score[(i1 + 1) % n] > 0:
            i1 = (i1 + 1) % n; acc2 += seglen[i1]
        al = arc_len(i0, i1)
        if al < arc_km[0] * 0.6:
            taken[np.arange(i0, i1 + (n if i1 < i0 else 0) + 1) % n] = True
            continue
        gp = int(round(gap_km))
        taken[np.arange(i0 - gp, i1 + (n if i1 < i0 else 0) + gp + 1) % n] = True
        arcs.append(dict(i0=int(i0), i1=int(i1), km=float(al), kind="proposed"))
        total += al
    for a in arcs:
        L = a["km"]
        share = 0.0
        for lo_, sh_ in gshare:
            if L >= lo_:
                share = sh_
        a["graded_share"] = share
        a["graded"] = []
        if share == 0:
            continue
        npatch = 1 if L < 250 else (2 if L < 600 else 3)
        each = share * L / npatch
        i0, i1 = a["i0"], a["i1"] + (n if a["i1"] < a["i0"] else 0)
        span = np.arange(i0, i1 + 1)
        for k in range(npatch):
            lo = int(len(span) * k / npatch); hi = int(len(span) * (k + 1) / npatch)
            s0 = int(rng.integers(lo, max(lo + 1, hi - max(2, int(each)))))
            acc = 0.0; j = s0
            while acc < each and j < len(span) - 1:
                acc += seglen[span[j] % n]; j += 1
            a["graded"].append([int(span[s0] % n), int(span[j] % n), round(acc, 1)])
    return arcs


def arc_index(n, i0, i1):
    return np.arange(i0, i1 + (n if i1 < i0 else 0) + 1) % n


# ------------------------------------------------------------------------------------------------ the coast treatment
def coast_profile(w, body, z_in, pts, seglen, arcs, hc_pts, C, cliff_ramp_km, end_taper_km):
    """cliff arcs (a cliff top Hc at the coast cell, the surface easing from Hc to the inland plan over cliff_ramp_km)
    and the graded coast (the inland plan x smoothstep(D / w_g), w_g = clip(z / 28 m per km, 4, 25) km) blended by the
    cliff weight of each land cell's nearest coast cell (smoothed along the coast over end_taper_km)."""
    n = len(pts)
    cw_pt = np.zeros(n); hc_pt = np.zeros(n); gr_pt = np.zeros(n, bool)
    for a, hcs in zip(arcs, hc_pts):
        idx = arc_index(n, a["i0"], a["i1"])
        cw_pt[idx] = 1.0; hc_pt[idx] = hcs
        for g0, g1, _ in a["graded"]:
            gi = arc_index(n, g0, g1)
            cw_pt[gi] = 0.0; gr_pt[gi] = True
    water = ~body
    coast = body & ndimage.binary_dilation(water, S4)
    # the contour points' values to the coast cells (nearest contour point), smoothed along the coast
    P = np.zeros(body.shape, bool); P[pts[:, 0], pts[:, 1]] = True
    dP, (iy, ix) = ndimage.distance_transform_edt(~P, return_indices=True)
    pid = -np.ones(body.shape, np.int64); pid[pts[:, 0], pts[:, 1]] = np.arange(n)
    cw_c = np.zeros(body.shape); hc_c = np.zeros(body.shape); gr_c = np.zeros(body.shape, bool)
    cy_, cx_ = np.nonzero(coast)
    pk = pid[iy[cy_, cx_], ix[cy_, cx_]]
    ok = (pk >= 0) & (dP[cy_, cx_] <= 3.0)       # inner shores (an enclosed inlet) take no arc of the outer coast
    cw_c[cy_[ok], cx_[ok]] = cw_pt[pk[ok]]; hc_c[cy_[ok], cx_[ok]] = hc_pt[pk[ok]]; gr_c[cy_[ok], cx_[ok]] = gr_pt[pk[ok]]
    sg = (end_taper_km / w.dy, end_taper_km / w.dx)
    den = ndimage.gaussian_filter(coast.astype(np.float64), sg)
    cw_s = np.where(coast, ndimage.gaussian_filter(cw_c * coast, sg) / np.maximum(den, 1e-9), 0.0)
    hnum = ndimage.gaussian_filter(hc_c * cw_c * coast, sg)
    hden = ndimage.gaussian_filter(cw_c * coast, sg)
    hc_s = np.where(coast & (hden > 1e-6), hnum / np.maximum(hden, 1e-9), 0.0)
    # to every land cell: its nearest coast cell's values
    D = w.edt(body)
    _, (jy, jx) = ndimage.distance_transform_edt(~coast, sampling=(w.dy, w.dx), return_indices=True)
    cwL = np.where(body, cw_s[jy, jx], 0.0); hcL = np.where(body, hc_s[jy, jx], 0.0)
    wg = np.clip(np.maximum(z_in, 1.0) / 28.0, 4.0, 25.0)
    z_gr = z_in * smoothstep(D / wg)
    rise = smoothstep(np.maximum(D - 1.0, 0.0) / cliff_ramp_km)
    z_cl = hcL + (z_in - hcL) * rise
    z = np.where(body, (1.0 - cwL) * z_gr + cwL * z_cl, 0.0)
    z = np.where(body, np.maximum(z, 1.0), 0.0)
    cliff = np.zeros(body.shape, np.uint8)
    cliff[coast & (cw_c > 0.5)] = 1
    cliff[coast & gr_c] = 2
    return z, D, cwL, np.where(coast, hc_s, 0.0).astype(np.float32), cliff, coast


# ------------------------------------------------------------------------------------------------ the islands
def plains_m(D, cfg):
    return (cfg["a_m"] + cfg["b_m"] * (1.0 - np.exp(-D / cfg["L_km"]))) * smoothstep(D / cfg["coast_taper_km"])


def titha(fr, w, body, lobe_m, sp, cfg, keys, out):
    rng = SS.rng(cfg["seed"], cfg["seed_key"], "W-ISL-01", "layout")
    main = body & ~lobe_m
    lobe = body & lobe_m
    sy, sx = w.rc(*sp["summit_latlon"])
    r = w.dist_from(sy, sx)
    th = w.ang_from(sy, sx)
    D = w.edt(body)
    poly = [tuple(p) for p in sp["plateau_boundary_B"]] + [tuple(p) for p in sp["plateau_poly_close"]]
    plateau = main & in_poly(w.LA, w.LO, poly)
    d_plat, (py_, px_) = w.edt(~plateau, indices=True)
    ramp = main & ~plateau & (d_plat <= sp["ramp_km"])
    plains = main & ~plateau & ~ramp
    R_SH, R_HILL, R_CAL = sp["shield_r_km"], sp["hill_outer_km"], sp["caldera_r_km"]
    n60 = noise(fr, w, 60.0, keys + ("hill_ring",), 2)
    wob = (1.0 + 0.16 * np.sin(2 * th + rng.uniform(0, 6.28)) + 0.12 * np.sin(3 * th + rng.uniform(0, 6.28))
           + 0.08 * np.sin(5 * th + rng.uniform(0, 6.28)) + 0.10 * n60)
    wsh = 1.0 + sp["shield_wobble"] * (np.sin(3 * th + rng.uniform(0, 6.28)) * 0.6 + np.sin(5 * th + rng.uniform(0, 6.28)) * 0.4)
    reff = r / wsh
    hills = plateau & (r < R_HILL * wob)
    shield = main & (reff < R_SH)
    caldera = main & (r < R_CAL)
    zone = np.zeros(body.shape, np.uint8)
    zone[plains] = 15; zone[lobe] = 16; zone[ramp] = 14; zone[plateau] = 13; zone[hills] = 12; zone[shield] = 10; zone[caldera] = 11
    # ---- the plan surface
    P = plains_m(D, cfg["plains"])
    nZp = noise(fr, w, 60.0, keys + ("plateau_var",), 2)
    kn = sp.get("plateau_var_knee")            # v3: the soft clip (v1/v2: a hard clip at +-1.5 sd -> flat floors and tops)
    Zp = sp["plateau_m"] + sp["plateau_var_m"] * (np.clip(nZp, -1.5, 1.5) if kn is None else soft_clip(nZp, float(kn), 1.5))
    z = np.where(plains | lobe, P, 0.0)
    # the north lobe's low central rise (to ~350 m)
    if lobe.any():
        ly, lx = np.nonzero(lobe)
        lr = np.sqrt(float(w.area[lobe].sum()) / np.pi)
        dl = w.dist_from(float(ly.mean()), float(lx.mean()))
        z = np.where(lobe, P + sp["lobe_rise_m"] * np.exp(-(dl / (0.55 * lr)) ** 2) * smoothstep(D / 25.0), z)
    # the plateau and its graded edge into the plains
    zp_edge = Zp[py_, px_]
    z = np.where(plateau, Zp, z)
    z = np.where(ramp, P + (zp_edge - P) * (1.0 - smoothstep(d_plat / sp["ramp_km"])), z)
    # the hill ring: 650-1,100 m (500 + 150-600), higher toward the shield, faded in over 15 km at its outer edge
    hn = 0.55 * noise(fr, w, 22.0, keys + ("hills", 22), 2) + 0.30 * noise(fr, w, 11.0, keys + ("hills", 11), 2) + 0.15 * noise(fr, w, 5.0, keys + ("hills", 5), 2)
    q = unit01(hn, hills)
    wr = np.clip(0.55 + 0.45 * (1.0 - (r - R_SH) / np.maximum(R_HILL * wob - R_SH, 1.0)), 0.55, 1.0)
    h = (sp["hill_m"][0] - sp["plateau_m"]) + ((sp["hill_m"][1] - sp["plateau_m"]) - (sp["hill_m"][0] - sp["plateau_m"])) * q * wr
    hb = smoothstep((R_HILL * wob - r) / 15.0)
    z = np.where(hills, Zp + hb * h, z)
    # parasitic cones in the ring
    cone = np.zeros(body.shape, np.uint16)
    hy, hx = np.nonzero(hills & (r > R_SH + 8))
    placed = []
    tries = 0
    while len(placed) < sp["cones"] and tries < 20 * sp["cones"] and hy.size:
        tries += 1
        k = int(rng.integers(hy.size))
        cy0, cx0 = float(hy[k]), float(hx[k])
        if any(np.hypot((cy0 - a_) * w.dy, (cx0 - b_) * w.dx) < 12.0 for a_, b_, _, _ in placed):
            continue
        rc_ = float(rng.uniform(*sp["cone_r_km"])); hc_ = float(rng.uniform(*sp["cone_h_m"]))
        placed.append((cy0, cx0, rc_, hc_))
        a0, a1 = int(max(0, cy0 - rc_ - 2)), int(min(w.h, cy0 + rc_ + 3)); b0, b1 = int(max(0, cx0 - rc_ / w.dx - 2)), int(min(w.w, cx0 + rc_ / w.dx + 3))
        dd = np.hypot((np.arange(a0, a1)[:, None] - cy0) * w.dy, (np.arange(b0, b1)[None, :] - cx0) * w.dx)
        add = hc_ * np.clip(1.0 - dd / rc_, 0.0, 1.0) ** 1.5
        sub = z[a0:a1, b0:b1]
        sub += np.where(hills[a0:a1, b0:b1], (add * hb[a0:a1, b0:b1] if sp.get("cone_edge_fade") else add), 0.0)   # v3: the edge fade
        cone[a0:a1, b0:b1][add > 1.0] = len(placed)
    # ---- the shield: a concave profile (5 deg at the summit, 2.4 deg at the toe), the 6,500 m datum at the rim
    toe = sp["toe_m"] + sp["toe_var_m"] * np.clip(noise(fr, w, 30.0, keys + ("toe",), 2), -1.5, 1.5)
    Lsh = R_SH - R_CAL
    kap = sp["slope_ratio_toe_to_summit"]
    s_top = 2.0 * (sp["summit_m"] - toe) / ((1.0 + kap) * Lsh)
    s_toe = kap * s_top
    rho = np.clip((reff - R_CAL) / Lsh, 0.0, None)
    prof = np.where(rho <= 1.0, sp["summit_m"] - Lsh * (s_top * rho + (s_toe - s_top) * rho ** 2 / 2.0),
                    toe - s_toe * (reff - R_SH))       # beyond the toe: the toe slope continues (lava aprons over the hills)
    # young flow texture: radially elongated noise (25 km down-flank, 4 km across at r = 45 km)
    flow = np.zeros(r.shape)
    for (nth, nr, dr_km, wt) in ((96, 8, 20.0, 0.6), (192, 16, 8.0, 0.4)):   # 3 km / 1.5 km across at r = 45 km; 20 / 8 km down-flank
        lat_g = SS.rng(cfg["seed"], cfg["seed_key"], "W-ISL-01", "flow_lattice", nth).standard_normal((nr + 4, nth))
        up = np.concatenate([lat_g, lat_g, lat_g], axis=1)
        tt = (th % (2 * np.pi)) / (2 * np.pi) * nth + nth
        rr_ = np.clip(r / dr_km, 0, nr + 2)
        f1 = ndimage.map_coordinates(up, [rr_.ravel(), tt.ravel()], order=3, mode="nearest").reshape(r.shape)
        flow += wt * f1 / max(float(f1[shield].std()), 1e-6) if shield.any() else wt * f1
    prof = prof + sp["flow_texture_m"] * (0.3 + 0.7 * np.clip(rho, 0, 1)) * np.clip(flow, -2.5, 2.5)
    # satellite (parasitic) cones on the flanks -- Mauna Kea carries ~300 at 1-2 km; here the larger ones that 1 km resolves
    sat = []
    sy_, sx_ = np.nonzero(main & (rho > 0.15) & (rho < 0.95))
    tries = 0
    while len(sat) < sp.get("shield_cones", 0) and tries < 30 * max(1, sp.get("shield_cones", 0)) and sy_.size:
        tries += 1
        k_ = int(rng.integers(sy_.size))
        cy0, cx0 = float(sy_[k_]), float(sx_[k_])
        if any(np.hypot((cy0 - a_) * w.dy, (cx0 - b_) * w.dx) < 8.0 for a_, b_ in sat):
            continue
        sat.append((cy0, cx0))
        rc_ = float(rng.uniform(*sp["shield_cone_r_km"])); hc_ = float(rng.uniform(*sp["shield_cone_h_m"]))
        a0, a1 = int(max(0, cy0 - rc_ - 2)), int(min(w.h, cy0 + rc_ + 3)); b0, b1 = int(max(0, cx0 - rc_ / w.dx - 2)), int(min(w.w, cx0 + rc_ / w.dx + 3))
        dd = np.hypot((np.arange(a0, a1)[:, None] - cy0) * w.dy, (np.arange(b0, b1)[None, :] - cx0) * w.dx)
        prof[a0:a1, b0:b1] += hc_ * np.clip(1.0 - dd / rc_, 0.0, 1.0) ** 1.3
    # 20 young radial gullies (deeper on the wet side)
    gul = np.zeros(body.shape)
    gmask = np.zeros(body.shape, bool)
    th_wet = {"E": 0.0, "N": -np.pi / 2, "S": np.pi / 2, "W": np.pi}[sp["wet_quadrant"]]
    for k in range(sp["gullies"]):
        a = 2 * np.pi * k / sp["gullies"] + rng.uniform(-0.08, 0.08)
        ph = rng.uniform(0, 6.28)
        dg = sp["gully_depth_m"][0] + (sp["gully_depth_m"][1] - sp["gully_depth_m"][0]) * max(0.0, np.cos(a - th_wet))
        ac = a + 0.05 * np.sin(r / 15.0 + ph)                      # a gently wandering course
        dth = np.angle(np.exp(1j * (th - ac)))
        nperp = np.abs(dth) * np.maximum(r, 1e-3)
        on = (rho > 0.08) & (rho < 0.97) & (np.abs(dth) < 0.5)
        dep = dg * np.sin(np.pi * np.clip((rho - 0.08) / 0.89, 0, 1)) ** 0.8
        cut = np.where(on, dep * np.clip(1.0 - nperp / sp["gully_halfwidth_km"], 0.0, 1.0), 0.0)
        gul = np.maximum(gul, cut)
        gmask |= on & (nperp < 0.5)
    prof = prof - gul
    # the caldera: rim 6,350-6,500 (a seeded drop, 0 at one bearing: the summit), floor 170 m below the summit
    fth = noise(fr, w, 4.0, keys + ("rim",), 2)
    ring = (r > R_CAL - 0.6) & (r < R_CAL + 0.6)
    fr_ = fth[ring] if ring.any() else np.zeros(1)
    drop = sp["rim_drop_m"][1] * (fth - fr_.min()) / max(float(fr_.max() - fr_.min()), 1e-6)
    drop = np.clip(drop, 0.0, sp["rim_drop_m"][1])
    rim_r = R_CAL - 0.1
    zc = np.where(r <= rim_r - 0.8, sp["summit_m"] - sp["caldera_floor_below_m"],
                  sp["summit_m"] - drop - (sp["caldera_floor_below_m"] - drop) * np.clip((rim_r - r) / 0.8, 0.0, 1.0))
    prof = np.where(r <= rim_r, zc, np.minimum(prof - drop * np.exp(-np.maximum(r - rim_r, 0.0) / 3.0), sp["summit_m"] - 1.0))
    sh_zone = shield | caldera | (main & (reff < R_SH + 25.0) & (prof > z))
    z = np.where(sh_zone, np.maximum(prof, np.where(reff >= R_SH, z, -np.inf)), z)
    # v2 R111 (ADQ-160): the second, older shield and the rift zones on the merged plan, before the summit datum
    r111_out = r111(fr, w, main, z, zone, D, sp, cfg, keys) if (sp.get("second_shield") or sp.get("rifts")) else None
    if r111_out is not None:
        z, zone = r111_out["z"], r111_out["zone"]
    # the summit datum: exactly one cell at 6,500 m (on the rim at the zero-drop bearing), every other cell below it
    near = main & (r <= R_CAL + 1.5)
    cand = np.where(near, z, -np.inf)
    ky, kx = np.unravel_index(int(np.argmax(cand)), cand.shape)
    z = np.where(main, np.minimum(z, sp["summit_m"] - 0.5), z)
    z[ky, kx] = sp["summit_m"]
    held = main & (r <= sp["held_r_km"])
    if r111_out is not None:
        held = held | r111_out["pits"]                      # v2: the pit craters held, as the caldera
    # ---- the coast: the authored south tip (the plateau edge, 450-650 m) + the proposed E-coast arcs to R96's 20%
    ck = cfg["coast"]
    pts = trace_outer(body)
    seg = contour_km(pts, w)
    n = len(pts)
    i_s = int(np.argmax(pts[:, 0]))
    dS = np.hypot((pts[:, 0] - pts[i_s, 0]) * w.dy, (pts[:, 1] - pts[i_s, 1]) * w.dx)
    tip = dS <= sp["south_tip_km"]
    i0 = i_s
    while tip[(i0 - 1) % n] and (i_s - i0) % n < n - 1:
        i0 = (i0 - 1) % n
    i1 = i_s
    while tip[(i1 + 1) % n] and (i1 - i_s) % n < n - 1:
        i1 = (i1 + 1) % n
    plat_lat = w.LA[pts[:, 0], pts[:, 1]]; plat_lon = w.LO[pts[:, 0], pts[:, 1]]
    nb = ndimage.maximum_filter(np.isin(zone, (12, 13)).astype(np.uint8), size=7)[pts[:, 0], pts[:, 1]] > 0
    pz = sp["proposed_cliff_zone"]
    score = np.where(nb & (plat_lon >= pz["lon_min"]) & (plat_lat < pz["lat_max"]), 1.0 + rng.random(n) * 0.2, -1.0)
    arcs = pick_cliffs(seg, score, ck["cliff_share"] * float(seg.sum()), rng, forced=[(i0, i1, "authored")],
                       arc_km=(60.0, 330.0), gap_km=ck["gap_km"], gshare=tuple(tuple(v) for v in ck["graded_share_by_length_km"]))
    n40 = noise(fr, w, 40.0, keys + ("cliff_h",), 2)
    hc_pts = []
    for a in arcs:
        idx = arc_index(n, a["i0"], a["i1"])
        if a["kind"] == "authored":
            lo_, hi_ = sp["south_tip_cliff_m"]
            hcs = np.clip(z[pts[idx, 0], pts[idx, 1]] + 0.0, lo_, hi_)
            # the plateau level at the tip, read 6 km inland (the coast cell itself is at the shore)
            ins = np.clip(ndimage.maximum_filter(np.where(plateau | hills, z, 0.0), size=13)[pts[idx, 0], pts[idx, 1]], lo_, hi_)
            hcs = ins
        else:
            lo_, hi_ = ck["cliff_m"]
            base = float(rng.uniform(lo_, hi_))
            hcs = np.clip(base * (1.0 + 0.15 * np.clip(n40[pts[idx, 0], pts[idx, 1]], -2, 2)), lo_, hi_)
        hcs = np.minimum(hcs, ck["cliff_cap_m"])
        hc_pts.append(hcs)
        a["hc_m_min_mean_max"] = [round(float(hcs.min()), 1), round(float(hcs.mean()), 1), round(float(hcs.max()), 1)]
        a["graded_km"] = round(float(sum(g_[2] for g_ in a["graded"])), 1)
    zf, Dk, cwL, hc_c, cliff, coast = coast_profile(w, body, z, pts, seg, arcs, hc_pts, None, ck["cliff_ramp_km"], ck["end_taper_km"])
    zf = np.where(held, z, zf)
    zf[ky, kx] = sp["summit_m"]
    drain_rep = None
    if sp.get("plan_drain"):                     # v3: the plateau family's large closed basins filled to their spill
        zf, drain_rep = plan_drain(w, zf, body, zone, held, sp["plan_drain"])
        assert float(zf[ky, kx]) == sp["summit_m"] and int((zf >= sp["summit_m"] - 1e-6).sum()) == 1, "the drain touched the datum"
    lines = np.zeros(body.shape, np.uint8); lines[gmask & body] |= LINE_GULLY
    if r111_out is not None:                                  # v2: the rift crests, the second shield's gullies, its and the rifts' cones
        lines[r111_out["rift_line"] & body] |= LINE_RIFT
        lines[r111_out["gully2"] & body] |= LINE_GULLY
        cone = np.where(r111_out["cone"] > 0, r111_out["cone"], cone).astype(np.uint16)
    out.update(zone=zone, z=zf, dcoast=Dk, cliff_w=cwL, cliff_h=hc_c, cliff=cliff, lines=lines, held=held, cone=cone,
               sub=np.where(lobe, 11, 0).astype(np.uint8))
    info = dict(summit_rc_frame=[int(ky + w.y0), int(kx + w.x0)], summit_latlon=[round(float(w.LA[ky, kx]), 4), round(float(w.LO[ky, kx]), 4)],
                summit_m=float(zf[ky, kx]), summit_unique=bool((zf >= sp["summit_m"] - 1e-6).sum() == 1),
                held_px=int(held.sum()), cones=len(placed), toe_m_p10_p50_p90=[round(float(np.percentile(toe[shield], q_)), 1) for q_ in (10, 50, 90)],
                shield_slope_deg_summit_toe=[round(float(np.degrees(np.arctan(np.median(s_top[shield]) / 1000.0))), 2), round(float(np.degrees(np.arctan(np.median(s_toe[shield]) / 1000.0))), 2)])
    if r111_out is not None:
        info["r111"] = r111_measure(w, zf, main, held, r111_out, (ky, kx), sp)
    if drain_rep is not None:
        info["plan_drain"] = drain_rep
    return info, pts, seg, arcs


def soft_max(a, b, k):
    """v2 (R111): the polynomial smooth maximum: max(a, b) where |a - b| >= k, at most k / 4 above it where a == b."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return a * (1.0 - h) + b * h + k * h * (1.0 - h)


def cone_add(z, mask, cy, cx, rk, hk, w, expo=1.3):
    """v2 (R111): add a cone (radius rk km, height hk m) centred at window cell (cy, cx) on the mask; returns its slice and add."""
    a0, a1 = int(max(0, cy - rk / w.dy - 2)), int(min(w.h, cy + rk / w.dy + 3))
    b0, b1 = int(max(0, cx - rk / w.dx - 2)), int(min(w.w, cx + rk / w.dx + 3))
    dd = np.hypot((np.arange(a0, a1)[:, None] - cy) * w.dy, (np.arange(b0, b1)[None, :] - cx) * w.dx)
    add = np.where(mask[a0:a1, b0:b1], hk * np.clip(1.0 - dd / rk, 0.0, 1.0) ** expo, 0.0)
    z[a0:a1, b0:b1] += add
    return (slice(a0, a1), slice(b0, b1)), add


def r111(fr, w, main, z, zone, D, sp, cfg, keys):
    """v2 (R111 / ADQ-160): Titha's second, older shield (with the ridgeline's col) and its rift zones, on the merged plan
    (the main shield, the hills, the plateau) before the summit datum is set. Its own seeded stream (key "r111")."""
    from scipy.spatial import cKDTree
    rng = SS.rng(cfg["seed"], cfg["seed_key"], "W-ISL-01", "r111")
    z = z.astype(np.float64).copy(); zone = zone.copy()
    sy, sx = w.rc(*sp["summit_latlon"])
    cone = np.zeros(z.shape, np.uint16)
    pits = np.zeros(z.shape, bool); rift_line = np.zeros(z.shape, bool); gully2 = np.zeros(z.shape, bool)
    th_wet = {"E": 0.0, "N": -np.pi / 2, "S": np.pi / 2, "W": np.pi}[sp["wet_quadrant"]]
    rep = dict(second_shield=None, rifts=[])
    c2 = None
    ss = sp.get("second_shield")
    if ss:
        az = np.radians(ss["azimuth_deg"])
        cy2 = sy - ss["distance_km"] * np.cos(az) / w.dy
        cx2 = sx + ss["distance_km"] * np.sin(az) / w.dx
        r2 = w.dist_from(cy2, cx2); th2 = w.ang_from(cy2, cx2)
        R2, RC2 = ss["r_km"], ss["summit_flat_km"]
        wob = 1.0 + ss["wobble"] * (0.6 * np.sin(3 * th2 + rng.uniform(0, 6.28)) + 0.4 * np.sin(5 * th2 + rng.uniform(0, 6.28)))
        re2 = r2 / wob
        L2 = R2 - RC2
        kap = ss["slope_ratio_toe_to_summit"]
        s_top = 2.0 * (ss["summit_m"] - ss["toe_m"]) / ((1.0 + kap) * L2)
        s_toe = kap * s_top
        rho2 = np.clip((re2 - RC2) / L2, 0.0, None)
        p2 = np.where(rho2 <= 1.0, ss["summit_m"] - L2 * (s_top * rho2 + (s_toe - s_top) * rho2 ** 2 / 2.0), ss["toe_m"] - s_toe * (re2 - R2))
        # an older surface: a weaker flow texture, radial gullies deeper on the wet side (Mauna Kea's Hamakua gulches)
        p2 = p2 + ss["texture_m"] * np.clip(noise(fr, w, 6.0, keys + ("r111", "texture2"), 2), -2.5, 2.5) * np.clip(rho2, 0.0, 1.0)
        gul = np.zeros(z.shape)
        for k in range(ss["gullies"]):
            a = 2 * np.pi * k / ss["gullies"] + rng.uniform(-0.1, 0.1)
            ph = rng.uniform(0, 6.28)
            dg = ss["gully_depth_m"][0] + (ss["gully_depth_m"][1] - ss["gully_depth_m"][0]) * max(0.0, np.cos(a - th_wet))
            ac = a + 0.06 * np.sin(r2 / 12.0 + ph)
            dth = np.angle(np.exp(1j * (th2 - ac)))
            nperp = np.abs(dth) * np.maximum(r2, 1e-3)
            on = (rho2 > 0.12) & (rho2 < 0.97) & (np.abs(dth) < 0.5)
            dep = dg * np.sin(np.pi * np.clip((rho2 - 0.12) / 0.85, 0, 1)) ** 0.8
            gul = np.maximum(gul, np.where(on, dep * np.clip(1.0 - nperp / ss["gully_halfwidth_km"], 0.0, 1.0), 0.0))
            gully2 |= on & (nperp < 0.5)
        p2 = p2 - gul
        # the merge: the younger shield's lavas bank against the older one -- a smooth maximum, a broad col
        near2 = main & (re2 < R2 + 30.0) & (zone != 11)
        zb = z.copy()
        z = np.where(near2, soft_max(z, p2, ss["blend_m"]), z)
        own = near2 & (p2 >= zb) & (re2 < R2 + 10.0)
        zone[own] = 17
        gully2 &= own
        # postshield cinder cones on its summit region (one on the summit itself)
        placed = [(cy2, cx2, float(ss["summit_cone_r_km"]), float(ss["summit_cone_m"]))]
        sl_, add_ = cone_add(z, main, cy2, cx2, placed[0][2], placed[0][3], w)
        cone[sl_][add_ > 1.0] = 2001
        cy_, cx_ = np.nonzero(main & (re2 < ss["cone_zone_frac"] * R2))
        tries = 0
        while len(placed) < ss["cones"] and tries < 40 * ss["cones"] and cy_.size:
            tries += 1
            k_ = int(rng.integers(cy_.size))
            cy0, cx0 = float(cy_[k_]), float(cx_[k_])
            if any(np.hypot((cy0 - a_) * w.dy, (cx0 - b_) * w.dx) < 5.0 for a_, b_, _, _ in placed):
                continue
            rc_ = float(rng.uniform(*ss["cone_r_km"])); hc_ = float(rng.uniform(*ss["cone_h_m"]))
            placed.append((cy0, cx0, rc_, hc_))
            sl_, add_ = cone_add(z, main, cy0, cx0, rc_, hc_, w)
            cone[sl_][add_ > 1.0] = 2000 + len(placed)
        c2 = (cy2, cx2)
        rep["second_shield"] = dict(design=dict(azimuth_deg=ss["azimuth_deg"], distance_km=ss["distance_km"], r_km=R2, summit_m=ss["summit_m"],
                                                toe_m=ss["toe_m"], blend_m=ss["blend_m"]),
                                    centre_rc_window=[round(cy2, 2), round(cx2, 2)], zone17_px=int(own.sum()), cones=len(placed),
                                    cone_h_m=[round(p_[3], 1) for p_ in placed], slope_deg_summit_toe=[round(float(np.degrees(np.arctan(s_top / 1000.0))), 2),
                                                                                                       round(float(np.degrees(np.arctan(s_toe / 1000.0))), 2)])
    # ---- the rift zones
    for i_r, rf in enumerate(sp.get("rifts", [])):
        L = float(rf["length_km"])
        s = np.arange(0.0, L + 0.25, 0.5)
        az = np.radians(rf["azimuth_deg"][0] + (rf["azimuth_deg"][1] - rf["azimuth_deg"][0]) * s / L)
        lam = float(rng.uniform(25.0, 45.0)); ph = float(rng.uniform(0, 6.28))
        wander = rf["wander_km"] * np.sin(2 * np.pi * s / lam + ph) * smoothstep(s / 15.0)
        north = np.concatenate([[0.0], np.cumsum(np.cos(az[1:]) * 0.5)]) - wander * np.sin(az)
        east = np.concatenate([[0.0], np.cumsum(np.sin(az[1:]) * 0.5)]) + wander * np.cos(az)
        ay = sy - north / w.dy; ax = sx + east / w.dx
        rise = smoothstep((s - rf["start_km"]) / rf["rise_km"])
        fall = 1.0 - smoothstep((s - (L - rf["taper_km"])) / rf["taper_km"])
        l1, l2 = float(rng.uniform(18.0, 30.0)), float(rng.uniform(7.0, 12.0))
        var = 1.0 + 0.12 * np.sin(2 * np.pi * s / l1 + rng.uniform(0, 6.28)) + 0.08 * np.sin(2 * np.pi * s / l2 + rng.uniform(0, 6.28))
        A = rf["ridge_m"] * rise * fall * var
        hw = float(rf["halfwidth_km"])
        reach = 3.0 * hw
        y0_, y1_ = int(max(0, ay.min() - reach / w.dy - 2)), int(min(w.h, ay.max() + reach / w.dy + 3))
        x0_, x1_ = int(max(0, ax.min() - reach / w.dx - 2)), int(min(w.w, ax.max() + reach / w.dx + 3))
        tree = cKDTree(np.c_[ay * w.dy, ax * w.dx])
        YY, XX = np.mgrid[y0_:y1_, x0_:x1_]
        dist, idx = tree.query(np.c_[YY.ravel() * w.dy, XX.ravel() * w.dx], distance_upper_bound=reach)
        dist = dist.reshape(YY.shape); idx = idx.reshape(YY.shape)
        ok = np.isfinite(dist)
        idx_ = np.where(ok, idx, 0)
        allowed = (main & ~np.isin(zone, (11, 14, 15, 16)))[y0_:y1_, x0_:x1_] * smoothstep(D[y0_:y1_, x0_:x1_] / 15.0)
        add = np.where(ok, A[idx_] * np.exp(-(np.where(ok, dist, 0.0) / hw) ** 2), 0.0) * allowed
        z[y0_:y1_, x0_:x1_] += add
        zsub = zone[y0_:y1_, x0_:x1_]
        beyond = (add > 40.0) & np.isin(zsub, (12, 13))
        zsub[beyond] = 18
        crest = ok & (np.where(ok, dist, 9.0) < 0.6) & (A[idx_] > 0.25 * rf["ridge_m"]) & (allowed > 0.5)
        rift_line[y0_:y1_, x0_:x1_] |= crest
        allowed_full = np.zeros(z.shape, bool); allowed_full[y0_:y1_, x0_:x1_] = allowed > 0.5
        # cones along the crest (one large: Pu'u 'O'o's 255 m), then pit craters between them
        cones_ = []
        sc = rf["start_km"] + float(rng.uniform(1.0, 4.0))
        big = int(rng.integers(max(1, int((L - rf["start_km"]) / np.mean(rf["cone_spacing_km"]))) )) if L > rf["start_km"] else 0
        while sc < L - 0.5 * rf["taper_km"]:
            j = int(round(sc / 0.5))
            off = float(rng.uniform(-1.2, 1.2))
            cy0 = ay[j] + off * np.sin(az[j]) / w.dy; cx0 = ax[j] + off * np.cos(az[j]) / w.dx
            rc_ = float(rng.uniform(*rf["cone_r_km"])); hc_ = float(rng.uniform(*rf["cone_h_m"]))
            if len(cones_) == big:
                hc_ = float(rf["big_cone_m"]); rc_ = float(rf["cone_r_km"][1])
            if 0 <= cy0 < w.h and 0 <= cx0 < w.w and allowed_full[int(round(cy0)), int(round(cx0))]:
                cones_.append((sc, cy0, cx0, rc_, hc_))
                sl_, add_ = cone_add(z, allowed_full, cy0, cx0, rc_, hc_, w)
                cone[sl_][add_ > 1.0] = 1000 + 100 * i_r + len(cones_)
            sc += float(rng.uniform(*rf["cone_spacing_km"]))
        pits_ = []
        tries = 0
        while len(pits_) < rf["pits"] and tries < 60 * max(1, rf["pits"]):
            tries += 1
            sp_ = float(rng.uniform(rf["start_km"] + 6.0, L - 0.6 * rf["taper_km"]))
            if any(abs(sp_ - q_[0]) < 8.0 for q_ in pits_) or any(abs(sp_ - c_[0]) < 3.0 for c_ in cones_):
                continue
            j = int(round(sp_ / 0.5))
            cy0, cx0 = float(ay[j]), float(ax[j])
            iy, ix = int(round(cy0)), int(round(cx0))
            if not (0 <= iy < w.h and 0 <= ix < w.w and allowed_full[iy, ix]):
                continue
            rp = float(rng.uniform(*rf["pit_r_km"])); dp = float(rng.uniform(*rf["pit_depth_m"]))
            a0, a1 = int(max(0, cy0 - rp / w.dy - 2)), int(min(w.h, cy0 + rp / w.dy + 3))
            b0, b1 = int(max(0, cx0 - rp / w.dx - 2)), int(min(w.w, cx0 + rp / w.dx + 3))
            dd = np.hypot((np.arange(a0, a1)[:, None] - cy0) * w.dy, (np.arange(b0, b1)[None, :] - cx0) * w.dx)
            ring_ = (dd > rp) & (dd <= rp + 1.0) & main[a0:a1, b0:b1]
            # the floor dp below the LOWEST rim cell: on a crest falling 40-85 m/km a pit cut below its centre stays open downhill
            lvl = float(z[a0:a1, b0:b1][ring_].min()) if ring_.any() else float(z[iy, ix])
            tgt = lvl - dp * np.clip((rp - dd) / (0.4 * rp), 0.0, 1.0)
            inside = (dd <= rp) & main[a0:a1, b0:b1]
            z[a0:a1, b0:b1] = np.where(inside, np.minimum(z[a0:a1, b0:b1], tgt), z[a0:a1, b0:b1])
            pits[a0:a1, b0:b1] |= inside
            pits_.append((sp_, cy0, cx0, rp, dp, lvl))
        rep["rifts"].append(dict(name=rf["name"], design=dict(azimuth_deg=rf["azimuth_deg"], length_km=L, ridge_m=rf["ridge_m"], halfwidth_km=hw,
                                                              fwhm_km=round(2.0 * hw * np.sqrt(np.log(2.0)), 1)),
                                 crest_end_rc_window=[round(float(ay[-1]), 1), round(float(ax[-1]), 1)],
                                 ridge_add_m_max=round(float(add.max()), 1), zone18_px=int(beyond.sum()), crest_px=int(crest.sum()),
                                 cones=len(cones_), cone_h_m=[round(c_[4], 1) for c_ in cones_], cone_s_km=[round(c_[0], 1) for c_ in cones_],
                                 pits=len(pits_), pit_r_km=[round(p_[3], 2) for p_ in pits_], pit_depth_m=[round(p_[4], 1) for p_ in pits_],
                                 pit_s_km=[round(p_[0], 1) for p_ in pits_],
                                 _axis=(ay, ax, az)))
    return dict(z=z, zone=zone, pits=pits, rift_line=rift_line, gully2=gully2, cone=cone, c2=c2, report=rep)


def r111_measure(w, zf, main, held, ro, summit_rc, sp):
    """v2 (R111): the realized numbers on the final plan: the second summit; the col between the two summits (the highest
    level at which they are still joined on the main body); each rift's ridge relief (the crest against the flanks 10 km to
    either side along the arc at fixed distance from the summit -- the ETOPO measure the spec cites) and its width at half
    relief, at 10 km steps; the pits' depth below their rims."""
    rep = {k_: v_ for k_, v_ in ro["report"].items() if k_ != "rifts"}
    rep["rifts"] = [{k_: v_ for k_, v_ in r_.items() if k_ != "_axis"} for r_ in ro["report"]["rifts"]]
    ky, kx = summit_rc
    sy, sx = w.rc(*sp["summit_latlon"])
    if ro["c2"] is not None:
        cy2, cx2 = ro["c2"]
        r2 = w.dist_from(cy2, cx2)
        m2 = main & (r2 < 6.0)
        k2 = np.unravel_index(int(np.argmax(np.where(m2, zf, -np.inf))), zf.shape)
        lo_, hi_ = 0.0, float(zf[k2])
        for _ in range(40):
            t = 0.5 * (lo_ + hi_)
            lab, _n = ndimage.label(main & (zf >= t), S8)
            if lab[ky, kx] > 0 and lab[ky, kx] == lab[k2]:
                lo_ = t
            else:
                hi_ = t
        lab_a, _n = ndimage.label(main & (zf >= hi_), S8)
        A_ = ndimage.binary_dilation(lab_a == lab_a[ky, kx], S8); B_ = ndimage.binary_dilation(lab_a == lab_a[k2], S8)
        cand = A_ & B_ & main & (zf >= lo_ - 0.01)
        cyx = np.argwhere(cand)
        col_rc = [int(cyx[0][0] + w.y0), int(cyx[0][1] + w.x0)] if cyx.size else None
        d12 = float(np.hypot((k2[0] - ky) * w.dy, (k2[1] - kx) * w.dx))
        dcol = float(np.hypot((cyx[0][0] - ky) * w.dy, (cyx[0][1] - kx) * w.dx)) if cyx.size else None
        rep["second_shield"].update(summit_m=round(float(zf[k2]), 1), summit_rc_frame=[int(k2[0] + w.y0), int(k2[1] + w.x0)],
                                    summit_latlon=[round(float(w.LA[k2]), 4), round(float(w.LO[k2]), 4)], summit_spacing_km=round(d12, 1),
                                    col_m=round(lo_, 1), col_rc_frame=col_rc, col_from_main_summit_km=round(dcol, 1) if dcol is not None else None,
                                    col_share_of_second_summit=round(lo_ / float(zf[k2]), 3))
    for r_, raw in zip(rep["rifts"], ro["report"]["rifts"]):
        ay, ax, az = raw["_axis"]
        L = raw["design"]["length_km"]
        prof = []
        for rk in np.arange(10.0, L + 0.1, 10.0):
            j = int(round(rk / 0.5)); j = min(j, ay.size - 1)
            # the arc at the crest point's distance from the summit, +-25 deg about the crest's bearing
            rr = float(np.hypot((ay[j] - sy) * w.dy, (ax[j] - sx) * w.dx))
            b0 = float(np.degrees(np.arctan2((ax[j] - sx) * w.dx, -(ay[j] - sy) * w.dy)))
            bs = np.radians(np.arange(b0 - 25.0, b0 + 25.01, 0.5))
            yy = sy - rr * np.cos(bs) / w.dy; xx = sx + rr * np.sin(bs) / w.dx
            okk = (yy >= 0) & (yy <= w.h - 1) & (xx >= 0) & (xx <= w.w - 1)
            if not okk.all():
                continue
            zz = ndimage.map_coordinates(zf.astype(np.float64), [yy, xx], order=1)
            i = int(np.argmax(zz))
            dthd = np.degrees(10.0 / max(rr, 1e-3))
            def at(bd):
                b_ = np.radians(bd)
                return float(ndimage.map_coordinates(zf.astype(np.float64), [[sy - rr * np.cos(b_) / w.dy], [sx + rr * np.sin(b_) / w.dx]], order=1)[0])
            bi = float(np.degrees(bs[i]))
            fl = 0.5 * (at(bi - dthd) + at(bi + dthd))
            rel = float(zz[i] - fl)
            half = fl + 0.5 * rel
            a_, b_ = i, i
            while a_ > 0 and zz[a_] > half:
                a_ -= 1
            while b_ < zz.size - 1 and zz[b_] > half:
                b_ += 1
            prof.append(dict(r_km=round(rr, 1), crest_m=round(float(zz[i]), 1), relief_vs_10km_flanks_m=round(rel, 1),
                             width_half_relief_km=round((b_ - a_) * np.radians(0.5) * rr, 1)))
        r_["measured_along_crest"] = prof
        rl = [p_["relief_vs_10km_flanks_m"] for p_ in prof]
        r_["relief_m_p50_max"] = [round(float(np.median(rl)), 1), round(float(np.max(rl)), 1)] if rl else None
    pit_lab, npit = ndimage.label(ro["pits"], S8)
    depths, closed = [], []
    for i in range(1, npit + 1):
        m_ = pit_lab == i
        rim = ndimage.binary_dilation(m_, S8) & ~m_ & main
        if rim.any():
            depths.append(round(float(zf[rim].min() - zf[m_].min()), 1))
            closed.append(bool(zf[rim].min() > zf[m_].min()))
    rep["pits_realized"] = dict(n=int(npit), held=bool((held | ~ro["pits"]).all()), depth_below_lowest_rim_m=depths, all_closed=bool(all(closed)))
    return rep


def soft_clip(n, k, lim):
    """v3: identity within +-k, then k + (lim - k) tanh((|n| - k) / (lim - k)) (signed): the hard clip's range, no plateau."""
    a = np.abs(n)
    return np.where(a <= k, n, np.sign(n) * (k + (lim - k) * np.tanh((a - k) / (lim - k))))


def plan_drain(w, zf, body, zone, held, cfg):
    """v3: fill the plan's large closed basins (priority flood from the coast) that lie mostly in the given zones and hold
    no held cell, to their spill level. Returns the plan and a report."""
    import cearoi_route_v2 as RT
    land = body.copy()
    outl = RT.outlets(land)
    nog = np.zeros_like(land)
    Fz, parent, order, seen = RT.priority_flood(zf.astype(np.float64), land, outl, nog, nog)
    Fz = np.asarray(Fz).reshape(zf.shape)
    dep = np.where(land, Fz - zf, 0.0)
    lab, n = ndimage.label(dep > cfg["min_depth_m"], S8)
    zs_ = np.isin(zone, cfg["zones"])
    zf = zf.astype(np.float64).copy()
    rows, skipped_held = [], 0
    for i, sl0 in enumerate(ndimage.find_objects(lab), 1):
        if sl0 is None:
            continue
        sl_ = (slice(max(0, sl0[0].start - 2), sl0[0].stop + 2), slice(max(0, sl0[1].start - 2), sl0[1].stop + 2))
        mm = lab[sl_] == i
        a_km2 = float(w.area[sl_][mm].sum())
        if a_km2 < cfg["min_km2"]:
            continue
        if held[sl_][mm].any():
            skipped_held += 1
            continue
        if float(zs_[sl_][mm].mean()) < cfg["share_in_zones"]:
            continue
        sub = zf[sl_]
        # filled to the spill, then tilted gently up away from the spill point (tilt_m_per_km, capped): no flat for the
        # routing to cross on the flood order's straight lines; the start relief (field) dominates locally
        spill = float(Fz[sl_][mm].max())
        rim = ndimage.binary_dilation(mm, S8) & ~mm & land[sl_]
        ry, rx = np.nonzero(rim & (np.abs(zf[sl_] - spill) <= np.abs(zf[sl_][rim] - spill).min() + 1e-6))
        sp_ = np.zeros(mm.shape, bool); sp_[ry, rx] = True
        dsp = ndimage.distance_transform_edt(~sp_, sampling=(w.dy, w.dx))
        sub[mm] = Fz[sl_][mm] + np.minimum(cfg.get("tilt_m_per_km", 0.0) * dsp[mm], cfg.get("tilt_cap_m", 0.0))
        rows.append(dict(km2=round(a_km2, 1), max_depth_m=round(float(dep[sl_][mm].max()), 1), spill_m=round(float(Fz[sl_][mm].max()), 1),
                         centre_rc_window=[int(np.nonzero(mm)[0].mean() + sl_[0].start), int(np.nonzero(mm)[1].mean() + sl_[1].start)]))
    rows.sort(key=lambda r_: -r_["km2"])
    rep = dict(rule="v3: closed basins of the plan >= min_km2 and >= min_depth_m deep, mostly in the zones, no held cell -> filled to the spill, tilted up away from the pour point",
               cfg=cfg, basins_filled=len(rows), km2_filled=round(sum(r_["km2"] for r_ in rows), 1), skipped_holding_held=skipped_held,
               largest=rows[:8])
    return zf, rep


def curved_march(start, d0, body, centre, gy, gx, rng, trend_az, rc, occ=None, step=1.5, max_km=2500):
    """v3 (R112-3): a radial canyon course that curves and wanders: persistence + away from the centre + toward the nearest
    coast + a smooth seeded turning (two sinusoids in arclength) + a pull toward the island's structural trend (signed
    outward) when the course runs within trend_window of it; it stops at the coast, or JOINS an existing course it comes
    within join_km of after join_after_km (convergence / capture). occ = (distance km, (iy, ix)) to the existing courses."""
    p = np.array(start, float); d = np.array(d0, float); d /= np.linalg.norm(d) + 1e-12
    pts = [p.copy()]
    H, W = body.shape
    l1, l2 = float(rng.uniform(25.0, 70.0)), float(rng.uniform(10.0, 25.0)); f1, f2 = float(rng.uniform(0, 6.28)), float(rng.uniform(0, 6.28))
    amp = np.radians(rc["turn_deg"]) * float(rng.uniform(0.5, 1.0))
    tv = np.array([-np.cos(np.radians(trend_az)), np.sin(np.radians(trend_az))])
    cw = np.cos(np.radians(rc["trend_window_deg"]))
    s, joined = 0.0, False
    for _ in range(int(max_km / step)):
        a = p - centre; a /= np.linalg.norm(a) + 1e-9
        iy, ix = int(round(p[0])), int(round(p[1]))
        g = np.array([gy[iy, ix], gx[iy, ix]]); g /= np.linalg.norm(g) + 1e-9
        al = float(tv @ d)
        pull = rc["trend_pull"] * max(0.0, (abs(al) - cw) / (1.0 - cw))
        d = rc["keep"] * d + rc["w_away"] * a + rc["w_coast"] * g + pull * (tv if al >= 0 else -tv) + rc["wig"] * rng.normal(size=2)
        tu = amp * (0.6 * np.cos(2 * np.pi * s / l1 + f1) + 0.4 * np.cos(2 * np.pi * s / l2 + f2)) * step / 10.0
        c_, s_ = np.cos(tu), np.sin(tu)
        d = np.array([c_ * d[0] - s_ * d[1], s_ * d[0] + c_ * d[1]]); d /= np.linalg.norm(d) + 1e-12
        p = p + step * d; s += step
        iy, ix = int(round(p[0])), int(round(p[1]))
        pts.append(p.copy())
        if not (0 <= iy < H and 0 <= ix < W) or not body[iy, ix]:
            break
        if occ is not None and s > rc["join_after_km"] and occ[0][iy, ix] <= rc["join_km"]:
            pts.append(np.array([float(occ[1][0][iy, ix]), float(occ[1][1][iy, ix])])); joined = True
            break
    return np.array(pts), joined


def old_shield_v3(fr, w, body, sub_m, sp, cfg, keys, iid_name, out):
    """v3 (R112-3: "less artificial ... valleys run nearly parallel ... minor dendritic branching off a straight line swept in
    a circle ... more varied and natural while preserving the radial canyon archetype"): v2's old_shield with the canyon
    courses replaced -- a HIERARCHY (n_dom dominant canyons from deep in the central high, with wide amphitheatre heads,
    among n_minor shorter valleys starting at mixed distances), IRREGULAR azimuths, CURVED and wandering courses with a pull
    toward a structural trend, CONVERGENCE (a course meeting an existing one joins it), per-course widths (dominant wide,
    minor narrow, varied along) so the planeze remnants are irregular wedges. The plan surface, the cirques on the wet side,
    the valley mouths, the coast: v2's. Own seeded stream (key "radial_v3"); v2's streams for the coast and the highs."""
    rng = SS.rng(cfg["seed"], cfg["seed_key"], iid_name, "layout")
    rv = SS.rng(cfg["seed"], cfg["seed_key"], iid_name, "radial_v3")
    rc = sp["radial_v3"]
    dist, gy, gx = edt_grad(w, body)
    D = dist
    highs = []
    for hd in sp["highs"]:
        r0, c0 = (int(round(v)) for v in w.rc(*hd["latlon"]))
        rad = int(round(60.0 / w.dy))
        a0, a1, b0, b1 = max(0, r0 - rad), min(w.h, r0 + rad + 1), max(0, c0 - rad), min(w.w, c0 + rad + 1)
        win = np.where(body[a0:a1, b0:b1], dist[a0:a1, b0:b1], -1.0)
        k = np.unravel_index(int(np.argmax(win)), win.shape)
        S = hd["summit_m"][0] + (hd["summit_m"][1] - hd["summit_m"][0]) * float(rng.uniform(0.3, 0.7))
        highs.append(dict(y=a0 + k[0], x=b0 + k[1], r=hd["r_km"], S=S))
    th_wet = {"E": 0.0, "N": -np.pi / 2, "S": np.pi / 2, "W": np.pi}[sp["wet_quadrant"]]
    d_high = np.full(body.shape, 1e9)
    for hg in highs:
        d_high = np.minimum(d_high, w.dist_from(hg["y"], hg["x"]))
    reach = float(np.percentile(d_high[body], 90))

    def azimuths(n, gap_deg, taken):
        out_, tries = [], 0
        while len(out_) < n and tries < 400 * max(1, n):
            tries += 1
            a_ = float(rv.uniform(0, 2 * np.pi))
            if all(abs(np.angle(np.exp(1j * (a_ - b_)))) >= np.radians(gap_deg) for b_ in taken + out_):
                out_.append(a_)
        return out_
    courses = []        # (points, rank 0 dominant / 1 minor, width factor, joined)
    occ_m = np.zeros(body.shape, bool)
    occ = None
    for hi, hg in enumerate(highs):
        centre = np.array([hg["y"], hg["x"]], float)
        taken = []
        doms = azimuths(rc["n_dom"][hi], 360.0 / (rc["n_dom"][hi] * 1.8), [])
        taken += doms
        mins = azimuths(rc["n_minor"][hi], rc["minor_gap_deg"], taken)
        for rank, azs in ((0, doms), (1, mins)):
            for a_ in azs:
                if rank == 0:
                    r_st = hg["r"] * float(rv.uniform(*rc["dom_start_frac"]))
                else:
                    r_st = hg["r"] * float(rv.uniform(0.6, 1.0)) + float(rv.uniform(0.0, rc["minor_start_reach_frac"])) * reach
                st = np.array([hg["y"] + r_st * np.sin(a_) / w.dy, hg["x"] + r_st * np.cos(a_) / w.dx])
                iy, ix = int(round(st[0])), int(round(st[1]))
                if not (0 <= iy < w.h and 0 <= ix < w.w) or not body[iy, ix] or (rank == 1 and dist[iy, ix] < 12):
                    continue
                ln, joined = curved_march(st, [np.sin(a_), np.cos(a_)], body, centre, gy, gx, rv, rc["trend_deg"], rc, occ=occ)
                if len(ln) < 4:
                    continue
                wf_ = float(rv.uniform(*rc["dom_width"])) if rank == 0 else float(rv.uniform(*rc["minor_width"]))
                courses.append((ln, rank, wf_, joined))
                occ_m |= raster_lines([ln], body.shape)
                dd_, ii_ = w.edt(~occ_m, indices=True)
                occ = (dd_, ii_)
    lines_p = [c[0] for c in courses if c[1] == 0]; lines_s = [c[0] for c in courses if c[1] == 1]
    # the wet-side cirques at the heads of the dominant courses (v2's rule on the dominants) + an amphitheatre head per dominant
    cand = []
    for ln in lines_p:
        v = ln[min(6, len(ln) - 1)] - ln[0]
        ang = np.arctan2(v[0] * w.dy, v[1] * w.dx)
        cand.append((abs(((ang - th_wet + np.pi) % (2 * np.pi)) - np.pi), ln))
    cand.sort(key=lambda t: t[0])
    cirques = []
    for _, ln in cand[:sp["n_cirques"]]:
        c = ln[min(len(ln) - 1, int(sp["cirque_offset_km"] / 1.5))]
        ra = float(rng.uniform(*sp["cirque_radius_km"]))
        cirques.append((float(c[0]), float(c[1]), ra, ra * float(rng.uniform(0.7, 0.95)), float(np.arctan2((c - ln[0])[0], (c - ln[0])[1]))))
    for _, ln in cand[sp["n_cirques"]:]:
        c = ln[min(len(ln) - 1, 3)]
        ra = float(rv.uniform(*rc["amphi_r_km"]))
        cirques.append((float(c[0]), float(c[1]), ra, ra * float(rv.uniform(0.6, 0.9)), float(np.arctan2((c - ln[0])[0], (c - ln[0])[1]))))
    # per-course widths: the nearest course cell's factor, varied along by a noise
    fac = np.zeros(body.shape)
    cm1 = np.zeros(body.shape, bool); cm2 = np.zeros(body.shape, bool)
    for ln, rank, wf_, _ in courses:
        m_ = raster_lines([ln], body.shape)
        fac[m_] = np.maximum(fac[m_], wf_)
        if rank == 0:
            cm1 |= m_
        else:
            cm2 |= m_
    cma = cm1 | cm2
    dcan, (jy, jx) = w.edt(~cma, indices=True)
    dcan1 = w.edt(~cm1); dcan2 = w.edt(~cm2)
    fnear = fac[jy, jx] * (1.0 + rc["width_var"] * np.clip(noise(fr, w, 12.0, keys + ("radial_v3", "width"), 2), -1.5, 1.5))
    cw_ = sp["canyon_halfwidth_km"]
    wmap = cw_[1] + (cw_[0] - cw_[1]) * np.exp(-d_high / sp["canyon_decay_km"])
    mouth = np.zeros(body.shape, bool)
    for ln in [c[0] for c in courses if not c[3]]:          # joined courses have no mouth of their own
        e = ln[-1]
        mouth |= body & (w.dist_from(e[0], e[1]) <= sp["mouth_plain_km"]) & (D <= sp["mouth_plain_km"])
    highm = np.zeros(body.shape, bool)
    domes = []
    for hg in highs:
        th = w.ang_from(hg["y"], hg["x"])
        wob = 1.0 + 0.18 * np.sin(3 * th + rng.uniform(0, 6.28)) + 0.10 * np.sin(5 * th + rng.uniform(0, 6.28))
        rr = w.dist_from(hg["y"], hg["x"])
        highm |= body & (rr <= hg["r"] * wob)
        domes.append((rr / wob, hg))
    cirm = np.zeros(body.shape, bool)
    for (cy, cx, ra, rb, ang) in cirques:
        dy_ = (w.Y - cy) * w.dy; dx_ = (w.X - cx) * w.dxr
        u_ = dy_ * np.sin(ang) + dx_ * np.cos(ang); v_ = -dy_ * np.cos(ang) + dx_ * np.sin(ang)
        cirm |= body & ((u_ / ra) ** 2 + (v_ / rb) ** 2 <= 1.0)
    isth = np.zeros(body.shape, bool)
    if len(highs) == 2 and sp.get("isthmus_t_half"):
        d1 = w.dist_from(highs[0]["y"], highs[0]["x"]); d2 = w.dist_from(highs[1]["y"], highs[1]["x"])
        t_ = d1 / (d1 + d2 + 1e-9)
        isth = body & (np.abs(t_ - 0.5) <= sp["isthmus_t_half"]) & ~cirm
    fixed = mouth | highm | cirm | isth
    tgt = sp["planeze_target"]
    tot = float(w.area[body].sum())
    lo_s, hi_s = 0.05, 8.0
    for _ in range(40):
        sc = 0.5 * (lo_s + hi_s)
        cut = body & ~fixed & (dcan <= sc * wmap * fnear)
        share = float(w.area[body & ~fixed & ~cut].sum()) / tot
        if share > tgt:
            lo_s = sc
        else:
            hi_s = sc
    zone = np.zeros(body.shape, np.uint8)
    zone[body] = 22
    zone[cut] = 23; zone[mouth] = 24; zone[highm] = 20; zone[cirm] = 21; zone[isth] = 25
    p0, ptop = sp["planeze_m"]
    dh = np.full(body.shape, 1e9)
    for rr_, hg in domes:
        dh = np.minimum(dh, np.maximum(rr_ - hg["r"], 0.0))
    t = D / (D + dh + 1e-6)
    zpl = p0 + (ptop - p0) * t ** 0.85 + 40.0 * np.clip(noise(fr, w, 30.0, keys + ("planeze",), 2), -1.5, 1.5)
    z = zpl.copy()
    for rr_, hg in domes:
        dome = ptop + (hg["S"] - ptop) * np.clip(1.0 - (rr_ / hg["r"]) ** 2, 0.0, 1.0) ** 0.9
        z = np.where(rr_ <= hg["r"], np.maximum(z, dome), z)
    if isth.any():
        di = w.edt(~isth)
        cap = sp.get("isthmus_m", 150.0) + 30.0 * np.clip(noise(fr, w, 20.0, keys + ("isthmus",), 2), -1.5, 1.5)
        bl = 1.0 - smoothstep(di / 15.0)
        z = np.where(body, z + bl * (np.minimum(z, cap) - z), z)
    if mouth.any():
        dm = w.edt(~mouth)
        capm = 20.0 + 60.0 * smoothstep(D / sp["mouth_plain_km"])
        bl = 1.0 - smoothstep(dm / 8.0)
        z = np.where(body, z + bl * (np.minimum(z, capm) - z), z)
    # light pre-cuts on the courses (deeper on the dominants), the landscape model cuts the canyons
    z = z - rc["precut_m"][0] * np.exp(-(dcan1 / 4.0) ** 2) * (~highm) - rc["precut_m"][1] * np.exp(-(dcan2 / 3.0) ** 2) * (~highm)
    for (cy, cx, ra, rb, ang) in cirques:
        dy_ = (w.Y - cy) * w.dy; dx_ = (w.X - cx) * w.dxr
        u_ = dy_ * np.sin(ang) + dx_ * np.cos(ang); v_ = -dy_ * np.cos(ang) + dx_ * np.sin(ang)
        z = z - 120.0 * np.clip(1.0 - (u_ / ra) ** 2 - (v_ / rb) ** 2, 0.0, 1.0)
    z = np.where(body, z, 0.0)
    ck = cfg["coast"]
    pts = trace_outer(body)
    seg = contour_km(pts, w)
    n = len(pts)
    lf = ndimage.uniform_filter(body.astype(np.float32), size=81)[pts[:, 0], pts[:, 1]]
    angc = np.arctan2((pts[:, 0] - highs[0]["y"]) * w.dy, (pts[:, 1] - highs[0]["x"]) * w.dx)
    score = lf * (1.0 + 0.35 * np.cos(angc - th_wet)) + 0.05 * rng.random(n)
    score[np.isin(zone[pts[:, 0], pts[:, 1]], (24, 25))] = -1.0
    arcs = pick_cliffs(seg, score, ck["cliff_share"] * float(seg.sum()), rng, arc_km=(ck["arc_km"][0], sp.get("max_arc_km", ck["arc_km"][1])),
                       gap_km=ck["gap_km"], gshare=tuple(tuple(v) for v in ck["graded_share_by_length_km"]))
    n40 = noise(fr, w, 40.0, keys + ("cliff_h",), 2)
    hc_pts = []
    for a in arcs:
        idx = arc_index(n, a["i0"], a["i1"])
        lo_, hi_ = ck["cliff_m"]
        base = float(rng.uniform(lo_, hi_))
        hcs = np.minimum(np.clip(base * (1.0 + 0.15 * np.clip(n40[pts[idx, 0], pts[idx, 1]], -2, 2)), lo_, hi_), ck["cliff_cap_m"])
        hc_pts.append(hcs)
        a["hc_m_min_mean_max"] = [round(float(hcs.min()), 1), round(float(hcs.mean()), 1), round(float(hcs.max()), 1)]
        a["graded_km"] = round(float(sum(g_[2] for g_ in a["graded"])), 1)
    zf, Dk, cwL, hc_c, cliff, coast = coast_profile(w, body, z, pts, seg, arcs, hc_pts, None, ck["cliff_ramp_km"], ck["end_taper_km"])
    lines = np.zeros(body.shape, np.uint8); lines[cm1 & body] |= LINE_CANYON; lines[cm2 & body] |= LINE_CANYON2
    cirq = np.zeros(body.shape, np.uint8)
    for i_, (cy, cx, ra, rb, ang) in enumerate(cirques, 1):
        dy_ = (w.Y - cy) * w.dy; dx_ = (w.X - cx) * w.dxr
        u_ = dy_ * np.sin(ang) + dx_ * np.cos(ang); v_ = -dy_ * np.cos(ang) + dx_ * np.sin(ang)
        cirq[body & ((u_ / ra) ** 2 + (v_ / rb) ** 2 <= 1.0)] = min(i_, 255)
    out.update(zone=zone, z=zf, dcoast=Dk, cliff_w=cwL, cliff_h=hc_c, cliff=cliff, lines=lines, held=np.zeros(body.shape, bool),
               sub=np.where(sub_m, 4, 0).astype(np.uint8) if sub_m is not None else np.zeros(body.shape, np.uint8), cirque=cirq,
               dcan1=dcan1, dcan2=dcan2, d_high=d_high)
    lens = [float(np.sum(np.hypot(np.diff(c[0][:, 0]) * w.dy, np.diff(c[0][:, 1]) * w.dx))) for c in courses]
    info = dict(highs=[dict(rc_frame=[int(hg["y"] + w.y0), int(hg["x"] + w.x0)], latlon=[round(float(w.LA[hg["y"], hg["x"]]), 3), round(float(w.LO[hg["y"], hg["x"]]), 3)],
                            r_km=hg["r"], summit_m=round(hg["S"], 1)) for hg in highs],
                planeze_m=[p0, ptop], n_canyons=len(lines_p), n_secondary=len(lines_s), canyon_width_scale=round(sc, 3),
                canyon_halfwidth_km=[round(sc * cw_[0], 1), round(sc * cw_[1], 1)],
                cirques_km=[[round(2 * c[2], 1), round(2 * c[3], 1)] for c in cirques],
                radial_v3=dict(dominant=len(lines_p), minor=len(lines_s), joined=int(sum(1 for c in courses if c[3])),
                               mouths=int(sum(1 for c in courses if not c[3])), course_km_p10_p50_p90=[round(float(np.percentile(lens, q_)), 1) for q_ in (10, 50, 90)] if lens else None,
                               trend_deg=rc["trend_deg"], amphitheatres=max(0, len(cirques) - sp["n_cirques"])))
    return info, pts, seg, arcs


def old_shield(fr, w, body, sub_m, sp, cfg, keys, iid_name, out):
    rng = SS.rng(cfg["seed"], cfg["seed_key"], iid_name, "layout")
    dist, gy, gx = edt_grad(w, body)
    D = dist
    highs = []
    for hd in sp["highs"]:
        r0, c0 = (int(round(v)) for v in w.rc(*hd["latlon"]))
        rad = int(round(60.0 / w.dy))
        a0, a1, b0, b1 = max(0, r0 - rad), min(w.h, r0 + rad + 1), max(0, c0 - rad), min(w.w, c0 + rad + 1)
        win = np.where(body[a0:a1, b0:b1], dist[a0:a1, b0:b1], -1.0)
        k = np.unravel_index(int(np.argmax(win)), win.shape)
        S = hd["summit_m"][0] + (hd["summit_m"][1] - hd["summit_m"][0]) * float(rng.uniform(0.3, 0.7))
        highs.append(dict(y=a0 + k[0], x=b0 + k[1], r=hd["r_km"], S=S))
    th_wet = {"E": 0.0, "N": -np.pi / 2, "S": np.pi / 2, "W": np.pi}[sp["wet_quadrant"]]
    # canyon courses: primaries from 0.6 r_high, then secondaries further out (the v1 proposal's march)
    lines_p, lines_s = [], []
    for hi, hg in enumerate(highs):
        nc = sp["n_canyons"][hi]
        base = rng.uniform(0, 2 * np.pi)
        for k in range(nc):
            a = base + 2 * np.pi * k / nc + rng.uniform(-0.18, 0.18)
            st = np.array([hg["y"] + 0.6 * hg["r"] * np.sin(a) / w.dy, hg["x"] + 0.6 * hg["r"] * np.cos(a) / w.dx])
            if not (0 <= int(st[0]) < w.h and 0 <= int(st[1]) < w.w) or not body[int(st[0]), int(st[1])]:
                continue
            lines_p.append(march(st, [np.sin(a), np.cos(a)], body, np.array([hg["y"], hg["x"]], float), gy, gx, rng, w_away=0.34, w_coast=0.20, wig=0.14))
    d_high = np.full(body.shape, 1e9)
    for hg in highs:
        d_high = np.minimum(d_high, w.dist_from(hg["y"], hg["x"]))
    for hi, hg in enumerate(highs):
        reach = float(np.percentile(d_high[body], 90))
        for frac in sp["secondary_at"]:
            nsec = int(round(sp["n_canyons"][hi] * (1.0 + frac)))
            base = rng.uniform(0, 2 * np.pi)
            for k in range(nsec):
                a = base + 2 * np.pi * k / nsec + rng.uniform(-0.12, 0.12)
                st = np.array([hg["y"] + frac * reach * np.sin(a) / w.dy, hg["x"] + frac * reach * np.cos(a) / w.dx])
                iy, ix = int(round(st[0])), int(round(st[1]))
                if not (0 <= iy < w.h and 0 <= ix < w.w) or not body[iy, ix] or dist[iy, ix] < 15:
                    continue
                lines_s.append(march(st, [np.sin(a), np.cos(a)], body, np.array([hg["y"], hg["x"]], float), gy, gx, rng, w_away=0.30, w_coast=0.28, wig=0.16))
    # cirques at the heads of the canyons facing the wet side
    cand = []
    for ln in lines_p:
        v = ln[min(6, len(ln) - 1)] - ln[0]
        ang = np.arctan2(v[0] * w.dy, v[1] * w.dx)
        cand.append((abs(((ang - th_wet + np.pi) % (2 * np.pi)) - np.pi), ln))
    cand.sort(key=lambda t: t[0])
    cirques = []
    for _, ln in cand[:sp["n_cirques"]]:
        c = ln[min(len(ln) - 1, int(sp["cirque_offset_km"] / 1.5))]
        ra = float(rng.uniform(*sp["cirque_radius_km"]))
        cirques.append((float(c[0]), float(c[1]), ra, ra * float(rng.uniform(0.7, 0.95)), float(np.arctan2((c - ln[0])[0], (c - ln[0])[1]))))
    cm1 = raster_lines(lines_p, body.shape); cm2 = raster_lines(lines_s, body.shape)
    dcan1 = w.edt(~cm1); dcan2 = w.edt(~cm2)
    cw_ = sp["canyon_halfwidth_km"]
    wmap = cw_[1] + (cw_[0] - cw_[1]) * np.exp(-d_high / sp["canyon_decay_km"])
    mouth = np.zeros(body.shape, bool)
    for ln in lines_p + lines_s:
        e = ln[-1]
        mouth |= body & (w.dist_from(e[0], e[1]) <= sp["mouth_plain_km"]) & (D <= sp["mouth_plain_km"])
    highm = np.zeros(body.shape, bool)
    domes = []
    for hg in highs:
        th = w.ang_from(hg["y"], hg["x"])
        wob = 1.0 + 0.18 * np.sin(3 * th + rng.uniform(0, 6.28)) + 0.10 * np.sin(5 * th + rng.uniform(0, 6.28))
        rr = w.dist_from(hg["y"], hg["x"])
        highm |= body & (rr <= hg["r"] * wob)
        domes.append((rr / wob, hg))
    cirm = np.zeros(body.shape, bool)
    for (cy, cx, ra, rb, ang) in cirques:
        # an ellipse elongated along the canyon (ra along, rb across)
        dy_ = (w.Y - cy) * w.dy; dx_ = (w.X - cx) * w.dxr
        u_ = dy_ * np.sin(ang) + dx_ * np.cos(ang); v_ = -dy_ * np.cos(ang) + dx_ * np.sin(ang)
        cirm |= body & ((u_ / ra) ** 2 + (v_ / rb) ** 2 <= 1.0)
    isth = np.zeros(body.shape, bool)
    if len(highs) == 2 and sp.get("isthmus_t_half"):
        d1 = w.dist_from(highs[0]["y"], highs[0]["x"]); d2 = w.dist_from(highs[1]["y"], highs[1]["x"])
        t_ = d1 / (d1 + d2 + 1e-9)
        isth = body & (np.abs(t_ - 0.5) <= sp["isthmus_t_half"]) & ~cirm
    fixed = mouth | highm | cirm | isth
    tgt = sp["planeze_target"]
    tot = float(w.area[body].sum())
    lo_s, hi_s = 0.05, 8.0
    for _ in range(40):
        sc = 0.5 * (lo_s + hi_s)
        cut = body & ~fixed & ((dcan1 <= sc * wmap) | (dcan2 <= 0.6 * sc * wmap))
        share = float(w.area[body & ~fixed & ~cut].sum()) / tot
        if share > tgt:
            lo_s = sc
        else:
            hi_s = sc
    zone = np.zeros(body.shape, np.uint8)
    zone[body] = 22
    zone[cut] = 23; zone[mouth] = 24; zone[highm] = 20; zone[cirm] = 21; zone[isth] = 25
    # ---- the plan surface: the planeze from 150 m at the coast to its top at the highs' edge (t = D / (D + dh)),
    # the central highs as domes to their summits, the isthmus and the valley mouths low
    p0, ptop = sp["planeze_m"]
    dh = np.full(body.shape, 1e9)
    for rr_, hg in domes:
        dh = np.minimum(dh, np.maximum(rr_ - hg["r"], 0.0))
    t = D / (D + dh + 1e-6)
    zpl = p0 + (ptop - p0) * t ** 0.85 + 40.0 * np.clip(noise(fr, w, 30.0, keys + ("planeze",), 2), -1.5, 1.5)
    z = zpl.copy()
    for rr_, hg in domes:
        dome = ptop + (hg["S"] - ptop) * np.clip(1.0 - (rr_ / hg["r"]) ** 2, 0.0, 1.0) ** 0.9
        z = np.where(rr_ <= hg["r"], np.maximum(z, dome), z)
    if isth.any():
        di = w.edt(~isth)
        cap = sp.get("isthmus_m", 150.0) + 30.0 * np.clip(noise(fr, w, 20.0, keys + ("isthmus",), 2), -1.5, 1.5)
        bl = 1.0 - smoothstep(di / 15.0)
        z = np.where(body, z + bl * (np.minimum(z, cap) - z), z)
    if mouth.any():
        dm = w.edt(~mouth)
        capm = 20.0 + 60.0 * smoothstep(D / sp["mouth_plain_km"])
        bl = 1.0 - smoothstep(dm / 8.0)
        z = np.where(body, z + bl * (np.minimum(z, capm) - z), z)
    # light pre-cuts that seed the network on the courses (the landscape model cuts the canyons): 40 m / 25 m Gaussian troughs
    z = z - 40.0 * np.exp(-(dcan1 / 4.0) ** 2) * (~highm) - 25.0 * np.exp(-(dcan2 / 3.0) ** 2) * (~highm)
    for (cy, cx, ra, rb, ang) in cirques:
        dy_ = (w.Y - cy) * w.dy; dx_ = (w.X - cx) * w.dxr
        u_ = dy_ * np.sin(ang) + dx_ * np.cos(ang); v_ = -dy_ * np.cos(ang) + dx_ * np.sin(ang)
        z = z - 120.0 * np.clip(1.0 - (u_ / ra) ** 2 - (v_ / rb) ** 2, 0.0, 1.0)
    z = np.where(body, z, 0.0)
    # ---- the coast: R96's 20% on the windward headlands (100-300 m), R106-4 patches; graded elsewhere
    ck = cfg["coast"]
    pts = trace_outer(body)
    seg = contour_km(pts, w)
    n = len(pts)
    lf = ndimage.uniform_filter(body.astype(np.float32), size=81)[pts[:, 0], pts[:, 1]]
    ang = np.arctan2((pts[:, 0] - highs[0]["y"]) * w.dy, (pts[:, 1] - highs[0]["x"]) * w.dx)
    score = lf * (1.0 + 0.35 * np.cos(ang - th_wet)) + 0.05 * rng.random(n)
    score[np.isin(zone[pts[:, 0], pts[:, 1]], (24, 25))] = -1.0
    arcs = pick_cliffs(seg, score, ck["cliff_share"] * float(seg.sum()), rng, arc_km=(ck["arc_km"][0], sp.get("max_arc_km", ck["arc_km"][1])),
                       gap_km=ck["gap_km"], gshare=tuple(tuple(v) for v in ck["graded_share_by_length_km"]))
    n40 = noise(fr, w, 40.0, keys + ("cliff_h",), 2)
    hc_pts = []
    for a in arcs:
        idx = arc_index(n, a["i0"], a["i1"])
        lo_, hi_ = ck["cliff_m"]
        base = float(rng.uniform(lo_, hi_))
        hcs = np.minimum(np.clip(base * (1.0 + 0.15 * np.clip(n40[pts[idx, 0], pts[idx, 1]], -2, 2)), lo_, hi_), ck["cliff_cap_m"])
        hc_pts.append(hcs)
        a["hc_m_min_mean_max"] = [round(float(hcs.min()), 1), round(float(hcs.mean()), 1), round(float(hcs.max()), 1)]
        a["graded_km"] = round(float(sum(g_[2] for g_ in a["graded"])), 1)
    zf, Dk, cwL, hc_c, cliff, coast = coast_profile(w, body, z, pts, seg, arcs, hc_pts, None, ck["cliff_ramp_km"], ck["end_taper_km"])
    lines = np.zeros(body.shape, np.uint8); lines[cm1 & body] |= LINE_CANYON; lines[cm2 & body] |= LINE_CANYON2
    cirq = np.zeros(body.shape, np.uint8)
    for i_, (cy, cx, ra, rb, ang) in enumerate(cirques, 1):
        dy_ = (w.Y - cy) * w.dy; dx_ = (w.X - cx) * w.dxr
        u_ = dy_ * np.sin(ang) + dx_ * np.cos(ang); v_ = -dy_ * np.cos(ang) + dx_ * np.sin(ang)
        cirq[body & ((u_ / ra) ** 2 + (v_ / rb) ** 2 <= 1.0)] = i_
    out.update(zone=zone, z=zf, dcoast=Dk, cliff_w=cwL, cliff_h=hc_c, cliff=cliff, lines=lines, held=np.zeros(body.shape, bool),
               sub=np.where(sub_m, 4, 0).astype(np.uint8) if sub_m is not None else np.zeros(body.shape, np.uint8), cirque=cirq,
               dcan1=dcan1, dcan2=dcan2, d_high=d_high)
    info = dict(highs=[dict(rc_frame=[int(hg["y"] + w.y0), int(hg["x"] + w.x0)], latlon=[round(float(w.LA[hg["y"], hg["x"]]), 3), round(float(w.LO[hg["y"], hg["x"]]), 3)],
                            r_km=hg["r"], summit_m=round(hg["S"], 1)) for hg in highs],
                planeze_m=[p0, ptop], n_canyons=len(lines_p), n_secondary=len(lines_s), canyon_width_scale=round(sc, 3),
                canyon_halfwidth_km=[round(sc * cw_[0], 1), round(sc * cw_[1], 1)],
                cirques_km=[[round(2 * c[2], 1), round(2 * c[3], 1)] for c in cirques])
    return info, pts, seg, arcs


def strata_f(zq, cb, ch, N=5, rise=0.35, blend=0.55):
    """the driver's STRATA BENCH map (v12; STRATA_N, STRATA_RISE, STRATA_BLEND) as a function of height."""
    q_ = np.clip((zq - cb) / max(ch, 1.0), 0.0, 1.0)
    t_ = q_ * N; fl_ = np.floor(t_); fr_ = t_ - fl_
    sm_ = np.clip((fr_ - (1.0 - rise)) / rise, 0.0, 1.0); sm_ = sm_ * sm_ * (3 - 2 * sm_)
    qb_ = np.minimum((fl_ + sm_) / N, 1.0)
    return cb + ch * ((1.0 - blend) * q_ + blend * qb_)


def mon_alar(fr, w, body, sp, cfg, keys, out):
    rng = SS.rng(cfg["seed"], cfg["seed_key"], "W-ISL-05", "layout")
    dist, gy, gx = edt_grad(w, body)
    D = dist
    tot = float(w.area[body].sum())
    massifs = []
    for md in sp["massifs"]:
        r0, c0 = (int(round(v)) for v in w.rc(*md["latlon"]))
        rad = int(round(70.0 / w.dy))
        a0, a1, b0, b1 = max(0, r0 - rad), min(w.h, r0 + rad + 1), max(0, c0 - rad), min(w.w, c0 + rad + 1)
        win = np.where(body[a0:a1, b0:b1], dist[a0:a1, b0:b1], -1.0)
        k = np.unravel_index(int(np.argmax(win)), win.shape)
        S = md["summit_m"][0] + (md["summit_m"][1] - md["summit_m"][0]) * float(rng.uniform(0.25, 0.75))
        massifs.append(dict(y=a0 + k[0], x=b0 + k[1], r=md["r_km"], S=S))
    coast = body & ndimage.binary_dilation(~body, S4)
    cyx = np.argwhere(coast)
    mouths = []
    for (la, lo) in sp["gorge_mouths_latlon"]:
        r0, c0 = w.rc(la, lo)
        dd = np.hypot((cyx[:, 0] - r0) * w.dy, (cyx[:, 1] - c0) * w.dx)
        k = int(np.argmin(dd))
        if dd[k] <= 40.0:
            mouths.append(cyx[k].astype(float))
    lines = []
    for m in mouths:
        ms = min(massifs, key=lambda q: np.hypot((q["y"] - m[0]) * w.dy, (q["x"] - m[1]) * w.dx))
        msv = np.array([ms["y"], ms["x"]], float)
        p = msv + 50.0 * (m - msv) / (np.linalg.norm(m - msv) + 1e-9)
        d = (m - p) / (np.linalg.norm(m - p) + 1e-9)
        ln = [p.copy()]
        for _ in range(3000):
            to = m - p; dn = np.linalg.norm(to)
            if dn < 2:
                break
            d = 0.72 * d + 0.28 * to / dn + 0.16 * rng.normal(size=2)
            d /= np.linalg.norm(d)
            p = p + 1.5 * d
            ln.append(p.copy())
        ln.append(m.copy())
        lines.append(np.array(ln))
    gm, seqs = raster_lines(lines, body.shape, order=True)
    dg = w.edt(~gm)
    deff = dist + 28.0 * noise(fr, w, 90.0, keys + ("deff",), 2) - 55.0 * np.exp(-dg / 14.0)
    massm = np.zeros(body.shape, bool)
    mrr = []
    for ms in massifs:
        rr = w.dist_from(ms["y"], ms["x"]); th = w.ang_from(ms["y"], ms["x"])
        wob = 1.0 + 0.2 * np.sin(3 * th + rng.uniform(0, 6.28)) + 0.1 * noise(fr, w, 40.0, keys + ("massif", len(mrr)), 2)
        massm |= body & (rr <= ms["r"] * wob)
        mrr.append((rr / wob, ms))
    lfm = ndimage.uniform_filter(body.astype(np.float32), size=101)
    near_mouth = np.zeros(body.shape, bool)
    for m in mouths:
        near_mouth |= w.dist_from(m[0], m[1]) <= 55.0
    low = body & ~massm & (D < 24) & ((lfm < 0.55) | near_mouth)

    def share(mask):
        return float(w.area[mask].sum()) / tot

    def thr_for(target):
        vals = deff[body & ~massm & ~low]
        lo_, hi_ = float(vals.min()), float(vals.max())
        mid = lo_
        for _ in range(50):
            mid = 0.5 * (lo_ + hi_)
            if share((body & ~low & (deff >= mid)) | massm) > target:
                lo_ = mid
            else:
                hi_ = mid
        return mid
    d2 = thr_for(sp["shares"]["plateau_cover"])
    d1 = thr_for(sp["shares"]["high_plus_massif"])
    zone = np.zeros(body.shape, np.uint8)
    zone[body] = 33
    zone[body & (deff >= d2)] = 32
    zone[body & (deff >= d1)] = 31
    zone[low] = 34
    zone[massm] = 30
    # ---- the plan surface by band: margin 150-600 over deff in [0, d2], benches 600-1,300 in 3 treads over [d2, d1],
    # the high plateau 1,300-1,900 rising inland, the lowlands 0-150, the massifs as cones to 2,200-2,700
    B = sp["bands_m"]
    dmax = float(np.percentile(deff[body], 99.5))
    x_m = np.clip(deff / max(d2, 1.0), 0.0, 1.0)
    T = B["margin"][0] + (B["margin"][1] - B["margin"][0]) * x_m
    nt_ = sp["bench_treads"]
    xb = np.clip((deff - d2) / max(d1 - d2, 1.0), 0.0, 1.0) * nt_
    fl = np.floor(np.minimum(xb, nt_ - 1e-9)); frc = xb - fl
    stairs = (fl + smoothstep((frc - 0.72) / 0.28)) / nt_
    T = np.where(deff >= d2, B["bench"][0] + (B["bench"][1] - B["bench"][0]) * stairs, T)
    xh = np.clip((deff - d1) / max(dmax - d1, 1.0), 0.0, 1.0)
    T = np.where(deff >= d1, B["high"][0] + (B["high"][1] - B["high"][0]) * xh ** 0.8, T)
    T = T + 60.0 * np.clip(noise(fr, w, 40.0, keys + ("plateau_var",), 2), -1.5, 1.5) * (deff >= d2)
    T = np.where(low, B["low"][0] + 20.0 + (B["low"][1] - 20.0) * smoothstep(D / 24.0), T)
    for rr_, ms in mrr:
        cone = ms["S"] - (ms["S"] - B["high"][1]) * np.clip(rr_ / ms["r"], 0.0, 1.0) ** 0.8
        T = np.where(rr_ <= ms["r"], np.maximum(T, cone), T)
    T = np.where(body, T, 0.0)
    # ---- the gorges: graded floors from 600 m below the rim at the head to the sea at the drawn notch
    trunk = np.zeros(body.shape, bool); trunk_z = np.zeros(body.shape, np.float32)
    grep = []
    for seq in seqs:
        seq = [p_ for p_ in seq if body[p_]]
        if len(seq) < 10:
            continue
        sy_, sx_ = np.array([p_[0] for p_ in seq]), np.array([p_[1] for p_ in seq])
        sk = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(sy_) * w.dy, np.diff(sx_) * w.dxr[sy_[1:], 0]))])
        L = float(sk[-1])
        zh = max(float(ndimage.maximum_filter(T, size=9)[sy_[0], sx_[0]]) - sp["gorge_head_depth_m"], 50.0)
        prof = zh * (1.0 - sk / max(L, 1e-6)) ** sp["gorge_profile_exp"]
        prof = np.minimum.accumulate(prof)
        new = ~trunk[sy_, sx_]
        trunk[sy_, sx_] = True
        trunk_z[sy_[new], sx_[new]] = prof[new].astype(np.float32)
        grep.append(dict(length_km=round(L, 1), head_floor_m=round(zh, 1), head_rim_m=round(zh + sp["gorge_head_depth_m"], 1),
                         mouth_latlon=[round(float(w.LA[sy_[-1], sx_[-1]]), 3), round(float(w.LO[sy_[-1], sx_[-1]]), 3)]))
    # ---- the coast: R96's 20% on the windward headlands (not the lowlands), 100-300 m; graded elsewhere
    ck = cfg["coast"]
    pts = trace_outer(body)
    seg = contour_km(pts, w)
    n = len(pts)
    yy, xx = np.nonzero(body)
    cy0, cx0 = float(yy.mean()), float(xx.mean())
    lfp = ndimage.uniform_filter(body.astype(np.float32), size=81)[pts[:, 0], pts[:, 1]]
    th_wet = {"E": 0.0, "N": -np.pi / 2, "S": np.pi / 2, "W": np.pi}[sp["wet_quadrant"]]
    ang = np.arctan2((pts[:, 0] - cy0) * w.dy, (pts[:, 1] - cx0) * w.dx)
    score = lfp * (1.0 + 0.35 * np.cos(ang - th_wet)) + 0.05 * rng.random(n)
    # no cliffs on the embayment lowlands (low ground reaching >= 8 km inland, within 8 km of the point) nor at a gorge
    # mouth; the thin fringe the lowland rule leaves along straight coast is not an embayment
    lowdeep = ndimage.binary_dilation(low & (D >= 8.0), S8, 8)
    score[lowdeep[pts[:, 0], pts[:, 1]] | ndimage.binary_dilation(trunk, S8, 8)[pts[:, 0], pts[:, 1]]] = -1.0
    print("   Mon Alar coast eligible for cliffs (km):", round(float(seg[score > 0].sum()), 1), "of", round(float(seg.sum()), 1), flush=True)
    arcs = pick_cliffs(seg, score, ck["cliff_share"] * float(seg.sum()), rng, arc_km=(60.0, 260.0), gap_km=30.0,
                       gshare=tuple(tuple(v) for v in ck["graded_share_by_length_km"]))
    n40 = noise(fr, w, 40.0, keys + ("cliff_h",), 2)
    hc_pts = []
    for a in arcs:
        idx = arc_index(n, a["i0"], a["i1"])
        lo_, hi_ = ck["cliff_m"]
        base = float(rng.uniform(lo_, hi_))
        hcs = np.minimum(np.clip(base * (1.0 + 0.15 * np.clip(n40[pts[idx, 0], pts[idx, 1]], -2, 2)), lo_, hi_), ck["cliff_cap_m"])
        hc_pts.append(hcs)
        a["hc_m_min_mean_max"] = [round(float(hcs.min()), 1), round(float(hcs.mean()), 1), round(float(hcs.max()), 1)]
        a["graded_km"] = round(float(sum(g_[2] for g_ in a["graded"])), 1)
    zf, Dk, cwL, hc_c, cliff, coast = coast_profile(w, body, T, pts, seg, arcs, hc_pts, None, ck["cliff_ramp_km"], ck["end_taper_km"])
    lines_r = np.zeros(body.shape, np.uint8); lines_r[gm & body] |= LINE_GORGE
    out.update(zone=zone, z=zf, dcoast=Dk, cliff_w=cwL, cliff_h=hc_c, cliff=cliff, lines=lines_r, held=np.zeros(body.shape, bool),
               sub=np.zeros(body.shape, np.uint8), trunk=trunk, trunk_z=trunk_z, dg=dg)
    info = dict(massifs=[dict(rc_frame=[int(ms["y"] + w.y0), int(ms["x"] + w.x0)], latlon=[round(float(w.LA[ms["y"], ms["x"]]), 3), round(float(w.LO[ms["y"], ms["x"]]), 3)],
                              r_km=ms["r"], summit_m=round(ms["S"], 1)) for ms in massifs],
                gorges=grep, gorge_mouths_snapped=len(mouths), bench_deff_km=[round(float(d2), 1), round(float(d1), 1)],
                plateau_cover=round(share(np.isin(zone, (30, 31, 32))), 4), high_plus_massif=round(share(np.isin(zone, (30, 31))), 4))
    return info, pts, seg, arcs


# ------------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", required=True)
    ap.add_argument("--outline", required=True, help="the outline run folder (outline.npz)")
    ap.add_argument("--outline-key", default="island_post")
    ap.add_argument("--lobe-key", default="lobe_post")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--slug", default="farhold_group")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t0 = time.time()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    cfg = dict(seed=int(spec["seed"]), seed_key=spec["seed_key"], plains=spec["plains"], coast=spec["coast"])
    fr = Frame(a.frame, a.slug)
    O = np.load(Path(a.outline) / "outline.npz")
    isl = O[a.outline_key].astype(np.uint8)
    lobe = O[a.lobe_key] if a.lobe_key in O.files else np.zeros_like(isl)
    foreign = O["foreign"].astype(bool) if "foreign" in O.files else np.zeros(isl.shape, bool)
    assert isl.shape == (fr.H, fr.W), (isl.shape, fr.H, fr.W)
    H, W = fr.H, fr.W
    zone = np.zeros((H, W), np.uint8); z = np.zeros((H, W), np.float32); dco = np.zeros((H, W), np.float32)
    cw = np.zeros((H, W), np.float32); ch = np.zeros((H, W), np.float32); cl = np.zeros((H, W), np.uint8)
    lines = np.zeros((H, W), np.uint8); held = np.zeros((H, W), bool); sub = np.zeros((H, W), np.uint8)
    cone = np.zeros((H, W), np.uint16); cirq = np.zeros((H, W), np.uint8)
    trunk = np.zeros((H, W), bool); trunk_z = np.zeros((H, W), np.float32)
    report = dict(producer=Path(__file__).name, slug=a.slug, generation=out.name, date=str(date.today()),
                  authority=spec["authority"], inputs=dict(frame=str(a.frame), outline=str(a.outline), outline_key=a.outline_key, spec=str(a.spec),
                                                           spec_name=spec["spec"]),
                  seeds=dict(project=cfg["seed"], key=cfg["seed_key"], schema=SS.SEED_SCHEMA), islands={})
    for name, sp in spec["islands"].items():
        iid = int(sp["id"])
        body_f = isl == iid
        if not body_f.any():
            report["islands"][name] = dict(missing=True)
            continue
        w = Win(fr, body_f, pad=12)
        body = body_f[w.sl]
        keys = (cfg["seed_key"], name)
        res = {}
        ti = time.time()
        if sp["kind"] == "titha":
            info, pts, seg, arcs = titha(fr, w, body, (lobe[w.sl] == sp["lobe_code"]) & body, sp, cfg, keys, res)
        elif sp["kind"] == "old_shield":
            sm = (lobe[w.sl] == sp["lobe_code"]) & body if sp.get("lobe_code") else None
            info, pts, seg, arcs = (old_shield_v3 if sp.get("radial_v3") else old_shield)(fr, w, body, sm, sp, cfg, keys, name, res)   # v3 (R112-3)
        elif sp["kind"] == "trap_plateau":
            info, pts, seg, arcs = mon_alar(fr, w, body, sp, cfg, keys, res)
        else:
            raise SystemExit(f"unknown kind {sp['kind']}")
        bsl = body
        zone[w.sl][bsl] = res["zone"][bsl]
        z[w.sl][bsl] = res["z"][bsl].astype(np.float32)
        dco[w.sl][bsl] = res["dcoast"][bsl].astype(np.float32)
        cw[w.sl][bsl] = res["cliff_w"][bsl].astype(np.float32)
        ch[w.sl][bsl] = res["cliff_h"][bsl]
        cl[w.sl][bsl] = res["cliff"][bsl]
        lines[w.sl][bsl] = res["lines"][bsl]
        held[w.sl][bsl] = res["held"][bsl]
        sub[w.sl][bsl] = res["sub"][bsl]
        if "cone" in res:
            cone[w.sl][bsl] = res["cone"][bsl]
        if "cirque" in res:
            cirq[w.sl][bsl] = res["cirque"][bsl] + np.where(res["cirque"][bsl] > 0, 10 * iid, 0).astype(np.uint8)
        if "trunk" in res:
            trunk[w.sl][bsl] = res["trunk"][bsl]
            trunk_z[w.sl][bsl] = res["trunk_z"][bsl]
        coast_km = float(seg.sum())
        ar = w.area
        ztab = []
        for code in sorted(set(np.unique(res["zone"][body]).tolist())):
            m_ = body & (res["zone"] == code)
            zz_ = res["z"][m_]
            ztab.append(dict(code=int(code), zone=ZONE.get(int(code), str(code)), km2=round(float(ar[m_].sum()), 0),
                             share=round(float(ar[m_].sum()) / float(ar[body].sum()), 4),
                             plan_m_p5_p50_p95=[round(float(np.percentile(zz_, q_)), 0) for q_ in (5, 50, 95)]))
        cliff_km = float(sum(a_["km"] for a_ in arcs)); graded_km = float(sum(a_.get("graded_km", 0.0) for a_ in arcs))
        hcmax = max((a_["hc_m_min_mean_max"][2] for a_ in arcs), default=0.0)
        report["islands"][name] = dict(id=iid, kind=sp["kind"], window_yxyx=[w.y0, w.y1, w.x0, w.x1], area_km2=round(float(ar[body].sum()), 1),
                                       outer_coast_km=round(coast_km, 1), cliff_km=round(cliff_km, 1), cliff_share=round(cliff_km / coast_km, 4),
                                       graded_patch_km=round(graded_km, 1), cliff_top_max_m=hcmax, cliff_cap_m=cfg["coast"]["cliff_cap_m"],
                                       cliff_cap_ok=bool(hcmax <= cfg["coast"]["cliff_cap_m"]),
                                       arcs=[{k_: v_ for k_, v_ in a_.items() if k_ not in ("i0", "i1")} for a_ in arcs],
                                       plan_max_m=round(float(res["z"][body].max()), 1), plan_mean_m=round(float((res["z"][body] * ar[body]).sum() / ar[body].sum()), 1),
                                       zones=ztab, seconds=round(time.time() - ti, 1), **info)
        print(name, json.dumps({k_: report["islands"][name][k_] for k_ in ("area_km2", "outer_coast_km", "cliff_share", "cliff_top_max_m", "plan_max_m", "plan_mean_m", "seconds")}), flush=True)
    land = isl > 0
    cls = np.where(land, 12, 0).astype(np.uint8)
    z = np.where(land, z, 0.0).astype(np.float32)
    out.mkdir(parents=True)
    meta = dict(producer=Path(__file__).name, slug=a.slug, classes={"0": "water (sea; Titha's V inlet as sea, ADQ-155; other sheets' land, see foreign)",
                                                                       "12": "world-island land (the plan zones in `zone`; uplands join Stage D through the field)"},
                frame=fr.rec.get("slug"), H=H, W=W)
    np.savez_compressed(out / f"{a.slug}_partition.npz", cls=cls, valley_id=np.zeros((H, W), np.int16), corridor_id=np.zeros((H, W), np.int16),
                        lake_id=np.zeros((H, W), np.int16), land_final=land, island_id=isl, sub_id=sub, zone=zone, foreign=foreign,
                        cliff=cl, cliff_h=ch, cliff_w=cw, dcoast_km=dco, lines=lines, trunk=trunk, trunk_z=trunk_z, held=held, cone=cone,
                        cirque=cirq, _meta=np.array(json.dumps(meta)))
    np.save(out / f"{a.slug}_elev_feathered.npy", z)
    report["totals"] = dict(land_km2=round(float((land * fr.area_r[:, None]).sum()), 1), foreign_px=int(foreign.sum()),
                            plan_max_m=round(float(z.max()), 1), summit_cells_at_6500=int((z >= 6500.0 - 1e-6).sum()),
                            cliff_cap_ok_all=all(v_.get("cliff_cap_ok", True) for v_ in report["islands"].values()), seconds=round(time.time() - t0, 1))
    (out / f"{a.slug}_partition.json").write_text(json.dumps(report, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    # an overview plate: the zones and the plan surface (fixed light), 1/2
    f = 2
    zs_ = z[::f, ::f].astype(np.float64)
    gy_, gx_ = np.gradient(zs_, 2.0 * 1000.0)
    az, el = np.radians(315.0), np.radians(45.0)
    slope = np.arctan(np.hypot(gx_, gy_) * 3.0); aspect = np.arctan2(-gx_, gy_)
    hs = np.clip(np.sin(el) * np.cos(slope) + np.cos(el) * np.sin(slope) * np.cos(az - aspect), 0, 1)
    pal = {0: (205, 226, 240), 10: (168, 112, 86), 11: (92, 58, 48), 12: (204, 168, 112), 13: (224, 204, 146), 14: (196, 208, 138),
           15: (150, 196, 122), 16: (136, 186, 128), 20: (150, 100, 80), 21: (178, 136, 176), 22: (220, 196, 136), 23: (192, 142, 96),
           24: (152, 198, 124), 25: (138, 202, 150), 30: (150, 100, 80), 31: (208, 180, 122), 32: (232, 214, 162), 33: (176, 126, 96), 34: (152, 198, 124),
           17: (122, 80, 66), 18: (186, 120, 92)}
    zr = zone[::f, ::f]
    rgb = np.zeros(zr.shape + (3,), np.uint8)
    for c_, col in pal.items():
        rgb[zr == c_] = col
    rgb[(cl[::f, ::f] == 1)] = (200, 0, 0); rgb[(cl[::f, ::f] == 2)] = (255, 170, 0)
    rgb[(lines[::f, ::f] & (LINE_CANYON | LINE_GORGE)) > 0] = (60, 30, 20)
    rgb[(lines[::f, ::f] & LINE_RIFT) > 0] = (225, 40, 150)          # v2: the rift crests
    im2 = (np.stack([hs] * 3, -1) * 230 + 20).astype(np.uint8); im2[~land[::f, ::f]] = (170, 195, 215)
    cv = Image.new("RGB", (2 * rgb.shape[1] + 10, rgb.shape[0] + 30), (245, 245, 240))
    d = ImageDraw.Draw(cv)
    d.text((6, 6), f"l3_world_island_layout_v3 {a.slug}: zones + cliff arcs (red; graded patches orange) + canyon/gorge courses | the plan surface (fixed light, 1/{f})", fill=(0, 0, 0))
    cv.paste(Image.fromarray(rgb), (0, 30)); cv.paste(Image.fromarray(im2), (rgb.shape[1] + 10, 30))
    cv.save(out / f"{a.slug}_layout_plate.png")
    print(json.dumps(report["totals"]), flush=True)


if __name__ == "__main__":
    main()
