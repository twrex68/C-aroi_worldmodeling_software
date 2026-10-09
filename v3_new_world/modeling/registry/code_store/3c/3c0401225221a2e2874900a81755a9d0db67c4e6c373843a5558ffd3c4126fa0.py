"""Integrated erosion engine v2 — the S7-01 repair (R25-1), replacing the v1 helper
prototype with one explicit entry point (`erode`) whose hot kernels are REALLY
compiled (@njit, verified signatures; no silent Python fallback).

Method (R24 moderate; illiriac constants as implementation values, R24/R20):
  1. Priority-flood epsilon fill + D8 receivers in ONE pass on a float64 ROUTING
     surface, kept separate from terrain (audit: float32 spacing at 8,424 m is
     9.8e-4 m > the 1e-4 epsilon — float64 is mandatory for routing). Outlets are
     an explicit boundary-policy mask: ocean cells for a full sheet, frame edges
     (or supplied cells) for an interior crop — the audit's all-land 7x7 case.
  2. Flow accumulation in km^2 with PER-CELL areas (latitude-true; cells are not
     equal-area) in fill-surface topological order.
  3. Stream-power incision, implicit in topo order (Braun-Willett):
     z' = (z + a*z'_recv)/(1+a), a = K_eff * A^m * dt / dist; unconditionally
     stable, K_eff = K * 0.75 (illiriac, R24) * R23 jitter. Slope is dimensionless
     (dz[m] / dist[m]); receiver distances are true step lengths in km.
  4. Sediment routing downstream with capacity Qc = Kc * A^m * S; excess deposits
     where capacity drops, EXCEPT on protected cells: blocked mass is carried
     further downstream and the blocked budget reported (v1's repaired semantics,
     now integrated).
  5. Nonlinear hillslope diffusion with critical slope S_c (45 deg = 1.0
     dimensionless): flux = D * S / (1 - (S/S_c)^2), S clamped at 0.985*S_c,
     explicit sub-stepped under a CFL bound.
  Protected cells (v13 aux `protect` bitmask: lakes/channels/rift/cliffs/passes/
  margins) NEVER change elevation; mass conservation is tracked per step
  (incised = deposited + exported + in-transit, |error| reported).

Units: elevation m; distances km (converted to m in slopes); areas km^2;
sediment budgets m*km^2 (volume/1e6 m^3... reported as m3).

`require_compiled()` asserts every kernel actually JIT-compiled — the audit's
core S7-01 finding was fixtures green while nothing compiled. Timings (cold
compile vs warm) are returned by `erode` for the benchmark record.

Fixtures: test_cearoi_erosion_v2.py (audit counterexamples + integration,
mass balance, rotation, restart).
"""

from __future__ import annotations

import time

import numpy as np

from numba import njit

# D8 neighborhood: (dy, dx) and the length factor of each step
D8_DY = np.array([-1, -1, -1, 0, 0, 1, 1, 1], np.int64)
D8_DX = np.array([-1, 0, 1, -1, 1, -1, 0, 1], np.int64)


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


@njit(cache=True)
def fill_and_route(z, outlets, eps, diag_factor):
    """Priority-flood epsilon fill + D8 receivers (Barnes 2014, single pass).

    z: float64 routing surface (H, W). outlets: bool, drainage exits (their
    elevation is kept; receivers = -1). Returns (zfill float64, recv int32 flat
    index, order int64 pop order — already topologically sorted from low to
    high fill surface). Every cell is reachable: no unrouted land (the audit's
    33-cell failure), provided outlets is non-empty.
    """
    H, W = z.shape
    N = H * W
    # int32 indices suffice for native sheet sizes (audit: with the range checked);
    # 62M cells < 2^31. Saves ~1 GB on a full sheet vs int64 heap/order.
    zf = np.full(N, np.inf, np.float64)
    recv = np.full(N, -1, np.int32)
    closed = np.zeros(N, np.uint8)
    hz = np.empty(N, np.float64)
    hi = np.empty(N, np.int32)
    hn = 0
    order = np.empty(N, np.int32)
    zr = z.ravel()
    ot = outlets.ravel()
    for i in range(N):
        if ot[i]:
            zf[i] = zr[i]
            hn = _heap_push(hz, hi, hn, zr[i], i)
            closed[i] = 1
    k = 0
    while hn > 0:
        zc, c, hn = _heap_pop(hz, hi, hn)
        order[k] = c
        k += 1
        cy = c // W
        cx = c % W
        for d in range(8):
            ny = cy + D8_DY[d]
            nx = cx + D8_DX[d]
            if ny < 0 or ny >= H or nx < 0 or nx >= W:
                continue
            n_ = ny * W + nx
            if closed[n_]:
                continue
            closed[n_] = 1
            step = eps * diag_factor[d]
            znew = zr[n_]
            if znew <= zc + step:
                znew = zc + step
            zf[n_] = znew
            recv[n_] = c
            hn = _heap_push(hz, hi, hn, znew, n_)
    return zf, recv, order[:k]


