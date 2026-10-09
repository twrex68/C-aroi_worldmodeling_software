"""cearoi_shore_feather_v4.py -- v3 with NECK-ONLY thin holds: a thin residual (the part of land or water
an opening of radius R_thin removes) is held only if it touches the opened body in >= 2 places (an isthmus, a
strait) or in none (a small island or pond); promontories and bays (1 contact) move freely (v3 held them all,
which froze the shore under a lobe-scale field).

cearoi_shore_feather_v3.py -- v2 with the hold taper T = max(A_peak, 3 px) (v2: 3 A_peak, which
suppressed the larger candidates around every cliff arc and river mouth) and a shoreline-attenuation report.

cearoi_shore_feather_v2.py -- v1 with the octave floor at LAM_MIN_PX = 4 px (v1 went to 2 px:
pixel sawtooth at 2x) and the topology-repair hold dilated by R_thin (v1: 2 R_thin, patchy at 2x).

cearoi_shore_feather_v1.py -- the Stage G core (R84-3, R84-4; architecture §G): organic feathering of every
drawn shoreline (sea coasts AND lake shores) below the drawn pen width, area conserved per body, topology held.

Method (a level-set perturbation; derivation 46a):
  phi   = signed distance to the drawn shoreline in km (water > 0, land < 0; shore at 0, the half-pixel
          offset makes phi never exactly 0, so a zero field reproduces the input bit-for-bit);
  f     = w * A_peak * tanh(A_rms * n / A_peak), n a seeded, unit-std, multi-octave band-limited noise
          (wavelengths lam_max .. 2 px, octave weight (lam / lam_max) ** SPEC_EXP, the R78 rim spectrum);
  new water = phi + f + w * c[key] > 0,
          key = (nearest water body, nearest land component), c[key] a scalar offset found by bisection so
          that every key region keeps its water pixel count: every water body AND every land component
          (continent, coastal island, drawn lake island) keeps its area to within the pixel quantum.
  w     = 1 away from holds, smoothstep to 0 over T km at every held feature (0 inside it): held pixels
          cannot change (their phi is untouched and |phi| >= half a pixel).
Holds (hard): the caller's protected features, plus THIN features the field could cut or close -- land or
water strips narrower than 2 R_THIN (R_THIN = A_peak (1 + C_FRAC) + one pixel: the largest one-sided
shift plus a pixel) -- plus the narrow land between two DIFFERENT water bodies (the Voronoi boundary of the
bodies where the gap is under 2 R_THIN + the seal): lakes never approach the sea or each other.
Topology gate (after each round): no new water component (pond), no new land component (islet), no body
or land component split, merged or erased (8-connectivity both ways, compared against the input's own
component structure). Offending changes are held (dilated by 2 R_THIN) and the round repeats (<= 6).

No island is ever invented or removed (R84-4): the drawn islands are land components like any other,
feathered where they are wide enough and held where they are not.
"""
import numpy as np
from scipy import ndimage

S8 = np.ones((3, 3), bool)
S4 = ndimage.generate_binary_structure(2, 1)
SPEC_EXP = 0.55
C_FRAC = 0.25            # |c| <= C_FRAC * A_peak
MAX_ROUNDS = 6
LAM_MIN_PX = 4.0


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def octave_noise(shape, step_yx_km, lam_max_km, rng_for, dtype=np.float32):
    """Unit-std multi-octave noise. rng_for(lam_km) -> np.random.Generator (seeded per octave).
    Octaves lam_max, lam_max/2, ... down to 2 pixels (the Nyquist floor)."""
    dy, dx = step_yx_km
    px = 0.5 * (dy + dx)
    lams = []
    lam = float(lam_max_km)
    while lam >= LAM_MIN_PX * px - 1e-9:
        lams.append(lam)
        lam /= 2.0
    out = np.zeros(shape, dtype)
    for lam in lams:
        wn = rng_for(lam).standard_normal(shape, dtype=np.float32)
        g = ndimage.gaussian_filter(wn, (lam / 4.0 / dy, lam / 4.0 / dx))
        s = float(g.std())
        if s > 0:
            out += ((lam / lams[0]) ** SPEC_EXP / s) * g
        del wn, g
    s = float(out.std())
    return (out / s if s > 0 else out), lams


def _comp_structure(lab, owner, valid):
    """Pairs (component, owner) over `valid` pixels -> (n components per owner, set of owners in multi-owner comps)."""
    l = lab[valid].astype(np.int64)
    o = owner[valid].astype(np.int64)
    base = int(o.max()) + 1 if o.size else 1
    pairs = np.unique(l * base + o)
    pc, po = pairs // base, pairs % base
    n_per_owner = np.bincount(po, minlength=base)
    n_per_comp = np.bincount(pc, minlength=int(lab.max()) + 1)
    multi = set(po[n_per_comp[pc] > 1].tolist())
    return n_per_owner, multi, set(pc.tolist())


