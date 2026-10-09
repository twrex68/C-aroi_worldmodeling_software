"""Erosion/transport engine v3 — the R29 step-2 contract repairs (F1–F4) plus the
R30 marine requirements. Supersedes v2 (preserved as the declined pilot's
engine evidence, derivation 20).

Repairs, by detail-review finding (F1/F2 were integrator-verified on v2):
  F1  Receivers are now TRUE STEEPEST DESCENT on the epsilon-conditioned
      surface with physical per-direction lengths (v2 assigned each cell to its
      priority-flood parent — a spill tree, not steepest D8; the 3×3
      counterexample is fixture t09). Topological order is ascending fill
      surface, valid because a steepest receiver is strictly lower.
  F2  Deposition can no longer lift a cell above ANY of its already-processed
      donors: a running min-donor elevation caps every deposit (v2 produced
      [30, 40.6, 0] from [30, 29, 0] with a perfectly balanced budget; fixture
      t10). Bed connectivity along flow edges is a gate, not an assumption.
  F3  Geometry is local: per-row step lengths and per-row (or per-cell) areas
      everywhere; receiver distances are physical; hillslope diffusion
      exchanges VOLUME across faces (face width × flux, divided by each side's
      own area) — v2's equal-and-opposite height update conserved height sum,
      not volume, on unequal areas (fixture t11).
  F4  Diffusion derives its own substep count from spacing and the nonlinear
      flux derivative at the slope clamp (S clamped at 0.9·S_c; effective
      diffusivity there is ~50×D). No caller-tuned substeps; the review's
      250 m-grid explosion case is fixture t12.
R30 marine requirements:
  fill_mode="preserve"  Marine basins are REAL: interior local minima become
      sinks (flux entering them is TRAPPED, reported separately from exported);
      no depression is spilled over its rim. "drain" keeps terrestrial
      priority-flood semantics (fixture t13).
  wrap_x  Longitude wrap for world-grid use (fixture t14).

Units: elevation m; step lengths km (converted internally); areas km²;
sediment budgets m·km² (volume ×1e6 m³); D m²/yr; slopes dimensionless.
`require_compiled()` asserts real JIT signatures (S7-01 lesson).
Fixtures: test_cearoi_erosion_v3.py (all v2 groups carried + t09–t15).
"""

from __future__ import annotations

import time

import numpy as np

from numba import njit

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
def local_minima(z, wrap_x):
    """Cells with no strictly-lower D8 neighbour (frame edges count as walls)."""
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
    """Priority-flood epsilon fill from `seeds` (Barnes 2014). Returns zf only —
    receivers are computed separately by steepest descent (F1)."""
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
def steepest_receivers(zf, seeds, dy_km_row, dx_km_row, dg_km_row, wrap_x):
    """F1: true steepest-descent D8 receivers on the conditioned surface, with
    physical per-row step lengths. Seeds (outlets/sinks) get recv = -1.
    Returns (recv int32, dist_m float32)."""
    H = dy_km_row.shape[0]
    W = zf.shape[0] // H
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
                if D8_DY[d] != 0 and D8_DX[d] != 0:
                    L = dg_km_row[y] * 1000.0
                elif D8_DY[d] != 0:
                    L = dy_km_row[y] * 1000.0
                else:
                    L = dx_km_row[y] * 1000.0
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
def incise_implicit(order, recv, z, acc, dist_m, protect, k_eff, m_exp, dt):
    """Braun-Willett implicit stream power in topo order; donors below their
    receivers are never lifted (filled-lake interiors stay inert)."""
    N = order.shape[0]
    for i in range(N):
        c = order[i]
        r = recv[c]
        if r < 0 or protect[c]:
            continue
        if z[r] >= z[c]:
            continue
        a = k_eff * (acc[c] ** m_exp) * dt / dist_m[c]
        z[c] = (z[c] + a * z[r]) / (1.0 + a)


