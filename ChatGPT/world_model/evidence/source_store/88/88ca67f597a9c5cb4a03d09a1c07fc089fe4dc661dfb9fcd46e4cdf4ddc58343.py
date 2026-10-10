"""Erosion/transport engine v4 — the DT-audit kernel repairs (R32-1, S8 plan
Phase 2). Supersedes v3 (preserved; its 15 fixture groups still document the
F1-F4 repairs).

Repairs, by adopted audit finding (all three counterexamples reproduced at
source level before adoption, R32-1):

  DT-03  FULL LOCAL METRIC. v3 took per-row dy/dx and gave every diagonal the
      same hypot(dy,dx) length — on a rotated native sheet the axes are
      nonorthogonal in physical space, the two diagonal FAMILIES differ, and
      lengths vary along a row (audit: Sironia (10,65) diagonal represented
      236% too long; a 3x3 probe routed east while the physically steepest
      neighbour was northwest). v4 represents the geometry as a per-cell
      local frame G: col_y = (gyy, gxy) and col_x = (gyx, gxx) are the km
      world-vectors of a +1 native y / x step; the length of any D8 step
      (dy, dx) is |dy*col_y + dx*col_x| — both diagonal families, exact — and
      the cell area is |det G| (never dx*dy on a skew grid). Diffusion uses
      the same frame for face widths, center distances and areas. Helpers:
      geom_from_rows (orthogonal, reproduces v3 geometry exactly) and
      geom_from_affine (rotated equirectangular sheets; the polar azeq frame
      is built by the caller from PolnariaAzeq the same way).
  DT-04  END-OF-STEP BED CONNECTIVITY. v3's min-donor cap ran BEFORE
      diffusion; diffusion could re-lift a receiver above a protected donor
      (audit toy: receiver 29.9999 m -> 31.51 m under default parameters,
      fed by high lateral banks). v4 re-assesses the ACTUAL BED after the
      last height-changing operation: per-step new-interior-pit counts
      (relative to the initial bed) in the step records, and caller-declared
      `required_connections` [(src, dst), ...] walked by strict steepest
      descent on the final bed — a failed required connection RAISES by
      default (`on_broken="report"` records it instead). No silent clipping
      back to a desired profile.
  DT-05  SPATIAL COEFFICIENTS. K, Kc and D each accept a scalar or an (H, W)
      field (v3's scalar-only k_eff raised ValueError on arrays). Incision
      and transport read the local coefficient inside the SHARED routing
      solve — never per-district closed catchments; diffusion uses the
      harmonic mean of the two cells' D as the face coefficient. Substep
      derivation uses max(D).

Everything else carries v3's repaired semantics: true steepest receivers on
the conditioned surface, min-donor deposition cap, volume-conserving
diffusion, derived substeps, fill_mode="preserve" marine sinks, wrap_x.

Units: elevation m; G fields km; areas km²; budgets m·km²; D m²/yr.
Fixtures: test_cearoi_erosion_v4.py (DT-03/04/05 counterexamples + v3
regression). `require_compiled()` asserts real JIT signatures (S7-01).
"""

from __future__ import annotations

import time

import numpy as np

from numba import njit

D8_DY = np.array([-1, -1, -1, 0, 0, 1, 1, 1], np.int64)
D8_DX = np.array([-1, 0, 1, -1, 1, -1, 0, 1], np.int64)


# ---------------------------------------------------------------------------
# geometry builders (DT-03)
# ---------------------------------------------------------------------------