def _bridges(mask, owner):
    """Pixels of `mask` 8-adjacent to a `mask` pixel of a different owner (where two features touch)."""
    out = np.zeros(mask.shape, bool)
    H, W = mask.shape
    for sy, sx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = (slice(0, H - sy), slice(max(0, -sx), W - max(0, sx)))
        b = (slice(sy, H), slice(max(0, sx), W - max(0, -sx)))
        hit = mask[a] & mask[b] & (owner[a] != owner[b])
        out[a] |= hit
        out[b] |= hit
    return out


def _minor_pieces(lab, owner, valid, bad_owners):
    """For owners now spread over several components, every component except the owner's largest."""
    sel = valid & np.isin(owner, np.fromiter(bad_owners, np.int64, len(bad_owners)))
    l = lab[sel].astype(np.int64)
    o = owner[sel].astype(np.int64)
    base = int(l.max()) + 1
    pairs, cnt = np.unique(o * base + l, return_counts=True)
    po, pl = pairs // base, pairs % base
    minor = []
    for ow in np.unique(po):
        k = np.flatnonzero(po == ow)
        main = k[np.argmax(cnt[k])]
        minor.extend(pl[k[k != main]].tolist())
    return np.isin(lab, np.asarray(minor, np.int64)) if minor else np.zeros(lab.shape, bool)


def _gate(water, new_water, body, nb, nbody, land_lab, land_near, wstruct0, conn):
    """One connectivity's topology check. Returns (violation pixels, counts)."""
    wb_n0, wb_multi0 = wstruct0
    viol = np.zeros(water.shape, bool)
    gained_w = new_water & ~water
    lost_w = water & ~new_water
    wl, _ = ndimage.label(new_water, conn)
    n_per_body, multi, comps_with_orig = _comp_structure(wl, body, water & new_water)
    ponds = np.setdiff1d(np.unique(wl[gained_w]), np.fromiter(comps_with_orig, np.int64, len(comps_with_orig)))
    if ponds.size:
        viol |= np.isin(wl, ponds)
    m = min(len(n_per_body), len(wb_n0))
    split_b = set(np.flatnonzero(n_per_body[:m] > wb_n0[:m]).tolist())
    erased_b = set(np.flatnonzero((n_per_body[:m] == 0) & (wb_n0[:m] > 0)).tolist())
    erased_b |= {int(i) + m for i in np.flatnonzero(wb_n0[m:])}
    merged_b = multi - wb_multi0
    for s_ in (split_b, erased_b, merged_b):
        s_.discard(0)
    if split_b:
        viol |= _minor_pieces(wl, body, water & new_water, split_b)
    if erased_b:
        viol |= np.isin(body, np.fromiter(erased_b, np.int64, len(erased_b)))
    if merged_b:
        viol |= _bridges(new_water, nbody) & gained_w
    del wl
    new_land = ~new_water
    land = ~water
    n_land = int(land_lab.max())
    ll, _ = ndimage.label(new_land, conn)
    n_per_lc, lmulti, lcomps_with_orig = _comp_structure(ll, land_lab, land & new_land)
    islets = np.setdiff1d(np.unique(ll[lost_w]), np.fromiter(lcomps_with_orig, np.int64, len(lcomps_with_orig)))
    if islets.size:
        viol |= np.isin(ll, islets)
    n_lc = np.zeros(n_land + 1, np.int64)
    k_ = min(len(n_per_lc), n_land + 1)
    n_lc[:k_] = n_per_lc[:k_]
    split_l = {int(b) + 1 for b in np.flatnonzero(n_lc[1:] > 1)}
    erased_l = {int(b) + 1 for b in np.flatnonzero(n_lc[1:] == 0)}
    merged_l = set(lmulti)
    merged_l.discard(0)
    if split_l:
        viol |= _minor_pieces(ll, land_lab, land & new_land, split_l)
    if erased_l:
        viol |= np.isin(land_lab, np.fromiter(erased_l, np.int64, len(erased_l)))
    if merged_l:
        viol |= _bridges(new_land, land_near) & lost_w
    del ll
    return viol, dict(ponds=int(ponds.size), islets=int(islets.size), split_bodies=len(split_b),
                      erased_bodies=len(erased_b), merged_bodies=len(merged_b), split_land=len(split_l),
                      erased_land=len(erased_l), merged_land=len(merged_l))


