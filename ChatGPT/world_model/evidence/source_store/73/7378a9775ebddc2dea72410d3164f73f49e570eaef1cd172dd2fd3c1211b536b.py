"""Erosion/transport engine v7 -- v6 plus a D-INFINITY (Tarboton 1997) flow option, selected by the
`routing=` parameter of erode() (default 'd8'). Supersedes v6 for Stage D; every v6 / v4 name is imported
unchanged (geom_from_rows/geom_from_affine/_step_len_m/..., and the v6 LEM entry point).

Builder B, Cëaroi medium update (R123-4; Worker B tier-3). Reference numpy implementation of the facet angle:
`worker_B/repair_proofs_v1.dinf_dirs()` (validated against D8 on windows: LP-volcanic cardinal-lock 3.76x ->
3.00x, Maris 2.91x -> 1.38x). This engine carries that mechanism INTO the landscape model: the SAME D-inf flow
partition drives accumulation, stream-power incision, the sediment routing AND the per-step bed book-keeping --
a flow OVERLAY alone cannot fix the grown drainage skeleton (the comb lives in the raw field), so the whole
channel solve uses it.

  routing='d8'  (default): erode() DELEGATES to cearoi_erosion_v6.erode() with every argument unchanged, so the
                output is cearoi_erosion_v6 BIT-FOR-BIT (test F1 here + the real-tile null). The dinf kernels are
                never touched. This is the production path for the eleven sheets with --routing off.
  routing='dinf': the v6 LEM loop with the D8 channel kernels replaced by their D-infinity counterparts:
                * dinf_receivers -- the Tarboton facet method on the PER-CELL skewed metric (DT-03): each facet's
                  two edge slopes use _step_len_m, the facet max angle is atan2(leg, cardinal) (= pi/4 on a square
                  isotropic grid, the state these sheets are resampled to), the within-facet flow angle r is
                  partitioned LINEARLY between the facet's cardinal and diagonal neighbour (Tarboton 1997 eq.
                  (1)-(2)); flow goes to at most TWO downslope cells, never uphill.
                * accumulate_area_dinf -- drainage area by the two-receiver weighted push, donors before receivers
                  (reverse zf order), so area is a continuous (non-lattice-quantised) field.
                * incise_implicit_dinf -- the Braun-Willett implicit stream power generalised to two receivers:
                  z_c <- (z_c + sum_k a_k z_rk)/(1 + sum_k a_k), a_k = w_k K A^m dt / dist_k, receivers (lower on
                  zf) solved first (forward zf order). Reduces to v4's single-receiver scheme when one weight is 1.
                * route_sediment_dinf -- the v4 min-donor / gentle-slope / receiver-drop deposition cap with the
                  flux split by the SAME weights, so sediment and water share one partition. Mass closes:
                  eroded = deposited + exported + trapped (balance_err ~ 0, asserted in the proofs).
                Hillslope diffusion (diffuse_volume), the priority-flood conditioning (fill_epsilon) and the pit
                census (local_minima) are DEM operations independent of the channel partition and are carried from
                v4 unchanged, exactly as TauDEM fills then applies D-inf.

Units, options (uplift/ceiling/acc_crit_km2/stop/track_mask) and the report are v6's. Fixtures:
test_cearoi_erosion_v7 (null F1 + the dinf mass-balance / monotone / no-new-pit checks).
"""
from __future__ import annotations

import time

import numpy as np
from numba import njit

import cearoi_erosion_v6 as E6
import cearoi_erosion_v4 as E4
# re-export v6's (and thus v4's) public surface unchanged: a caller that imports v7 as the engine finds
# geom_from_rows / geom_from_affine / fill_epsilon / ... as the SAME objects v6 exposes.
from cearoi_erosion_v6 import *  # noqa: F401,F403
from cearoi_erosion_v4 import (D8_DX, D8_DY, BedConnectivityError, accumulate_area, derive_diff_substeps,  # noqa: F401
                               diffuse_volume, fill_epsilon, geom_from_affine, geom_from_rows, local_minima,
                               masked_gaussian_denudation, require_compiled, route_sediment, steepest_receivers,
                               walk_steepest, incise_implicit, _as_field, _step_len_m)
from cearoi_erosion_v6 import DEFAULT_PARAMS, incise_implicit_crit, incise_implicit_critf  # noqa: F401