@njit(cache=True)
def accumulate_area(order, recv, cell_area, acc):
    """Contributing area in km^2: per-cell areas summed downstream (topo order)."""
    N = order.shape[0]
    for i in range(N):
        acc[order[i]] += cell_area[order[i]]
    for i in range(N - 1, -1, -1):
        c = order[i]
        r = recv[c]
        if r >= 0:
            acc[r] += acc[c]


@njit(cache=True)
def incise_implicit(order, recv, z, zf, acc, dist_m, protect, k_eff, m_exp, dt):
    """Braun-Willett implicit stream-power on terrain z (m), topo order.

    a = k_eff * A^m * dt / dist. Protected cells and outlets unchanged. A cell
    never erodes below its receiver's (already-updated) elevation implicitly by
    construction. Returns total eroded volume proxy sum((z_old - z_new)*area)
    computed by the caller. Slope exponent n = 1.
    """
    N = order.shape[0]
    for i in range(N):
        c = order[i]
        r = recv[c]
        if r < 0 or protect[c]:
            continue
        if z[r] >= z[c]:
            # receiver above donor: this cell sits in a filled depression and
            # routes uphill over the spill — stream power cannot RAISE terrain
            # (calibration sweep 1 caught exactly this: crest-adjacent pits
            # pulled up ~9% regardless of dt). Skip; the lake interior is inert.
            continue
        a = k_eff * (acc[c] ** m_exp) * dt / dist_m[c]
        z[c] = (z[c] + a * z[r]) / (1.0 + a)


@njit(cache=True)
def route_sediment(order, recv, z, acc, cell_area, dist_m, protect, eroded_vol,
                   kc, m_exp, dep_frac, s_dep):
    """Downstream sediment routing with capacity; deposition blocked on protected.

    eroded_vol[c]: volume produced at c this step (m * km^2). Capacity
    Qc = kc * A^m * S. Where flux exceeds capacity AND the local slope is below
    s_dep (deposition happens on GENTLE ground — plains at range feet, R24 — not
    on steep flanks, which caused crest-adjacent aggradation in calibration
    sweep 1), the excess deposits on the CELL (dz = volume / cell_area, capped
    at 0.4x the drop to the receiver so routing stays monotone) — EXCEPT on
    protected cells, where deposition is denied and the mass STAYS IN TRANSIT
    (blocked is a diagnostic, not a sink). Mass balance:
    eroded = deposited + exported. Returns (deposited, exported, blocked).
    """
    N = order.shape[0]
    flux = np.zeros(z.shape[0], np.float64)
    deposited = 0.0
    exported = 0.0
    blocked = 0.0
    for i in range(N - 1, -1, -1):
        c = order[i]
        flux[c] += eroded_vol[c]
        r = recv[c]
        if r < 0:
            exported += flux[c]
            flux[c] = 0.0
            continue
        s = (z[c] - z[r]) / dist_m[c]
        if s < 1e-6:
            s = 1e-6
        qc = kc * (acc[c] ** m_exp) * s
        if flux[c] > qc and s < s_dep:
            excess = (flux[c] - qc) * dep_frac
            if protect[c]:
                blocked += excess          # denied; mass continues downstream
            else:
                ca = cell_area[c]
                dz = excess / ca
                cap = 0.4 * (z[c] - z[r])
                if cap < 0.0:
                    cap = 0.0
                if dz > cap:
                    dz = cap
                z[c] += dz
                dep = dz * ca
                deposited += dep
                flux[c] -= dep
        flux[r] += flux[c]
        flux[c] = 0.0
    return deposited, exported, blocked