@njit(cache=True)
def route_sediment(order, recv, z, acc, cell_area, dist_m, protect, sinks,
                   eroded_vol, kc, m_exp, dep_frac, s_dep):
    """F2-repaired sediment routing: deposition on a cell is capped so the cell
    NEVER rises above any already-processed donor (min_donor ledger), on top of
    the gentle-slope gate and the receiver-drop cap. Protected cells deny
    deposition (mass travels on). Flux reaching a SINK cell (marine basin
    bottom, preserve mode) is TRAPPED; flux reaching an outlet is EXPORTED.
    Balance: eroded = deposited + exported + trapped.
    Returns (deposited, exported, trapped, blocked)."""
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
        qc = kc * (acc[c] ** m_exp) * s
        if flux[c] > qc and s < s_dep:
            excess = (flux[c] - qc) * dep_frac
            if protect[c]:
                blocked += excess
            else:
                ca = cell_area[c]
                dz = excess / ca
                cap1 = 0.4 * (z[c] - z[r])
                cap2 = min_donor[c] - EPSD - z[c]      # F2: stay below donors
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
def diffuse_volume(z, protect, dy_km_row, dx_km_row, area_km2_row, d_coef, sc,
                   dt, n_sub, wrap_x):
    """F3/F4: nonlinear hillslope diffusion exchanging VOLUME across faces.

    Face flux V = q · face_width · dtq with q = D·S/(1−(S/S_c)²), S clamped at
    0.9·S_c; each side changes by ∓V / its OWN area. Conserves volume exactly
    on unequal-area rows. n_sub is derived by the caller (F4). Lengths km,
    areas km²; V bookkept in m·km² (dz·area) to match sediment budgets.
    """
    H, W = z.shape
    dtq = dt / n_sub
    smax = 0.9 * sc
    for _ in range(n_sub):
        dz = np.zeros((H, W), np.float64)
        for y in range(H):
            for x in range(W):
                if protect[y * W + x]:
                    continue
                zc = z[y, x]
                for d in range(2):
                    if d == 0:
                        ny = y + 1
                        nx = x
                        if ny >= H:
                            continue
                        L_m = dy_km_row[y] * 1000.0
                        face_km = 0.5 * (dx_km_row[y] + dx_km_row[ny])
                    else:
                        ny = y
                        nx = x + 1
                        if nx >= W:
                            if not wrap_x:
                                continue
                            nx = 0
                        L_m = dx_km_row[y] * 1000.0
                        face_km = dy_km_row[y]
                    if protect[ny * W + nx]:
                        continue
                    s = (zc - z[ny, nx]) / L_m
                    if s > smax:
                        s = smax
                    elif s < -smax:
                        s = -smax
                    q = d_coef * s / (1.0 - (s / sc) ** 2)      # m^2/yr
                    vol = q * (face_km * 1000.0) * dtq / 1.0e6  # m * km^2
                    dz[y, x] -= vol / area_km2_row[y]
                    dz[ny, nx] += vol / area_km2_row[ny]
        z += dz
    return z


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
            incise_implicit, route_sediment, diffuse_volume)


def require_compiled(kernels=None):
    """Assert real JIT signatures for the kernels a run actually used (S7-01
    lesson: never trust an import). Default: the full kernel set."""
    ks = _KERNELS if kernels is None else kernels
    missing = [k.__name__ for k in ks if not getattr(k, "signatures", None)]
    if missing:
        raise RuntimeError("kernels NOT compiled (call after a warm run): "
                           + ", ".join(missing))


def derive_diff_substeps(d_coef, sc, dt, min_len_km):
    """F4: substeps from the nonlinear flux derivative at the clamp (S=0.9·S_c):
    D_eff = D·(1+s²)/(1−s²)², CFL dtq ≤ 0.2·L²/(4·D_eff)."""
    s = 0.9
    d_eff = d_coef * (1 + s * s) / (1 - s * s) ** 2
    L = min_len_km * 1000.0
    dtq_max = 0.2 * L * L / (4.0 * d_eff)
    return max(1, int(np.ceil(dt / dtq_max)))


DEFAULT_PARAMS = dict(
    K=2.0e-6, illiriac_K_mult=0.75, m_exp=0.5, dt=2.0e4, n_steps=10,
    Kc=5.0e-4, dep_frac=0.6, S_dep=0.15,
    D=8.0e-3, Sc=1.0,
    eps=1.0e-4,
    denude_sigma_px=0.0,
)