# ---------------------------------------------------------------------------
# D-infinity kernels (Tarboton 1997) on the per-cell skewed metric (DT-03)
# ---------------------------------------------------------------------------
# The 8 facets, each a (cardinal neighbour, adjacent diagonal neighbour) pair (dy, dx); together they tile the
# plane. Same geometry as repair_proofs_v1.dinf_dirs, expressed as the two neighbour offsets.
_F_CDY = np.array([0, -1, -1, 0, 0, 1, 1, 0], np.int64)
_F_CDX = np.array([1, 0, 0, -1, -1, 0, 0, 1], np.int64)
_F_DDY = np.array([-1, -1, -1, -1, 1, 1, 1, 1], np.int64)
_F_DDX = np.array([1, 1, -1, -1, -1, -1, 1, 1], np.int64)


@njit(cache=True)
def dinf_receivers(zf, seeds, gyy, gxy, gyx, gxx, H, W, wrap_x, fcdy, fcdx, fddy, fddx):
    """Tarboton D-inf two-receiver routing on the conditioned surface zf with the per-cell physical metric.
    Returns recv1, recv2 (int32; -1 = none), w1, w2 (float64 proportions summing to 1 over the valid receivers),
    d1, d2 (float64 m, centre->receiver). Seeds get recv1=recv2=-1. Never routes to a cell that is not strictly
    lower on zf (a zero-weight / uphill side of a facet is dropped)."""
    N = H * W
    recv1 = np.full(N, -1, np.int32)
    recv2 = np.full(N, -1, np.int32)
    w1 = np.zeros(N, np.float64)
    w2 = np.zeros(N, np.float64)
    d1 = np.ones(N, np.float64)
    d2 = np.ones(N, np.float64)
    for y in range(H):
        for x in range(W):
            c = y * W + x
            if seeds[c]:
                continue
            zc = zf[c]
            best_s = 0.0
            b_rc = -1
            b_rd = -1
            b_wc = 0.0
            b_wd = 0.0
            b_dc = 1.0
            b_dd = 1.0
            for f in range(8):
                cdy = fcdy[f]
                cdx = fcdx[f]
                ddy = fddy[f]
                ddx = fddx[f]
                ny1 = y + cdy
                nx1 = x + cdx
                ny2 = y + ddy
                nx2 = x + ddx
                ok1 = True
                ok2 = True
                if ny1 < 0 or ny1 >= H:
                    ok1 = False
                if nx1 < 0 or nx1 >= W:
                    if wrap_x:
                        nx1 = nx1 % W
                    else:
                        ok1 = False
                if ny2 < 0 or ny2 >= H:
                    ok2 = False
                if nx2 < 0 or nx2 >= W:
                    if wrap_x:
                        nx2 = nx2 % W
                    else:
                        ok2 = False
                if (not ok1) and (not ok2):
                    continue
                L1 = _step_len_m(gyy, gxy, gyx, gxx, c, cdy, cdx)            # centre -> cardinal
                Lp = _step_len_m(gyy, gxy, gyx, gxx, c, ddy - cdy, ddx - cdx)  # cardinal -> diagonal leg
                Ldg = _step_len_m(gyy, gxy, gyx, gxx, c, ddy, ddx)          # centre -> diagonal
                amax = np.arctan2(Lp, L1)
                i1 = ny1 * W + nx1 if ok1 else -1
                i2 = ny2 * W + nx2 if ok2 else -1
                z1 = zf[i1] if ok1 else 1.0e30
                z2 = zf[i2] if ok2 else 1.0e30
                s1 = (zc - z1) / L1 if ok1 else -1.0e18
                if ok1 and s1 > 0.0:
                    if ok2:
                        s2 = (z1 - z2) / Lp
                        r = np.arctan2(s2, s1)
                        if r < 0.0:
                            r = 0.0
                            s = s1
                        elif r > amax:
                            r = amax
                            s = (zc - z2) / Ldg
                        else:
                            s = np.sqrt(s1 * s1 + s2 * s2)
                    else:
                        r = 0.0
                        s = s1
                    pdg = (r / amax) if amax > 0.0 else 0.0
                    pc = 1.0 - pdg
                    rc = i1
                    rd = i2
                    dc = L1
                    dd = Ldg
                elif ok2 and (zc - z2) > 0.0:
                    # the cardinal is not downhill but the diagonal is: all flow to the diagonal
                    s = (zc - z2) / Ldg
                    pc = 0.0
                    pdg = 1.0
                    rc = -1
                    rd = i2
                    dc = L1
                    dd = Ldg
                else:
                    continue
                if s > best_s:
                    best_s = s
                    b_rc = rc
                    b_rd = rd
                    b_wc = pc
                    b_wd = pdg
                    b_dc = dc
                    b_dd = dd
            if best_s <= 0.0:
                continue
            if b_wc <= 0.0 or b_rc < 0:
                b_rc = -1
                b_wc = 0.0
            if b_wd <= 0.0 or b_rd < 0:
                b_rd = -1
                b_wd = 0.0
            tot = b_wc + b_wd
            if tot <= 0.0:
                continue
            recv1[c] = b_rc
            recv2[c] = b_rd
            w1[c] = b_wc / tot
            w2[c] = b_wd / tot
            d1[c] = b_dc
            d2[c] = b_dd
    return recv1, recv2, w1, w2, d1, d2