def _necks(resid, solid):
    """Residual components that are necks (>= 2 separate contacts with the solid body) or isolated (0 contacts)."""
    rl, nr = ndimage.label(resid, S8)
    if nr == 0:
        return np.zeros(resid.shape, bool)
    rd = ndimage.grey_dilation(rl, size=(3, 3))
    contact = solid & (rd > 0)
    cl, nc = ndimage.label(contact, S8)
    n_contacts = np.zeros(nr + 1, np.int64)
    if nc:
        pairs = np.unique(rd[cl > 0].astype(np.int64) * (nc + 1) + cl[cl > 0])
        n_contacts += np.bincount(pairs // (nc + 1), minlength=nr + 1)
    keep = (n_contacts != 1)
    keep[0] = False
    return keep[rl]


def feather(body, hold, noise, step_yx_km, a_rms_km, a_peak_km, seal_px=3, log=print):
    """body: int32 (0 land, >0 water body id). hold: bool. noise: unit-std float32 (same shape).
    Returns (new_body, report). new_body keeps the id of the body a new water pixel joins."""
    dy, dx = step_yx_km
    px = 0.5 * (dy + dx)
    water = body > 0
    land = ~water
    rep = dict(a_rms_km=a_rms_km, a_peak_km=a_peak_km, step_yx_km=[dy, dx])
    if a_peak_km <= 0:
        rep.update(rounds=0, changed_px=0, topology_ok=True, note="zero amplitude: identity")
        return body.copy(), rep

    dW, iL = ndimage.distance_transform_edt(water, sampling=(dy, dx), return_indices=True)
    nl_lab, n_land = ndimage.label(land, S8)
    nl = nl_lab[iL[0], iL[1]]                      # nearest land component (own for land px)
    nl4_lab, _ = ndimage.label(land, S4)
    land_lab = {"c8": nl_lab, "c4": nl4_lab}
    land_near = {"c8": nl, "c4": nl4_lab[iL[0], iL[1]]}
    del iL
    dL, iW = ndimage.distance_transform_edt(land, sampling=(dy, dx), return_indices=True)
    nb = body[iW[0], iW[1]]                        # nearest water body (own for water px)
    del iW
    # signed distance: the half-pixel offset puts the shore between pixel centres
    half = 0.5 * px
    phi = np.where(water, dW - half, -(dL - half)).astype(np.float32)

    r_thin = a_peak_km * (1.0 + C_FRAC) + px
    opened_land = ndimage.distance_transform_edt(~(dL > r_thin), sampling=(dy, dx)) <= r_thin
    opened_water = ndimage.distance_transform_edt(~(dW > r_thin), sampling=(dy, dx)) <= r_thin
    thin_land = _necks(land & ~opened_land, land & opened_land)
    thin_water = _necks(water & ~opened_water, water & opened_water)
    del opened_land, opened_water
    vor = np.zeros_like(land)
    vor[:-1, :] |= nb[:-1, :] != nb[1:, :]
    vor[:, :-1] |= nb[:, :-1] != nb[:, 1:]
    gap = 2.0 * r_thin + seal_px * px
    vor &= land & (dL <= gap)
    near_gap = ndimage.distance_transform_edt(~vor, sampling=(dy, dx)) <= gap if vor.any() else np.zeros_like(land)
    del dW, dL
    hold_all = hold | thin_land | thin_water | near_gap
    rep.update(r_thin_km=round(r_thin, 3), gap_km=round(gap, 3),
               hold_px=dict(caller=int(hold.sum()), thin_land=int(thin_land.sum()),
                            thin_water=int(thin_water.sum()), body_gap=int(near_gap.sum())))
    del thin_land, thin_water, near_gap, vor

    band = np.abs(phi) <= (a_peak_km * (1.0 + C_FRAC) + px)
    by, bx = np.nonzero(band)
    phi_b = phi[by, bx]
    wat_b = water[by, bx]
    nz = noise[by, bx].astype(np.float64)
    s = float(nz.std()) or 1.0
    f_raw = a_peak_km * np.tanh((a_rms_km * nz / s) / a_peak_km)
    rep["field_band_std_km"] = round(float(f_raw.std()), 4)
    kb = nb[by, bx].astype(np.int64) * (n_land + 1) + nl[by, bx].astype(np.int64)
    keys, key_b = np.unique(kb, return_inverse=True)
    K = len(keys)
    target = np.bincount(key_b, wat_b, minlength=K)

    # original component structure (for the topology gate)
    wstruct0 = {}
    for cname, conn in (("c8", S8), ("c4", S4)):
        wl0, _ = ndimage.label(water, conn)
        wstruct0[cname] = _comp_structure(wl0, body, water)[:2]
        del wl0
    T = max(a_peak_km, 3.0 * px)
    extra_hold = np.zeros_like(land)
    new_body = body
    for rnd in range(1, MAX_ROUNDS + 1):
        dh = ndimage.distance_transform_edt(~(hold_all | extra_hold), sampling=(dy, dx)) if (hold_all | extra_hold).any() \
            else np.full(body.shape, np.inf, np.float32)
        w_b = smoothstep(dh[by, bx] / T)
        del dh
        f_b = w_b * f_raw
        # remove each key's own along-shore mean (a short shoreline -- a small island -- does not average the
        # field to zero, and the bounded offset could not then conserve its area), then re-bound at A_peak
        shore_b = np.abs(phi_b) < px
        den = np.bincount(key_b, w_b * shore_b, minlength=K)
        mk = np.where(den > 1e-9, np.bincount(key_b, f_b * shore_b, minlength=K) / np.maximum(den, 1e-9), 0.0)
        f_b = np.clip(f_b - w_b * mk[key_b], -a_peak_km, a_peak_km)
        live = np.bincount(key_b, w_b, minlength=K) > 1e-9
        lo = np.full(K, -C_FRAC * a_peak_km); hi = np.full(K, C_FRAC * a_peak_km)
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            cnt = np.bincount(key_b, (phi_b + f_b + w_b * mid[key_b]) > 0, minlength=K)
            lo = np.where(cnt < target, mid, lo)
            hi = np.where(cnt < target, hi, mid)
        c_lo = np.bincount(key_b, (phi_b + f_b + w_b * lo[key_b]) > 0, minlength=K)
        c_hi = np.bincount(key_b, (phi_b + f_b + w_b * hi[key_b]) > 0, minlength=K)
        c = np.where(np.abs(c_lo - target) <= np.abs(c_hi - target), lo, hi)
        c = np.where(live, c, 0.0)
        nw_b = (phi_b + f_b + w_b * c[key_b]) > 0
        new_water = water.copy()
        new_water[by, bx] = nw_b
        # ---- topology gate, under BOTH 8- and 4-connectivity (a diagonal pinch is a feature change under one
        # of them). Localised: a violation marks only the pixels that caused it.
        nbody = np.where(new_water, np.where(water, body, nb), 0).astype(body.dtype)
        viol = np.zeros_like(land)
        gstats = {}
        for cname, conn in (("c8", S8), ("c4", S4)):
            v_, st_ = _gate(water, new_water, body, nb, nbody, land_lab[cname], land_near[cname], wstruct0[cname], conn)
            viol |= v_
            gstats[cname] = st_
        gained_w = new_water & ~water
        lost_w = water & ~new_water
        nv = int(viol.sum())
        log(f"  round {rnd}: changed {int((gained_w | lost_w).sum()):,} px (+water {int(gained_w.sum()):,} / "
            f"-water {int(lost_w.sum()):,}); violations {nv} {gstats}")
        new_body = nbody
        rep.setdefault("rounds_log", []).append(dict(round=rnd, violations_px=nv, **gstats))
        if nv == 0:
            break
        extra_hold |= ndimage.distance_transform_edt(~viol, sampling=(dy, dx)) <= r_thin
    sh = np.abs(phi_b) < px
    rep['shore_attenuation'] = dict(taper_km=round(T, 3), shore_px=int(sh.sum()),
                                    share_w_below_half=round(float((w_b[sh] < 0.5).mean()), 4) if sh.any() else 0.0,
                                    mean_w=round(float(w_b[sh].mean()), 4) if sh.any() else 0.0)
    rep.update(rounds=rnd, topology_ok=bool(nv == 0), extra_hold_px=int(extra_hold.sum()),
               changed_px=int((new_body != body).sum()), keys=int(K), live_keys=int(live.sum()),
               offset_km_absmax=round(float(np.abs(c).max()), 4) if K else 0.0,
               key_count_residual_px_absmax=int(np.abs(np.bincount(key_b, nw_b, minlength=K) - target).max()) if K else 0)
    return new_body, rep


def perimeter_px(mask):
    """4-neighbour edge count of a mask (a relative length measure)."""
    m = mask.astype(np.int8)
    return int(np.abs(np.diff(m, axis=0)).sum() + np.abs(np.diff(m, axis=1)).sum())


def compactness(mask):
    a = float(mask.sum())
    p = float(perimeter_px(mask))
    return 4.0 * np.pi * a / (p * p) if p > 0 else 0.0


def enclosed_islands(lake_mask):
    """Land components fully enclosed by a lake (8-connected land), sizes descending."""
    ys, xs = np.nonzero(lake_mask)
    if not ys.size:
        return []
    sl = (slice(max(ys.min() - 2, 0), ys.max() + 3), slice(max(xs.min() - 2, 0), xs.max() + 3))
    m = lake_mask[sl]
    isl = ndimage.binary_fill_holes(m) & ~m
    lb, n = ndimage.label(isl, S8)
    return sorted(np.bincount(lb.ravel())[1:].tolist(), reverse=True) if n else []
