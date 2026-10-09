#!/usr/bin/env python3
"""make_glacial_v5.py -- l3_glacial_v5 = v4 + three opt-in world-island options (Agent K, 2026-10-01; R112-2 / ADQ-162:
"these should be redone so they are less artificial while still accomplishing the goal of giving the shield texture. stop
glaciation at ~2500-3000m"). With none of the three flags the arithmetic is v4's (the eleven sheets bit-exact: the null proof).
    python make_glacial_v5.py --src scripts/l3_glacial_v4.py --out scripts/l3_glacial_v5.py [--check]
  --ice-limit-band LO,HI   no glacial carving below a TERMINUS seeded per glacier (each tree of glaciated trunk cells, keyed by
                           its downstream-most cell) uniformly inside [LO, HI] m; the trunk is cut at it, and the deepening and
                           the trough width taper to the terminus over TAPER_M (smoothstep), so the trough fades out in the band;
  --troughs follow         the troughs widen the EXISTING valleys: only trunk cells in a valley >= TF_VD_MIN deep (the valley depth =
                           grey closing over a 3-cell disc minus the surface, max within 1 cell) are glaciated -- on a barely cut
                           shield the rest of the D8 trunk net is straight radial lines a trough would comb -- and the deepening is
                           bounded by TF_MIN + TF_K x that depth; the U re-profiling of the sides toward the floor (v1's) is kept;
  --cirques open           cirques only where glaciated valleys EXIST (a trunk head with a valley >= CQ_VD_MIN deep within 2 cells,
                           at least CQ_ABOVE_T above the glacier's terminus; the CQ_N longest glaciers only -- many small ones
                           on a barely cut shield read as isolated dents), placed at the VALLEY's head (walked up the main stem
                           from the trunk head while the valley stays >= CQ_VD_WALK deep, at most CQ_UP_KM; heads sharing a valley
                           head share one amphitheatre), as AMPHITHEATRES OPENING DOWNSLOPE: the head's own
                           CATCHMENT within R (its rim the drainage divides, so neighbouring amphitheatres meet in aretes),
                           lowered most at the head (1 - (d/R)^2), and a spout down the valley fading to zero 1.5 R below the head
                           (no rim across the valley); R seeded in CQ_R_KM x (1 + CQ_R_UP x the head's height above the ice limit /
                           2,000 m: larger high up), the depth in CQ_D_M; overlapping amphitheatres combine (the deepest wins) --
                           v1's round 2.5-km / 110-m bowls at every trunk head (on a smooth shield: isolated round pockmarks) are
                           not cut.
The report gains `v5` (the options, glaciers, termini, cirques).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageH_patchcore_v1 as PC  # noqa: E402

HEAD_OLD = '"""\nl3_glacial_v4.py (2026-10-01, agent_K; Stage H)'
HEAD_NEW = ('"""\nl3_glacial_v5.py (2026-10-01, agent_K; Stage H, R112-2 / ADQ-162) -- v4 + three opt-in world-island options: --ice-limit-band\n'
            'LO,HI (a seeded terminus per glacier inside the band; no carving below it), --troughs follow (troughs widen the existing\n'
            'valleys), --cirques open (amphitheatres at the heads of existing valleys, open downslope, varied, coalescing). With none of\n'
            'them every sheet == v4.\n'
            'l3_glacial_v4.py (2026-10-01, agent_K; Stage H)')
CONSTS = ('CIRQUE_MIN_M = 500.0   # cirques only at heads at or above this height (declared)\n'
          '# v5 (R112-2), used only by the opt-in options\n'
          'TAPER_M = 400.0                         # the deepening / width taper above a glacier\'s terminus (m)\n'
          'TF_MIN, TF_K = 10.0, 1.5                # --troughs follow: deepening <= TF_MIN + TF_K x the valley\'s own depth (m)\n'
          'TF_VD_MIN = 12.0                        # --troughs follow: a trunk cell is glaciated only in a valley >= 12 m deep (within 1 cell)\n'
          'TF_MIN_CELLS = 8                        # --troughs follow: ... and in a continuous valley piece of >= 8 trunk cells\n'
          'CQ_VD_MIN, CQ_ABOVE_T = 25.0, 300.0     # --cirques open: a head with a valley >= 25 m deep nearby, >= 300 m above its terminus\n'
          'CQ_R_KM, CQ_D_M, CQ_R_UP = (4.0, 7.0), (60.0, 160.0), 0.5\n'
          'CQ_N = 16                               # --cirques open (without --troughs follow): the longest glaciers that carry an amphitheatre\n'
          'TF_N = 16                               # --troughs follow: the longest glaciers kept whole (head to terminus); their heads carry the amphitheatres\n'
          'CQ_VD_WALK, CQ_UP_KM = 10.0, 15.0      # --cirques open: walk up the valley from the trunk head while it is >= 10 m deep, <= 15 km\n')
