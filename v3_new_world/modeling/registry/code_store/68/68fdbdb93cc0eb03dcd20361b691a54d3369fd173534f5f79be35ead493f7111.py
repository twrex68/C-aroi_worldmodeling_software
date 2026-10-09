"""Patcher (S12, ADQ-112 / ADQ-113, 2026-09-26): l3_mountain_lem_v18 -> v19. Written by a parallel Opus agent (agent_A);
the integrator checks it before any tracked use.

(A) --pass-saddles (ADQ-112 / R100-4; defect D23). The held pass polygons inside ranges (classes 7 and 9, protected,
    not released as upland cols by Stage C v10+) were flat tabletops at their record height. v19 (pass_geometry):
     - groups them into complexes; ABSORBS enclosed low-ground pockets up to the complex's size (the margin wedge inside a
       V-shaped corridor: left as margin it was either a barrier or a bypass of the col); finds the two approach SIDES
       (the largest open ring groups), their APPROACH ZONES (open low ground within L_app = the half-route, 10-40 km) and
       the CREST (the medial line of the two sides' geodesic distances, thickened until it separates them);
     - HOLDS the crest at the record height of the nearest original pass cell (the authored control), rising by at most
       tol (2% of the control, >= 10 m) toward the mountains: the col is exactly the record height;
     - HOLDS the crest's extension into the flanks (the SPUR: the medial line through the mountain cells within 5 km of the
       crest) at crest + tol + 5% x distance: the transverse profile rises into the mountains and no way round the col is
       cut through the flank feet (a resistant spur, erodibility x 0.2, was cut 361-750 m below the col in the draft test);
     - releases the rest of the complex into the landscape model on a SADDLE START (a smoothstep ramp from the crest to the
       nearest approach cell's start, >= 1% grade, plus seeded 12/6/3 km start relief min(30 m, 15% of the drop), nil at
       the crest), erosion only (u = 1e-6), with the nearest range cell's erodibility, carving area and diffusivity;
       the whole complex is capped at its crest + tol (the ceiling): passability cannot be lost;
     - fades the R91 MARGIN growth toward the pass on the approach sides (uplift during the model, rescale after it; w_app
       smoothstep 0 at the polygon edge to 1 at L_app): full-uplift margins rose in front of the approaches and dammed them;
     - after the model, fits the approach LINEARLY about the saddle start (carving and deposits alike) so the carving p90
       is min(80 m, 35% of the drop), faded to nil at the crest; the far end follows the side's fitted surface;
     - PROVES the route (report pass_saddles_v19, gate pass_route_proof, flag on only; pass_route_proof()): the least-climb
       path from the low ground of side 1 to that of side 2 under the control + tol with no step steeper than 25%, its
       col on the crest, its descent to both sides, its counter-climb; no lower crossing through any land within 15 km of
       the crest; the usable share of the crest; the flat share; the mountains above the col.
    Tiles whose bbox holds a changed cell take '|ps19:...' in their signature (they rerun); every other tile resumes.
(B) --lone-prominence (ADQ-113 / R100-5; defect D24). Every lone (class 5, any size) is checked against its local base
    (the median of the land ring within 5 km of its footprint; the lone rule's own cones aside) and its ring's high
    ground (p90, range cells aside). With the flag every lone is fitted AFTER the hills (the v8-v14 loop body, verbatim,
    as a function), on its ring's final heights. A lone whose target stands less than P_min = min(200 m, 15% x its
    footprint's equivalent radius) above the base, or under the ring p90, takes the target
    max(base + max(record relief, P_min), p90 + P_min / 2), capped by its R22 tier cap (x1.031, R23-1); its ceiling (its
    target) is re-based and the plateau-lone additive correction / linear rescale carry the relief. Lones under 5 px,
    lones still failing, and spike summits take a cone (reaching max(2 cells, r_eq / 2) beyond the stamp; it only raises
    domain cells). When a cap prevents the raise, or with --lone-prominence-mode lower (the author's alternative), the
    neighbouring UPLAND is lowered over a broad seeded transition (>= 15 km, never below the record) and the lone rebuilt
    as a cone to its target; an infeasible lowering is reported, never waived. Gates (flag on only): lone_prominence
    (every lone), lone_no_spike_crater_moat (every lone the rule shaped; the others are reported). Post-model only: the
    tile signature is unchanged (tiles resume). Off = v18 bit-for-bit.
Authority: R100-4 (ADQ-112), R100-5 (ADQ-113); R100-7 order of work item 3 (bounded proofs with the D23/D24 sites).
"""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_mountain_lem_v18.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_mountain_lem_v18.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_mountain_lem_v19.py -- v18 with --pass-saddles (ADQ-112 / R100-4, D23: the held pass polygons inside ranges become broad' + NL
              + 'saddles -- enclosed pockets absorbed, the crest held at the record height and its divide spur into the flanks held, the' + NL
              + 'approaches released on a saddle start, carved and fitted, the approach margins faded, the complex capped at the crest + tol,' + NL
              + 'a route PROOF in the report; only tiles holding a changed cell rerun) and --lone-prominence (ADQ-113 / R100-5, D24: every' + NL
              + 'lone fitted after the hills and checked against its local base and high ground; a lone under P_min is re-based, with a cone' + NL
              + 'for tiny lones and spikes, or the upland lowered when a tier cap prevents the raise; post-model, tiles resume). Default OFF =' + NL
              + 'v18 bit-for-bit.' + NL + NL + 'l3_mountain_lem_v18.py --', 1)

