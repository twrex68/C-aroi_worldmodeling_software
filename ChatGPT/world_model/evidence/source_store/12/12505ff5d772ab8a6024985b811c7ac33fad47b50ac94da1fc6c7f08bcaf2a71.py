"""Optional dry-shore lower bounds inside incision and conservative diffusion.
No-floor path delegates bit-for-bit to the installed v7 engine. Active bounds
currently support D8, drain, unwrapped grids and zero final denudation only.
Generated from v6's complete erosion loop; no final-raster height repair.
"""
import sys
import time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
sys.path.insert(0,str(ROOT/'ChatGPT/model_update_review_20261009/tools'))
import cearoi_erosion_v7 as LEGACY
from cearoi_erosion_v6 import *
from cearoi_erosion_v6 import _as_field
import carrand_erosion_floor_v1 as FLOOR

def erode(z, *, bed_floor=None, routing='d8', **kwargs):
    if bed_floor is None:
        return LEGACY.erode(z, routing=routing, **kwargs)
    floor=np.asarray(bed_floor,float)
    if floor.shape!=z.shape or np.isnan(floor).any() or np.isposinf(floor).any():
        raise ValueError('Invalid registered lower bound')
    if not np.isfinite(floor).any():
        return LEGACY.erode(z, routing=routing, **kwargs)
    if routing!='d8' or kwargs.get('wrap_x',False) or kwargs.get('fill_mode','drain')!='drain':
        raise ValueError('Floor path currently supports unwrapped D8 drain only')
    if kwargs.get('params',{}).get('denude_sigma_px',0)!=0:
        raise ValueError('Final denudation has no floor contract')
    if kwargs.get('ceiling') is not None and np.any(np.asarray(kwargs['ceiling'])<floor):
        raise ValueError('Ceiling conflicts with lower bound')
    return _erode_floor(z, bed_floor=floor, **kwargs)

def _erode_floor(z, *, geom, protect, outlets, params=None, jitter=1.0, fill_mode="drain", wrap_x=False,
          required_connections=None, on_broken="raise",
          uplift=None, ceiling=None, acc_crit_km2=0.0, stop=None, track_mask=None, bed_floor=None):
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
    floor = np.asarray(bed_floor, np.float64)
    if floor.shape != z.shape or np.isnan(floor).any() or np.isposinf(floor).any(): raise ValueError("Invalid bed floor")
    if np.any(z64 < floor): raise ValueError("Initial terrain already below bed floor")
    floor = floor.ravel()
    prot = (np.asarray(protect).ravel() != 0)

    k_f, k_spatial = _as_field(p["K"], H, W, "K")
    kc_f, kc_spatial = _as_field(p["Kc"], H, W, "Kc")
    d_f, d_spatial = _as_field(p["D"], H, W, "D")
    k_f = k_f * p["illiriac_K_mult"] * jitter

    used_kernels = [fill_epsilon, steepest_receivers, accumulate_area,
                    route_sediment]  # Optional kernels below are explicit Python/NumPy; no false JIT claim.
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
        crit = acc_field if acc_field is not None else np.full(H*W, float(acc_crit_km2))
        _floor_step = FLOOR.incise(order, recv, z64.ravel(), acc, dist_m, prot, k_f,
                                   p["m_exp"], p["dt"], crit, floor, cell_area)
        eroded_vol = (z_before - z64.ravel()) * cell_area
        eroded = float(eroded_vol.sum())
        dep, exp_, trp, blk = route_sediment(
            order, recv, z64.ravel(), acc, cell_area, dist_m, prot, sinks,
            eroded_vol, kc_f, p["m_exp"], p["dep_frac"], p["S_dep"])
        _floor_step.update(FLOOR.diffuse(z64, prot, gyy, gxy, gyx, gxx, cell_area, d_f, p["Sc"], p["dt"], n_sub, floor))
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
                          seconds=round(te, 3), **_floor_step))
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
