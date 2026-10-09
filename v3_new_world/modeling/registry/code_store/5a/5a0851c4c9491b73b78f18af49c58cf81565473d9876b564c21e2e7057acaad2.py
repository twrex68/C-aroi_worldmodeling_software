#!/usr/bin/env python3
"""
l3_glacial_v5.py (2026-10-01, agent_K; Stage H, R112-2 / ADQ-162) -- v4 + three opt-in world-island options: --ice-limit-band
LO,HI (a seeded terminus per glacier inside the band; no carving below it), --troughs follow (troughs widen the existing
valleys), --cirques open (amphitheatres at the heads of existing valleys, open downslope, varied, coalescing). With none of
them every sheet == v4.
l3_glacial_v4.py (2026-10-01, agent_K; Stage H) -- v3 with the districts loader v2 (+ the sparse generation v11 that
carries the world-island sheets); every other sheet == v3.
l3_glacial_v3.py (2026-09-29, agent_J) -- v2 with the sheet geometry through cearoi_s12_sheet_geom_v1 (the window's frame and
the mean steps from the adapter), so Polnaria (the azeq sheet) runs; the ten sheets == v2 bit-exact.

l3_glacial_v2.py -- v1 with the fjord-family trough geometry as parameters (--fjord-w0/-wmax/-g0/-gmax/-rcap; the
fjord calibration, R93-1) and the created (not total) depth on the trough-lake candidates.

l3_glacial_v1.py -- Stage E, the glacial pass (architecture §E; ADQ-83 (a) accepted in R85: glacial sculpture where the
district is flagged glacial OR the range crest sits above the local snowline; scope re-read after climate pass 3).
Declared as LANDFORM GEOMETRY, not ice physics; every number is a candidate judged on the plates.

    python l3_glacial_v1.py --slug lp --field <Stage C dir> --lem <Stage D dir> --out <new dir>

1. SOURCES (ice accumulation areas), inside the sculpt domain (the Stage D domain + unprotected valley/pass-corridor
   cells + unprotected plain cells of fjord-coast district blocks, so fjord troughs reach the coast):
     - the R33-1 glacial overlay blocks (glacial_overlay_20260920_v1: LP's selected cold-latitude chunks + E038);
     - the fjord (8) and old-glaciated (17) families;
     - the snowline proxy (PROVISIONAL until pass 3): L8 p2d peak SWE >= SWE_G mm on the Stage D surface's mountain cells.
2. GLACIATED TRUNKS: on the Stage D surface's D8 network, cells whose ice-source catchment acc_g >= A_G0 km2 and whose
   catchment is at least half ice source (valley glaciers descend from the sources until the share falls below 1/2).
3. OVERDEEPENING: trunk floors lowered by min(G_MAX, G0 (acc_g / A_G0)^0.3), never more than 35% of the local 10-km relief.
4. U-TROUGHS: every cell within the half-width w = W0 (acc_g / A_G0)^0.3 km (<= W_MAX) of its nearest trunk cell is
   re-profiled toward the trunk floor f: z' = f + (z - f) * max(0, (t - FF) / (1 - FF)), t = d / w (flat floor FF w,
   walls steepening to the trough shoulder, continuous at t = 1); only lowering. Tributary troughs are not regraded to the
   deepened trunk, so they HANG where the trunk was overdeepened.
5. CIRQUES at the trunk heads at or above CIRQUE_MIN_M: bowls of radius R_C km, floor D_C m (+-3% seeded) below the head, z' = h + (z - h) (d / R_C)^2.
   Arêtes are below the native pixel (~2 km) and are not drawn (declared).
6. INFILL: the closed basins the pass creates (overdeepenings, cirque tarns) are filled to their sills (sediment flats;
   capped at the pre-pass height); their footprints are listed as TROUGH-LAKE CANDIDATES for the author (new water bodies
   are the author's call, R84-4 spirit) -- not added to the partition.
7. Protected cells, lone summits (the 0.5-m top set) and every cell outside the sculpt domain are bit-exact.
Outputs <slug>_glacial.npy (heights), <slug>_glacial_touched.npy (bool), candidates.json, report.json, plate.
"""
import argparse
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_s12_sheet_geom_v1 as SGEO     # v3: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)
import cearoi_seeds_v1 as SS

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SEED = 20260918
BLOCK = 96
SWE_G = 1000.0         # mm peak SWE: the provisional snowline proxy (pass 3 re-reads the scope)
A_G0 = 25.0            # km2 ice catchment for a glaciated trunk
G0, G_MAX = 60.0, 350.0
W0, W_MAX = 2.0, 9.0   # km half-width
FF = 0.3
R_C, D_C = 2.5, 110.0  # km, m
CIRQUE_MIN_M = 500.0   # cirques only at heads at or above this height (declared)
# v5 (R112-2), used only by the opt-in options
TAPER_M = 400.0                         # the deepening / width taper above a glacier's terminus (m)
TF_MIN, TF_K = 10.0, 1.5                # --troughs follow: deepening <= TF_MIN + TF_K x the valley's own depth (m)
TF_VD_MIN = 12.0                        # --troughs follow: a trunk cell is glaciated only in a valley >= 12 m deep (within 1 cell)
TF_MIN_CELLS = 8                        # --troughs follow: ... and in a continuous valley piece of >= 8 trunk cells
CQ_VD_MIN, CQ_ABOVE_T = 25.0, 300.0     # --cirques open: a head with a valley >= 25 m deep nearby, >= 300 m above its terminus
CQ_R_KM, CQ_D_M, CQ_R_UP = (4.0, 7.0), (60.0, 160.0), 0.5
CQ_N = 16                               # --cirques open (without --troughs follow): the longest glaciers that carry an amphitheatre
TF_N = 16                               # --troughs follow: the longest glaciers kept whole (head to terminus); their heads carry the amphitheatres
CQ_VD_WALK, CQ_UP_KM = 10.0, 15.0      # --cirques open: walk up the valley from the trunk head while it is >= 10 m deep, <= 15 km