def erode(z, *, dy_km_row, dx_km_row, area_km2_row, protect, outlets,
          params=None, jitter=1.0, fill_mode="drain", wrap_x=False):
    """The v3 entry point (F1–F4 repaired; R30 modes).

    z (H,W) terrain m (copied). dy/dx_km_row, area_km2_row: per-row NS/EW step
    lengths and cell areas (F3; scalars are broadcast). protect: nonzero cells
    never change. outlets: drainage boundary (must be non-empty in "drain").
    fill_mode: "drain" = terrestrial priority-flood spill; "preserve" = R30
    marine semantics — interior local minima are SINKS (their inflow is trapped,
    basins are never spilled over their rims). wrap_x: longitude wrap.
    Returns (z_out float32, report).
    """
    p = dict(DEFAULT_PARAMS)
    if params:
        p.update(params)
    H, W = z.shape
    dy_r = np.full(H, float(dy_km_row), np.float64) if np.isscalar(dy_km_row) \
        else np.asarray(dy_km_row, np.float64)
    dx_r = np.full(H, float(dx_km_row), np.float64) if np.isscalar(dx_km_row) \
        else np.asarray(dx_km_row, np.float64)
    ar_r = np.full(H, float(area_km2_row), np.float64) if np.isscalar(area_km2_row) \
        else np.asarray(area_km2_row, np.float64)
    dg_r = np.hypot(dy_r, dx_r)
    z64 = z.astype(np.float64).copy()
    prot = (np.asarray(protect).ravel() != 0)
    cell_area = np.repeat(ar_r, W)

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

    dfac = np.empty(8, np.float64)
    mean_dx = float(dx_r.mean())
    for d in range(8):
        dy, dx = D8_DY[d], D8_DX[d]
        L = (float(dg_r.mean()) if dy != 0 and dx != 0
             else (float(dy_r.mean()) if dy != 0 else mean_dx))
        dfac[d] = L / mean_dx
    k_eff = p["K"] * p["illiriac_K_mult"] * jitter
    n_sub = derive_diff_substeps(p["D"], p["Sc"], p["dt"],
                                 float(min(dy_r.min(), dx_r.min())))

    t0 = time.perf_counter()
    steps = []
    t_first = None
    for _ in range(p["n_steps"]):
        ts = time.perf_counter()
        zf = fill_epsilon(z64, seeds, p["eps"], dfac, wrap_x)
        recv, dist_m = steepest_receivers(zf, seeds, dy_r, dx_r, dg_r, wrap_x)
        order = np.argsort(zf, kind="stable").astype(np.int32)
        acc = np.zeros(H * W, np.float64)
        accumulate_area(order, recv, cell_area, acc)
        z_before = z64.ravel().copy()
        incise_implicit(order, recv, z64.ravel(), acc, dist_m, prot,
                        k_eff, p["m_exp"], p["dt"])
        eroded_vol = (z_before - z64.ravel()) * cell_area
        eroded = float(eroded_vol.sum())
        dep, exp_, trp, blk = route_sediment(
            order, recv, z64.ravel(), acc, cell_area, dist_m, prot, sinks,
            eroded_vol, p["Kc"], p["m_exp"], p["dep_frac"], p["S_dep"])
        diffuse_volume(z64, prot, dy_r, dx_r, ar_r, p["D"], p["Sc"],
                       p["dt"], n_sub, wrap_x)
        te = time.perf_counter() - ts
        if t_first is None:
            t_first = te
        steps.append(dict(eroded_m_km2=round(eroded, 3), deposited=round(dep, 3),
                          exported=round(exp_, 3), trapped=round(trp, 3),
                          blocked_on_protected=round(blk, 3),
                          balance_err=round(eroded - dep - exp_ - trp, 3),
                          seconds=round(te, 3)))
    denude_note = None
    if p["denude_sigma_px"] > 0:
        movable = (~prot.reshape(H, W)) & (~np.asarray(outlets))
        z64 = masked_gaussian_denudation(z64, movable, p["denude_sigma_px"])
        denude_note = dict(sigma_px=p["denude_sigma_px"])
    require_compiled(used_kernels)
    report = dict(params={k: (v if np.isscalar(v) else str(v))
                          for k, v in p.items()},
                  fill_mode=fill_mode, wrap_x=wrap_x, diff_substeps=n_sub,
                  k_eff=k_eff, jitter=jitter, denudation=denude_note,
                  n_sinks=int(sinks.sum()), steps=steps,
                  protected_cells=int(prot.sum()),
                  seconds_total=round(time.perf_counter() - t0, 3),
                  seconds_first_step_incl_compile=round(t_first, 3),
                  seconds_warm_step=round(np.median([s["seconds"]
                                                     for s in steps[1:]])
                                          if len(steps) > 1 else t_first, 3),
                  compiled=[k.__name__ for k in used_kernels])
    return z64.astype(np.float32), report
