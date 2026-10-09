"""c1_rough_regions_v2.py -- v1 with the per-province distances reduced by a RUNNING MINIMUM inside each province's own
sub-box (S12, 2026-09-26). v1 stacked one bbox-sized float64 array per province before the minimum: Kethara's KE-2
(265 provinces, bbox 8,070 x 5,088) asked for 81.1 GiB and failed (scratch verify_bindings_all.py). The minimum is exact
and the noise / taper fields are the same arrays computed earlier, so every output equals v1's (scratch
test_regions_v2_equals_v1.py on the ET and LP regions, draft 1); memory is O(bbox) whatever the number of provinces.
SECOND FIX (v2 only): v1's native distance took the bilinear value wherever it was below 0.5 x the BIG sentinel
(c1_rough_regions_v1.py:213-216), so a cell whose four 1/Q neighbours included an unreachable (inf -> BIG = 1e7) one at
weight 1/16..3/8 got a 'finite' distance of 625,000-3,750,000 km and membership 0: pinholes beside water blocks
(KU-1c: 0.83 -> 0 at y586 x4005; scratch diag_jumps.py). v2 takes the bilinear value only where every neighbour with a
non-zero weight is finite (at Q = 2 the weights are products of 1/4 and 3/4, so the test is exact), else the nearest
block's value, as v1 intended. Where v1 took a clean bilinear value the result is unchanged (scratch
test_regions_v2_equals_v1.py measures every cell that differs).
return_parts: True keeps v1's per-province dict (small regions) and adds parts_max / parts_sum; "max" returns only
the running parts_max / parts_sum (any region size).

c1_rough_regions_v1.py -- the BOUND rough-country regions (R100-2, R101-1) as continuous MEMBERSHIP fields (S12, 2026-09-26).

Used by Stage C v16 (l3_uplift_field_v16.py --regions <bindings.json>). A region is a set of the locator's provinces
(rf1/rough_country_locator_20260926_v1, recomputed bit-for-bit by c1_rough_provinces_v1) bound by the author (R101-1).
Its membership m (0..1) is:

  1 on the provinces' CORES (the drawn hill + lone stamps closed across the locator's 50 km join) and for SHOULDER_KM
  beyond them, then falling to 0 over a FADE width, as a function of the GEODESIC distance from the cores over land
  (it never crosses water: sea, lakes and 1-px channels block it at the 1/Q morphology resolution, knight and diagonal
  steps included), warped by seeded noise so the edge wanders (no rings, no straight edges):

      m = 1 - smoothstep((d_km + min(WARP_AMP_KM * n(WARP_KM), SHOULDER_KM) - SHOULDER_KM) / L_km),
      L_km = FADE_KM * clip(1 + FADE_VAR * n(FADE_VAR_KM), 0.75, 1.25)        (n: unit value noise, one octave, clipped +-2.5)
  (the positive warp is capped at the shoulder, so the cores always keep membership 1).

  The warp is ADDITIVE in km and smooth, so it cannot make walls: a multiplicative warp (d x f(n), the first draft) scales
  the noise gradient by the distance itself and cut 1-cell membership cliffs (0.26 -> 0) 60 km out. The amplitudes are
  set from the measured gradients of the noise (scratch noise_gradients.py: 120 km one octave, max 0.050 /km; 150 km
  about 0.04 /km): WARP_AMP_KM x max|grad n| = 0.75 km/km, so the warped distance changes at most ~1.75 km per km, and
  the fade-width term adds at most ~0.7 km/km: the membership gradient stays under ~0.07 per km (measured in the unit
  test, scratch test_max_exact.py).

  so neighbouring provinces of one region closer than about 2 (SHOULDER + FADE) join through a saddle whose height
  falls with the gap, and farther ones stay apart (no transitive growth: only the bound provinces seed a region);
  the membership is the MAX over the region's provinces (a distance to the union of the cores), never a sum;
  near a LAKE it is tapered to 0 over LAKE_KM (the lake approaches stay; R100-2).

Per region (bindings): a kind (mean / peak fractions, REGION_KINDS, a proposal), optional per-province kinds (blended
over FRAC_SMOOTH_KM from the nearest core), and an optional TILT {toward_deg, drop}: the rise falls by `drop` toward the
sheet-frame bearing across the cores' 5-95% extent (smoothstep) -- the author's "sloping down into the western plains".

Every constant is an implementation proposal of this helper (judged on plates), not the author's geography.
Seeds: cearoi_noise_v1 keys (slug, 'uplift_field_v16', 'region', <region id>, <field>, <bbox origin>).
"""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