def geom_from_rows(dy_km_row, dx_km_row, area_km2_row, H, W):
    """Orthogonal per-row geometry (unrotated sheets, all v3 callers).
    col_y = (dy_km, 0), col_x = (0, dx_km): both diagonal families equal
    hypot(dy, dx) and area = dy*dx — exactly v3's assumption, valid here."""
    dy_r = np.full(H, float(dy_km_row)) if np.isscalar(dy_km_row) \
        else np.asarray(dy_km_row, np.float64)
    dx_r = np.full(H, float(dx_km_row)) if np.isscalar(dx_km_row) \
        else np.asarray(dx_km_row, np.float64)
    gyy = np.repeat(dy_r, W).reshape(H, W).astype(np.float32)
    gxx = np.repeat(dx_r, W).reshape(H, W).astype(np.float32)
    zero = np.zeros((H, W), np.float32)
    if area_km2_row is None:
        area = (gyy.astype(np.float64) * gxx.astype(np.float64))
    else:
        ar = np.full(H, float(area_km2_row)) if np.isscalar(area_km2_row) \
            else np.asarray(area_km2_row, np.float64)
        area = np.repeat(ar, W).reshape(H, W)
    return dict(gyy=gyy, gxy=zero, gyx=zero.copy(), gxx=gxx,
                area_km2=area.astype(np.float64))


def geom_from_affine(J, ns_km, ew_km_equator, lat_field):
    """Per-cell frame for a rotated equirectangular native sheet.

    J: constant 2x2 native->world-pixel Jacobian (NativeTransform.jacobian()).
    ns_km / ew_km_equator: world-pixel step lengths (EW at cos(lat)=1).
    lat_field: per-cell latitude, degrees (NativeTransform.lat_field()).
    col_y = (ns*J00, ew(lat)*J10), col_x = (ns*J01, ew(lat)*J11);
    area = |det G| = |det J| * ns * ew(lat)."""
    lat = np.asarray(lat_field, np.float64)
    ew = ew_km_equator * np.cos(np.radians(lat))
    gyy = np.full(lat.shape, ns_km * J[0, 0], np.float64)
    gyx = np.full(lat.shape, ns_km * J[0, 1], np.float64)
    gxy = ew * J[1, 0]
    gxx = ew * J[1, 1]
    area = np.abs(gyy * gxx - gyx * gxy)
    return dict(gyy=gyy.astype(np.float32), gxy=gxy.astype(np.float32),
                gyx=gyx.astype(np.float32), gxx=gxx.astype(np.float32),
                area_km2=area)


def _as_field(v, H, W, name):
    """Scalar-or-field parameter handling (DT-05): explicit, never implicit."""
    if np.isscalar(v):
        return np.full(H * W, float(v), np.float64), False
    a = np.asarray(v, np.float64)
    if a.shape != (H, W):
        raise ValueError(f"{name} field must be (H, W)={H, W}, got {a.shape}")
    return a.ravel().copy(), True


# ---------------------------------------------------------------------------
# kernels
# ---------------------------------------------------------------------------

@njit(cache=True)
def _heap_push(hz, hi, n, z, idx):
    hz[n] = z
    hi[n] = idx
    c = n
    while c > 0:
        p = (c - 1) >> 1
        if hz[p] <= hz[c]:
            break
        hz[p], hz[c] = hz[c], hz[p]
        hi[p], hi[c] = hi[c], hi[p]
        c = p
    return n + 1


@njit(cache=True)
def _heap_pop(hz, hi, n):
    z = hz[0]
    idx = hi[0]
    n -= 1
    hz[0] = hz[n]
    hi[0] = hi[n]
    c = 0
    while True:
        l = 2 * c + 1
        r = l + 1
        s = c
        if l < n and hz[l] < hz[s]:
            s = l
        if r < n and hz[r] < hz[s]:
            s = r
        if s == c:
            break
        hz[s], hz[c] = hz[c], hz[s]
        hi[s], hi[c] = hi[c], hi[s]
        c = s
    return z, idx, n


@njit(cache=True, inline="always")
def _step_len_m(gyy, gxy, gyx, gxx, c, dy, dx):
    """Physical length (m) of the D8 step (dy, dx) at flat cell index c:
    |dy*col_y + dx*col_x| — exact for BOTH diagonal families (DT-03)."""
    a = dy * gyy[c] + dx * gyx[c]
    b = dy * gxy[c] + dx * gxx[c]
    return np.sqrt(a * a + b * b) * 1000.0