@njit(cache=True)
def accumulate_area_dinf(order, recv1, recv2, w1, w2, cell_area, acc):
    """Two-receiver weighted flow accumulation. `order` is argsort(zf) ascending; the reverse pass processes
    donors (higher) before receivers (lower), so each cell's area is complete when it pushes to its receivers."""
    N = order.shape[0]
    for i in range(N):
        acc[order[i]] += cell_area[order[i]]
    for i in range(N - 1, -1, -1):
        c = order[i]
        r1 = recv1[c]
        r2 = recv2[c]
        if r1 >= 0:
            acc[r1] += w1[c] * acc[c]
        if r2 >= 0:
            acc[r2] += w2[c] * acc[c]


@njit(cache=True)
def incise_implicit_dinf(order, recv1, recv2, w1, w2, z, acc, d1, d2, protect, k_field, m_exp, dt, acc_crit_f):
    """Braun-Willett implicit stream power with the two D-inf receivers and a per-cell channel-initiation area
    (acc_crit_f, zeros = none). Forward zf order: receivers (lower) are solved before donors. Never lifts a cell
    (a receiver not strictly below is dropped from that cell's update)."""
    N = order.shape[0]
    for i in range(N):
        c = order[i]
        if protect[c]:
            continue
        if acc[c] < acc_crit_f[c]:
            continue
        r1 = recv1[c]
        r2 = recv2[c]
        zc = z[c]
        num = zc
        den = 1.0
        if r1 >= 0 and w1[c] > 0.0 and z[r1] < zc:
            a1 = k_field[c] * (acc[c] ** m_exp) * dt * w1[c] / d1[c]
            num += a1 * z[r1]
            den += a1
        if r2 >= 0 and w2[c] > 0.0 and z[r2] < zc:
            a2 = k_field[c] * (acc[c] ** m_exp) * dt * w2[c] / d2[c]
            num += a2 * z[r2]
            den += a2
        if den > 1.0:
            z[c] = num / den


@njit(cache=True)
def route_sediment_dinf(order, recv1, recv2, w1, w2, z, acc, cell_area, d1, d2, protect, sinks,
                        eroded_vol, kc_field, m_exp, dep_frac, s_dep):
    """v4's min-donor / gentle-slope / receiver-drop-capped deposition with the flux split by the SAME two D-inf
    weights (water and sediment share one partition). Effective transport slope is the weighted drop to the
    receivers. Balance: eroded = deposited + exported + trapped."""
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
        r1 = recv1[c]
        r2 = recv2[c]
        if r1 < 0 and r2 < 0:
            if sinks[c]:
                trapped += flux[c]
            else:
                exported += flux[c]
            flux[c] = 0.0
            continue
        s = 0.0
        zr_low = np.inf
        if r1 >= 0:
            s += w1[c] * (z[c] - z[r1]) / d1[c]
            if z[r1] < zr_low:
                zr_low = z[r1]
        if r2 >= 0:
            s += w2[c] * (z[c] - z[r2]) / d2[c]
            if z[r2] < zr_low:
                zr_low = z[r2]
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
                cap1 = 0.4 * (z[c] - zr_low)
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
        if r1 >= 0:
            if z[c] < min_donor[r1]:
                min_donor[r1] = z[c]
            flux[r1] += w1[c] * flux[c]
        if r2 >= 0:
            if z[c] < min_donor[r2]:
                min_donor[r2] = z[c]
            flux[r2] += w2[c] * flux[c]
        flux[c] = 0.0
    return deposited, exported, trapped, blocked


