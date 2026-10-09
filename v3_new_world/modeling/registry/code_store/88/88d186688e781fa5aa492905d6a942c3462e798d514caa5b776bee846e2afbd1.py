#!/usr/bin/env python3
"""make_world_island_layout_v2.py -- l3_world_island_layout_v2 = v1 + R111 (ADQ-160: "add 2 and 3 ... 2-3 rift zones and a
second smaller shield with a ridgeline between") on Titha (Agent K, 2026-10-01; Stage H). The R111 forms are drawn only
where the spec's Titha entry carries `rifts` / `second_shield` (spec v2), on their OWN seeded stream (cearoi_seeds_v1 key
"r111"), so v1's streams -- the hill cones, the satellite cones, the gullies, the coast arcs -- are unchanged; on spec v1 the
output is v1's bit for bit.
    python make_world_island_layout_v2.py --src scripts/l3_world_island_layout_v1.py --out scripts/l3_world_island_layout_v2.py [--check]
Changes (titha() and the plate; old_shield() / mon_alar() untouched):
  * r111(): after the main shield is merged into the plan and before the 6,500 m datum is set --
    THE SECOND, OLDER SHIELD at a bearing / distance from the main summit (a concave profile, no caldera, a smoothed
    surface, radial gullies deeper on the wet side, postshield cinder cones on its summit region), merged with a polynomial
    smooth maximum (the younger shield's lavas bank against the older one in a broad saddle: the RIDGELINE's col); its
    cells where it stands above the v1 plan are zone 17;
    THE RIFT ZONES: per rift a crest line from the summit (a bend between two bearings, a seeded +-wander), a ridge of a
    Gaussian cross-section (half-width hw) rising over rise_km beyond start_km and tapering over its last taper_km, with a
    +-20% along-crest variation, on the island's main body but not on the caldera, the graded edge or the plains, faded
    over 15 km from the coast; cones (seeded spacing, one large) and PIT CRATERS (flat-floored, steep-walled; HELD like the
    caldera, so the landscape model and the integrity pass keep them) along the crest; ridge cells beyond the main shield
    (on the hills or the plateau) are zone 18 (the rift's young lava, aged as the shield in the field); the crests are
    `lines` bit 16;
  * r111_measure(): on the final plan -- the second summit, the col between the two summits (the highest level at which
    they are still joined), each rift's ridge relief against the flanks 10 km to either side along the arc at fixed
    distance from the summit and its width at half relief (the ETOPO measure the spec cites), cones, pits;
  * the zone names / plate palette for 17 and 18, the rift crests on the plate; the plate title v2.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageH_patchcore_v1 as PC  # noqa: E402

HEAD_OLD = '"""l3_world_island_layout_v1.py -- Stage H (R107)'
HEAD_NEW = ('"""l3_world_island_layout_v2.py (Agent K, 2026-10-01; R111 / ADQ-160; PROPOSED) -- v1 + Titha\'s RIFT ZONES and its\n'
            'SECOND, OLDER SHIELD joined to the main one by a ridgeline (a broad col), drawn where the spec\'s Titha entry carries\n'
            '`rifts` / `second_shield` (stageH_layout_spec_v2), on their own seeded stream: on spec v1 the output is v1\'s bit for bit.\n'
            'New zones 17 (the second shield) and 18 (a rift ridge beyond the main toe); `lines` bit 16 = a rift crest; the pit\n'
            'craters along the crests are HELD (as the caldera). The 6,500 m datum stays the main summit\'s, exactly one cell.\n'
            '    python l3_world_island_layout_v2.py --frame <frame.json> --outline <outline run dir> --spec <stageH_layout_spec_v2.json> --out <partition dir>\n'
            '\n'
            'l3_world_island_layout_v1.py -- Stage H (R107)')

R111_FUNCS = r'''def soft_max(a, b, k):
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


def old_shield(fr, w, body, sub_m, sp, cfg, keys, iid_name, out):
'''