@njit(cache=True)
def local_minima(z, wrap_x):
    """Cells with no strictly-lower D8 neighbour (frame edges are walls)."""
    H, W = z.shape
    out = np.zeros((H, W), np.uint8)
    for y in range(H):
        for x in range(W):
            zc = z[y, x]
            is_min = True
            for d in range(8):
                ny = y + D8_DY[d]
                nx = x + D8_DX[d]
                if ny < 0 or ny >= H:
                    continue
                if nx < 0 or nx >= W:
                    if not wrap_x:
                        continue
                    nx = nx % W
                if z[ny, nx] < zc:
                    is_min = False
                    break
            out[y, x] = 1 if is_min else 0
    return out


@njit(cache=True)
def fill_epsilon(z, seeds, eps, diag_factor, wrap_x):
    """Priority-flood epsilon fill from `seeds` (Barnes 2014); zf only."""
    H, W = z.shape
    N = H * W
    zf = np.full(N, np.inf, np.float64)
    closed = np.zeros(N, np.uint8)
    hz = np.empty(N, np.float64)
    hi = np.empty(N, np.int32)
    hn = 0
    zr = z.ravel()
    sd = seeds.ravel()
    for i in range(N):
        if sd[i]:
            zf[i] = zr[i]
            hn = _heap_push(hz, hi, hn, zr[i], i)
            closed[i] = 1
    while hn > 0:
        zc, c, hn = _heap_pop(hz, hi, hn)
        cy = c // W
        cx = c % W
        for d in range(8):
            ny = cy + D8_DY[d]
            nx = cx + D8_DX[d]
            if ny < 0 or ny >= H:
                continue
            if nx < 0 or nx >= W:
                if not wrap_x:
                    continue
                nx = nx % W
            n_ = ny * W + nx
            if closed[n_]:
                continue
            closed[n_] = 1
            znew = zr[n_]
            step = eps * diag_factor[d]
            if znew <= zc + step:
                znew = zc + step
            zf[n_] = znew
            hn = _heap_push(hz, hi, hn, znew, n_)
    return zf


@njit(cache=True)
def steepest_receivers(zf, seeds, gyy, gxy, gyx, gxx, H, W, wrap_x):
    """True steepest-descent D8 receivers on the conditioned surface with the
    per-cell metric (DT-03: each of the 8 directions gets its own physical
    length at that cell). Seeds get recv = -1."""
    recv = np.full(H * W, -1, np.int32)
    dist_m = np.ones(H * W, np.float32)
    sd = seeds.ravel()
    for y in range(H):
        for x in range(W):
            c = y * W + x
            if sd[c]:
                continue
            zc = zf[c]
            best_s = -1.0
            best_n = -1
            best_d = 1.0
            for d in range(8):
                ny = y + D8_DY[d]
                nx = x + D8_DX[d]
                if ny < 0 or ny >= H:
                    continue
                if nx < 0 or nx >= W:
                    if not wrap_x:
                        continue
                    nx = nx % W
                n_ = ny * W + nx
                if zf[n_] >= zc:
                    continue
                L = _step_len_m(gyy, gxy, gyx, gxx, c, D8_DY[d], D8_DX[d])
                s = (zc - zf[n_]) / L
                if s > best_s:
                    best_s = s
                    best_n = n_
                    best_d = L
            recv[c] = best_n
            dist_m[c] = best_d
    return recv, dist_m


@njit(cache=True)
def accumulate_area(order, recv, cell_area, acc):
    N = order.shape[0]
    for i in range(N):
        acc[order[i]] += cell_area[order[i]]
    for i in range(N - 1, -1, -1):
        c = order[i]
        r = recv[c]
        if r >= 0:
            acc[r] += acc[c]


@njit(cache=True)
def incise_implicit(order, recv, z, acc, dist_m, protect, k_field, m_exp, dt):
    """Braun-Willett implicit stream power in topo order with a PER-CELL
    erodibility (DT-05); donors below their receivers are never lifted."""
    N = order.shape[0]
    for i in range(N):
        c = order[i]
        r = recv[c]
        if r < 0 or protect[c]:
            continue
        if z[r] >= z[c]:
            continue
        a = k_field[c] * (acc[c] ** m_exp) * dt / dist_m[c]
        z[c] = (z[c] + a * z[r]) / (1.0 + a)