REPL = [
    ('CIRQUE_MIN_M = 500.0   # cirques only at heads at or above this height (declared)\n', CONSTS),
    ('    ap.add_argument("--fjord-rcap", type=float, default=0.35)\n',
     '    ap.add_argument("--fjord-rcap", type=float, default=0.35)\n'
     '    ap.add_argument("--ice-limit-band", default="", help="v5: LO,HI m -- a seeded terminus per glacier inside the band; no carving below it")\n'
     '    ap.add_argument("--troughs", default="v1", choices=("v1", "follow"), help="v5: follow = troughs widen the existing valleys")\n'
     '    ap.add_argument("--cirques", default="v1", choices=("v1", "open"), help="v5: open = amphitheatres at existing valley heads, open downslope")\n'),
    ('    trunk = sculpt & (accg >= A_G0) & (accg >= 0.5 * acc)\n',
     '    trunk = sculpt & (accg >= A_G0) & (accg >= 0.5 * acc)\n'
     '    v5 = dict(ice_limit_band=a.ice_limit_band or None, troughs=a.troughs, cirques=a.cirques)\n'
     '    Tcell = None\n'
     '    if a.ice_limit_band:                         # v5: a terminus per glacier (a tree of trunk cells, keyed by its lowest cell)\n'
     '        lo_, hi_ = (float(v_) for v_ in a.ice_limit_band.split(","))\n'
     '        rrv = recv.ravel(); trv = trunk.ravel(); zfr = np.asarray(zf).ravel()\n'
     '        tid = np.nonzero(trv)[0]\n'
     '        term = np.full(H * W, -1, np.int64)\n'
     '        for i_ in tid[np.argsort(zfr[tid], kind="stable")]:       # downstream first\n'
     '            r_ = rrv[i_]\n'
     '            term[i_] = term[r_] if (r_ >= 0 and trv[r_]) else i_\n'
     '        uniq = np.unique(term[tid])\n'
     '        Tv = np.array([float(SS.rng(SEED, slug, "glacial_v5", "terminus", int(u_ // W), int(u_ % W)).uniform(lo_, hi_)) for u_ in uniq])\n'
     '        Tm = np.full(H * W, np.inf); Tm[tid] = Tv[np.searchsorted(uniq, term[tid])]\n'
     '        Tcell = Tm.reshape(H, W)\n'
     '        n0 = int(trunk.sum())\n'
     '        trunk = trunk & (zD >= Tcell)\n'
     '        v5.update(glaciers=int(uniq.size), terminus_m_p10_p50_p90=[round(float(np.percentile(Tv, q_)), 1) for q_ in (10, 50, 90)] if uniq.size else None,\n'
     '                  trunk_px_before_limit=n0, trunk_px_after_limit=int(trunk.sum()))\n'),
    ('    del g0c, gmc, rcc\n',
     '    del g0c, gmc, rcc\n'
     '    vd = None\n'
     '    if a.troughs == "follow" or a.cirques == "open":     # v5: the valleys\' own depth (grey closing over a 3-cell disc)\n'
     '        yy_, xx_ = np.mgrid[-3:4, -3:4]\n'
     '        vd = ndimage.grey_closing(zD, footprint=(yy_ ** 2 + xx_ ** 2) <= 9) - zD\n'
     '        vd[ndimage.binary_dilation(prot, iterations=2)] = 0.0       # a held hollow (a pit crater, the caldera) is no valley\n'
     '    main_heads = []\n'
     '    if a.troughs == "follow":\n'
     '        # the glaciated trunk = (1) the TF_N LONGEST glaciers, whole (continuous U-troughs from the head to the terminus), and\n'
     '        # (2) elsewhere only trunk cells IN an existing valley (>= TF_VD_MIN deep, in pieces >= TF_MIN_CELLS): on a barely cut\n'
     '        # shield the rest of the D8 trunk net is straight radial lines a trough would comb, and short pieces read as dents\n'
     '        n_t0 = int(trunk.sum()); trr = trunk.ravel()\n'
     '        has_td = np.zeros(H * W, bool); idx = np.nonzero(trr & (rr >= 0))[0]; has_td[rr[idx]] = True\n'
     '        glen = []\n'
     '        for y0_, x0_ in zip(*np.nonzero(trunk & ~has_td.reshape(H, W))):\n'
     '            c_ = y0_ * W + x0_; path = []\n'
     '            while c_ >= 0 and trr[c_] and len(path) < 10 * H:\n'
     '                path.append(c_); c_ = rr[c_]\n'
     '            glen.append((len(path), int(y0_), int(x0_), path))\n'
     '        glen.sort(key=lambda t_: (-t_[0], t_[1], t_[2]))\n'
     '        mainm = np.zeros(H * W, bool)\n'
     '        for n_, y0_, x0_, path in glen[:TF_N]:\n'
     '            mainm[path] = True; main_heads.append((y0_, x0_))\n'
     '        vall = trunk & (ndimage.maximum_filter(vd, size=3) >= TF_VD_MIN)\n'
     '        lab_t, n_t = ndimage.label(vall, np.ones((3, 3), bool))\n'
     '        if n_t:\n'
     '            szt = np.bincount(lab_t.ravel()); keep = szt >= TF_MIN_CELLS; keep[0] = False\n'
     '            vall = keep[lab_t]\n'
     '        del lab_t\n'
     '        trunk = vall | mainm.reshape(H, W)\n'
     '        deep = np.where(trunk, np.minimum(deep, TF_MIN + TF_K * vd), 0.0)\n'
     '        v5.update(trunk_px_before_valley_rule=n_t0, trunk_px_main_glaciers=int(mainm.sum()), trunk_px_valley_pieces=int(vall.sum()),\n'
     '                  trunk_px_glaciated=int(trunk.sum()), main_glaciers=len(main_heads))\n'
     '        has_td = np.zeros(H * W, bool); idx = np.nonzero(trunk.ravel() & (rr >= 0))[0]; has_td[rr[idx]] = True\n'
     '        heads = trunk & ~has_td.reshape(H, W)\n'
     '    taper = None\n'
     '    if Tcell is not None:\n'
     '        taper = np.where(np.isfinite(Tcell), np.clip((zD - Tcell) / TAPER_M, 0.0, 1.0), 1.0)\n'
     '        taper = taper * taper * (3.0 - 2.0 * taper)\n'
     '        deep = deep * taper\n'),
    ('        wkm = np.where(fjf, np.minimum(a.fjord_wmax, a.fjord_w0 * ratio ** 0.3), np.minimum(W_MAX, W0 * ratio ** 0.3))\n',
     '        wkm = np.where(fjf, np.minimum(a.fjord_wmax, a.fjord_w0 * ratio ** 0.3), np.minimum(W_MAX, W0 * ratio ** 0.3))\n'
     '        if taper is not None:\n'
     '            wkm = wkm * (0.4 + 0.6 * taper)              # v5: the trough narrows to its terminus\n'),
    ('    # ---- 5 cirques at the heads\n    hy, hx = np.nonzero(heads & (z >= CIRQUE_MIN_M))\n',
     '    # ---- 5 cirques at the heads\n'
     '    if a.cirques == "open":                      # v5: amphitheatres at the heads of existing valleys, open downslope\n'
     '        hv = heads & (ndimage.maximum_filter(vd, size=5) >= CQ_VD_MIN) & (z >= CIRQUE_MIN_M)\n'
     '        if Tcell is not None:\n'
     '            hv &= zD >= Tcell + CQ_ABOVE_T\n'
     '        z0c = z.copy(); low = np.zeros((H, W))\n'
     '        rngc = SS.rng(SEED, slug, "glacial_v5", "cirques")\n'
     '        zlo = float(a.ice_limit_band.split(",")[1]) if a.ice_limit_band else CIRQUE_MIN_M\n'
     '        cq = []\n'
     '        # the VALLEY head above each trunk head: walk up the main stem (the donor draining most) while the valley stays\n'
     '        # >= CQ_VD_WALK deep, at most CQ_UP_KM -- the amphitheatre sits where the existing valley begins\n'
     '        accr = acc.ravel(); don = np.nonzero(rr >= 0)[0]\n'
     '        o_ = np.lexsort((accr[don], rr[don])); last = np.r_[rr[don][o_][1:] != rr[don][o_][:-1], True]\n'
     '        mainup = np.full(H * W, -1, np.int64); mainup[rr[don][o_][last]] = don[o_][last]\n'
     '        vdr = vd.ravel(); seen_h = set()\n'
     '        starts = []\n'
     '        # only the longest glaciers carry an amphitheatre (their heads high on the cone, so they coalesce there): many small\n'
     '        # ones on a barely cut shield read as isolated dents. With --troughs follow: the TF_N main glaciers\' heads; else the\n'
     '        # CQ_N longest of the heads with a valley\n'
     '        if main_heads:\n'
     '            cands = [(y0_, x0_) for (y0_, x0_) in main_heads if (Tcell is None or zD[y0_, x0_] >= Tcell[y0_, x0_] + CQ_ABOVE_T)]\n'
     '        else:\n'
     '            trr = trunk.ravel(); glen = []\n'
     '            for y0_, x0_ in zip(*np.nonzero(hv)):\n'
     '                c_ = y0_ * W + x0_; n_ = 0\n'
     '                while c_ >= 0 and trr[c_] and n_ < 10 * H:\n'
     '                    c_ = rr[c_]; n_ += 1\n'
     '                glen.append((n_, int(y0_), int(x0_)))\n'
     '            glen.sort(key=lambda t_: (-t_[0], t_[1], t_[2]))\n'
     '            cands = [(y0_, x0_) for _, y0_, x0_ in glen[:CQ_N]]\n'
     '        for y0_, x0_ in cands:\n'
     '            c_ = y0_ * W + x0_; walked = 0.0\n'
     '            while walked < CQ_UP_KM:\n'
     '                u_ = mainup[c_]\n'
     '                if u_ < 0 or vdr[u_] < CQ_VD_WALK or not sculpt.ravel()[u_]:\n'
     '                    break\n'
     '                walked += float(np.hypot((u_ // W - c_ // W) * gyy_l[y0_, x0_], (u_ % W - c_ % W) * gxx_l[y0_, x0_])); c_ = int(u_)\n'
     '            if c_ not in seen_h:\n'
     '                seen_h.add(c_); starts.append((c_ // W, c_ % W))\n'
     '        for y, x in starts:\n'
     '            c_ = y * W + x\n'
     '            for _ in range(4):\n'
     '                if rr[c_] < 0:\n'
     '                    break\n'
     '                c_ = rr[c_]\n'
     '            vy_, vx_ = (c_ // W - y) * gyy_l[y, x], (c_ % W - x) * gxx_l[y, x]\n'
     '            nrm = float(np.hypot(vy_, vx_))\n'
     '            Rk = float(rngc.uniform(*CQ_R_KM)) * (1.0 + CQ_R_UP * float(np.clip((zD[y, x] - zlo) / 2000.0, 0.0, 1.0)))\n'
     '            Dq = float(rngc.uniform(*CQ_D_M))\n'
     '            if nrm <= 0:\n'
     '                continue\n'
     '            uy, ux = vy_ / nrm, vx_ / nrm\n'
     '            rp = int(np.ceil(1.6 * Rk / float(min(gyy_l[y, x], gxx_l[y, x])))) + 1\n'
     '            ya, yb, xa, xb = max(0, y - rp), min(H, y + rp + 1), max(0, x - rp), min(W, x + rp + 1)\n'
     '            yy, xx = np.mgrid[ya:yb, xa:xb]\n'
     '            py, px = (yy - y) * gyy_l[y, x], (xx - x) * gxx_l[y, x]\n'
     '            d_ = np.hypot(py, px)\n'
     '            # the amphitheatre is the head\'s own CATCHMENT within R (its rim the drainage divides: neighbouring\n'
     '            # amphitheatres meet in aretes), deepest at the head; it opens down the valley (the spout fades 1.5 R down it)\n'
     '            gi = (yy * W + xx).ravel(); rl = rr[gi]\n'
     '            inn = np.zeros(gi.size, bool); inn[(gi == y * W + x)] = True\n'
     '            pos = {int(g_): k_ for k_, g_ in enumerate(gi)}\n'
     '            rk_ = np.array([pos.get(int(r_), -1) for r_ in rl])\n'
     '            for _ in range(4 * rp):\n'
     '                grow = ~inn & (rk_ >= 0) & inn[np.maximum(rk_, 0)] & (d_.ravel() <= Rk)\n'
     '                if not grow.any():\n'
     '                    break\n'
     '                inn |= grow\n'
     '            inn = inn.reshape(d_.shape)\n'
     '            u = py * uy + px * ux; v = -py * ux + px * uy                    # along (downslope) / across, from the head\n'
     '            bowl = np.where(inn, np.clip(1.0 - (d_ / Rk) ** 2, 0.0, 1.0), 0.0)\n'
     '            spout = np.where(u > 0.0, np.clip(1.0 - (v / (0.6 * Rk)) ** 2, 0.0, 1.0) * np.clip(1.0 - u / (1.5 * Rk), 0.0, 1.0), 0.0)\n'
     '            L = Dq * np.maximum(bowl, spout)\n'
     '            ok = sculpt[ya:yb, xa:xb]\n'
     '            sl_ = low[ya:yb, xa:xb]; sl_[ok] = np.maximum(sl_[ok], L[ok])\n'
     '            cq.append((Rk, Dq))\n'
     '        z = np.minimum(z, z0c - low)\n'
     '        v5.update(cirques_cut=len(cq), cirque_r_km_p10_p50_p90=[round(float(np.percentile([c_[0] for c_ in cq], q_)), 2) for q_ in (10, 50, 90)] if cq else None,\n'
     '                  cirque_depth_m_p10_p50_p90=[round(float(np.percentile([c_[1] for c_ in cq], q_)), 1) for q_ in (10, 50, 90)] if cq else None,\n'
     '                  heads=int(heads.sum()), heads_with_valley=int(hv.sum()), valley_heads=len(starts))\n'
     '    hy, hx = np.nonzero(heads & (z >= CIRQUE_MIN_M) & (a.cirques == "v1"))\n'),
    ('               gates=g, all_green=all(g.values()), seconds=round(time.perf_counter() - t0, 1))\n',
     '               gates=g, all_green=all(g.values()), seconds=round(time.perf_counter() - t0, 1))\n'
     '    if a.ice_limit_band or a.troughs != "v1" or a.cirques != "v1":\n'
     '        v5.update(TAPER_M=TAPER_M, TF_MIN=TF_MIN, TF_K=TF_K, TF_VD_MIN=TF_VD_MIN, TF_MIN_CELLS=TF_MIN_CELLS, CQ_VD_MIN=CQ_VD_MIN, CQ_ABOVE_T=CQ_ABOVE_T, CQ_R_KM=list(CQ_R_KM), CQ_D_M=list(CQ_D_M), CQ_R_UP=CQ_R_UP, CQ_VD_WALK=CQ_VD_WALK, CQ_UP_KM=CQ_UP_KM, CQ_N=CQ_N, TF_N=TF_N,\n'
     '                  lowest_touched_m=round(float(zD[touched].min()), 1) if touched.any() else None)\n'
     '        rep["v5"] = v5\n'),
]

if __name__ == "__main__":
    PC.run(REPL, HEAD_OLD, HEAD_NEW, src_must_start='#!/usr/bin/env python3\n"""\nl3_glacial_v4.py')