import c1_rough_provinces_v1 as RP
import cearoi_noise_v1 as NZ

SHOULDER_KM, FADE_KM, FADE_VAR, FADE_VAR_KM = 20.0, 70.0, 0.25, 150.0   # shoulder = the locator's 20 km province fringe
WARP_AMP_KM, WARP_KM = 15.0, 120.0      # additive warp (km) and its scale (one octave)
LAKE_KM = 20.0
M_MIN = 0.01                      # a cell is a region cell above this membership
FRAC_SMOOTH_KM = 30.0             # per-province kinds blend over this scale
REACH_MAX_KM = SHOULDER_KM + FADE_KM * 1.25 + 2.5 * WARP_AMP_KM + 10.0   # the largest distance that can carry membership
# kind -> (mean fraction, peak fraction) of the way from the plain base to the local summit envelope (PROPOSAL; R100-2
# leaves heights to the plates; v15 lone clusters used 0.25 / 0.45)
REGION_KINDS = {
    "raised plateau / canyonlands": (0.35, 0.55),
    "high plateau canyon and valley": (0.35, 0.55),
    "raised plateau": (0.35, 0.55),
    "raised ridge and hill": (0.25, 0.45),
    "canyon and hill": (0.25, 0.45),
    "hill and valley": (0.18, 0.35),
    "rolling": (0.18, 0.35),
}
OFFS = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1),
        (1, 2), (1, -2), (-1, 2), (-1, -2), (2, 1), (2, -1), (-2, 1), (-2, -1))


def load_bindings(path, slug, ledger_path=None):
    """The bindings for one sheet: regions (in file order) with their ledger labels. A province bound twice is REFUSED
    (the author decides where it belongs; never resolved silently)."""
    B = json.loads(Path(path).read_text(encoding="utf-8"))
    kinds = dict(REGION_KINDS)
    for k_, v_ in (B.get("kinds") or {}).items():
        kinds[k_] = (float(v_["mean_frac"]), float(v_["peak_frac"]))
    regs = []
    seen = {}
    for rid, r in B["regions"].items():
        if r.get("sheet") != slug:
            continue
        provs = []
        for p in r["provinces"]:
            pid = p if isinstance(p, str) else p["id"]
            if pid in seen:
                raise SystemExit(f"REFUSED: province {pid} is bound to both {seen[pid]} and {rid}; the bindings must place it once")
            seen[pid] = rid
            provs.append(pid)
        kind = r["kind"]
        if kind not in kinds:
            raise SystemExit(f"REFUSED: unknown region kind {kind!r} for {rid}")
        pk = dict(r.get("province_kinds") or {})
        for pid, kk in pk.items():
            if kk not in kinds:
                raise SystemExit(f"REFUSED: unknown province kind {kk!r} for {pid}")
            if pid not in provs:
                raise SystemExit(f"REFUSED: province kind for {pid}, which {rid} does not bind")
        tilt = r.get("tilt")
        if tilt is not None:
            tilt = dict(toward_deg=float(tilt["toward_deg"]), drop=float(tilt["drop"]))
            if not 0.0 <= tilt["drop"] < 1.0:
                raise SystemExit(f"REFUSED: {rid}: tilt drop must be in [0, 1)")
        regs.append(dict(id=rid, provinces=provs, kind=kind, province_kinds=pk, tilt=tilt, description=r.get("description"), ruling=r.get("ruling")))
    return dict(regions=regs, kinds=kinds, source=str(path), ledger=str(ledger_path) if ledger_path else str(RP.LEDGER_DEFAULT))