REPL = [
    ('        33: "plateau margin: escarpment + gorges", 34: "coastal lowland / embayment plain"}\n',
     '        33: "plateau margin: escarpment + gorges", 34: "coastal lowland / embayment plain",\n'
     '        17: "second, older shield (R111)", 18: "rift ridge beyond the main shield\'s toe (R111)"}\n'),
    ('LINE_CANYON, LINE_CANYON2, LINE_GORGE, LINE_GULLY = 1, 2, 4, 8\n',
     'LINE_CANYON, LINE_CANYON2, LINE_GORGE, LINE_GULLY = 1, 2, 4, 8\n'
     'LINE_RIFT = 16                          # v2 (R111): a rift-zone crest\n'),
    ('    z = np.where(sh_zone, np.maximum(prof, np.where(reff >= R_SH, z, -np.inf)), z)\n',
     '    z = np.where(sh_zone, np.maximum(prof, np.where(reff >= R_SH, z, -np.inf)), z)\n'
     '    # v2 R111 (ADQ-160): the second, older shield and the rift zones on the merged plan, before the summit datum\n'
     '    r111_out = r111(fr, w, main, z, zone, D, sp, cfg, keys) if (sp.get("second_shield") or sp.get("rifts")) else None\n'
     '    if r111_out is not None:\n'
     '        z, zone = r111_out["z"], r111_out["zone"]\n'),
    ('    held = main & (r <= sp["held_r_km"])\n',
     '    held = main & (r <= sp["held_r_km"])\n'
     '    if r111_out is not None:\n'
     '        held = held | r111_out["pits"]                      # v2: the pit craters held, as the caldera\n'),
    ('    lines = np.zeros(body.shape, np.uint8); lines[gmask & body] |= LINE_GULLY\n',
     '    lines = np.zeros(body.shape, np.uint8); lines[gmask & body] |= LINE_GULLY\n'
     '    if r111_out is not None:                                  # v2: the rift crests, the second shield\'s gullies, its and the rifts\' cones\n'
     '        lines[r111_out["rift_line"] & body] |= LINE_RIFT\n'
     '        lines[r111_out["gully2"] & body] |= LINE_GULLY\n'
     '        cone = np.where(r111_out["cone"] > 0, r111_out["cone"], cone).astype(np.uint16)\n'),
    ('                shield_slope_deg_summit_toe=[round(float(np.degrees(np.arctan(np.median(s_top[shield]) / 1000.0))), 2), round(float(np.degrees(np.arctan(np.median(s_toe[shield]) / 1000.0))), 2)])\n',
     '                shield_slope_deg_summit_toe=[round(float(np.degrees(np.arctan(np.median(s_top[shield]) / 1000.0))), 2), round(float(np.degrees(np.arctan(np.median(s_toe[shield]) / 1000.0))), 2)])\n'
     '    if r111_out is not None:\n'
     '        info["r111"] = r111_measure(w, zf, main, held, r111_out, (ky, kx), sp)\n'),
    ('def old_shield(fr, w, body, sub_m, sp, cfg, keys, iid_name, out):\n', R111_FUNCS),
    ('           24: (152, 198, 124), 25: (138, 202, 150), 30: (150, 100, 80), 31: (208, 180, 122), 32: (232, 214, 162), 33: (176, 126, 96), 34: (152, 198, 124)}\n',
     '           24: (152, 198, 124), 25: (138, 202, 150), 30: (150, 100, 80), 31: (208, 180, 122), 32: (232, 214, 162), 33: (176, 126, 96), 34: (152, 198, 124),\n'
     '           17: (122, 80, 66), 18: (186, 120, 92)}\n'),
    ('    rgb[(lines[::f, ::f] & (LINE_CANYON | LINE_GORGE)) > 0] = (60, 30, 20)\n',
     '    rgb[(lines[::f, ::f] & (LINE_CANYON | LINE_GORGE)) > 0] = (60, 30, 20)\n'
     '    rgb[(lines[::f, ::f] & LINE_RIFT) > 0] = (225, 40, 150)          # v2: the rift crests\n'),
    ('f"l3_world_island_layout_v1 {a.slug}: zones + cliff arcs', 'f"l3_world_island_layout_v2 {a.slug}: zones + cliff arcs'),
]

if __name__ == "__main__":
    PC.run(REPL, HEAD_OLD, HEAD_NEW, src_must_start='#!/usr/bin/env python3\n"""l3_world_island_layout_v1.py', forbid=('f"l3_world_island_layout_v1 {a.slug}',))
