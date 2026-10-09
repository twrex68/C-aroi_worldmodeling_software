"""Erosion/transport engine v6 -- v5 with acc_crit_km2 accepted as a per-cell (H, W) field (a scalar keeps
v5's path bit-for-bit): the channel-initiation area can differ by class (ranges vs lones).

Erosion/transport engine v5 -- landscape evolution under UPLIFT (architecture §B, Stage B; R84-2, R85).
Supersedes v4 for Stage D; v4 is preserved and every v4 kernel is imported unchanged from it.

New, each OFF by default (the null path is v4's code path, bit-for-bit -- test_cearoi_erosion_v5 F1):
  uplift        (H, W) m/yr or None. Added as U*dt to every unprotected, non-seed cell at the START of each
                step (before the fill/route/incise of that step), so the implicit incision balances it:
                at steady state a (z_c - z_r) = U dt, i.e. S = U / (K' A^m) -- exact for n = 1 and any dt.
  ceiling       (H, W) m or None. After the step's last height change, unprotected cells are capped at it
                (the envelope; the cap is the result, not a clamp to hide one -- the per-step at-ceiling share is
                recorded and Stage D's gate refuses > 5% per range).
  acc_crit_km2  scalar >= 0 (default 0). Channel initiation: stream-power incision acts only where the drainage
                area >= acc_crit; below it a cell is hillslope and changes only by diffusion (the valley-spacing
                control, architecture §B "valley spacing").
  stop          callable(step, z (H, W) float64 view, record) -> bool, or None. Called after every step; True ends
                the run (balance reached). n_steps remains the cap.
  track_mask    (H, W) bool or None: the cells whose crest p99 / mean / at-ceiling share are recorded per step
                (default: uplift > 0).

Units as v4: elevation m; G fields km; areas km2 (K is per km2^m); D m2/yr; U m/yr; dt yr.
The balance regime (architecture §B): a = K' A^m dt / dist must be ~0.5-5 across a range for divides to balance;
the v14 texture K (4-6e-6) is three orders too small for this and is not to be reused here.
"""
from __future__ import annotations

import time

import numpy as np
from numba import njit

import cearoi_erosion_v4 as E4
from cearoi_erosion_v4 import (D8_DX, D8_DY, BedConnectivityError, accumulate_area, derive_diff_substeps,  # noqa: F401
                               diffuse_volume, fill_epsilon, geom_from_affine, geom_from_rows, local_minima,
                               masked_gaussian_denudation, require_compiled, route_sediment, steepest_receivers,
                               walk_steepest, incise_implicit, _as_field)

DEFAULT_PARAMS = dict(E4.DEFAULT_PARAMS)


@njit(cache=True)
def incise_implicit_critf(order, recv, z, acc, dist_m, protect, k_field, m_exp, dt, acc_crit_f):
    """incise_implicit_crit with a per-cell channel-initiation area."""
    N = order.shape[0]
    for i in range(N):
        c = order[i]
        r = recv[c]
        if r < 0 or protect[c]:
            continue
        if acc[c] < acc_crit_f[c]:
            continue
        if z[r] >= z[c]:
            continue
        a = k_field[c] * (acc[c] ** m_exp) * dt / dist_m[c]
        z[c] = (z[c] + a * z[r]) / (1.0 + a)


@njit(cache=True)
def incise_implicit_crit(order, recv, z, acc, dist_m, protect, k_field, m_exp, dt, acc_crit):
    """v4's incise_implicit with a channel-initiation area: cells with acc < acc_crit are not incised."""
    N = order.shape[0]
    for i in range(N):
        c = order[i]
        r = recv[c]
        if r < 0 or protect[c]:
            continue
        if acc[c] < acc_crit:
            continue
        if z[r] >= z[c]:
            continue
        a = k_field[c] * (acc[c] ** m_exp) * dt / dist_m[c]
        z[c] = (z[c] + a * z[r]) / (1.0 + a)