def geodesic_km(src, passable, dyq, dxq, max_km, max_iter=600):
    """Chamfer geodesic distance (km) from src over passable cells: 16 neighbours (knight steps; measured <= 3.8% over
    Euclidean on the ET cell at Q = 2, scratch test_geodesic_synthetic.py), a
    diagonal step needs one of its two side cells passable, a knight step both of its intermediate cells (no step
    jumps a 1-cell water line). Values beyond max_km are inf."""
    H, W = src.shape
    pad = 2
    Pp = np.pad(passable, pad, constant_values=False)
    d = np.where(src & passable, 0.0, np.inf)
    steps = []
    for oy, ox in OFFS:
        w = float(np.hypot(oy * dyq, ox * dxq))
        # target t = (y, x) pulls from source s = (y - oy, x - ox)
        sv = Pp[pad - oy:pad - oy + H, pad - ox:pad - ox + W]
        ok = passable & sv
        sy, sx = int(np.sign(oy)), int(np.sign(ox))
        if abs(oy) == 1 and abs(ox) == 1:
            m1 = Pp[pad - oy + sy:pad - oy + sy + H, pad - ox:pad - ox + W]
            m2 = Pp[pad - oy:pad - oy + H, pad - ox + sx:pad - ox + sx + W]
            ok &= (m1 | m2)
        elif abs(ox) == 2:
            m1 = Pp[pad - oy:pad - oy + H, pad - ox + sx:pad - ox + sx + W]
            m2 = Pp[pad - oy + sy:pad - oy + sy + H, pad - ox + sx:pad - ox + sx + W]
            ok &= (m1 & m2)
        elif abs(oy) == 2:
            m1 = Pp[pad - oy + sy:pad - oy + sy + H, pad - ox:pad - ox + W]
            m2 = Pp[pad - oy + sy:pad - oy + sy + H, pad - ox + sx:pad - ox + sx + W]
            ok &= (m1 & m2)
        steps.append((oy, ox, w, ok))
    it = 0
    while it < max_iter:
        it += 1
        Dp = np.pad(d, pad, constant_values=np.inf)
        new = d.copy()
        for oy, ox, w, ok in steps:
            c = Dp[pad - oy:pad - oy + H, pad - ox:pad - ox + W] + w
            np.minimum(new, np.where(ok, c, np.inf), out=new)
        new[new > max_km] = np.inf
        if not (new < d).any():
            d = new
            break
        d = new
    return d, it


def _unit(shape, scale_px, *keys, octaves=3):
    f = NZ.value_noise(shape, max(2.0, scale_px), *keys, octaves=octaves).astype(np.float64)
    return np.clip((f - f.mean()) / max(float(f.std()), 1e-9), -2.5, 2.5)