@njit(cache=True)
def route_sediment(order, recv, z, acc, cell_area, dist_m, protect, sinks,
                   eroded_vol, kc_field, m_exp, dep_frac, s_dep):
    """v3's F2-repaired routing with a per-cell transport coefficient
    (DT-05). Deposition capped by the min-donor ledger, the gentle-slope gate
    and the receiver-drop cap; protected cells deny deposition; sink flux is
    TRAPPED, outlet flux EXPORTED. Balance: eroded = dep + exported + trapped."""
    N = order.shape[0]
    flux = np.zeros(z.shape[0], np.float64)
    min_donor = np.full(z.shape[0], np.inf, np.float64)
    deposited = 0.0
    exported = 0.0
    trapped = 0.0
    blocked = 0.0
    EPSD = 1.0e-3
    for i in range(N - 1, -1, -1):
        c = order[i]
        flux[c] += eroded_vol[c]
        r = recv[c]
        if r < 0:
            if sinks[c]:
                trapped += flux[c]
            else:
                exported += flux[c]
            flux[c] = 0.0
            continue
        s = (z[c] - z[r]) / dist_m[c]
        if s < 1e-6:
            s = 1e-6
        qc = kc_field[c] * (acc[c] ** m_exp) * s
        if flux[c] > qc and s < s_dep:
            excess = (flux[c] - qc) * dep_frac
            if protect[c]:
                blocked += excess
            else:
                ca = cell_area[c]
                dz = excess / ca
                cap1 = 0.4 * (z[c] - z[r])
                cap2 = min_donor[c] - EPSD - z[c]
                cap = cap1 if cap1 < cap2 else cap2
                if cap < 0.0:
                    cap = 0.0
                if dz > cap:
                    dz = cap
                z[c] += dz
                dep = dz * ca
                deposited += dep
                flux[c] -= dep
        if z[c] < min_donor[r]:
            min_donor[r] = z[c]
        flux[r] += flux[c]
        flux[c] = 0.0
    return deposited, exported, trapped, blocked


@njit(cache=True)
def diffuse_volume(z, protect, gyy, gxy, gyx, gxx, area_km2, d_field, sc,
                   dt, n_sub, wrap_x):
    """Nonlinear hillslope diffusion exchanging VOLUME across faces, on the
    per-cell frame (DT-03) with a per-cell D taken as the HARMONIC mean at
    each face (DT-05). Center distance and face width come from the two
    cells' own step vectors (averaged); each side changes by ∓V / its OWN
    area — volume conservation is exact by construction."""
    H, W = z.shape
    dtq = dt / n_sub
    smax = 0.9 * sc
    for _ in range(n_sub):
        dz = np.zeros((H, W), np.float64)
        for y in range(H):
            for x in range(W):
                c = y * W + x
                if protect[c]:
                    continue
                zc = z[y, x]
                for d in range(2):
                    if d == 0:
                        ny = y + 1
                        nx = x
                        if ny >= H:
                            continue
                    else:
                        ny = y
                        nx = x + 1
                        if nx >= W:
                            if not wrap_x:
                                continue
                            nx = 0
                    n_ = ny * W + nx
                    if protect[n_]:
                        continue
                    if d == 0:
                        L_m = 0.5 * (_step_len_m(gyy, gxy, gyx, gxx, c, 1, 0)
                                     + _step_len_m(gyy, gxy, gyx, gxx,
                                                   n_, 1, 0))
                        face_km = 0.5 * (
                            _step_len_m(gyy, gxy, gyx, gxx, c, 0, 1)
                            + _step_len_m(gyy, gxy, gyx, gxx, n_, 0, 1)) \
                            / 1000.0
                    else:
                        L_m = 0.5 * (_step_len_m(gyy, gxy, gyx, gxx, c, 0, 1)
                                     + _step_len_m(gyy, gxy, gyx, gxx,
                                                   n_, 0, 1))
                        face_km = 0.5 * (
                            _step_len_m(gyy, gxy, gyx, gxx, c, 1, 0)
                            + _step_len_m(gyy, gxy, gyx, gxx, n_, 1, 0)) \
                            / 1000.0
                    dc = d_field[c]
                    dn = d_field[n_]
                    if dc <= 0.0 or dn <= 0.0:
                        continue
                    d_face = 2.0 * dc * dn / (dc + dn)
                    s = (zc - z[ny, nx]) / L_m
                    if s > smax:
                        s = smax
                    elif s < -smax:
                        s = -smax
                    q = d_face * s / (1.0 - (s / sc) ** 2)      # m^2/yr
                    vol = q * (face_km * 1000.0) * dtq / 1.0e6  # m * km^2
                    dz[y, x] -= vol / area_km2[c]
                    dz[ny, nx] += vol / area_km2[n_]
        z += dz
    return z