@njit(cache=True)
def diffuse_nonlinear(z, protect, step_m_y, step_m_x, d_coef, sc, dt, n_sub):
    """Explicit nonlinear diffusion, 4-neighbor, critical slope sc (dimensionless).

    flux = D * S / (1 - (S/sc)^2), S clamped at 0.985*sc. Protected cells give
    and receive nothing. Sub-stepped n_sub times with dt/n_sub each.
    """
    H, W = z.shape
    dtq = dt / n_sub
    smax = 0.985 * sc
    for _ in range(n_sub):
        dz = np.zeros((H, W), np.float64)
        for y in range(H):
            for x in range(W):
                if protect[y * W + x]:
                    continue
                zc = z[y, x]
                for d in range(2):
                    if d == 0:
                        ny, nx, L = y + 1, x, step_m_y
                    else:
                        ny, nx, L = y, x + 1, step_m_x
                    if ny >= H or nx >= W:
                        continue
                    if protect[ny * W + nx]:
                        continue
                    s = (zc - z[ny, nx]) / L
                    if s > smax:
                        s = smax
                    elif s < -smax:
                        s = -smax
                    q = d_coef * s / (1.0 - (s / sc) ** 2)
                    f = q * dtq / L
                    dz[y, x] -= f
                    dz[ny, nx] += f
        z += dz
    return z


def masked_gaussian_denudation(z, movable, sigma_px):
    """Linear hillslope diffusion over total time T, solved EXACTLY in one pass:
    z(T) = Gaussian(z, sigma) with sigma = sqrt(2*D*T) — unconditionally stable
    (the explicit nonlinear pass keeps the S_c behavior on steep slopes; this
    carries the bulk crest denudation the R24 magnitude needs, which explicit
    stepping can only reach in hundreds of passes — calibration sweep v6).

    Masked: `movable` cells (unprotected land) exchange mass only among
    themselves — protected cells and ocean neither give nor receive (normalized
    masked convolution). Mass over movable cells is conserved up to the
    normalization at mask edges (measured and reported by the caller).
    """
    from scipy import ndimage as ndi
    w = movable.astype(np.float64)
    zw = ndi.gaussian_filter(z * w, sigma_px, mode="nearest")
    ww = ndi.gaussian_filter(w, sigma_px, mode="nearest")
    out = z.copy()
    m = movable & (ww > 1e-9)
    out[m] = zw[m] / ww[m]
    return out


_KERNELS = (fill_and_route, accumulate_area, incise_implicit, route_sediment,
            diffuse_nonlinear)


def require_compiled():
    """Assert every kernel actually JIT-compiled (S7-01: never trust an import)."""
    missing = [k.__name__ for k in _KERNELS
               if not getattr(k, "signatures", None)]
    if missing:
        raise RuntimeError(
            "kernels NOT compiled (call after a warm-up erode run): " + ", ".join(missing))


DEFAULT_PARAMS = dict(
    K=2.0e-6,          # stream-power erodibility (1/yr per km^2m of A^m), pre-illiriac
    illiriac_K_mult=0.75,   # R24
    m_exp=0.5, dt=2.0e4,    # years per step
    n_steps=10,
    Kc=5.0e-4,         # transport capacity coefficient (streams carry through steeps)
    dep_frac=0.6,
    S_dep=0.15,        # deposition only below this slope (~8.5 deg): feet and plains
    D=8.0e-3,          # hillslope diffusivity m^2/yr equivalent
    Sc=1.0,            # 45 degrees (R24), dimensionless
    diff_sub=2,
    eps=1.0e-4,        # fill epsilon, m
    denude_sigma_px=0.0,   # final masked-Gaussian denudation (0 = off)
)