_DINF_KERNELS = (fill_epsilon, dinf_receivers, accumulate_area_dinf, incise_implicit_dinf,
                 route_sediment_dinf, diffuse_volume, local_minima)


def erode(z, *, geom, protect, outlets, params=None, jitter=1.0, fill_mode="drain", wrap_x=False,
          required_connections=None, on_broken="raise",
          uplift=None, ceiling=None, acc_crit_km2=0.0, stop=None, track_mask=None, routing="d8"):
    """v6's erode() with a `routing` selector. routing='d8' (default) is cearoi_erosion_v6.erode BIT-FOR-BIT
    (delegated). routing='dinf' runs the identical LEM loop with the D-infinity channel kernels."""
    if routing == "d8":
        return E6.erode(z, geom=geom, protect=protect, outlets=outlets, params=params, jitter=jitter,
                        fill_mode=fill_mode, wrap_x=wrap_x, required_connections=required_connections,
                        on_broken=on_broken, uplift=uplift, ceiling=ceiling, acc_crit_km2=acc_crit_km2,
                        stop=stop, track_mask=track_mask)
    if routing != "dinf":
        raise ValueError("routing must be 'd8' or 'dinf'")

    # -------- D-infinity path (the v6 loop; only the channel kernels change) --------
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

    sinks = np.zeros(H * W, bool)
    if fill_mode == "preserve":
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

    pits0 = local_minima(z64, wrap_x).astype(bool).ravel() & ~seeds_flat

    # Stage B options (as v6)
    acc_field = None
    if not np.isscalar(acc_crit_km2):
        acc_field = np.ascontiguousarray(np.asarray(acc_crit_km2, np.float64).ravel())
        if acc_field.shape[0] != H * W:
            raise ValueError('acc_crit_km2 field must be (H, W)')
    acc_on = acc_field is not None or acc_crit_km2 > 0
    # the D-inf incision kernel always takes a per-cell crit array (zeros = no gate)
    if acc_field is not None:
        acc_crit_f = acc_field
    elif acc_crit_km2 > 0:
        acc_crit_f = np.full(H * W, float(acc_crit_km2), np.float64)
    else:
        acc_crit_f = np.zeros(H * W, np.float64)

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
        recv1, recv2, w1, w2, d1, d2 = dinf_receivers(zf, seeds_flat, gyy, gxy, gyx, gxx, H, W, wrap_x,
                                                       _F_CDY, _F_CDX, _F_DDY, _F_DDX)
        order = np.argsort(zf, kind="stable").astype(np.int32)
        acc = np.zeros(H * W, np.float64)
        accumulate_area_dinf(order, recv1, recv2, w1, w2, cell_area, acc)
        z_before = z64.ravel().copy()
        incise_implicit_dinf(order, recv1, recv2, w1, w2, z64.ravel(), acc, d1, d2, prot,
                             k_f, p["m_exp"], p["dt"], acc_crit_f)
        eroded_vol = (z_before - z64.ravel()) * cell_area
        eroded = float(eroded_vol.sum())
        dep, exp_, trp, blk = route_sediment_dinf(
            order, recv1, recv2, w1, w2, z64.ravel(), acc, cell_area, d1, d2, prot, sinks,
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
    used_kernels = list(_DINF_KERNELS)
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
                  routing="dinf",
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
        report["lem"] = dict(uplift=uplift is not None, ceiling=ceil_f is not None,
                             acc_crit_km2=("field" if acc_field is not None else float(acc_crit_km2)),
                             stop=stop is not None, stopped_at=stopped_at, steps_run=len(steps),
                             tracked_cells=int(track.sum()), records=lem_rec)
    if broken and on_broken == "raise":
        raise BedConnectivityError(
            f"{broken} required connection(s) failed on the final bed (DT-04); connections: {connections}. "
            "Reject or explicitly reconcile - do not clip. Pass on_broken='report' to inspect.")
    return z64.astype(np.float32), report