@njit(cache=True)
def walk_steepest(z, gyy, gxy, gyx, gxx, H, W, wrap_x, start, target,
                  seed_mask, max_steps):
    """DT-04 gate: strict steepest descent on the ACTUAL BED from `start`.
    Returns (reached, end_index): reached=1 if the walk hits `target` or any
    seed cell (outlet/sink); 0 if it strands on a flat/pit first. No
    conditioned surface, no epsilon — the real bed only."""
    c = start
    for _ in range(max_steps):
        if c == target or seed_mask[c]:
            return 1, c
        y = c // W
        x = c % W
        zc = z[y, x]
        best_s = 0.0
        best_n = -1
        for d in range(8):
            ny = y + D8_DY[d]
            nx = x + D8_DX[d]
            if ny < 0 or ny >= H:
                continue
            if nx < 0 or nx >= W:
                if not wrap_x:
                    continue
                nx = nx % W
            n_ = ny * W + nx
            if z[ny, nx] >= zc:
                continue
            L = _step_len_m(gyy, gxy, gyx, gxx, c, D8_DY[d], D8_DX[d])
            s = (zc - z[ny, nx]) / L
            if s > best_s:
                best_s = s
                best_n = n_
        if best_n < 0:
            return 0, c
        c = best_n
    return 0, c


def masked_gaussian_denudation(z, movable, sigma_px):
    from scipy import ndimage as ndi
    w = movable.astype(np.float64)
    zw = ndi.gaussian_filter(z * w, sigma_px, mode="nearest")
    ww = ndi.gaussian_filter(w, sigma_px, mode="nearest")
    out = z.copy()
    m = movable & (ww > 1e-9)
    out[m] = zw[m] / ww[m]
    return out


_KERNELS = (fill_epsilon, local_minima, steepest_receivers, accumulate_area,
            incise_implicit, route_sediment, diffuse_volume, walk_steepest)


def require_compiled(kernels=None):
    """Assert real JIT signatures for the kernels a run actually used."""
    ks = _KERNELS if kernels is None else kernels
    missing = [k.__name__ for k in ks if not getattr(k, "signatures", None)]
    if missing:
        raise RuntimeError("kernels NOT compiled (call after a warm run): "
                           + ", ".join(missing))


def derive_diff_substeps(d_max, sc, dt, min_len_km):
    """Substeps from the nonlinear flux derivative at the clamp (S=0.9·S_c),
    using max(D) over the field (DT-05) and the min cell length (DT-03)."""
    if d_max <= 0.0:
        return 1
    s = 0.9
    d_eff = d_max * (1 + s * s) / (1 - s * s) ** 2
    L = min_len_km * 1000.0
    dtq_max = 0.2 * L * L / (4.0 * d_eff)
    return max(1, int(np.ceil(dt / dtq_max)))


class BedConnectivityError(RuntimeError):
    """A caller-declared required connection failed on the final bed (DT-04)."""


DEFAULT_PARAMS = dict(
    K=2.0e-6, illiriac_K_mult=0.75, m_exp=0.5, dt=2.0e4, n_steps=10,
    Kc=5.0e-4, dep_frac=0.6, S_dep=0.15,
    D=8.0e-3, Sc=1.0,
    eps=1.0e-4,
    denude_sigma_px=0.0,
)