def erode(z, *, step_km_y, step_km_x, cell_area_km2, protect, outlets,
          params=None, jitter=1.0):
    """One explicit erosion entry point (S7-01).

    z: float32/float64 terrain (m), modified COPY returned. step_km_*: native
    step lengths (scalars, km). cell_area_km2: per-cell area (scalar or (H,W)).
    protect: uint8/bool — nonzero cells never change. outlets: bool — drainage
    boundary (ocean, or crop edges/supplied cells for interior tiles; must be
    non-empty). params: DEFAULT_PARAMS overrides. jitter: R23-1 factor applied
    to K_eff (caller derives it from cearoi_seeds_v1).

    Returns (z_out float32, report dict): per-step budgets, mass-balance error,
    timings with the cold-compile share, and the realized parameters.
    """
    p = dict(DEFAULT_PARAMS)
    if params:
        p.update(params)
    H, W = z.shape
    if not outlets.any():
        raise ValueError("outlets is empty: an interior crop needs a boundary "
                         "policy (edges or supplied cells) — audit S7-01")
    z64 = z.astype(np.float64).copy()
    prot = (np.asarray(protect).ravel() != 0)
    area = (np.full((H, W), float(cell_area_km2))
            if np.isscalar(cell_area_km2) else np.asarray(cell_area_km2,
                                                          np.float64))
    diag = float(np.hypot(step_km_y, step_km_x))
    dfac = np.empty(8, np.float64)
    for d in range(8):
        dy, dx = D8_DY[d], D8_DX[d]
        dfac[d] = (diag if dy != 0 and dx != 0
                   else (step_km_y if dy != 0 else step_km_x)) / step_km_x
    step_m = np.array([step_km_y * 1e3, step_km_x * 1e3, diag * 1e3])
    k_eff = p["K"] * p["illiriac_K_mult"] * jitter

    t0 = time.perf_counter()
    steps = []
    t_first = None
    for it in range(p["n_steps"]):
        ts = time.perf_counter()
        zf, recv, order = fill_and_route(z64, outlets, p["eps"], dfac)
        # true receiver distances in m (float32: metres to 1e-2 precision suffice)
        ci = np.arange(H * W, dtype=np.int64)
        dy = np.abs(ci // W - np.where(recv >= 0, recv // W, ci // W))
        dx = np.abs(ci % W - np.where(recv >= 0, recv % W, ci % W))
        dist_m = np.where((dy > 0) & (dx > 0), step_m[2],
                          np.where(dy > 0, step_m[0], step_m[1])).astype(np.float32)
        dist_m = np.maximum(dist_m, np.float32(1.0))
        del ci, dy, dx
        acc = np.zeros(H * W, np.float64)
        accumulate_area(order, recv, area.ravel(), acc)
        z_before = z64.ravel().copy()
        incise_implicit(order, recv, z64.ravel(), zf, acc, dist_m, prot,
                        k_eff, p["m_exp"], p["dt"])
        eroded_vol = (z_before - z64.ravel()) * area.ravel()
        eroded = float(eroded_vol.sum())
        dep, exp_, blk = route_sediment(order, recv, z64.ravel(), acc,
                                        area.ravel(), dist_m, prot, eroded_vol,
                                        p["Kc"], p["m_exp"], p["dep_frac"],
                                        p["S_dep"])
        diffuse_nonlinear(z64, prot, step_m[0], step_m[1], p["D"], p["Sc"],
                          p["dt"], p["diff_sub"])
        te = time.perf_counter() - ts
        if t_first is None:
            t_first = te
        steps.append(dict(eroded_m_km2=round(eroded, 3),
                          deposited=round(dep, 3), exported=round(exp_, 3),
                          blocked_on_protected=round(blk, 3),
                          balance_err=round(eroded - dep - exp_, 3),
                          seconds=round(te, 3)))
    denude_note = None
    if p["denude_sigma_px"] > 0:
        movable = (~prot.reshape(H, W)) & (~outlets)
        before = float(z64[movable].sum())
        z64 = masked_gaussian_denudation(z64, movable, p["denude_sigma_px"])
        denude_note = dict(sigma_px=p["denude_sigma_px"],
                           movable_mass_change_m=round(
                               float(z64[movable].sum()) - before, 1))
    require_compiled()
    report = dict(params={k: (v if np.isscalar(v) else str(v))
                          for k, v in p.items()},
                  denudation=denude_note,
                  k_eff=k_eff, jitter=jitter, steps=steps,
                  protected_cells=int(prot.sum()),
                  seconds_total=round(time.perf_counter() - t0, 3),
                  seconds_first_step_incl_compile=round(t_first, 3),
                  seconds_warm_step=round(np.median([s["seconds"]
                                                     for s in steps[1:]])
                                          if len(steps) > 1 else t_first, 3),
                  compiled=[k.__name__ for k in _KERNELS])
    return z64.astype(np.float32), report