def membership(slug, PV, reg, water_n, lake_n, kinds, return_parts=False):
    """One region's membership in its native bbox. PV = c1_rough_provinces_v1.recompute(...). Returns a dict with the
    bbox (y0, y1, x0, x1), m (float32), core (bool), fm / fp (the kind fractions, blended between provinces), tf (tilt)
    and stats; with return_parts, also parts = {province id: its own membership} (m is exactly their maximum)."""
    Q, dy, dx = PV["Q"], PV["dy"], PV["dx"]
    H, W = PV["lab"].shape
    labels = []
    for pid in reg["provinces"]:
        if pid not in PV["patches"]:
            raise SystemExit(f"REFUSED: {reg['id']}: province {pid} is not in the ledger")
        labels.append(int(PV["patches"][pid]["label"]))
    labq, coreq = PV["labq"], PV["coreq"]
    Hq, Wq = labq.shape
    core_q = coreq & np.isin(labq, labels)
    if not core_q.any():
        raise SystemExit(f"REFUSED: {reg['id']}: no core cells")
    ys, xs = np.nonzero(core_q)
    my, mx = int(np.ceil(REACH_MAX_KM / (dy * Q))) + 3, int(np.ceil(REACH_MAX_KM / (dx * Q))) + 3
    qy0, qy1 = max(0, ys.min() - my), min(Hq, ys.max() + 1 + my)
    qx0, qx1 = max(0, xs.min() - mx), min(Wq, xs.max() + 1 + mx)
    y0, y1, x0, x1 = qy0 * Q, min(H, qy1 * Q), qx0 * Q, min(W, qx1 * Q)
    # passable at 1/Q: a block is passable only if it holds no water at native (conservative: no join across water)
    wq = np.zeros((qy1 - qy0, qx1 - qx0), bool)
    wsub = water_n[y0:qy1 * Q, x0:qx1 * Q]
    hh, ww = wsub.shape
    wq[:hh // Q, :ww // Q] = wsub[:hh // Q * Q, :ww // Q * Q].reshape(hh // Q, Q, ww // Q, Q).any(axis=(1, 3))
    if hh % Q or ww % Q:
        wq[hh // Q:, :] = True; wq[:, ww // Q:] = True
    passq = ~wq
    srcq = core_q[qy0:qy1, qx0:qx1]
    hN, wN = y1 - y0, x1 - x0
    yq = (np.arange(hN) + 0.5) / Q - 0.5
    xq = (np.arange(wN) + 0.5) / Q - 0.5
    lab_n = PV["lab"][y0:y1, x0:x1]
    core_all = PV["core"][y0:y1, x0:x1]
    wat = water_n[y0:y1, x0:x1]
    core_n = core_all & np.isin(lab_n, labels)
    # the geodesic distance PER PROVINCE (in its own sub-box: core bbox + the largest reach, which no path within reach
    # can leave), taken to native, then the MINIMUM over provinces: the membership, a decreasing function of the
    # distance, is then the MAX over the region's provinces at native resolution -- never a sum
    # v2: the seeded warp, fade width and lake taper first (the same arrays as v1 computes after the loop)
    px_km = 0.5 * (dy + dx)
    keys = (slug, "uplift_field_v16", "region", reg["id"])
    nw = _unit((hN, wN), WARP_KM / px_km, *keys, "warp", int(y0), int(x0), octaves=1)
    nl = _unit((hN, wN), FADE_VAR_KM / px_km, *keys, "fade", int(y0), int(x0), octaves=1)
    dw = np.minimum(WARP_AMP_KM * nw, SHOULDER_KM)   # never pushes the fade into the cores
    L = FADE_KM * np.clip(1.0 + FADE_VAR * nl, 0.75, 1.25)
    # the lake approaches stay (R100-2): taper to 0 over LAKE_KM from a lake shore
    lk = lake_n[y0:y1, x0:x1]
    tap = None
    if lk.any():
        dl = ndimage.distance_transform_edt(~lk, sampling=(dy, dx))
        tl = np.clip(dl / LAKE_KM, 0.0, 1.0)
        tap = tl * tl * (3.0 - 2.0 * tl)

    def mfun(d_, sb=(slice(None), slice(None))):
        t = np.clip((d_ + dw[sb] - SHOULDER_KM) / L[sb], 0.0, 1.0)
        m_ = np.where(np.isfinite(d_), 1.0 - t * t * (3.0 - 2.0 * t), 0.0)
        if tap is not None:
            m_ = m_ * tap[sb]
        m_[wat[sb]] = 0.0
        return m_
    lab2pid = {int(PV["patches"][pid]["label"]): pid for pid in reg["provinces"]}
    parts = {} if return_parts is True else None
    parts_max = np.zeros((hN, wN), np.float32) if return_parts else None
    parts_sum = np.zeros((hN, wN), np.float32) if return_parts else None
    BIG = 1e7
    dn = np.full((hN, wN), np.inf)          # v2: running minimum over the provinces
    iters = []
    for lb in labels:
        cq = srcq & (labq[qy0:qy1, qx0:qx1] == lb)
        ys_, xs_ = np.nonzero(cq)
        if ys_.size == 0:
            continue
        a0, a1 = max(0, ys_.min() - my), min(qy1 - qy0, ys_.max() + 1 + my)
        b0, b1 = max(0, xs_.min() - mx), min(qx1 - qx0, xs_.max() + 1 + mx)
        pq_ = passq[a0:a1, b0:b1]
        dq, it_ = geodesic_km(cq[a0:a1, b0:b1], pq_, dy * Q, dx * Q, REACH_MAX_KM)
        iters.append(it_)
        # coastal land cells inside a water block take their nearest passable block's distance (no coastal zero strip)
        dfill = dq.copy()
        if (~pq_).any():
            _, (iy, ix) = ndimage.distance_transform_edt(~pq_, return_indices=True)
            dfill[~pq_] = dq[iy[~pq_], ix[~pq_]]
        # to native (bilinear where all four neighbours are finite, else nearest)
        ny0, ny1, nx0, nx1 = a0 * Q, min(hN, a1 * Q), b0 * Q, min(wN, b1 * Q)
        YY, XX = np.meshgrid(yq[ny0:ny1] - a0, xq[nx0:nx1] - b0, indexing="ij")
        fin_ = np.isfinite(dfill)
        dlin = ndimage.map_coordinates(np.where(fin_, dfill, 0.0), [YY, XX], order=1, mode="nearest")
        wlin = ndimage.map_coordinates(fin_.astype(np.float64), [YY, XX], order=1, mode="nearest")   # v2: 1 only if all weighted neighbours are finite
        dnn = dfill[np.clip(np.rint(YY).astype(int), 0, dfill.shape[0] - 1), np.clip(np.rint(XX).astype(int), 0, dfill.shape[1] - 1)]
        sb = (slice(ny0, ny1), slice(nx0, nx1))
        d_ = np.where(wlin >= 1.0 - 1e-9, dlin, dnn)
        d_[core_all[sb] & (lab_n[sb] == lb)] = 0.0
        d_[wat[sb]] = np.inf
        np.minimum(dn[sb], d_, out=dn[sb])
        if return_parts:
            mp_ = mfun(d_, sb).astype(np.float32)
            np.maximum(parts_max[sb], mp_, out=parts_max[sb]); parts_sum[sb] += mp_
            if parts is not None:
                full_ = np.zeros((hN, wN), np.float32); full_[sb] = mp_; parts[lab2pid[lb]] = full_
        del YY, XX, dlin, dnn, d_, wlin, fin_
    iters = max(iters)
    m = mfun(dn)
    taper_px = int(((tap < 1.0) & (m > M_MIN)).sum()) if tap is not None else 0
    # kind fractions: each province's kind, spread to the support by the nearest core, blended over FRAC_SMOOTH_KM
    fm0, fp0 = kinds[reg["kind"]]
    fmq = np.full(srcq.shape, fm0); fpq = np.full(srcq.shape, fp0)
    if reg["province_kinds"]:
        _, (jy, jx) = ndimage.distance_transform_edt(~srcq, return_indices=True)
        nearlab = labq[qy0:qy1, qx0:qx1][jy, jx]
        for pid, kk in reg["province_kinds"].items():
            sel = nearlab == int(PV["patches"][pid]["label"])
            fmq[sel] = kinds[kk][0]; fpq[sel] = kinds[kk][1]
        sg = (FRAC_SMOOTH_KM / (dy * Q), FRAC_SMOOTH_KM / (dx * Q))
        fmq = ndimage.gaussian_filter(fmq, sg, mode="nearest"); fpq = ndimage.gaussian_filter(fpq, sg, mode="nearest")
    YY, XX = np.meshgrid(yq, xq, indexing="ij")
    fm = ndimage.map_coordinates(fmq, [YY, XX], order=1, mode="nearest")
    fp = ndimage.map_coordinates(fpq, [YY, XX], order=1, mode="nearest")
    del YY, XX
    # an optional regional TILT (the author's "sloping down into / fading to the western plains"): the rise falls by
    # `drop` toward the bearing `toward_deg` (sheet frame: 0 = up, 90 = right), across the cores' 5-95% extent
    tf = np.ones((hN, wN), np.float32)
    tilt_st = None
    if reg.get("tilt"):
        b_ = np.radians(reg["tilt"]["toward_deg"]); ey_, ex_ = -np.cos(b_), np.sin(b_)
        pr_ = (np.arange(y0, y1, dtype=np.float64)[:, None] * dy) * ey_ + (np.arange(x0, x1, dtype=np.float64)[None, :] * dx) * ex_
        lo_, hi_ = np.percentile(pr_[core_n], (5, 95))
        tt_ = np.clip((pr_ - lo_) / max(hi_ - lo_, 1.0), 0.0, 1.0)
        tf = (1.0 - reg["tilt"]["drop"] * tt_ * tt_ * (3.0 - 2.0 * tt_)).astype(np.float32)
        tilt_st = dict(reg["tilt"], extent_km=round(float(hi_ - lo_), 1), factor_min_max=[round(float(tf.min()), 3), round(float(tf.max()), 3)])
    ar = dy * dx
    st = dict(region=reg["id"], provinces=reg["provinces"], labels=labels, kind=reg["kind"], province_kinds=reg["province_kinds"],
              bbox_yyxx=[int(y0), int(y1), int(x0), int(x1)], geodesic_iterations=int(iters),
              core_km2=round(float(core_n.sum()) * ar), support_km2=round(float((m > M_MIN).sum()) * ar),
              full_km2=round(float((m >= 0.999).sum()) * ar), lake_taper_px=taper_px, tilt=tilt_st,
              province_km2_ledger={pid: PV["patches"][pid]["province_km2"] for pid in reg["provinces"]})
    return dict(bbox=(y0, y1, x0, x1), m=m.astype(np.float32), core=core_n, fm=fm.astype(np.float32), fp=fp.astype(np.float32), tf=tf,
                dist_km=np.where(np.isfinite(dn), dn, -1.0).astype(np.float32), stats=st, parts=parts, parts_max=parts_max, parts_sum=parts_sum)


def constants():
    return dict(shoulder_km=SHOULDER_KM, fade_km=FADE_KM, fade_var=FADE_VAR, fade_var_km=FADE_VAR_KM, warp_amp_km=WARP_AMP_KM, warp_km=WARP_KM,
                lake_km=LAKE_KM, m_min=M_MIN, frac_smooth_km=FRAC_SMOOTH_KM, reach_max_km=round(REACH_MAX_KM, 1), kinds_proposal=REGION_KINDS)