def erode(z, *, geom, protect, outlets, params=None, jitter=1.0,
          fill_mode="drain", wrap_x=False, required_connections=None,
          on_broken="raise"):
    """The v4 entry point (DT-03/04/05 repaired; v3 semantics carried).

    z (H,W) terrain m (copied). geom: dict from geom_from_rows /
    geom_from_affine (or an equivalent per-cell frame: gyy/gxy/gyx/gxx km
    fields + area_km2). protect: nonzero cells never change. outlets:
    drainage boundary. params K/Kc/D: scalar OR (H,W) field (DT-05).
    fill_mode "drain"/"preserve", wrap_x: as v3.
    required_connections: [(src_flat_idx, dst_flat_idx), ...] — each must be
    reachable by strict steepest descent on the FINAL actual bed (reaching
    any outlet/sink also satisfies a connection). on_broken: "raise"
    (BedConnectivityError) or "report". Returns (z_out float32, report).
    """
    p = dict(DEFAULT_PARAMS)
    if params:
        p.update(params)
    if on_broken not in ("raise", "report"):
        raise ValueError("on_broken must be 'raise' or 'report'")
    H, W = z.shape
    gyy = np.ascontiguousarray(geom["gyy"], np.float32).ravel()
    gxy = np.ascontiguousarray(geom["gxy"], np.float32).ravel()
    gyx = np.ascontiguousarray(geom["gyx"], np.float32).ravel()
    gxx = np.ascontiguousarray(geom["gxx"], np.float32).ravel()
    cell_area = np.ascontiguousarray(geom["area_km2"], np.float64).ravel()
    if cell_area.shape[0] != H * W:
        raise ValueError("geom fields must match z shape")
    if (cell_area <= 0).any():
        raise ValueError("non-positive cell areas in geom")
    z64 = z.astype(np.float64).copy()
    prot = (np.asarray(protect).ravel() != 0)

    k_f, k_spatial = _as_field(p["K"], H, W, "K")
    kc_f, kc_spatial = _as_field(p["Kc"], H, W, "Kc")
    d_f, d_spatial = _as_field(p["D"], H, W, "D")
    k_f = k_f * p["illiriac_K_mult"] * jitter

    used_kernels = [fill_epsilon, steepest_receivers, accumulate_area,
                    incise_implicit, route_sediment, diffuse_volume]
    sinks = np.zeros(H * W, bool)
    if fill_mode == "preserve":
        used_kernels.append(local_minima)
        lm = local_minima(z64, wrap_x).astype(bool)
        lm &= ~np.asarray(outlets)
        seeds = np.asarray(outlets) | lm
        sinks = lm.ravel().copy()
    else:
        if not outlets.any():
            raise ValueError("outlets empty: drain mode needs a boundary policy")
        seeds = np.asarray(outlets)
    if not seeds.any():
        raise ValueError("no seeds: no outlets and no interior minima")
    seeds_flat = np.ascontiguousarray(seeds).ravel()

    # epsilon tie-break factors from the domain-mean frame (scale only)
    myy, mxy = float(gyy.mean()), float(gxy.mean())
    myx, mxx = float(gyx.mean()), float(gxx.mean())
    dfac = np.empty(8, np.float64)
    base = np.hypot(myy, mxy)
    for d in range(8):
        dy, dx = int(D8_DY[d]), int(D8_DX[d])
        a = dy * myy + dx * myx
        b = dy * mxy + dx * mxx
        dfac[d] = np.hypot(a, b) / max(base, 1e-12)

    # min cell length over the domain for substep derivation (DT-03)
    len_y = np.hypot(gyy.astype(np.float64), gxy.astype(np.float64))
    len_x = np.hypot(gyx.astype(np.float64), gxx.astype(np.float64))
    min_len_km = float(min(len_y.min(), len_x.min()))
    n_sub = derive_diff_substeps(float(d_f.max()), p["Sc"], p["dt"],
                                 min_len_km)

    # DT-04 baseline: interior minima of the INITIAL bed (lakes etc. are real)
    if local_minima not in used_kernels:
        used_kernels.append(local_minima)
    pits0 = local_minima(z64, wrap_x).astype(bool).ravel() & ~seeds_flat

    t0 = time.perf_counter()
    steps = []
    t_first = None
    for _ in range(p["n_steps"]):
        ts = time.perf_counter()
        zf = fill_epsilon(z64, seeds, p["eps"], dfac, wrap_x)
        recv, dist_m = steepest_receivers(zf, seeds_flat, gyy, gxy, gyx, gxx,
                                          H, W, wrap_x)
        order = np.argsort(zf, kind="stable").astype(np.int32)
        acc = np.zeros(H * W, np.float64)
        accumulate_area(order, recv, cell_area, acc)
        z_before = z64.ravel().copy()
        incise_implicit(order, recv, z64.ravel(), acc, dist_m, prot,
                        k_f, p["m_exp"], p["dt"])
        eroded_vol = (z_before - z64.ravel()) * cell_area
        eroded = float(eroded_vol.sum())
        dep, exp_, trp, blk = route_sediment(
            order, recv, z64.ravel(), acc, cell_area, dist_m, prot, sinks,
            eroded_vol, kc_f, p["m_exp"], p["dep_frac"], p["S_dep"])
        diffuse_volume(z64, prot, gyy, gxy, gyx, gxx, cell_area, d_f,
                       p["Sc"], p["dt"], n_sub, wrap_x)
        # DT-04 per-step diagnostic: NEW interior pits on the actual bed
        pits = local_minima(z64, wrap_x).astype(bool).ravel() & ~seeds_flat
        new_pits = int((pits & ~pits0).sum())
        te = time.perf_counter() - ts
        if t_first is None:
            t_first = te
        steps.append(dict(eroded_m_km2=round(eroded, 3), deposited=round(dep, 3),
                          exported=round(exp_, 3), trapped=round(trp, 3),
                          blocked_on_protected=round(blk, 3),
                          balance_err=round(eroded - dep - exp_ - trp, 3),
                          new_interior_pits=new_pits,
                          seconds=round(te, 3)))
    denude_note = None
    if p["denude_sigma_px"] > 0:
        movable = (~prot.reshape(H, W)) & (~np.asarray(outlets))
        z64 = masked_gaussian_denudation(z64, movable, p["denude_sigma_px"])
        denude_note = dict(sigma_px=p["denude_sigma_px"])

    # ---- DT-04: end-of-step bed connectivity, AFTER the last height change ----
    pits_end = local_minima(z64, wrap_x).astype(bool).ravel() & ~seeds_flat
    connections = []
    broken = 0
    if required_connections:
        used_kernels.append(walk_steepest)
        for (src, dst) in required_connections:
            ok, end = walk_steepest(z64, gyy, gxy, gyx, gxx, H, W, wrap_x,
                                    int(src), int(dst), seeds_flat, H * W)
            connections.append(dict(src=int(src), dst=int(dst),
                                    ok=bool(ok), stranded_at=int(end)))
            if not ok:
                broken += 1
    require_compiled(used_kernels)
    bed = dict(new_interior_pits_final=int((pits_end & ~pits0).sum()),
               required_connections=connections,
               broken=broken)
    report = dict(params={k: (v if np.isscalar(v) else "field")
                          for k, v in p.items()},
                  spatial=dict(K=k_spatial, Kc=kc_spatial, D=d_spatial),
                  fill_mode=fill_mode, wrap_x=wrap_x, diff_substeps=n_sub,
                  jitter=jitter, denudation=denude_note,
                  n_sinks=int(sinks.sum()), steps=steps,
                  bed_connectivity=bed,
                  protected_cells=int(prot.sum()),
                  min_cell_len_km=min_len_km,
                  seconds_total=round(time.perf_counter() - t0, 3),
                  seconds_first_step_incl_compile=round(t_first, 3),
                  seconds_warm_step=round(np.median([s["seconds"]
                                                     for s in steps[1:]])
                                          if len(steps) > 1 else t_first, 3),
                  compiled=[k.__name__ for k in used_kernels])
    if broken and on_broken == "raise":
        raise BedConnectivityError(
            f"{broken} required connection(s) failed on the final bed "
            f"(DT-04); connections: {connections}. Reject or explicitly "
            "reconcile - do not clip. Pass on_broken='report' to inspect.")
    return z64.astype(np.float32), report
