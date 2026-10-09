#!/usr/bin/env python3
"""make_world_island_layout_v3.py -- l3_world_island_layout_v3 = v2 + three spec-gated plan fixes on Titha (Agent K,
2026-10-01; Stage H, the coordinator's item 1: the straight NW-SE line on the R111 final plate). On spec v2 (none of the three
keys) the output is v2's bit for bit.
    python make_world_island_layout_v3.py --src scripts/l3_world_island_layout_v2.py --out scripts/l3_world_island_layout_v3.py [--check]
The line: a 55-km dead-straight 45-degree channel across Titha's plateau SE of the second shield (frame ~(2575,1502) ->
(2675,1605)), present at Stage D. Cause, measured: the plateau's R19 variance (70 m x a 60 km noise) was CLIPPED at -1.5 sd, so
the noise minima became flat floors at exactly 395 m (13,859 km2 of zone 13; and 28,402 km2 of flat tops at 605 m) inside
closed basins of the plan (33 basins >= 500 km2 on Titha; the line's basin 16,969 km2, 81 m deep). Stage D's routing fills a
closed basin flat and crosses it on the flood order's straight D8 diagonals (a 73-cell straight run already on the start
surface); the landscape model incises that path. The E-W stripes beside it are the same mechanism. Changes (spec keys on the
Titha entry):
  1. `plateau_var_knee` k: the plateau variance soft-clipped above k sd (identity within +-k, k + (1.5 - k) tanh((|n| - k) /
     (1.5 - k)) beyond: the same +-1.5 sd range, no flat plates);
  2. `plan_drain` {zones, min_km2, min_depth_m, share_in_zones}: after the coast treatment, every closed basin of Titha's
     plan (priority flood to the coast) at least min_km2 large and min_depth_m deep, lying mostly (share) in the given zones
     and holding no held cell (the caldera, the pit craters stay closed), is filled to its spill level and tilted gently up
     away from its pour point (tilt_m_per_km, at most tilt_cap_m) -- the start relief (field) then gives it its local
     roughness, so no large flat or closed basin is left for the routing to cross in straight lines;
  3. `cone_edge_fade` true: the hill-ring cones fade with the ring's own 15-km edge fade (v1/v2 cut them at the ring edge:
     3 of 60 cones left 100-313 m steps).
The report gains `plan_drain` (basins filled, km2, depths) on Titha.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageH_patchcore_v1 as PC  # noqa: E402

HEAD_OLD = '"""l3_world_island_layout_v2.py (Agent K, 2026-10-01; R111 / ADQ-160; PROPOSED)'
HEAD_NEW = ('"""l3_world_island_layout_v3.py (Agent K, 2026-10-01; PROPOSED) -- v2 + three spec-gated fixes of Titha\'s plan (the\n'
            'straight NW-SE line of the R111 final plate): `plateau_var_knee` (the plateau variance soft-clipped: no flat plates),\n'
            '`plan_drain` (the plateau family\'s large closed basins filled to their spill: no large flat for the routing to cross in\n'
            'straight D8 lines), `cone_edge_fade` (hill-ring cones fade with the ring edge). On spec v2 the output is v2\'s bit for bit.\n'
            '    python l3_world_island_layout_v3.py --frame <frame.json> --outline <outline run dir> --spec <stageH_layout_spec_v3.json> --out <partition dir>\n'
            '\n'
            'l3_world_island_layout_v2.py (Agent K, 2026-10-01; R111 / ADQ-160; PROPOSED)')

FUNCS = r'''def soft_clip(n, k, lim):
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
'''

REPL = [
    ('    Zp = sp["plateau_m"] + sp["plateau_var_m"] * np.clip(noise(fr, w, 60.0, keys + ("plateau_var",), 2), -1.5, 1.5)\n',
     '    nZp = noise(fr, w, 60.0, keys + ("plateau_var",), 2)\n'
     '    kn = sp.get("plateau_var_knee")            # v3: the soft clip (v1/v2: a hard clip at +-1.5 sd -> flat floors and tops)\n'
     '    Zp = sp["plateau_m"] + sp["plateau_var_m"] * (np.clip(nZp, -1.5, 1.5) if kn is None else soft_clip(nZp, float(kn), 1.5))\n'),
    ('        sub += np.where(hills[a0:a1, b0:b1], add, 0.0)\n',
     '        sub += np.where(hills[a0:a1, b0:b1], (add * hb[a0:a1, b0:b1] if sp.get("cone_edge_fade") else add), 0.0)   # v3: the edge fade\n'),
    ('    zf = np.where(held, z, zf)\n    zf[ky, kx] = sp["summit_m"]\n',
     '    zf = np.where(held, z, zf)\n    zf[ky, kx] = sp["summit_m"]\n'
     '    drain_rep = None\n'
     '    if sp.get("plan_drain"):                     # v3: the plateau family\'s large closed basins filled to their spill\n'
     '        zf, drain_rep = plan_drain(w, zf, body, zone, held, sp["plan_drain"])\n'
     '        assert float(zf[ky, kx]) == sp["summit_m"] and int((zf >= sp["summit_m"] - 1e-6).sum()) == 1, "the drain touched the datum"\n'),
    ('    if r111_out is not None:\n        info["r111"] = r111_measure(w, zf, main, held, r111_out, (ky, kx), sp)\n',
     '    if r111_out is not None:\n        info["r111"] = r111_measure(w, zf, main, held, r111_out, (ky, kx), sp)\n'
     '    if drain_rep is not None:\n        info["plan_drain"] = drain_rep\n'),
    ('def old_shield(fr, w, body, sub_m, sp, cfg, keys, iid_name, out):\n', FUNCS),
    ('            info, pts, seg, arcs = old_shield(fr, w, body, sm, sp, cfg, keys, name, res)\n',
     '            info, pts, seg, arcs = (old_shield_v3 if sp.get("radial_v3") else old_shield)(fr, w, body, sm, sp, cfg, keys, name, res)   # v3 (R112-3)\n'),
    ('f"l3_world_island_layout_v2 {a.slug}: zones + cliff arcs', 'f"l3_world_island_layout_v3 {a.slug}: zones + cliff arcs'),
]

if __name__ == "__main__":
    PC.run(REPL, HEAD_OLD, HEAD_NEW, src_must_start='#!/usr/bin/env python3\n"""l3_world_island_layout_v2.py', forbid=('f"l3_world_island_layout_v2 {a.slug}',))
