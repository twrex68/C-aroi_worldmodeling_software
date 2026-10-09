"""Shared rasterization: a feature's (trunk/tributary) centreline+stations -> a per-pixel corridor weight field
(window-local), generalizing builder_P1/rasterize_control_design.py's rasterize_feature() to any number of
independent features (used here per-feature, not pasted into one shared canvas, since v7's --control contract
carries exactly one trunk_valley or tributary_valley feature per npz -- see ws_common / run_carves.py). Also
assigns each feature's floor_depth_m_below_local_upland from the REAL Stage D baseline's local-10km relief at the
feature's own mid-point, per the brief Sec(STEP1): 'scaled [PROPOSED] 50-70% of local 10-km relief at mid-trunk'.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage

import ws_common as C

DEPTH_SCALE = 0.6     # [PROPOSED] within the brief's stated 50-70% band
DEPTH_FLOOR_M = 60.0  # [PROPOSED] a minimum carve depth so a near-flat midpoint still yields a nonzero trough


def local_relief10(zD, geom: C.ETGeom):
    dy_mean, dx_mean = geom.mean_steps()
    step = 0.5 * (dy_mean + dx_mean)
    n10 = max(3, int(round(10.0 / step)) | 1)
    return ndimage.maximum_filter(zD, size=n10) - zD, step


def assign_floor_depths(design, zD, geom: C.ETGeom):
    """[PROPOSED, revised after a dry run]: a single scalar floor_depth applies to the WHOLE feature in v7's
    contract (one number, not a per-station profile), and v7 enforces a MONOTONE non-increasing floor walking
    downstream (plan Sec4.1c item 3). Sizing the depth off the MID-POINT's relief alone (the first draft) let an
    inland high-relief point's deep target get carried, via the monotone rule, all the way to the mouth -- at a
    real single-trunk test this cap-bound 66% of the trunk's dense points and produced a 603 m residual uphill
    step. 'Feasible by construction under control_rcap 0.7' instead means: take the LOW-PERCENTILE (p20,
    [PROPOSED], robust to single-pixel relief noise, more representative than a hard min) of local-10km relief
    SAMPLED ALONG THE WHOLE feature, not just its mid-point -- so 0.6x that is <= 0.7x the local cap almost
    everywhere along the feature by construction, and the monotone carry-forward from a locally-deeper reach can
    no longer force a shallower reach past its own cap. This necessarily gives a shallower, more uniform trough
    than a true per-station taper would (v7's contract has no per-station depth input); reported, not hidden."""
    relief10, step = local_relief10(zD, geom)
    H, W = zD.shape
    for feat in design["features"]:
        if feat["kind"] not in ("trunk_valley", "tributary_valley"):
            continue
        pts_local = [(p["y"], p["x"]) for p in feat["centreline_local"]]
        ys, xs, frac, total = C.densify_polyline(pts_local, geom, step_km=1.0)
        iy = np.clip(np.round(ys).astype(int), 0, H - 1); ix = np.clip(np.round(xs).astype(int), 0, W - 1)
        r_along = relief10[iy, ix]
        r_p20 = float(np.percentile(r_along, 20))
        r_mid = float(r_along[int(np.argmin(np.abs(frac - 0.5)))])
        depth = max(DEPTH_SCALE * r_p20, DEPTH_FLOOR_M)
        feat["floor_depth_m_below_local_upland"] = round(depth, 1)
        feat["floor_depth_note"] = (f"[PROPOSED] {DEPTH_SCALE:.0%} of the p20 (low-percentile, along the whole "
                                      f"feature) local-10km relief ({r_p20:.1f} m; mid-point relief was {r_mid:.1f} m) "
                                      f"floored at {DEPTH_FLOOR_M:.0f} m; relief computed exactly as "
                                      f"l3_glacial_v7.py computes its own relief10 (max_filter(zD,n10)-zD) over the "
                                      f"REAL Stage D baseline (builder_P1/outD_b), so the depth is feasible by "
                                      f"construction under --control-set control_rcap=0.7 along nearly the whole "
                                      f"feature (not just its mid-point) given v7's single-scalar-depth, monotone-"
                                      f"floor contract.")
    return design


def rasterize_feature_weight(pts_local, stations, geom: C.ETGeom, shape, pad_km=2.0):
    """Returns (weight_full) same shape as the window, float32 in [0,1], the raised-cosine corridor weight (as
    builder_P1's rasterize_feature, generalized to arbitrary window size / placed directly on the full canvas
    rather than a cropped sub-canvas -- simpler at this feature count, still cheap: one (h,w) float32 per call)."""
    H, W = shape
    ys, xs, frac, total = C.densify_polyline(pts_local, geom, step_km=0.5)
    st_frac = np.array([s["frac"] for s in stations]); st_w = np.array([s["width_km"] for s in stations])
    order = np.argsort(st_frac)
    # bounding box with padding
    max_half_w = 0.5 * float(st_w.max()) + pad_km
    y_min = max(0, int(np.floor(ys.min() - max_half_w)) - 2)
    y_max = min(H, int(np.ceil(ys.max() + max_half_w)) + 2)
    x_min = max(0, int(np.floor(xs.min() - max_half_w)) - 2)
    x_max = min(W, int(np.ceil(xs.max() + max_half_w)) + 2)
    weight = np.zeros((H, W), np.float32)
    if y_max <= y_min or x_max <= x_min:
        return weight
    Yg, Xg = np.meshgrid(np.arange(y_min, y_max), np.arange(x_min, x_max), indexing="ij")
    gxx_pix = geom.gxx(np.arange(y_min, y_max))[:, None]
    gyy_pix = geom.gyy(np.arange(y_min, y_max))[:, None]
    ny, nx = Yg.shape
    best_d = np.full((ny, nx), np.inf, np.float32)
    best_frac = np.zeros((ny, nx), np.float32)
    CH = 300
    for i0 in range(0, len(ys), CH):
        yc = ys[i0:i0 + CH]; xc = xs[i0:i0 + CH]; fc = frac[i0:i0 + CH]
        dy = (Yg[:, :, None] - yc[None, None, :]) * gyy_pix[:, :, None]
        dx = (Xg[:, :, None] - xc[None, None, :]) * gxx_pix[:, :, None]
        d = np.sqrt(dy * dy + dx * dx)
        idx = np.argmin(d, axis=2)
        dmin = np.take_along_axis(d, idx[:, :, None], axis=2)[:, :, 0]
        upd = dmin < best_d
        best_d = np.where(upd, dmin, best_d).astype(np.float32)
        best_frac = np.where(upd, fc[idx], best_frac).astype(np.float32)
    width = np.interp(best_frac, st_frac[order], st_w[order])
    halfw = width / 2.0
    w = np.where(best_d <= halfw, 0.5 * (1.0 + np.cos(np.pi * np.minimum(best_d / np.maximum(halfw, 1e-9), 1.0))), 0.0)
    weight[y_min:y_max, x_min:x_max] = w.astype(np.float32)
    return weight


def corridor_mask_from_weight(weight, pad_km, geom: C.ETGeom):
    """weight>0 footprint dilated by pad_km (physical), using the window-mean step for a single dilation radius
    (adequate for a 2 km pad at this resolution: mean step ~1.2-1.9 km -> 1-2 px)."""
    dy_mean, dx_mean = geom.mean_steps()
    step = min(dy_mean, dx_mean)
    iters = max(1, int(round(pad_km / step)))
    return ndimage.binary_dilation(weight > 1e-6, iterations=iters)