def erode(z, *, geom, protect, outlets, params=None, jitter=1.0, fill_mode="drain", wrap_x=False,
          required_connections=None, on_broken="raise",
          uplift=None, ceiling=None, acc_crit_km2=0.0, stop=None, track_mask=None):
    """v4's erode() plus the Stage B options (module docstring). Returns (z_out float32, report); the report
    gains `lem` (per-step crest records, stop step, ceiling stats) when any new option is on."""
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

    myy, mxy = float(gyy.mean()), float(gxy.mean())
    myx, mxx = float(gyx.mean()), float(gxx.mean())
    dfac = np.empty(8, np.float64)
    base = np.hypot(myy, mxy)
    for d in range(8):
        dy, dx = int(D8_DY[d]), int(D8_DX[d])
        a = dy * myy + dx * myx
        b = dy * mxy + dx * mxx
        dfac[d] = np.hypot(a, b) / max(base, 1e-12)

    len_y = np.hypot(gyy.astype(np.float64), gxy.astype(np.float64))
    len_x = np.hypot(gyx.astype(np.float64), gxx.astype(np.float64))
    min_len_km = float(min(len_y.min(), len_x.min()))
    n_sub = derive_diff_substeps(float(d_f.max()), p["Sc"], p["dt"], min_len_km)

    if local_minima not in used_kernels:
        used_kernels.append(local_minima)
    pits0 = local_minima(z64, wrap_x).astype(bool).ravel() & ~seeds_flat

    # ---- Stage B options (all off = the v4 path)
    acc_field = None
    if not np.isscalar(acc_crit_km2):
        acc_field = np.ascontiguousarray(np.asarray(acc_crit_km2, np.float64).ravel())
        if acc_field.shape[0] != H * W:
            raise ValueError('acc_crit_km2 field must be (H, W)')
    acc_on = acc_field is not None or acc_crit_km2 > 0
    lem_on = (uplift is not None) or (ceiling is not None) or acc_on or (stop is not None)
    movable = ~prot & ~seeds_flat
    u_dt = None
    if uplift is not None:
        u = np.asarray(uplift, np.float64)
        if u.shape != (H, W):
            raise ValueError("uplift must be (H, W)")
        u_dt = np.where(movable, u.ravel() * p["dt"], 0.0)
    ceil_f = None
    if ceiling is not None:
        ceil_f = np.asarray(ceiling, np.float64)
        if ceil_f.shape != (H, W):
            raise ValueError("ceiling must be (H, W)")
        ceil_f = ceil_f.ravel()
    if track_mask is None:
        track = (u_dt > 0) if u_dt is not None else np.zeros(H * W, bool)
    else:
        track = np.asarray(track_mask, bool).ravel()
    if acc_field is not None:
        used_kernels[used_kernels.index(incise_implicit)] = incise_implicit_critf
    elif acc_crit_km2 > 0:
        used_kernels[used_kernels.index(incise_implicit)] = incise_implicit_crit
    lem_rec = []
    stopped_at = None

    t0 = time.perf_counter()
    steps = []
    t_first = None
    for si in range(p["n_steps"]):
        ts = time.perf_counter()
        zr = z64.ravel()
        if u_dt is not None:
            zr += u_dt
        zf = fill_epsilon(z64, seeds, p["eps"], dfac, wrap_x)
        recv, dist_m = steepest_receivers(zf, seeds_flat, gyy, gxy, gyx, gxx, H, W, wrap_x)
        order = np.argsort(zf, kind="stable").astype(np.int32)
        acc = np.zeros(H * W, np.float64)
        accumulate_area(order, recv, cell_area, acc)
        z_before = z64.ravel().copy()
        if acc_field is not None:
            incise_implicit_critf(order, recv, z64.ravel(), acc, dist_m, prot, k_f, p["m_exp"], p["dt"], acc_field)
        elif acc_crit_km2 > 0:
            incise_implicit_crit(order, recv, z64.ravel(), acc, dist_m, prot, k_f, p["m_exp"], p["dt"],
                                 float(acc_crit_km2))
        else:
            incise_implicit(order, recv, z64.ravel(), acc, dist_m, prot, k_f, p["m_exp"], p["dt"])
        eroded_vol = (z_before - z64.ravel()) * cell_area
        eroded = float(eroded_vol.sum())
        dep, exp_, trp, blk = route_sediment(
            order, recv, z64.ravel(), acc, cell_area, dist_m, prot, sinks,
            eroded_vol, kc_f, p["m_exp"], p["dep_frac"], p["S_dep"])
        diffuse_volume(z64, prot, gyy, gxy, gyx, gxx, cell_area, d_f, p["Sc"], p["dt"], n_sub, wrap_x)
        at_ceiling = 0
        if ceil_f is not None:
            zr = z64.ravel()
            over = movable & (zr > ceil_f)
            zr[over] = ceil_f[over]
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
        if lem_on:
            zr = z64.ravel()
            rec = dict(step=si + 1)
            if track.any():
                zt = zr[track]
                rec.update(crest_p99_m=round(float(np.percentile(zt, 99)), 3), mean_m=round(float(zt.mean()), 3))
                if ceil_f is not None:
                    at_ceiling = int((zr[track] >= ceil_f[track] - 1e-9).sum())
                    rec["at_ceiling_share"] = round(at_ceiling / int(track.sum()), 5)
            lem_rec.append(rec)
            if stop is not None and stop(si + 1, z64, rec):
                stopped_at = si + 1
                break
    denude_note = None
    if p["denude_sigma_px"] > 0:
        mv = (~prot.reshape(H, W)) & (~np.asarray(outlets))
        z64 = masked_gaussian_denudation(z64, mv, p["denude_sigma_px"])
        denude_note = dict(sigma_px=p["denude_sigma_px"])

    pits_end = local_minima(z64, wrap_x).astype(bool).ravel() & ~seeds_flat
    connections = []
    broken = 0
    if required_connections:
        used_kernels.append(walk_steepest)
        for (src, dst) in required_connections:
            ok, end = walk_steepest(z64, gyy, gxy, gyx, gxx, H, W, wrap_x, int(src), int(dst), seeds_flat, H * W)
            connections.append(dict(src=int(src), dst=int(dst), ok=bool(ok), stranded_at=int(end)))
            if not ok:
                broken += 1
    require_compiled(used_kernels)
    bed = dict(new_interior_pits_final=int((pits_end & ~pits0).sum()), required_connections=connections,
               broken=broken)
    report = dict(params={k: (v if np.isscalar(v) else "field") for k, v in p.items()},
                  spatial=dict(K=k_spatial, Kc=kc_spatial, D=d_spatial),
                  fill_mode=fill_mode, wrap_x=wrap_x, diff_substeps=n_sub,
                  jitter=jitter, denudation=denude_note,
                  n_sinks=int(sinks.sum()), steps=steps,
                  bed_connectivity=bed,
                  protected_cells=int(prot.sum()),
                  min_cell_len_km=min_len_km,
                  seconds_total=round(time.perf_counter() - t0, 3),
                  seconds_first_step_incl_compile=round(t_first, 3),
                  seconds_warm_step=round(np.median([s["seconds"] for s in steps[1:]]) if len(steps) > 1 else t_first, 3),
                  compiled=[k.__name__ for k in used_kernels])
    if lem_on:
        report["lem"] = dict(uplift=uplift is not None, ceiling=ceil_f is not None, acc_crit_km2=("field" if acc_field is not None else float(acc_crit_km2)),
                             stop=stop is not None, stopped_at=stopped_at, steps_run=len(steps),
                             tracked_cells=int(track.sum()), records=lem_rec)
    if broken and on_broken == "raise":
        raise BedConnectivityError(
            f"{broken} required connection(s) failed on the final bed (DT-04); connections: {connections}. "
            "Reject or explicitly reconcile - do not clip. Pass on_broken='report' to inspect.")
    return z64.astype(np.float32), report