def blocks_to_px(blk, H, W):
    a = np.kron(blk, np.ones((BLOCK, BLOCK), blk.dtype))
    return np.pad(a, ((0, max(0, H - a.shape[0])), (0, max(0, W - a.shape[1]))), mode="edge")[:H, :W]


def network(z, geom, outlets, w=None):
    H, W = z.shape
    gyy = np.ascontiguousarray(geom["gyy"], np.float32).ravel(); gxy = np.ascontiguousarray(geom["gxy"], np.float32).ravel()
    gyx = np.ascontiguousarray(geom["gyx"], np.float32).ravel(); gxx = np.ascontiguousarray(geom["gxx"], np.float32).ravel()
    area = np.ascontiguousarray(geom["area_km2"], np.float64).ravel()
    seeds = np.ascontiguousarray(outlets)
    zf = E5.fill_epsilon(z.astype(np.float64), seeds, 1e-4, np.ones(8, np.float64), False)
    recv, dist = E5.steepest_receivers(zf, seeds.ravel(), gyy, gxy, gyx, gxx, H, W, False)
    order = np.argsort(zf, kind="stable").astype(np.int32)
    acc = np.zeros(H * W, np.float64)
    E5.accumulate_area(order, recv, area, acc)
    accg = None
    if w is not None:
        accg = np.zeros(H * W, np.float64)
        E5.accumulate_area(order, recv, area * w.ravel(), accg)
        accg = accg.reshape(H, W)
    return zf, recv, acc.reshape(H, W), accg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--field", required=True)
    ap.add_argument("--lem", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fjord-w0", type=float, default=W0)
    ap.add_argument("--fjord-wmax", type=float, default=W_MAX)
    ap.add_argument("--fjord-g0", type=float, default=G0)
    ap.add_argument("--fjord-gmax", type=float, default=G_MAX)
    ap.add_argument("--fjord-rcap", type=float, default=0.35)
    ap.add_argument("--ice-limit-band", default="", help="v5: LO,HI m -- a seeded terminus per glacier inside the band; no carving below it")
    ap.add_argument("--troughs", default="v1", choices=("v1", "follow"), help="v5: follow = troughs widen the existing valleys")
    ap.add_argument("--cirques", default="v1", choices=("v1", "open"), help="v5: open = amphitheatres at existing valley heads, open downslope")
    a = ap.parse_args()
    slug, out = a.slug, Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    t0 = time.perf_counter()
    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")
    lemrep = json.loads((Path(a.lem) / "report.json").read_text(encoding="utf-8"))
    y0w, x0w, hw, ww = lemrep["window"]
    sw = (slice(y0w, y0w + hw), slice(x0w, x0w + ww))
    prot, outl, fam = F["protect"][sw], F["outlets"][sw].copy(), F["family"][sw]
    part = lemrep["partition"]
    cls_f = np.load(RF / part / f"{slug}_partition.npz")["cls"]
    Hf, Wf = cls_f.shape
    cls = cls_f[sw]
    if (hw, ww) != (Hf, Wf):
        outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    zD = np.load(Path(a.lem) / f"{slug}_lem.npy").astype(np.float64)
    dom = np.load(Path(a.lem) / f"{slug}_lem_domain.npy")
    H, W = zD.shape
    nt = SGEO.sheet_geom(slug, Hf, Wf)     # v3: the adapter (the ten sheets: v2's NativeTransform arithmetic; Polnaria: azeq)
    geom = nt.geom_grid(np.arange(y0w, y0w + H, dtype=np.float64), np.arange(x0w, x0w + W, dtype=np.float64))
    dy, dx = nt.mean_step_km(); step = 0.5 * (dy + dx)
    gyy_l = np.hypot(np.asarray(geom['gyy'], np.float64), np.asarray(geom['gxy'], np.float64))   # local N-S cell length (km)
    gxx_l = np.hypot(np.asarray(geom['gyx'], np.float64), np.asarray(geom['gxx'], np.float64))   # local E-W cell length (km)
    import cearoi_districts_loader_v2 as DL     # v4: + the Stage H generation v11 (sparse; every other sheet == v3)
    dfam = blocks_to_px(DL.load_districts(slug, purpose="terrain")["district"].astype(np.uint8), Hf, Wf)[sw]
    gpath = RF / "glacial_overlay_20260920_v1" / f"{slug}_glacial.npz"
    gflag = blocks_to_px(np.load(gpath)["glacial"].astype(np.uint8), Hf, Wf)[sw].astype(bool) if gpath.exists() else np.zeros((H, W), bool)
    swe = np.asarray(np.load(RF / f"l8_routing_20260924_v16_p2d_{slug}/{slug}_l8.npz", mmap_mode="r")["swe_peak_mm"][sw], np.float32)
    swe = np.nan_to_num(swe, nan=0.0)
    # ---- 1 sculpt domain and ice sources
    sculpt = (dom | (np.isin(cls, (8, 9)) & ~prot) | ((dfam == 8) & (cls == 12) & ~prot)) & ~prot
    lone_top = np.zeros((H, W), bool)
    lab_l, n_l = ndimage.label(cls == 5, np.ones((3, 3), bool))
    for i, sl in enumerate(ndimage.find_objects(lab_l), 1):
        if sl is None:
            continue
        m = lab_l[sl] == i
        zi = zD[sl]; top = zi[m].max()
        lone_top[sl] |= m & (zi >= top - 0.5)
    sculpt &= ~lone_top
    src_flag = gflag & sculpt
    src_fam = np.isin(fam, (8, 17)) & sculpt
    src_swe = (swe >= SWE_G) & dom
    src = src_flag | src_fam | src_swe
    # ---- 2 glaciated trunks
    zf, recv, acc, accg = network(zD, geom, outl, src.astype(np.float64))
    trunk = sculpt & (accg >= A_G0) & (accg >= 0.5 * acc)
    v5 = dict(ice_limit_band=a.ice_limit_band or None, troughs=a.troughs, cirques=a.cirques)
    Tcell = None
    if a.ice_limit_band:                         # v5: a terminus per glacier (a tree of trunk cells, keyed by its lowest cell)
        lo_, hi_ = (float(v_) for v_ in a.ice_limit_band.split(","))
        rrv = recv.ravel(); trv = trunk.ravel(); zfr = np.asarray(zf).ravel()
        tid = np.nonzero(trv)[0]
        term = np.full(H * W, -1, np.int64)
        for i_ in tid[np.argsort(zfr[tid], kind="stable")]:       # downstream first
            r_ = rrv[i_]
            term[i_] = term[r_] if (r_ >= 0 and trv[r_]) else i_
        uniq = np.unique(term[tid])
        Tv = np.array([float(SS.rng(SEED, slug, "glacial_v5", "terminus", int(u_ // W), int(u_ % W)).uniform(lo_, hi_)) for u_ in uniq])
        Tm = np.full(H * W, np.inf); Tm[tid] = Tv[np.searchsorted(uniq, term[tid])]
        Tcell = Tm.reshape(H, W)
        n0 = int(trunk.sum())
        trunk = trunk & (zD >= Tcell)
        v5.update(glaciers=int(uniq.size), terminus_m_p10_p50_p90=[round(float(np.percentile(Tv, q_)), 1) for q_ in (10, 50, 90)] if uniq.size else None,
                  trunk_px_before_limit=n0, trunk_px_after_limit=int(trunk.sum()))
    rr = recv.ravel()
    tr = trunk.ravel()
    has_td = np.zeros(H * W, bool)
    idx = np.nonzero(tr & (rr >= 0))[0]
    has_td[rr[idx]] = True
    heads = trunk & ~has_td.reshape(H, W)
    # ---- 3 overdeepening (relative to the local 10-km relief)
    n10 = max(3, int(round(10.0 / step)) | 1)
    relief10 = ndimage.maximum_filter(zD, size=n10) - zD
    ratio = np.clip(accg / A_G0, 1.0, None)
    fjf = np.isin(fam, (8, 17))                                    # v2: fjord / old-glaciated trunks take the fjord set
    g0c = np.where(fjf, a.fjord_g0, G0); gmc = np.where(fjf, a.fjord_gmax, G_MAX); rcc = np.where(fjf, a.fjord_rcap, 0.35)
    deep = np.where(trunk, np.minimum(np.minimum(gmc, g0c * ratio ** 0.3), rcc * relief10), 0.0)
    del g0c, gmc, rcc
    vd = None
    if a.troughs == "follow" or a.cirques == "open":     # v5: the valleys' own depth (grey closing over a 3-cell disc)
        yy_, xx_ = np.mgrid[-3:4, -3:4]
        vd = ndimage.grey_closing(zD, footprint=(yy_ ** 2 + xx_ ** 2) <= 9) - zD
        vd[ndimage.binary_dilation(prot, iterations=2)] = 0.0       # a held hollow (a pit crater, the caldera) is no valley
    main_heads = []
    if a.troughs == "follow":
        # the glaciated trunk = (1) the TF_N LONGEST glaciers, whole (continuous U-troughs from the head to the terminus), and
        # (2) elsewhere only trunk cells IN an existing valley (>= TF_VD_MIN deep, in pieces >= TF_MIN_CELLS): on a barely cut
        # shield the rest of the D8 trunk net is straight radial lines a trough would comb, and short pieces read as dents
        n_t0 = int(trunk.sum()); trr = trunk.ravel()
        has_td = np.zeros(H * W, bool); idx = np.nonzero(trr & (rr >= 0))[0]; has_td[rr[idx]] = True
        glen = []
        for y0_, x0_ in zip(*np.nonzero(trunk & ~has_td.reshape(H, W))):
            c_ = y0_ * W + x0_; path = []
            while c_ >= 0 and trr[c_] and len(path) < 10 * H:
                path.append(c_); c_ = rr[c_]
            glen.append((len(path), int(y0_), int(x0_), path))
        glen.sort(key=lambda t_: (-t_[0], t_[1], t_[2]))
        mainm = np.zeros(H * W, bool)
        for n_, y0_, x0_, path in glen[:TF_N]:
            mainm[path] = True; main_heads.append((y0_, x0_))
        vall = trunk & (ndimage.maximum_filter(vd, size=3) >= TF_VD_MIN)
        lab_t, n_t = ndimage.label(vall, np.ones((3, 3), bool))
        if n_t:
            szt = np.bincount(lab_t.ravel()); keep = szt >= TF_MIN_CELLS; keep[0] = False
            vall = keep[lab_t]
        del lab_t
        trunk = vall | mainm.reshape(H, W)
        deep = np.where(trunk, np.minimum(deep, TF_MIN + TF_K * vd), 0.0)
        v5.update(trunk_px_before_valley_rule=n_t0, trunk_px_main_glaciers=int(mainm.sum()), trunk_px_valley_pieces=int(vall.sum()),
                  trunk_px_glaciated=int(trunk.sum()), main_glaciers=len(main_heads))
        has_td = np.zeros(H * W, bool); idx = np.nonzero(trunk.ravel() & (rr >= 0))[0]; has_td[rr[idx]] = True
        heads = trunk & ~has_td.reshape(H, W)
    taper = None
    if Tcell is not None:
        taper = np.where(np.isfinite(Tcell), np.clip((zD - Tcell) / TAPER_M, 0.0, 1.0), 1.0)
        taper = taper * taper * (3.0 - 2.0 * taper)
        deep = deep * taper
    floor = np.where(trunk, zD - deep, np.nan)
    floor = np.where(trunk & (floor < 1.0), np.minimum(zD, 1.0), floor)
    # ---- 4 U-troughs
    z = zD.copy()
    if trunk.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~trunk, sampling=(float(np.median(gyy_l)), float(np.median(gxx_l))), return_indices=True)
        Yg, Xg = np.indices((H, W))
        dist = np.hypot((Yg - iy) * gyy_l, (Xg - ix) * gxx_l)            # local metric (km)
        del Yg, Xg
        wkm = np.where(fjf, np.minimum(a.fjord_wmax, a.fjord_w0 * ratio ** 0.3), np.minimum(W_MAX, W0 * ratio ** 0.3))
        if taper is not None:
            wkm = wkm * (0.4 + 0.6 * taper)              # v5: the trough narrows to its terminus
        wn = wkm[iy, ix]
        near = sculpt & (dist < wn)
        ny, nx_ = np.nonzero(near)
        f = floor[iy[ny, nx_], ix[ny, nx_]]
        t = dist[ny, nx_] / wn[ny, nx_]
        zc = z[ny, nx_]
        prof = np.clip((t - FF) / (1.0 - FF), 0.0, 1.0)
        zn = np.where(zc > f, f + (zc - f) * prof, zc)
        z[ny, nx_] = np.minimum(zc, zn)
        z[trunk] = np.minimum(z[trunk], floor[trunk])
        del dist, iy, ix, wn
    # ---- 5 cirques at the heads
    if a.cirques == "open":                      # v5: amphitheatres at the heads of existing valleys, open downslope
        hv = heads & (ndimage.maximum_filter(vd, size=5) >= CQ_VD_MIN) & (z >= CIRQUE_MIN_M)
        if Tcell is not None:
            hv &= zD >= Tcell + CQ_ABOVE_T
        z0c = z.copy(); low = np.zeros((H, W))
        rngc = SS.rng(SEED, slug, "glacial_v5", "cirques")
        zlo = float(a.ice_limit_band.split(",")[1]) if a.ice_limit_band else CIRQUE_MIN_M
        cq = []
        # the VALLEY head above each trunk head: walk up the main stem (the donor draining most) while the valley stays
        # >= CQ_VD_WALK deep, at most CQ_UP_KM -- the amphitheatre sits where the existing valley begins
        accr = acc.ravel(); don = np.nonzero(rr >= 0)[0]
        o_ = np.lexsort((accr[don], rr[don])); last = np.r_[rr[don][o_][1:] != rr[don][o_][:-1], True]
        mainup = np.full(H * W, -1, np.int64); mainup[rr[don][o_][last]] = don[o_][last]
        vdr = vd.ravel(); seen_h = set()
        starts = []
        # only the longest glaciers carry an amphitheatre (their heads high on the cone, so they coalesce there): many small
        # ones on a barely cut shield read as isolated dents. With --troughs follow: the TF_N main glaciers' heads; else the
        # CQ_N longest of the heads with a valley
        if main_heads:
            cands = [(y0_, x0_) for (y0_, x0_) in main_heads if (Tcell is None or zD[y0_, x0_] >= Tcell[y0_, x0_] + CQ_ABOVE_T)]
        else:
            trr = trunk.ravel(); glen = []
            for y0_, x0_ in zip(*np.nonzero(hv)):
                c_ = y0_ * W + x0_; n_ = 0
                while c_ >= 0 and trr[c_] and n_ < 10 * H:
                    c_ = rr[c_]; n_ += 1
                glen.append((n_, int(y0_), int(x0_)))
            glen.sort(key=lambda t_: (-t_[0], t_[1], t_[2]))
            cands = [(y0_, x0_) for _, y0_, x0_ in glen[:CQ_N]]
        for y0_, x0_ in cands:
            c_ = y0_ * W + x0_; walked = 0.0
            while walked < CQ_UP_KM:
                u_ = mainup[c_]
                if u_ < 0 or vdr[u_] < CQ_VD_WALK or not sculpt.ravel()[u_]:
                    break
                walked += float(np.hypot((u_ // W - c_ // W) * gyy_l[y0_, x0_], (u_ % W - c_ % W) * gxx_l[y0_, x0_])); c_ = int(u_)
            if c_ not in seen_h:
                seen_h.add(c_); starts.append((c_ // W, c_ % W))
        for y, x in starts:
            c_ = y * W + x
            for _ in range(4):
                if rr[c_] < 0:
                    break
                c_ = rr[c_]
            vy_, vx_ = (c_ // W - y) * gyy_l[y, x], (c_ % W - x) * gxx_l[y, x]
            nrm = float(np.hypot(vy_, vx_))
            Rk = float(rngc.uniform(*CQ_R_KM)) * (1.0 + CQ_R_UP * float(np.clip((zD[y, x] - zlo) / 2000.0, 0.0, 1.0)))
            Dq = float(rngc.uniform(*CQ_D_M))
            if nrm <= 0:
                continue
            uy, ux = vy_ / nrm, vx_ / nrm
            rp = int(np.ceil(1.6 * Rk / float(min(gyy_l[y, x], gxx_l[y, x])))) + 1
            ya, yb, xa, xb = max(0, y - rp), min(H, y + rp + 1), max(0, x - rp), min(W, x + rp + 1)
            yy, xx = np.mgrid[ya:yb, xa:xb]
            py, px = (yy - y) * gyy_l[y, x], (xx - x) * gxx_l[y, x]
            d_ = np.hypot(py, px)
            # the amphitheatre is the head's own CATCHMENT within R (its rim the drainage divides: neighbouring
            # amphitheatres meet in aretes), deepest at the head; it opens down the valley (the spout fades 1.5 R down it)
            gi = (yy * W + xx).ravel(); rl = rr[gi]
            inn = np.zeros(gi.size, bool); inn[(gi == y * W + x)] = True
            pos = {int(g_): k_ for k_, g_ in enumerate(gi)}
            rk_ = np.array([pos.get(int(r_), -1) for r_ in rl])
            for _ in range(4 * rp):
                grow = ~inn & (rk_ >= 0) & inn[np.maximum(rk_, 0)] & (d_.ravel() <= Rk)
                if not grow.any():
                    break
                inn |= grow
            inn = inn.reshape(d_.shape)
            u = py * uy + px * ux; v = -py * ux + px * uy                    # along (downslope) / across, from the head
            bowl = np.where(inn, np.clip(1.0 - (d_ / Rk) ** 2, 0.0, 1.0), 0.0)
            spout = np.where(u > 0.0, np.clip(1.0 - (v / (0.6 * Rk)) ** 2, 0.0, 1.0) * np.clip(1.0 - u / (1.5 * Rk), 0.0, 1.0), 0.0)
            L = Dq * np.maximum(bowl, spout)
            ok = sculpt[ya:yb, xa:xb]
            sl_ = low[ya:yb, xa:xb]; sl_[ok] = np.maximum(sl_[ok], L[ok])
            cq.append((Rk, Dq))
        z = np.minimum(z, z0c - low)
        v5.update(cirques_cut=len(cq), cirque_r_km_p10_p50_p90=[round(float(np.percentile([c_[0] for c_ in cq], q_)), 2) for q_ in (10, 50, 90)] if cq else None,
                  cirque_depth_m_p10_p50_p90=[round(float(np.percentile([c_[1] for c_ in cq], q_)), 1) for q_ in (10, 50, 90)] if cq else None,
                  heads=int(heads.sum()), heads_with_valley=int(hv.sum()), valley_heads=len(starts))
    hy, hx = np.nonzero(heads & (z >= CIRQUE_MIN_M) & (a.cirques == "v1"))
    rng = SS.rng(SEED, slug, "glacial_v1", "cirques")
    rpx = int(np.ceil(R_C / float(gxx_l.min()))) + 1
    for y, x in zip(hy, hx):
        dc = D_C * float(rng.uniform(0.97, 1.03))
        h = max(z[y, x] - dc, min(float(z[y, x]), 1.0))
        ya, yb, xa, xb = max(0, y - rpx), min(H, y + rpx + 1), max(0, x - rpx), min(W, x + rpx + 1)
        yy, xx = np.mgrid[ya:yb, xa:xb]
        d = np.hypot((yy - y) * gyy_l[y, x], (xx - x) * gxx_l[y, x]) / R_C
        sub = z[ya:yb, xa:xb]; ok = (d < 1.0) & sculpt[ya:yb, xa:xb] & (sub > h)
        sub[ok] = np.minimum(sub[ok], h + (sub[ok] - h) * d[ok] ** 2)
    # ---- 6 infill the created closed basins (to the sill, capped at the pre-pass height); list candidates
    z = np.maximum(z, np.minimum(zD, 1.0))
    changed = z < zD - 1e-6
    zfill = np.asarray(E5.fill_epsilon(z, np.ascontiguousarray(outl), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)
    zfill0 = np.asarray(E5.fill_epsilon(zD, np.ascontiguousarray(outl), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)
    basin = changed & ((zfill - z) > (zfill0 - zD) + 0.5)
    created = np.where(basin, (zfill - z) - (zfill0 - zD), 0.0)   # v2: the created depth
    del zfill0
    zb = np.where(basin, np.minimum(zfill, zD), z)
    lab_b, n_b = ndimage.label(basin, np.ones((3, 3), bool))
    cand = []
    if n_b:
        area_km2 = np.asarray(geom["area_km2"], np.float64)
        dep = created
        for i, sl in enumerate(ndimage.find_objects(lab_b), 1):
            m = lab_b[sl] == i
            A = float(area_km2[sl][m].sum())
            if A < 20.0:
                continue
            yy, xx = np.nonzero(m)
            cand.append(dict(id=len(cand) + 1, y=int(sl[0].start + yy.mean()), x=int(sl[1].start + xx.mean()), area_km2=round(A, 1),
                             max_depth_m=round(float(dep[sl][m].max()), 1), sill_m=round(float(zfill[sl][m].max()), 1)))
        cand.sort(key=lambda c_: -c_["area_km2"])
    z = zb
    z[~sculpt] = zD[~sculpt]
    z32 = z.astype(np.float32)
    touched = z32 != zD.astype(np.float32)
    # ---- gates
    g = dict(protection_bit_exact=bool(np.array_equal(z32[prot], zD.astype(np.float32)[prot])),
             outside_domain_bit_exact=bool(np.array_equal(z32[~sculpt], zD.astype(np.float32)[~sculpt])),
             only_lowering=bool((z32 <= zD.astype(np.float32) + 1e-3).all()),
             lone_summits_kept=bool(np.array_equal(z32[lone_top], zD.astype(np.float32)[lone_top])),
             land_above_sea=bool((z32[touched] >= np.minimum(zD.astype(np.float32)[touched], 1.0) - 1e-3).all()) if touched.any() else True)
    bpx = max(4, int(round(64.0 / step)))
    dz = np.where(touched, z - zD, 0.0)
    bm = ndimage.uniform_filter(dz, bpx)
    rep = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()),
               authority="ADQ-83 (a) (R85); the author 2026-09-25 'build full sheet ... and all'; architecture §E",
               window=[y0w, x0w, hw, ww], inputs=dict(field=Path(a.field).name, lem=Path(a.lem).name, partition=part, glacial_overlay=gpath.parent.name if gpath.exists() else None,
                           l8=f"l8_routing_20260924_v16_p2d_{slug}"),
               params=dict(SWE_G_mm=SWE_G, A_G0_km2=A_G0, G0_m=G0, G_MAX_m=G_MAX, W0_km=W0, W_MAX_km=W_MAX, fjord_families=[8, 17], fjord_w0_km=a.fjord_w0, fjord_wmax_km=a.fjord_wmax, fjord_g0_m=a.fjord_g0, fjord_gmax_m=a.fjord_gmax, fjord_relief_cap=a.fjord_rcap, FF=FF, R_C_km=R_C, D_C_m=D_C,
                           relief_cap="0.35 x local 10-km relief", seeds=[slug, "glacial_v1", "cirques"]),
               sources_px=dict(overlay=int(src_flag.sum()), family_fjord_oldglac=int(src_fam.sum()), snowline_swe=int(src_swe.sum()), total=int(src.sum())),
               trunk_px=int(trunk.sum()), trunk_km=round(float(trunk.sum() * step), 1), heads=int(heads.sum()),
               deepening_m=dict(p50=round(float(np.median(deep[trunk])), 1), max=round(float(deep[trunk].max()), 1)) if trunk.any() else None,
               touched_px=int(touched.sum()), lowered_m=dict(p50=round(float(np.median(-dz[touched])), 1), p99=round(float(np.percentile(-dz[touched], 99)), 1)) if touched.any() else None,
               infilled_px=int(basin.sum()), trough_lake_candidates=len(cand),
               block64_mean_change_m=dict(min=round(float(bm.min()), 1)),
               gates=g, all_green=all(g.values()), seconds=round(time.perf_counter() - t0, 1))
    if a.ice_limit_band or a.troughs != "v1" or a.cirques != "v1":
        v5.update(TAPER_M=TAPER_M, TF_MIN=TF_MIN, TF_K=TF_K, TF_VD_MIN=TF_VD_MIN, TF_MIN_CELLS=TF_MIN_CELLS, CQ_VD_MIN=CQ_VD_MIN, CQ_ABOVE_T=CQ_ABOVE_T, CQ_R_KM=list(CQ_R_KM), CQ_D_M=list(CQ_D_M), CQ_R_UP=CQ_R_UP, CQ_VD_WALK=CQ_VD_WALK, CQ_UP_KM=CQ_UP_KM, CQ_N=CQ_N, TF_N=TF_N,
                  lowest_touched_m=round(float(zD[touched].min()), 1) if touched.any() else None)
        rep["v5"] = v5
    out.mkdir(parents=True)
    np.save(out / f"{slug}_glacial.npy", z32)
    np.save(out / f"{slug}_glacial_touched.npy", touched)
    (out / "trough_lake_candidates.json").write_text(json.dumps(dict(slug=slug, note="closed basins created by the glacial pass, INFILLED to their sills in this generation; each is a trough-lake candidate for the author's word (R84-4: the drawing decides water)", candidates=cand), indent=1), encoding="utf-8")
    (out / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    # plate: the densest glacial 600-px crop, before | after | lowering
    if touched.any():
        k = max(1, int(round(60.0 / step)))
        dens = ndimage.uniform_filter(touched.astype(np.float32), k)
        cy_, cx_ = np.unravel_index(np.argmax(dens), dens.shape)
        C = 600
        y0 = int(np.clip(cy_ - C // 2, 0, max(0, H - C))); x0 = int(np.clip(cx_ - C // 2, 0, max(0, W - C)))
        s = (slice(y0, y0 + C), slice(x0, x0 + C))

        def hs(zz):
            gy, gx = np.gradient(zz.astype(np.float64), step * 1000.0)
            a_, h_ = np.radians(315.0), np.radians(45.0)
            v = (np.sin(h_) + np.cos(h_) * (gx * np.cos(a_) - gy * np.sin(a_))) / np.sqrt(1 + gx ** 2 + gy ** 2)
            return (np.clip(v, 0, 1) * 255).astype(np.uint8)
        low = np.clip(-dz[s] / 300.0, 0, 1)
        L3 = np.stack([255 * np.ones_like(low), 255 * (1 - low), 255 * (1 - low)], -1).astype(np.uint8)
        cv = Image.new("RGB", (3 * (C + 8), C + 40), (240, 240, 240)); d = ImageDraw.Draw(cv)
        d.text((6, 6), f"Stage E {slug} at y{y0} x{x0}: Stage D | glacial pass | lowering (0-300 m); trunks {rep['trunk_km']} km, "
                       f"heads {rep['heads']}, candidates {len(cand)}; gates {'GREEN' if rep['all_green'] else g}", fill=(10, 10, 10))
        for i_, im in enumerate((hs(zD[s]), hs(z[s]))):
            cv.paste(Image.fromarray(im).convert("RGB"), (i_ * (C + 8), 40))
        cv.paste(Image.fromarray(L3), (2 * (C + 8), 40))
        cv.save(out / f"{slug}_glacial_plate.png")
    print(json.dumps({k: rep[k] for k in ("sources_px", "trunk_km", "heads", "deepening_m", "touched_px", "lowered_m", "infilled_px",
                                           "trough_lake_candidates", "gates", "seconds")}, indent=0))


if __name__ == "__main__":
    main()