# ---- constants -------------------------------------------------------------------------------------------------------
OLD = "HILL_CLIP = (0.002, 5.0)   # hills: the free relief runs 5-20x the authored hill relief (scratch test); linear, exact for n = 1" + NL
NEW = OLD + r'''# v19 (ADQ-112 / R100-4, D23): pass saddles
PASS_CLS = (7, 9)                          # pass_authored, pass_corridor
PASS_MIN_PX = 20                           # smaller pass complexes stay held (sub-resolution)
PASS_PAD_PX = 36                           # the bbox pad around a complex (pockets, approach zones, the flank distance)
PASS_POCKET_MAX = 1.0                      # an enclosed low-ground pocket up to 1 x the complex's size is absorbed into it
PASS_APP_KM = (10.0, 40.0)                 # the approach zone reach: the median half-route, clipped (the margin growth fades there)
PASS_FOOT_KM = 15.0                        # proof: no lower crossing through ANY land (flank feet included) within 15 km of the crest
PASS_FLANK_KM = 5.0                        # the divide into the flanks: the crest's extension (the medial line between the two
PASS_SPUR_G = 0.05                         # sides) through the mountain cells within 5 km of the crest is HELD, like the crest,
                                           # at crest + tol + 5% x distance (a resistant spur, x0.2 erodibility, was cut 361-750 m
                                           # below it in the draft test: the range edge drains into the released approaches)
PASS_RING_PX = 2                           # the contact ring (flanks = range / lone cells; approaches = other land)
PASS_TOL_FRAC, PASS_TOL_MIN_M = 0.02, 10.0   # the col tolerance: 2% of the control height, >= 10 m (inside R23-1's +-3%)
PASS_CREST_W = 1.0                         # crest band: |g1 - g2| <= this x the mean cell length
PASS_GRADE_MIN = 0.01                      # the approach descends from the crest at >= 1% (the col stays the crossing's high point)
PASS_START_AMP_M, PASS_START_FRAC = 30.0, 0.15   # seeded start relief: min(30 m, 15% of the crest-to-side drop), nil at the crest
PASS_U = 1e-6                              # the released approaches: erosion only (the start ramp is carved, not grown)
PASS_GULLY_M, PASS_GULLY_FRAC = 80.0, 0.35   # the pass fit: carving p90 -> min(80 m, 35% of the drop p50) (shallow gullies)
PASS_FIT_CLIP = (0.05, 3.0)
PASS_TAPER_Q = 0.3                         # the carving (and the start relief) fade to nil at the crest over 30% of the half-route
PASS_CLIMB_W = 20.0                        # the least-climb route: cost = km + 20 x climb (km)
PASS_ROUTE_GRADE_MAX = 0.25                # proof: no step on the route steeper than 25% (14 deg): no cliff across the route
PASS_USE_SLOPE = 0.25                      # a usable cell: steepest grade <= 25% and z <= control + tol
PASS_USABLE_MIN = 0.5                      # proof: the usable share of the crest (the authored width) >= 50%
PASS_COUNTER_M, PASS_COUNTER_FRAC = 20.0, 0.10   # proof: counter-climb <= max(20 m, 10% of the route relief) ("monotone enough")
PASS_SIDE_DROP_M = 10.0                    # proof: the route descends >= 10 m from its col to each side
PASS_FLAT_M, PASS_FLAT_MAX = 2.0, 0.25     # proof: the flat share (5-cell relief < 2 m, the D27 probe) of the polygon <= 25%
# v19 (ADQ-113 / R100-5, D24): lone prominence
LONE_RING_KM = 5.0                         # the local base: the median of the land ring within 5 km of the footprint
LONE_PROM_M, LONE_PROM_SLOPE = 200.0, 0.15   # P_min = min(200 m [heights v13 lone floor b_loc + 200], 15% x equivalent radius)
LONE_TIER_CAP = {"normal": 3185.0, "moderate": 3800.0, "large": 4300.0, "extreme": 5000.0}   # R22 tier caps
LONE_CAP_JIT = 1.031                       # R23-1: the caps carry +-3% jitter (heights v12's own check: max cap x 1.031)
LONE_SKIRT_CELLS, LONE_SKIRT_FRAC = 2.0, 0.5   # a cone reaches max(2 cells, 0.5 x r_eq) beyond the equivalent radius
LONE_LOWER_KM = 15.0                       # lower mode: the upland dips over >= 15 km (>= 3 x r_eq)
LONE_SPIKE_M, LONE_SPIKE_FRAC = 30.0, 0.5  # spike: the summit > max(30 m, 50% of P) above its 8-neighbour mean
LONE_CRATER_M = 5.0                        # crater: a closed depression > 5 m deep inside the footprint
LONE_MOAT_M = 10.0                         # moat: a closed depression > 10 m deep in the 2-cell ring around the footprint
'''
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# ---- helpers (module level: importable by the measure scripts) ---------------------------------------------------------
OLD = "def main():" + NL
NEW = r'''S8_ = np.ones((3, 3), bool)


def _smooth01(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _grid_graph(mask, dyk, dxk, z=None, climb_w=0.0):
    """v19: the 8-neighbour graph of the mask cells (edge cost = the physical step, km); with z and climb_w an edge also
    costs climb_w x its climb (km), which makes the graph directed. Returns (csr, idx (cell index or -1), ys, xs)."""
    from scipy.sparse import csr_matrix
    ys, xs = np.nonzero(mask)
    n = ys.size
    idx = np.full(mask.shape, -1, np.int64)
    idx[ys, xs] = np.arange(n)
    Hm, Wm = mask.shape
    r_, c_, w_ = [], [], []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)):
        sy0, sy1 = max(0, -dy), Hm - max(0, dy)
        sx0, sx1 = max(0, -dx), Wm - max(0, dx)
        a_ = idx[sy0:sy1, sx0:sx1]
        b_ = idx[sy0 + dy:sy1 + dy, sx0 + dx:sx1 + dx]
        ok = (a_ >= 0) & (b_ >= 0)
        if not ok.any():
            continue
        cost = np.full(int(ok.sum()), float(np.hypot(dy * dyk, dx * dxk)))
        if z is not None and climb_w > 0:
            za = z[sy0:sy1, sx0:sx1][ok]
            zb = z[sy0 + dy:sy1 + dy, sx0 + dx:sx1 + dx][ok]
            cost = cost + climb_w * np.maximum(zb - za, 0.0) / 1000.0
        r_.append(a_[ok]); c_.append(b_[ok]); w_.append(cost)
    if not r_:
        return csr_matrix((n, n)), idx, ys, xs
    return csr_matrix((np.concatenate(w_), (np.concatenate(r_), np.concatenate(c_))), shape=(n, n)), idx, ys, xs


def _geodesic(mask, seeds, dyk, dxk):
    """v19: the geodesic distance (km) inside the mask from the seed cells (inf where unreachable)."""
    from scipy.sparse.csgraph import dijkstra
    out = np.full(mask.shape, np.inf)
    sd = seeds & mask
    if not sd.any():
        return out
    G_, idx, ys, xs = _grid_graph(mask, dyk, dxk)
    out[ys, xs] = dijkstra(G_, directed=False, indices=idx[sd], min_only=True)
    return out


def _slope_max(z, dyk, dxk):
    """v19: the steepest 8-neighbour grade (m/m) of every cell."""
    Hm, Wm = z.shape
    zp = np.pad(np.asarray(z, np.float64), 1, mode="edge")
    s = np.zeros((Hm, Wm))
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)):
        ln = float(np.hypot(dy * dyk, dx * dxk)) * 1000.0
        s = np.maximum(s, np.abs(zp[1 + dy:1 + dy + Hm, 1 + dx:1 + dx + Wm] - zp[1:1 + Hm, 1:1 + Wm]) / ln)
    return s


def _fill_from_edge(zi, region):
    """v19: the spill surface of `region` filled from its outer boundary (morphological reconstruction by erosion,
    iterated to convergence): depth = fill - z > 0 marks a closed depression (a crater or a moat)."""
    zi = np.asarray(zi, np.float64)
    inner = region & ndimage.binary_erosion(region, S8_)
    mk = np.where(inner, float(zi.max()) + 1e4, zi)
    for _ in range(20000):
        nw = np.where(inner, np.maximum(ndimage.grey_erosion(mk, footprint=S8_), zi), zi)
        if np.array_equal(nw, mk):
            break
        mk = nw
    return mk


def pass_geometry(cls, prot, pcol, z_rec, zs, nt, y0w, x0w):
    """v19 (ADQ-112 / R100-4, D23): the held pass complexes inside ranges and their saddle frame.

    A complex is an 8-connected group of held pass cells (classes 7 and 9, protected, not released as an upland col by
    Stage C v10+) that touches range or lone cells (its flanks) within PASS_RING_PX. Low ground = land that is not
    mountain, pass, water or an authored valley (class 8, held). A low-ground region (8-connected in the complex's bbox,
    padded PASS_PAD_PX) that touches the complex but not the bbox border is an enclosed POCKET (e.g. the margin wedge
    between the lobes of a V-shaped corridor): a pocket up to PASS_POCKET_MAX x the complex's size is ABSORBED into the
    complex (it is part of the gap between the mountain pieces; left as a margin it is either a barrier or a bypass of the
    col); larger enclosed regions and valleys act as flanks. The APPROACH contacts are the ring cells in OPEN low ground,
    grouped along the ring; the two largest groups are the two SIDES of the crossing; their APPROACH ZONES are the open
    low ground within L_app (geodesic, km) of each side's contacts, L_app = the median half-route clipped to
    PASS_APP_KM (the R91 margin growth fades toward the pass there: w_app). Inside the complex: g1, g2 = the geodesic
    distances from the two sides; the CREST (the col line, flank to flank) = |g1 - g2| <= PASS_CREST_W cells (one side
    only: the head, the cells farthest from it); gc = the distance to the crest, ga = to any approach contact,
    q = gc / (gc + ga) (0 on the crest, 1 at an approach). The CONTROL is the record height of the nearest original pass
    cell (the authored col); the crest rises from it by at most tol toward the flanks: Hc = control + tol (1 - d_mtn /
    d_mtn,max)^2, so the col (the crest cell farthest from the mountains) is exactly the record height. drop = Hc - (the
    start height of the nearest approach cell), at least PASS_GRADE_MIN x (gc + ga). One row per complex (skip = reason)."""
    H, W = cls.shape
    pc_ = pcol if pcol is not None else np.zeros((H, W), bool)
    cand = np.isin(cls, PASS_CLS) & prot & ~pc_
    lab, _ = ndimage.label(cand, S8_)
    mtn = np.isin(cls, (4, 5)); wat = np.isin(cls, (0, 1, 2)); vly = cls == 8
    low = ~mtn & ~np.isin(cls, PASS_CLS) & ~wat & ~vly
    taken = np.zeros((H, W), bool)
    rows = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        ya, yb = max(0, sl[0].start - PASS_PAD_PX), min(H, sl[0].stop + PASS_PAD_PX)
        xa, xb = max(0, sl[1].start - PASS_PAD_PX), min(W, sl[1].stop + PASS_PAD_PX)
        bs = (slice(ya, yb), slice(xa, xb))
        cx0 = lab[bs] == i
        px0 = int(cx0.sum())
        lowb = low[bs] & ~taken[bs]
        lo_lab, _ = ndimage.label(lowb, S8_)
        brd = np.zeros(cx0.shape, bool); brd[0, :] = brd[-1, :] = brd[:, 0] = brd[:, -1] = True
        open_ids = np.unique(lo_lab[brd & lowb]); open_ids = open_ids[open_ids > 0]
        ring0 = ndimage.binary_dilation(cx0, S8_, PASS_RING_PX) & ~cx0
        touch = np.unique(lo_lab[ring0 & lowb]); touch = touch[touch > 0]
        enc = [t for t in touch if t not in set(open_ids.tolist())]
        enc_sz = np.bincount(lo_lab.ravel())
        pockets = [t for t in enc if enc_sz[t] <= PASS_POCKET_MAX * px0]
        pk = np.isin(lo_lab, pockets) & (lo_lab > 0)
        cx = cx0 | pk
        px = int(cx.sum())
        ring = ndimage.binary_dilation(cx, S8_, PASS_RING_PX) & ~cx
        flank = ring & mtn[bs]
        opn = np.isin(lo_lab, open_ids) & (lo_lab > 0)
        appr = ring & opn
        la, na = ndimage.label(appr, S8_)
        sizes = np.bincount(la.ravel())[1:] if na else np.zeros(0, np.int64)
        edge_ = sl[0].start == 0 or sl[1].start == 0 or sl[0].stop == H or sl[1].stop == W
        lat_ = float(np.asarray(nt.latlon((ya + yb) / 2.0 + y0w, (xa + xb) / 2.0 + x0w)[0]))
        dyk, dxk = (float(v) for v in nt.step_km(lat_))
        skip = ("small" if px0 < PASS_MIN_PX else "no_flank" if not flank.any() else "no_approach" if na == 0
                else "window_edge" if edge_ else None)
        row = dict(id=i, px=px0, bbox=[ya + y0w, yb + y0w, xa + x0w, xb + x0w], bs=bs, cx=cx, cx0=cx0, dyk=dyk, dxk=dxk,
                   classes=sorted(int(c) for c in np.unique(cls[bs][cx0])), flank_px=int(flank.sum()), approach_px=int(appr.sum()),
                   approach_groups=[int(v) for v in sorted(sizes.tolist(), reverse=True)], skip=skip, mode=None,
                   pocket_px=int(pk.sum()), pocket_classes={int(k_): int(v_) for k_, v_ in zip(*np.unique(cls[bs][pk], return_counts=True))},
                   enclosed_not_absorbed_px=int((np.isin(lo_lab, [t for t in enc if t not in pockets]) & (lo_lab > 0)).sum()))
        rows.append(row)
        if skip:
            continue
        taken[bs] |= pk
        cl_ = 0.5 * (dyk + dxk)
        order = np.argsort(-sizes)
        s1 = la == order[0] + 1
        s2 = (la == order[1] + 1) if na >= 2 else None

        def near_(m_):
            return cx & ndimage.binary_dilation(m_, S8_, PASS_RING_PX)
        ga = _geodesic(cx, near_(appr), dyk, dxk)
        if s2 is not None:
            g1 = _geodesic(cx, near_(s1), dyk, dxk); g2 = _geodesic(cx, near_(s2), dyk, dxk)
            fin12 = np.isfinite(g1) & np.isfinite(g2)
            crest = cx & fin12 & (np.abs(np.where(fin12, g1, 0.0) - np.where(fin12, g2, 0.0)) <= PASS_CREST_W * cl_)
            row["mode"] = "two_sided"
            n1_, n2_ = near_(s1), near_(s2)
            row["crest_thickened"] = 0
            for _ in range(4):           # the crest must SEPARATE the sides inside the complex (8-connected paths slip through a
                lb_, _ = ndimage.label(cx & ~crest, S8_)   # one-cell diagonal band): thicken it (4-connected) until it does
                l1_ = np.unique(lb_[n1_ & ~crest]); l2_ = np.unique(lb_[n2_ & ~crest])
                if np.intersect1d(l1_[l1_ > 0], l2_[l2_ > 0]).size == 0:
                    break
                crest = crest | (cx & ndimage.binary_dilation(crest) & fin12 & (g1 <= g2))   # toward side 1 only: +1 cell
                row["crest_thickened"] += 1
        else:
            fin_ = cx & np.isfinite(ga)
            crest = fin_ & (ga >= float(ga[fin_].max()) - PASS_CREST_W * cl_)
            row["mode"] = "one_sided"
        if not crest.any():
            row["skip"] = "no_crest"
            continue
        gc = _geodesic(cx, crest, dyk, dxk)
        ga_ = np.where(np.isfinite(ga), ga, 0.0); gc_ = np.where(np.isfinite(gc), gc, 0.0)
        q = np.where(cx, gc_ / np.maximum(gc_ + ga_, 1e-6), 0.0)
        dfl = ndimage.distance_transform_edt(~mtn[bs], sampling=(dyk, dxk))
        dfc = float(dfl[crest].max())
        _, (iy0_, ix0_) = ndimage.distance_transform_edt(~cx0, return_indices=True)
        ctrl = np.asarray(z_rec[bs], np.float64)[iy0_, ix0_]          # the record height of the nearest ORIGINAL pass cell
        ctrl_med = float(np.median(ctrl[cx0]))
        tol = max(PASS_TOL_MIN_M, PASS_TOL_FRAC * ctrl_med)
        Hc = ctrl + tol * (1.0 - np.clip(dfl / max(dfc, 1e-6), 0.0, 1.0)) ** 2
        _, (iy_, ix_) = ndimage.distance_transform_edt(~appr, sampling=(dyk, dxk), return_indices=True)
        b_ = np.asarray(zs[bs], np.float64)[iy_, ix_]
        drop = np.maximum(Hc - b_, PASS_GRADE_MIN * (gc_ + ga_) * 1000.0)
        L_app = float(np.clip(np.median((gc_ + ga_)[cx]), PASS_APP_KM[0], PASS_APP_KM[1]))
        zones = []; zd = []; w_app = np.ones(cx.shape)
        for s_ in ((s1, s2) if s2 is not None else (s1,)):
            reg_ = np.isin(lo_lab, np.unique(lo_lab[s_])) & opn
            dz_ = _geodesic(reg_ | s_, s_, dyk, dxk)
            zn_ = (reg_ | s_) & (dz_ <= L_app)
            zones.append(zn_); zd.append(dz_)
            w_app = np.where(zn_, np.minimum(w_app, _smooth01(dz_ / L_app)), w_app)
        if len(zones) == 2:              # exclusive zones (a cell reached from both sides goes to the nearer) and a cut between
            z1_ = zones[0] & ~(zones[1] & (zd[1] < zd[0])); z2_ = zones[1] & ~z1_   # them outside the complex: a route must cross it
            cut_ = (z1_ & ndimage.binary_dilation(z2_, S8_)) | (z2_ & ndimage.binary_dilation(z1_, S8_))
            row["zones_touch_px"] = int(cut_.sum())
            zones = [z1_ & ~cut_, z2_ & ~cut_]
        cy_, cxs_ = np.nonzero(crest)
        pts = np.stack([cy_ * dyk, cxs_ * dxk], 1)
        ext = float(np.sqrt(((pts[:, None, :] - pts[None, :, :]) ** 2).sum(-1)).max()) if pts.shape[0] <= 1500 else float("nan")
        dcr_, (icy_, icx_) = ndimage.distance_transform_edt(~crest, sampling=(dyk, dxk), return_indices=True)
        row["foot"] = ~wat[bs] & (dcr_ <= PASS_FOOT_KM)                  # the proof's bypass region (around the crest ends)
        spur = np.zeros(cx.shape, bool)
        if s2 is not None:               # the crest's extension into the flanks: the medial line of the two sides through the
            ext_ = cx | (mtn[bs] & (dcr_ <= PASS_FLANK_KM))          # mountain cells near the crest (a resistant divide spur)
            g1e = _geodesic(ext_, n1_, dyk, dxk); g2e = _geodesic(ext_, n2_, dyk, dxk)
            fe_ = np.isfinite(g1e) & np.isfinite(g2e)
            dge_ = np.abs(np.where(fe_, g1e, 0.0) - np.where(fe_, g2e, 0.0))
            spur = ext_ & ~cx & fe_ & (dge_ <= PASS_CREST_W * cl_)
            spur = spur | (ext_ & ~cx & fe_ & ndimage.binary_dilation(spur) & (g1e <= g2e))   # 2 cells: blocks diagonal cuts
        row["spur"] = spur
        row["spur_floor"] = np.where(spur, Hc[icy_, icx_] + tol + PASS_SPUR_G * dcr_ * 1000.0, -np.inf)
        row["mtn"] = mtn[bs]
        row.update(s1=s1, s2=s2, appr=appr, flank=flank, crest=crest, q=q, gc=gc_, ga=ga_, Hc=Hc, tol=tol, drop=drop, near_iy=iy_, near_ix=ix_,
                   ctrl_med=ctrl_med, ctrl_min=float(ctrl[crest].min()), ctrl_max=float(ctrl[crest].max()), crest_px=int(crest.sum()),
                   crest_extent_km=round(ext + cl_, 2), side_px=[int(s1.sum()), int(s2.sum()) if s2 is not None else 0],
                   d_flank_crest_max_km=round(dfc, 2), L_app_km=round(L_app, 1), zones=zones, w_app=w_app,
                   zone_px=[int(z_.sum()) for z_ in zones], crest_in_pocket_px=int((crest & pk).sum()))
    return rows


def pass_route_proof(z, r):
    """v19 (R100-4): the route proof of one shaped complex on a surface z (the window array). The region = the complex
    and its two approach zones. The ROUTE = the least-climb path (cost km + PASS_CLIMB_W x climb km) from the low ground
    of side 1 (zone cells at or under the zone's 25th percentile) to that of side 2, using only cells at or under the
    control + tol (Hc + tol on the complex) and only steps no steeper than PASS_ROUTE_GRADE_MAX: it exists or the proof
    fails. Measured on it: the maximum vs the control at its crest crossing, whether that maximum is the col (on the
    crest), the descent to each side, the counter-climb (descent before the col + climb after it), the steepest step.
    The BOTTLENECK = the lowest level at which the two sides connect in the region, unconstrained, and the FOOT bottleneck
    through ANY land within PASS_FOOT_KM of the crest (the flank feet included): under the control - tol means a BYPASS
    (a lower crossing than the authored col). The USABLE share of the crest = crest cells in a both-sides-connected set of
    cells <= Hc + tol with a steepest grade <= PASS_USE_SLOPE; the FLAT share (5-cell relief < PASS_FLAT_M); the flanks:
    the highest mountain cell within PASS_FOOT_KM of the crest above the col + tol. ok = route & usable & shape."""
    from scipy.sparse.csgraph import dijkstra
    bs = r["bs"]; cx = r["cx"]; dyk, dxk = r["dyk"], r["dxk"]
    zb = np.asarray(z[bs], np.float64)
    out = dict(mode=r["mode"], control_m=round(r["ctrl_med"], 1), control_min_max_m=[round(r["ctrl_min"], 1), round(r["ctrl_max"], 1)],
               tol_m=round(r["tol"], 1), crest_px=r["crest_px"], crest_extent_km=r["crest_extent_km"], L_app_km=r["L_app_km"],
               pocket_px=r["pocket_px"])
    rel5 = ndimage.maximum_filter(zb, 5) - ndimage.minimum_filter(zb, 5)
    out["flat_share"] = round(float((rel5[cx] < PASS_FLAT_M).mean()), 4)
    out["flat_share_original_polygon"] = round(float((rel5[r["cx0"]] < PASS_FLAT_M).mean()), 4)
    out["z_p5_p50_p95"] = [round(float(np.percentile(zb[cx], q_)), 1) for q_ in (5, 50, 95)]
    out["max_over_crest_ceiling_m"] = round(float((zb - r["Hc"] - r["tol"])[cx].max()), 2)
    mtn_ring = r["flank"]
    flank_p50 = float(np.median(zb[mtn_ring])) if mtn_ring.any() else float("nan")
    if r["s2"] is None:
        out.update(route=None, ok=None, note="one-sided (a dead-end notch): no crossing to prove")
        return out, None
    z1, z2 = r["zones"]
    reg = cx | z1 | z2
    lim = np.where(cx, r["Hc"] + r["tol"], r["ctrl_med"] + r["tol"])
    src_m = z1 & (zb <= np.percentile(zb[z1], 25)); dst_m = z2 & (zb <= np.percentile(zb[z2], 25))
    def bottleneck(reg_):
        lv_ = np.unique(zb[reg_])

        def conn(L_):
            lb, _ = ndimage.label(reg_ & (zb <= L_), S8_)
            return np.intersect1d(np.unique(lb[src_m & (lb > 0)]), np.unique(lb[dst_m & (lb > 0)])).size > 0
        if not conn(lv_[-1]):
            return None
        lo, hi = 0, lv_.size - 1
        while lo < hi:
            md = (lo + hi) // 2
            if conn(lv_[md]):
                hi = md
            else:
                lo = md + 1
        return float(lv_[lo])
    L = bottleneck(reg)
    Lf = bottleneck(reg | r["foot"])          # through ANY land within PASS_FOOT_KM (the flank feet included)
    out["bottleneck_m"] = round(L, 1) if L is not None else None
    out["bottleneck_foot_m"] = round(Lf, 1) if Lf is not None else None
    out["bypass"] = bool(L is not None and L < r["ctrl_min"] - r["tol"])
    out["bypass_foot"] = bool(Lf is not None and Lf < r["ctrl_min"] - r["tol"])
    # the constrained route: cells <= lim, steps <= PASS_ROUTE_GRADE_MAX
    sub = reg & (zb <= lim + 0.01)
    G_, idx, ys, xs = _grid_graph(sub, dyk, dxk, zb, PASS_CLIMB_W)
    if G_.nnz:
        from scipy.sparse import csr_matrix
        Gc_ = G_.tocoo()
        a_, b_ = Gc_.row, Gc_.col
        gr_ = np.abs(zb[ys[b_], xs[b_]] - zb[ys[a_], xs[a_]]) / np.maximum(np.hypot((ys[b_] - ys[a_]) * dyk, (xs[b_] - xs[a_]) * dxk) * 1000.0, 1e-6)
        keep = gr_ <= PASS_ROUTE_GRADE_MAX
        G_ = csr_matrix((Gc_.data[keep], (a_[keep], b_[keep])), shape=G_.shape)
    src = idx[src_m & sub]; dst = idx[dst_m & sub]
    path = None
    if src.size and dst.size:
        d_, pred, _ = dijkstra(G_, directed=True, indices=src, min_only=True, return_predecessors=True)
        if np.isfinite(d_[dst]).any():
            j = int(dst[np.argmin(d_[dst])])
            path = [j]
            while pred[path[-1]] >= 0:
                path.append(int(pred[path[-1]]))
            path = path[::-1]
    slope = _slope_max(zb, dyk, dxk)
    U = reg & (zb <= lim + 0.01) & (slope <= PASS_USE_SLOPE)
    lu, _ = ndimage.label(U, S8_)
    both = np.intersect1d(np.unique(lu[src_m & U]), np.unique(lu[dst_m & U]))
    both = both[both > 0]
    usable = float((np.isin(lu, both) & r["crest"]).sum()) / max(int(r["crest"].sum()), 1)
    out["usable_crest_share"] = round(usable, 4)
    out["ok_usable"] = bool(usable >= PASS_USABLE_MIN)
    out["transverse"] = dict(flank_ring_p50_m=round(flank_p50, 1), crest_p50_m=round(float(np.median(zb[r["crest"]])), 1))
    if path is None:
        out.update(route=None, ok_route=False, ok_shape=False, ok=False,
                   note="no route from the low ground of side 1 to side 2 under the control + tol with steps <= the grade limit")
        return out, None
    py, pxx = ys[path], xs[path]
    pz = zb[py, pxx]
    k = int(np.argmax(pz))
    i1_ = int(np.argmin(pz[:k + 1])); i2_ = k + int(np.argmin(pz[k:]))   # the crossing: from the low point before the col to the one after
    out["route_trimmed_cells"] = [i1_, len(path) - 1 - i2_]
    py, pxx, pz = py[i1_:i2_ + 1], pxx[i1_:i2_ + 1], pz[i1_:i2_ + 1]
    path = path[i1_:i2_ + 1]
    k = k - i1_
    stp = np.hypot(np.diff(py) * dyk, np.diff(pxx) * dxk)
    dz = np.diff(pz)
    counter = float(-dz[:k][dz[:k] < 0].sum() + dz[k:][dz[k:] > 0].sum())
    d1, d2 = float(pz[k] - pz[0]), float(pz[k] - pz[-1])
    relief = d1 + d2
    grade = np.abs(dz) / np.maximum(stp * 1000.0, 1e-6) if dz.size else np.zeros(1)
    on_crest = r["crest"][py, pxx]
    ctrl_x = float(r["Hc"][py, pxx][on_crest].max()) if on_crest.any() else float(np.median(r["Hc"][r["crest"]]))
    col_on_crest = bool(ndimage.binary_dilation(r["crest"], S8_, 1)[py[k], pxx[k]])
    col_z = float(pz[k])
    ok_route = bool(col_z <= ctrl_x + r["tol"] + 0.01 and col_z >= ctrl_x - r["tol"] and on_crest.any()
                    and counter <= max(PASS_COUNTER_M, PASS_COUNTER_FRAC * relief) and min(d1, d2) >= PASS_SIDE_DROP_M)
    near_m = r["mtn"] & r["foot"]
    flank_max = float(zb[near_m].max()) if near_m.any() else float("nan")
    ok_shape = bool(out["flat_share"] <= PASS_FLAT_MAX and not out["bypass_foot"] and np.isfinite(flank_max) and flank_max > col_z + r["tol"])
    out["transverse"]["col_m"] = round(col_z, 1)
    out["transverse"]["flank_max_within_foot_m"] = round(flank_max, 1)
    out.update(route=dict(cells=len(path), length_km=round(float(stp.sum()), 1), max_m=round(col_z, 1), crosses_crest=bool(on_crest.any()),
                          control_at_crossing_m=round(ctrl_x, 1), max_minus_control_m=round(col_z - ctrl_x, 2),
                          col_on_crest=col_on_crest, drop_to_sides_m=[round(d1, 1), round(d2, 1)],
                          counter_climb_m=round(counter, 1), relief_m=round(relief, 1),
                          max_grade=round(float(grade.max()), 4), mean_grade=round(float(np.mean(grade)), 4)),
               ok_route=ok_route, ok_shape=ok_shape)
    out["ok"] = bool(ok_route and out["ok_usable"] and ok_shape)
    y0b, x0b = bs[0].start, bs[1].start
    return out, dict(y=(py + y0b).tolist(), x=(pxx + x0b).tolist(), z=[round(float(v), 1) for v in pz])


def lone_ring(lab_l, i, sll, cls, rpx):
    """v19: (slice, footprint, ring) of lone i: the ring = land cells within rpx of the footprint, not lone, not water."""
    Hm, Wm = lab_l.shape
    ya, yb = max(0, sll[0].start - rpx - 2), min(Hm, sll[0].stop + rpx + 2)
    xa, xb = max(0, sll[1].start - rpx - 2), min(Wm, sll[1].stop + rpx + 2)
    s2 = (slice(ya, yb), slice(xa, xb))
    m = lab_l[s2] == i
    dil = ndimage.binary_dilation(m, S8_, rpx)
    ring = dil & ~m & ~np.isin(cls[s2], (0, 1, 2, 5))
    if not ring.any():
        ring = dil & ~m
    return s2, m, ring


def lone_cap(rec_top, target):
    """v19: the lone's R22 tier cap (x LONE_CAP_JIT): the lowest cap at or above its record summit / target."""
    ref = max(rec_top, target)
    for c in sorted(v * LONE_CAP_JIT for v in LONE_TIER_CAP.values()):
        if c >= ref:
            return float(c)
    return float(ref)


def lone_checks(z, z_rec, cls, lab_l, i, sll, rpx, dyk, dxk, exclude=None):
    """v19 (R100-5): one lone on a surface z: summit, local base (ring median; cells in `exclude` -- the cones the lone
    rule built, a lone's own foot -- are not its surroundings), record relief, P_min, prominence, spike, crater (the
    deepest closed depression in the footprint), moat (the deepest closed depression in the 2-cell ring)."""
    s2, m, ring = lone_ring(lab_l, i, sll, cls, rpx)
    if exclude is not None and (ring & ~exclude[s2]).any():
        ring = ring & ~exclude[s2]
    zi = np.asarray(z[s2], np.float64); zr = np.asarray(z_rec[s2], np.float64)
    px = int(m.sum())
    top = float(zi[m].max())
    base = float(np.median(zi[ring])) if ring.any() else float(zi[m].min())
    rbase = float(np.median(zr[ring])) if ring.any() else float(zr[m].min())
    r_eq = float(np.sqrt(px * dyk * dxk / np.pi))
    pmin = min(LONE_PROM_M, LONE_PROM_SLOPE * r_eq * 1000.0)
    iy, ix = np.unravel_index(np.argmax(np.where(m, zi, -np.inf)), zi.shape)
    nb = zi[max(0, iy - 1):iy + 2, max(0, ix - 1):ix + 2]
    mean8 = float((nb.sum() - zi[iy, ix]) / max(nb.size - 1, 1))
    prom = top - base
    rnr = ring & (cls[s2] != 4)                  # "above its surrounding land": the ring's high ground, range cells aside
    p90 = float(np.percentile(zi[rnr if rnr.any() else ring], 90)) if ring.any() else top
    spike_m = top - mean8
    reg = ndimage.binary_dilation(m, S8_, rpx)
    fill = _fill_from_edge(zi, reg)
    dep = fill - zi
    inner = ndimage.binary_dilation(m, S8_, 2) & ~m
    crater = float(dep[m].max()) if px else 0.0
    moat = float(dep[inner].max()) if inner.any() else 0.0
    spike = bool(spike_m > max(LONE_SPIKE_M, LONE_SPIKE_FRAC * max(prom, 0.0)))
    return dict(lone=int(i), y=int(s2[0].start + iy), x=int(s2[1].start + ix), px=px, top=round(top, 1), base=round(base, 1),
                prominence=round(prom, 1), p_min=round(pmin, 1), r_eq_km=round(r_eq, 2), record_top=round(float(zr[m].max()), 1),
                record_relief=round(float(zr[m].max()) - rbase, 1), spike_m=round(spike_m, 1), spike=spike,
                crater_m=round(crater, 1), moat_m=round(moat, 1), ring_p90=round(p90, 1), above_ring_p90_m=round(top - p90, 1),
                want=round(max(base + max(float(zr[m].max()) - rbase, pmin), p90 + 0.5 * pmin), 1),
                prom_ok=bool(prom >= pmin - 0.5 and top >= p90 - 0.5),
                shape_ok=bool(not spike and crater <= LONE_CRATER_M and moat <= LONE_MOAT_M))


def main():
'''
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# ---- the flags ---------------------------------------------------------------------------------------------------------
OLD = '    ap.add_argument("--plateau-hill-base-fit", action="store_true", help="v18 (D27): rescale the plateau hills\' grown relief about their per-cell plateau base to the authored hill relief (off = v16)")' + NL
NEW = OLD + NL.join([
    '    ap.add_argument("--pass-saddles", action="store_true", help="v19 (ADQ-112 / R100-4, D23): shape the held passes inside ranges as saddles, prove a route (off = v18)")',
    '    ap.add_argument("--lone-prominence", action="store_true", help="v19 (ADQ-113 / R100-5, D24): every lone stands P_min above its local base (off = v18)")',
    '    ap.add_argument("--lone-prominence-mode", choices=("auto", "lower"), default="auto", help="v19: auto = raise the lone (lower the upland only where a tier cap prevents it); lower = keep the lone, lower the upland")',
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# ---- (A) the pass release, right after the domain ------------------------------------------------------------------------
OLD = "    dom = ~prot & (u > 0) & (np.isin(cls, DOMAIN_CLS) | extra)" + NL
NEW = OLD + r'''    # ---- v19 (ADQ-112 / R100-4, D23): PASS SADDLES. The held pass complexes inside ranges: the crest held at the record
    # height (+ at most tol toward the flanks), the rest released on a saddle start (erosion only), the polygon capped at
    # the crest + tol; see pass_geometry. Off: nothing here runs and the tile signature is v18's.
    ps_all = None; ps_rows = None; ps_rel = None; ps_crest = None; ps_wapp = None; ps_spur = None; ps_uzone = None; ps_sig = ""
    if a.pass_saddles:
        ps_all = pass_geometry(cls, prot, pcol, z_rec, zs, nt, y0w, x0w)
        ps_rows = [r_ for r_ in ps_all if not r_["skip"]]
        if ps_rows:
            u = np.array(u, np.float32); km = np.array(km, np.float32); dmf = np.array(dmf, np.float32)
            accf = np.array(accf, np.float32); fam = np.array(fam); zs = np.array(zs, np.float32)
            prot = np.array(prot); ceil = np.array(ceil, np.float64); outl = np.array(outl)
            ps_rel = np.zeros((H, W), bool); ps_crest = np.zeros((H, W), bool); ps_wapp = np.ones((H, W)); ps_spur = np.zeros((H, W), bool)
            src_ = dom & (cls == 4)
            if not src_.any():
                src_ = dom.copy()
            _, (ny_, nx_) = ndimage.distance_transform_edt(~src_, return_indices=True)
            relp = np.zeros((H, W), np.float32)
            for wq_, sc_km in ((0.5, 12.0), (0.3, 6.0), (0.2, 3.0)):
                f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_km / step), slug, "lem_v19", "pass_start", int(sc_km), octaves=2)[sw].astype(np.float32)
                relp += wq_ * np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5)
            for r_ in ps_rows:
                bs_ = r_["bs"]; cx_ = r_["cx"]; cr_ = r_["crest"]; rl_ = cx_ & ~cr_
                z0 = r_["Hc"] - r_["drop"] * _smooth01(r_["q"])
                z0 = z0 + np.minimum(PASS_START_AMP_M, PASS_START_FRAC * r_["drop"]) * _smooth01(r_["q"] / PASS_TAPER_Q) * relp[bs_]
                z0 = np.minimum(z0, r_["Hc"] - PASS_GRADE_MIN * r_["gc"] * 1000.0)
                r_["z0"] = z0; r_["rel"] = rl_
                zsb = zs[bs_]; zsb[rl_] = z0[rl_].astype(np.float32); zsb[cr_] = r_["Hc"][cr_].astype(np.float32)
                ceb = ceil[bs_]; ceb[cx_] = (r_["Hc"] + r_["tol"])[cx_]
                pb_ = prot[bs_]; pb_[rl_] = False; pb_[cr_] = True     # the crest is held (an absorbed pocket's crest cells too)
                ob_ = outl[bs_]; ob_[cx_] = False
                ub_ = u[bs_]; ub_[rl_] = PASS_U
                uy_ = ny_[bs_][rl_]; ux_ = nx_[bs_][rl_]
                for arr_ in (km, dmf, accf, fam):
                    ab_ = arr_[bs_]; ab_[rl_] = arr_[uy_, ux_]
                ps_rel[bs_] |= rl_; ps_crest[bs_] |= cr_
                wb_ = ps_wapp[bs_]; np.minimum(wb_, r_["w_app"], out=wb_)
                sp_ = r_["spur"] & dom[bs_] & ~ps_spur[bs_] & ~ps_rel[bs_]
                sv_ = r_["spur_floor"]                                    # the divide spur into the flanks: HELD, rising from the crest
                zsb[sp_] = sv_[sp_].astype(np.float32); ceb[sp_] = sv_[sp_]; pb_[sp_] = True
                ps_spur[bs_] |= sp_
            del ny_, nx_, relp
            dom = (dom | ps_rel) & ~ps_crest & ~ps_spur
            # the approach-side R91 margins: their uplift fades toward the pass DURING the landscape model too (w_app); at full
            # uplift they rose in front of the approaches and dammed them (sediment filled the approaches >300 m, draft test 5)
            mz_ = dom & (cls == 11) & ~ps_rel & (ps_wapp < 0.999) & ((upl == 0) if upl is not None else True)
            u[mz_] = (u[mz_] * np.maximum(ps_wapp[mz_], 1e-3)).astype(np.float32)
            ps_uzone = mz_
            ps_sig = f"|ps19:{PASS_TOL_FRAC}:{PASS_TOL_MIN_M}:{PASS_CREST_W}:{PASS_GRADE_MIN}:{PASS_START_AMP_M}:{PASS_START_FRAC}:{PASS_U}:{PASS_TAPER_Q}:{PASS_POCKET_MAX}:{PASS_FLANK_KM}:{PASS_SPUR_G}"
        print("v19 pass saddles (ADQ-112):", dict(complexes=len(ps_all), shaped=len(ps_rows), released_px=int(ps_rel.sum()) if ps_rel is not None else 0,
                                                  crest_px=int(ps_crest.sum()) if ps_crest is not None else 0,
                                                  skipped={k_: sum(1 for r_ in ps_all if r_["skip"] == k_) for k_ in sorted({str(r_["skip"]) for r_ in ps_all if r_["skip"]})}), flush=True)
'''
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# the family roughness does not re-roughen the released pass cells (they carry their own seeded start)
OLD = "            mf = dom & (fam == fcode) & ~((upl > 0) if upl is not None else False)" + NL
NEW = OLD + "            if ps_rel is not None:" + NL + "                mf = mf & ~ps_rel          # v19: the released pass cells keep their own seeded saddle start" + NL
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# the tile signature changes only for the tiles whose bbox holds a shaped pass cell (their inputs changed); others resume
OLD = "{('|fr:%d' % a.family_rough_v) if a.family_rough else ''}\"" + NL
NEW = OLD + NL.join([
    "    ps_mod = (ps_rel | ps_crest | ps_spur | ps_uzone) if ps_rel is not None else None",
    "",
    "    def sig_of(ti_):",
    "        '''v19: a tile whose bbox holds a released or crest pass cell has new inputs (start, domain, fields): its signature",
    "        gains ps_sig; every other tile keeps v18's signature (and resumes). Off: always v18's.'''",
    "        if ps_mod is None:",
    "            return sig",
    "        y0_, y1_, x0_, x1_ = tiles[ti_]['bbox']",
    "        return sig + ps_sig if ps_mod[y0_:y1_, x0_:x1_].any() else sig",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = "                if tuple(d_['bbox']) == (y0, y1, x0, x1) and json.loads(str(d_['meta'])).get('sig', sig) == sig:" + NL
NEW = "                if tuple(d_['bbox']) == (y0, y1, x0, x1) and json.loads(str(d_['meta'])).get('sig', sig) == sig_of(ti):   # v19: per tile" + NL
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = "        return dict(geo_job, ti=ti, bbox=(y0, y1, x0, x1), n_groups=len(tiles[ti]['groups']), own=own," + NL
NEW = "        return dict(geo_job, ti=ti, bbox=(y0, y1, x0, x1), n_groups=len(tiles[ti]['groups']), own=own, sig=sig_of(ti)," + NL
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# the R91 margin rescale: absorbed pocket cells take the pass fit instead; on the approach sides the margin growth fades
# toward the pass (w_app: nil at the polygon edge, full at L_app), so the approaches stay below the authored col
OLD = "    marg = dom & (cls == 11) & ((upl == 0) if upl is not None else True)" + NL
NEW = OLD + NL.join([
    "    ps_marg = None",
    "    if ps_rel is not None:",
    "        marg = marg & ~ps_rel & ~ps_crest       # v19: the absorbed pocket cells take the pass fit, not the margin rescale",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = NL.join([
    "        rn = r_of[lab_r[iy[marg], ix[marg]]]",
    "        del iy, ix",
    ""])
NEW = OLD + NL.join([
    "        if ps_wapp is not None:",
    "            wm_ = ps_wapp[marg]",
    "            gr_ = np.maximum(zz[marg] - zs[marg], 0.0)",
    "            ps_marg = dict(px_faded=int((wm_ < 0.999).sum()), w_p10_p50=[round(float(np.percentile(wm_[wm_ < 0.999], q_)), 3) for q_ in (10, 50)] if (wm_ < 0.999).any() else None,",
    "                           growth_removed_m_p50_p90=[round(float(np.percentile((gr_ * rn * (1.0 - wm_))[wm_ < 0.999], q_)), 1) for q_ in (50, 90)] if (wm_ < 0.999).any() else None)",
    "            rn = rn * wm_                        # v19 (ADQ-112): the margin growth fades toward a pass on its approach sides",
    "            del wm_, gr_",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# ---- (B) the lone prominence: the re-base inside the v8 loop -------------------------------------------------------------
OLD = NL.join([
    "    lab_l, n_l = ndimage.label(cls == 5, np.ones((3, 3), bool))",
    "    lobj = ndimage.find_objects(lab_l)",
    "    n_sec = 0",
    ""])
NEW = OLD + r'''    # ---- v19 (ADQ-113 / R100-5, D24): LONE PROMINENCE. Every lone is fitted AFTER the hills (deferred, below). A lone whose
    # target stands less than P_min above its local base (the ring median of the fitted surface) or under the ring's p90
    # (its high ground, range cells aside) takes a new target max(base + max(record relief, P_min), p90 + P_min / 2),
    # capped by its tier cap; the part a cap prevents (or all of it, --lone-prominence-mode lower) is taken by lowering
    # the upland around it.
    lp_on = bool(a.lone_prominence)
    lp_rows = {}; lp_lower = []; lp_done = np.zeros((H, W), bool) if lp_on else None
    lp_rpx = max(2, int(round(LONE_RING_KM / step)))

    def lp_step(i_):
        sl_ = lobj[i_ - 1]
        lat_ = float(np.asarray(nt.latlon((sl_[0].start + sl_[0].stop) / 2.0 + y0w, (sl_[1].start + sl_[1].stop) / 2.0 + x0w)[0]))
        return tuple(float(v) for v in nt.step_km(lat_))

    def lp_rebase(i_, sll_, top_):
        s2_, mm_, _ = lone_ring(lab_l, i_, sll_, cls, lp_rpx)
        dyk_, dxk_ = lp_step(i_)
        ck_ = lone_checks(zz, z_rec, cls, lab_l, i_, sll_, lp_rpx, dyk_, dxk_, exclude=lp_done)
        base_, pmin_, rtop_, p90_ = ck_["base"], ck_["p_min"], ck_["record_top"], ck_["ring_p90"]
        row_ = dict(lone=int(i_), px=ck_["px"], target_old=round(top_, 1), base_fit=base_, ring_p90_fit=p90_, record_relief=ck_["record_relief"], p_min=pmin_)
        if top_ >= base_ + pmin_ - 0.5 and top_ >= p90_ - 0.5:
            row_["action"] = "none"
            lp_rows[i_] = row_
            return top_
        want_ = ck_["want"]              # max(base + max(record relief, P_min), ring p90 + P_min / 2)
        cap_ = lone_cap(rtop_, top_)
        new_ = top_ if a.lone_prominence_mode == "lower" else min(want_, cap_)
        dl_ = want_ - new_
        row_.update(action=("raise" if dl_ <= 0.5 else ("raise+lower" if new_ > top_ + 0.5 else "lower")), target_new=round(new_, 1),
                    target_new_exact=float(new_), tier_cap=round(cap_, 1), lower_m=round(max(dl_, 0.0), 1))
        if dl_ > 0.5:
            lp_lower.append((i_, dl_))
        if new_ > top_:
            cb_ = ceil[s2_]; cb_[mm_] = np.maximum(cb_[mm_], new_)     # the lone's ceiling IS its target: re-based with it
        lp_rows[i_] = row_
        return new_
'''
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# the v8-v14 lone loop body becomes a function (its arithmetic unchanged, taken verbatim from v18's text); with the flag
# every lone is DEFERRED past the hill fits (a lone ring is mostly hill / upland cells: measured before the hill rescale it
# was 270 m too high on ET lone 25, and its p90 made LP lone 10 look buried -- draft test 9); the fit itself only touches
# lone cells, so the deferral changes nothing else
LSTART = NL.join([
    "    for i, sll in enumerate(lobj, 1):",
    "        if sll is None:",
    "            continue",
    "        m = (lab_l[sll] == i) & ~prot[sll]",
    "        if m.sum() < 5:",
    "            continue",
    "        zi = zz[sll]",
    "        top = float(ltgt[sll][m].max()) if ltgt is not None else float(z_rec[sll][m].max())   # v10: R94-raised summits",
    ""])
LEND = "                n_sec += int(far_.sum())" + NL
assert p.count(LSTART) == 1 and p.count(LEND) == 1
i0_, i1_ = p.index(LSTART), p.index(LEND) + len(LEND)
body_ = p[i0_ + len(LSTART):i1_]
assert body_.startswith("        plat_ = upl_tr is not None")
p = p[:i0_] + NL.join([
    "    def lone_fit(i, sll, m, top):",
    "        '''v19: the v8-v14 lone fit to its target `top` (the loop body of v18, verbatim)'''",
    "        nonlocal n_sec",
    "        zi = zz[sll]",
    ""]) + body_ + NL.join([
    "    lp_deferred = []",
    "    for i, sll in enumerate(lobj, 1):",
    "        if sll is None:",
    "            continue",
    "        m = (lab_l[sll] == i) & ~prot[sll]",
    "        if m.sum() < 5:",
    "            continue",
    "        top = float(ltgt[sll][m].max()) if ltgt is not None else float(z_rec[sll][m].max())   # v10: R94-raised summits",
    "        if lp_on:",
    "            lp_deferred.append((i, top))          # v19 (ADQ-113): fitted after the hills, on its ring's final heights",
    "            continue",
    "        lone_fit(i, sll, m, top)",
    ""]) + p[i1_:]

# ---- the pass fit and the lone cones / lowering, before the soft ceiling ------------------------------------------------
OLD = "    # v13: a SOFT CEILING. The envelope fit maps the p99 of the free relief to the range ceiling, and the clamp below" + NL
NEW = r'''    # v19 (ADQ-112 / R100-4, D23): THE PASS FIT. The approaches were carved by the landscape model from the saddle start
    # (erosion only). The model's change is rescaled linearly about the start so the carving p90 meets min(PASS_GULLY_M,
    # PASS_GULLY_FRAC x the drop p50) (shallow gullies, spurs and benches, not a notch), faded to nil at the crest over
    # PASS_TAPER_Q of the half-route; the far end follows the side's FITTED surface (the change of the nearest approach cell
    # since its start, blended in by smoothstep(q): continuity at the polygon edge); every approach cell stays
    # PASS_GRADE_MIN below its crest.
    ps_fit = []
    if ps_rows:
        for r_ in ps_rows:
            bs_ = r_["bs"]; rl_ = r_["rel"]
            if not rl_.any():
                continue
            z0 = r_["z0"]; zb_ = zz[bs_]
            carve_ = np.maximum(z0 - zb_, 0.0); dep_ = np.maximum(zb_ - z0, 0.0)
            w_ = _smooth01(r_["q"] / PASS_TAPER_Q)
            wc_ = (w_ * carve_)[rl_]
            dt_ = min(PASS_GULLY_M, PASS_GULLY_FRAC * float(np.median(r_["drop"][rl_])))
            p90_ = float(np.percentile(wc_, 90))
            rk_ = float(np.clip(dt_ / max(p90_, 1.0), PASS_FIT_CLIP[0], PASS_FIT_CLIP[1]))
            iy_, ix_ = r_["near_iy"], r_["near_ix"]
            e_ = zb_[iy_, ix_] - zs[bs_].astype(np.float64)[iy_, ix_]
            # a LINEAR rescale of the model's change about the saddle start (carving and deposits alike: the hill rule, R19,
            # about the start), faded to nil at the crest; the far end follows the side's fitted surface
            new_ = z0 + rk_ * w_ * (zb_ - z0) + e_ * _smooth01(r_["q"])
            new_ = np.minimum(new_, r_["Hc"] - PASS_GRADE_MIN * r_["gc"] * 1000.0)
            zb_[rl_] = new_[rl_]
            # the DIVIDE INTO THE FLANKS: the released approaches lower the base level beside the flanks, and the landscape
            # model cut the flank feet next to the crest ends below the col (a way round the pass, the draft tests). The
            # crest's extension (the spur) is HELD in the model at crest + tol + PASS_SPUR_G x distance; this floor on any spur
            # cell left in the domain only guards (0 cells expected; reported)
            ff_ = r_["spur_floor"]
            cb_ = np.where(np.isfinite(ceil[bs_]), ceil[bs_], np.inf)
            fm_ = dom[bs_] & np.isfinite(ff_) & (zb_ < ff_)
            fok_ = fm_ & (cb_ >= ff_)
            fr_ = (ff_ - zb_)[fok_]
            zb_[fok_] = ff_[fok_]
            ps_fit.append(dict(id=r_["id"], raw_carve_p90_m=round(p90_, 1), target_m=round(dt_, 1), scale=round(rk_, 3),
                               spur_px=int(r_["spur"].sum()), spur_floor_px=int(fok_.sum()),
                               spur_floor_raise_m_p50_max=[round(float(np.median(fr_)), 1), round(float(fr_.max()), 1)] if fr_.size else None,
                               spur_floor_capped_px=int((fm_ & ~fok_).sum()),
                               drop_p50_m=round(float(np.median(r_["drop"][rl_])), 1), deposit_p90_m=round(float(np.percentile(dep_[rl_], 90)), 1),
                               side_shift_m_p10_p50_p90=[round(float(np.percentile(e_[rl_], q_)), 1) for q_ in (10, 50, 90)]))
        print("v19 pass fit (ADQ-112):", ps_fit, flush=True)
    # v19 (ADQ-113 / R100-5, D24): the LOWERING (a capped raise, or --lone-prominence-mode lower): the upland cells around
    # the lone dip by the missing prominence, fully to LONE_RING_KM and fading over max(LONE_LOWER_KM, 3 r_eq) along a
    # seeded warped distance (no circle); never below the record; the lone itself is then rebuilt as the cone to its target
    # (no pedestal step), or reported infeasible. Then the CONES: every lone (any size) still under P_min or with a spike summit takes a
    # cone -- base + (summit - base)(1 - d/r_c)^1.5 out to r_c = r_eq + max(2 cells, r_eq/2) -- that only raises domain
    # cells (no moat, no crater, no single-cell spike); their ceilings are lifted to the cone and the knee skips them.
    lp_rep_fit = None
    if lp_on:
        # the DEFERRED lones: the target is decided on the ring's final heights (the hills fitted), then the v8-v14 fit
        for i_, top_ in lp_deferred:
            sll_ = lobj[i_ - 1]
            m_ = (lab_l[sll_] == i_) & ~prot[sll_]
            lone_fit(i_, sll_, m_, lp_rebase(i_, sll_, top_))
        # the lones the v8 loop skipped (< 5 px): a capped raise (auto) or the lower mode also takes the lowering
        for i_, sll_ in enumerate(lobj, 1):
            if sll_ is None or i_ in lp_rows:
                continue
            dyk_, dxk_ = lp_step(i_)
            ck_ = lone_checks(zz, z_rec, cls, lab_l, i_, sll_, lp_rpx, dyk_, dxk_)
            if ck_["prom_ok"]:
                continue
            want_ = ck_["want"]
            cap_ = lone_cap(ck_["record_top"], ck_["top"])
            dl_ = (want_ - ck_["top"]) if a.lone_prominence_mode == "lower" else (want_ - cap_)
            if dl_ > 0.5:
                lp_rows[i_] = dict(lone=int(i_), px=ck_["px"], target_old=ck_["top"], base_fit=ck_["base"], record_relief=ck_["record_relief"],
                                   p_min=ck_["p_min"], action="lower", tier_cap=round(cap_, 1), lower_m=round(dl_, 1))
                lp_lower.append((i_, dl_))
        lowered_ = []
        if lp_lower:
            nzw_ = NZ.value_noise((Hf, Wf), max(2.0, 6.0 / step), slug, "lem_v19", "lone_lower", octaves=2)[sw].astype(np.float64)
            nzw_ = np.clip((nzw_ - nzw_.mean()) / max(float(nzw_.std()), 1e-9), -2.5, 2.5)
            lone_any_ = cls == 5
            for (i_, dl_) in lp_lower:
                sll_ = lobj[i_ - 1]
                dyk_, dxk_ = lp_step(i_)
                px_ = int((lab_l[sll_] == i_).sum()); r_eq_ = float(np.sqrt(px_ * dyk_ * dxk_ / np.pi))
                R_ = max(LONE_LOWER_KM, 3.0 * r_eq_)
                pad_ = int(np.ceil(1.3 * R_ / min(dyk_, dxk_))) + 2
                ya_, yb_ = max(0, sll_[0].start - pad_), min(H, sll_[0].stop + pad_)
                xa_, xb_ = max(0, sll_[1].start - pad_), min(W, sll_[1].stop + pad_)
                s3_ = (slice(ya_, yb_), slice(xa_, xb_))
                mm_ = lab_l[s3_] == i_
                d_ = ndimage.distance_transform_edt(~mm_, sampling=(dyk_, dxk_)) * (1.0 + 0.2 * nzw_[s3_])
                w_ = 1.0 - _smooth01((d_ - LONE_RING_KM) / max(R_ - LONE_RING_KM, 1e-6))
                cells_ = (upl_tr[s3_] if upl_tr is not None else np.zeros_like(mm_)) & dom[s3_] & ~lone_any_[s3_] & (w_ > 0)
                if ps_rel is not None:
                    cells_ &= ~ps_rel[s3_] & ~ps_crest[s3_]
                zb_ = zz[s3_]
                before_ = zb_[cells_].copy()
                zb_[cells_] = np.maximum(zb_[cells_] - dl_ * w_[cells_], z_rec[s3_][cells_].astype(np.float64))
                got_ = before_ - zb_[cells_]            # (the lone itself is rebuilt as a cone to its target below)
                lowered_.append(dict(lone=int(i_), wanted_m=round(dl_, 1), radius_km=round(R_, 1), cells=int(cells_.sum()),
                                     lowered_m_p50_max=[round(float(np.median(got_)), 1), round(float(got_.max()), 1)] if got_.size else None,
                                     floor_limited_px=int((before_ - dl_ * w_[cells_] < z_rec[s3_][cells_]).sum())))
                lp_rows[i_]["lowering"] = lowered_[-1]
            del nzw_
        coned_ = []
        lone_any_ = cls == 5
        for i_, sll_ in enumerate(lobj, 1):
            if sll_ is None:
                continue
            dyk_, dxk_ = lp_step(i_)
            ck_ = lone_checks(zz, z_rec, cls, lab_l, i_, sll_, lp_rpx, dyk_, dxk_, exclude=lp_done)
            lowered_lone = "lowering" in lp_rows.get(i_, {})
            if ck_["prom_ok"] and not ck_["spike"] and not lowered_lone:
                continue
            row_ = lp_rows.setdefault(i_, dict(lone=int(i_), px=ck_["px"], target_old=ck_["top"], base_fit=ck_["base"],
                                                record_relief=ck_["record_relief"], p_min=ck_["p_min"], action="none"))
            if lowered_lone:
                top_c = row_.get("target_new_exact", row_["target_old"])   # lower mode / capped: the lone keeps its (capped) target
                if top_c <= ck_["base"] + 1.0:
                    row_["lower_infeasible"] = dict(target_m=round(top_c, 1), base_after_lowering_m=ck_["base"],
                                                    note="the upland cannot be lowered below the record: the lone stays under its surroundings")
                    continue
            elif ck_["prom_ok"]:
                top_c = ck_["top"]                               # a spike: keep the summit, widen the footprint
            else:
                want_ = ck_["want"]
                top_c = min(want_, lone_cap(ck_["record_top"], row_.get("target_new_exact", ck_["top"])))
                top_c = max(top_c, ck_["top"])
            r_eq_ = ck_["r_eq_km"]
            r_c = r_eq_ + max(LONE_SKIRT_CELLS * 0.5 * (dyk_ + dxk_), LONE_SKIRT_FRAC * r_eq_)
            pad_ = int(np.ceil(r_c / min(dyk_, dxk_))) + 2
            ya_, yb_ = max(0, sll_[0].start - pad_), min(H, sll_[0].stop + pad_)
            xa_, xb_ = max(0, sll_[1].start - pad_), min(W, sll_[1].stop + pad_)
            s3_ = (slice(ya_, yb_), slice(xa_, xb_))
            mm_ = lab_l[s3_] == i_
            dcore_ = ndimage.distance_transform_edt(mm_)
            cy_, cx_ = np.unravel_index(np.argmax(np.where(mm_, dcore_ + 1e-3 * zz[s3_], -np.inf)), mm_.shape)
            Yc_, Xc_ = np.mgrid[0:mm_.shape[0], 0:mm_.shape[1]]
            d_ = np.hypot((Yc_ - cy_) * dyk_, (Xc_ - cx_) * dxk_)
            T_ = ck_["base"] + (top_c - ck_["base"]) * np.clip(1.0 - d_ / max(r_c, 1e-6), 0.0, 1.0) ** 1.5
            cells_ = (d_ < r_c) & dom[s3_] & (mm_ | ~lone_any_[s3_])
            if ps_rel is not None:
                cells_ &= ~ps_rel[s3_] & ~ps_crest[s3_]
            zb_ = zz[s3_]
            up_ = cells_ & (T_ > zb_)
            if lowered_lone:             # the lone is rebuilt as the cone to its target (its cells above the cone come down too)
                up_ = up_ | (cells_ & mm_)
            rz_ = (T_ - zb_)[up_]
            zb_[up_] = T_[up_]
            cb_ = ceil[s3_]; cb_[up_] = np.maximum(cb_[up_], T_[up_])
            ld_ = lp_done[s3_]; ld_[up_] = True
            coned_.append(dict(lone=int(i_), reason=("prominence" if not ck_["prom_ok"] else "spike"), top_m=round(top_c, 1),
                               base_m=ck_["base"], r_cone_km=round(r_c, 2), raised_px=int(up_.sum()),
                               raised_m_p50_max=[round(float(np.median(rz_)), 1), round(float(rz_.max()), 1)] if rz_.size else None))
            row_["cone"] = coned_[-1]
            if "target_new_exact" not in row_ or top_c > row_["target_new_exact"]:
                row_["target_new_exact"] = float(top_c); row_["target_new"] = round(top_c, 1)
        lp_rep_fit = dict(deferred=len(lp_deferred), lowered=lowered_, coned=len(coned_))
        print("v19 lone prominence (ADQ-113):", dict(rebased=sum(1 for r_ in lp_rows.values() if r_.get("action") not in (None, "none")),
                                                     lowered=len(lowered_), coned=len(coned_)), flush=True)
    # v13: a SOFT CEILING. The envelope fit maps the p99 of the free relief to the range ceiling, and the clamp below
'''
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# the knee skips the cells the lone rule set
OLD = NL.join([
    "            if kc == 6 and a.plateau_hill_ceiling and phc_hills is not None:",
    "                mk = mk | (dom & phc_hills & fin_c)     # v16 (D27): the plateau hills take the hill knee, not the guard clamp alone",
    ""])
NEW = OLD + NL.join([
    "            if lp_done is not None:",
    "                mk = mk & ~lp_done               # v19 (ADQ-113): the cone cells keep their height (ceiling lifted to it)",
    "            if ps_rel is not None:",
    "                mk = mk & ~ps_rel                # v19 (ADQ-112): the pass cells are fitted by the pass fit (ceiling = crest + tol)",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# ---- the gates: the one-summit reference follows a re-based target; the route proof; the lone checks --------------------
OLD = "        tref = float(ltgt[sll][m].max()) if ltgt is not None else float(z_rec[sll][m].max())" + NL
NEW = OLD + "        if lp_on and 'target_new_exact' in lp_rows.get(i, {}):" + NL + "            tref = lp_rows[i]['target_new_exact']     # v19: the re-based target (reported old/new)" + NL
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

OLD = '    g["one_summit_per_lone"] = summit_bad == 0' + NL
NEW = OLD + r'''    # v19 (R100-4): the ROUTE PROOF of every shaped pass complex (flag on only), and (R100-5) the LONE CHECKS of every lone
    ps_rep = None; ps_routes = None
    if a.pass_saddles:
        ps_rep = dict(constants=dict(tol_frac=PASS_TOL_FRAC, tol_min_m=PASS_TOL_MIN_M, crest_w_cells=PASS_CREST_W, grade_min=PASS_GRADE_MIN,
                                     start_amp=[PASS_START_AMP_M, PASS_START_FRAC], u=PASS_U, gully=[PASS_GULLY_M, PASS_GULLY_FRAC], fit_clip=PASS_FIT_CLIP,
                                     taper_q=PASS_TAPER_Q, climb_w=PASS_CLIMB_W, route_grade_max=PASS_ROUTE_GRADE_MAX, use_slope=PASS_USE_SLOPE,
                                     usable_min=PASS_USABLE_MIN, counter=[PASS_COUNTER_M, PASS_COUNTER_FRAC], side_drop_m=PASS_SIDE_DROP_M,
                                     flat=[PASS_FLAT_M, PASS_FLAT_MAX], min_px=PASS_MIN_PX, pad_px=PASS_PAD_PX, pocket_max=PASS_POCKET_MAX,
                                     app_km=PASS_APP_KM), fit=ps_fit, margin_fade=ps_marg, complexes=[])
        ps_routes = []
        for r_ in (ps_all or []):
            ent_ = {k_: r_[k_] for k_ in ("id", "px", "bbox", "classes", "flank_px", "approach_px", "approach_groups", "skip", "mode",
                                          "pocket_px", "pocket_classes", "enclosed_not_absorbed_px")}
            if not r_["skip"]:
                pr_, path_ = pass_route_proof(z, r_)
                ent_.update(pr_)
                for k_ in ("side_px", "d_flank_crest_max_km", "zone_px", "crest_in_pocket_px"):
                    ent_[k_] = r_[k_]
                if path_ is not None:
                    ps_routes.append(dict(id=r_["id"], origin_window_yx=[y0w, x0w], **path_))   # y/x in window coordinates
            ps_rep["complexes"].append(ent_)
        shaped_ = [c_ for c_ in ps_rep["complexes"] if not c_["skip"]]
        ps_rep["summary"] = dict(complexes=len(ps_rep["complexes"]), shaped=len(shaped_), proven=sum(1 for c_ in shaped_ if c_.get("ok")),
                                 one_sided=sum(1 for c_ in shaped_ if c_.get("mode") == "one_sided"),
                                 skipped={k_: sum(1 for c_ in ps_rep["complexes"] if c_["skip"] == k_) for k_ in sorted({str(c_["skip"]) for c_ in ps_rep["complexes"] if c_["skip"]})})
        g["pass_route_proof"] = all(c_.get("ok") is not False for c_ in shaped_)
        print("v19 pass route proof (ADQ-112):", ps_rep["summary"], flush=True)
    lp_rep = None
    if lp_on:
        chk_ = []
        for i_, sll_ in enumerate(lobj, 1):
            if sll_ is None:
                continue
            dyk_, dxk_ = lp_step(i_)
            c_ = lone_checks(z, z_rec, cls, lab_l, i_, sll_, lp_rpx, dyk_, dxk_, exclude=lp_done)
            c_["y"] += y0w; c_["x"] += x0w
            c_["rule"] = {k_: v_ for k_, v_ in lp_rows.get(i_, {}).items() if k_ != "target_new_exact"}
            c_["acted"] = bool(c_["rule"].get("action") not in (None, "none") or "cone" in c_["rule"] or "lowering" in c_["rule"])
            chk_.append(c_)
        g["lone_prominence"] = all(c_["prom_ok"] for c_ in chk_)                         # every lone
        g["lone_no_spike_crater_moat"] = all(c_["shape_ok"] for c_ in chk_ if c_["acted"])   # every lone the rule shaped
        lp_rep = dict(constants=dict(ring_km=LONE_RING_KM, ring_px=lp_rpx, prom_m=LONE_PROM_M, prom_slope=LONE_PROM_SLOPE, tier_caps=LONE_TIER_CAP,
                                     cap_jitter=LONE_CAP_JIT, skirt=[LONE_SKIRT_CELLS, LONE_SKIRT_FRAC], lower_km=LONE_LOWER_KM,
                                     spike=[LONE_SPIKE_M, LONE_SPIKE_FRAC], crater_m=LONE_CRATER_M, moat_m=LONE_MOAT_M, mode=a.lone_prominence_mode),
                      lones=len(chk_), prominence_fail=sum(1 for c_ in chk_ if not c_["prom_ok"]),
                      shape_fail_acted=sum(1 for c_ in chk_ if c_["acted"] and not c_["shape_ok"]),
                      shape_fail_untouched=sum(1 for c_ in chk_ if not c_["acted"] and not c_["shape_ok"]),
                      acted=[c_ for c_ in chk_ if c_["acted"]],
                      failing=[c_ for c_ in chk_ if not c_["prom_ok"] or (c_["acted"] and not c_["shape_ok"])],
                      untouched_shape_findings=[{k_: c_[k_] for k_ in ("lone", "y", "x", "px", "top", "prominence", "spike_m", "crater_m", "moat_m")}
                                                for c_ in chk_ if not c_["acted"] and not c_["shape_ok"]],
                      fit=lp_rep_fit, all_rows=chk_)
        print("v19 lone checks (ADQ-113):", {k_: lp_rep[k_] for k_ in ("lones", "prominence_fail", "shape_fail_acted", "shape_fail_untouched")}, "acted", len(lp_rep["acted"]), flush=True)
'''
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# ---- the report and the aux outputs --------------------------------------------------------------------------------------
OLD = "plateau_hill_base_fit_v18=phb_rep, soft_ceiling_v13=knee_rep,"
NEW = "plateau_hill_base_fit_v18=phb_rep, pass_saddles_v19=ps_rep, lone_prominence_v19=lp_rep, soft_ceiling_v13=knee_rep,"
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

OLD = '    np.save(out / f"{slug}_lem_raw.npy", z_raw)         # v12: the landscape model before the rescales and fits' + NL
NEW = OLD + NL.join([
    "    if ps_routes is not None:                          # v19: the pass frame and the proven routes (for the measure plates)",
    "        (out / 'pass_routes_v19.json').write_text(json.dumps(ps_routes), encoding='utf-8')",
    "        if ps_rel is not None:",
    "            np.savez_compressed(out / 'pass_frame_v19.npz', released=ps_rel, crest=ps_crest)",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

if __name__ == "__main__":      # (imported, the module only builds the text `p`: the scratch tests ran it as a draft first)
    out = S / "l3_mountain_lem_v19.py"
    assert not out.exists(), "v19 exists: never regenerate a driver in use"
    out.write_text(p, encoding="utf-8")
    print("wrote", out)
