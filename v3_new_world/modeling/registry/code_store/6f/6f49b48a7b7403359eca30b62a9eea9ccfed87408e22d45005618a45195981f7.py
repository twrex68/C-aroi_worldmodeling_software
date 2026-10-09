#!/usr/bin/env python3
"""
l3_plains_stage_v2.py -- v1 with a pre-relief floor at the intermontane value for plains inside mountain districts
(no long straight D8 channels on smooth mountain-district plains; R93-1).

l3_plains_stage_v1.py -- Stage F, the plains and floors stage on the FULL SHEET (architecture §F; ADQ-98 GO and the
author 2026-09-25: "build full sheet, include plains uplifts, cliffs, carving, and all"). The S11 carve pilot's pipeline
(l3_carve_windows_v5) ported from 2048-px windows to the whole native sheet, after Stages D (mountains) and E (glacial),
with the author's picks:
  ADQ-55  plains lever B = 3 (quiet-class pre-relief and trunk depth x B), the amplitude factor a = 1 (C2);
  ADQ-70  soft block-mean conservation, 25 m, for the plains only;
  ADQ-71  plains re-detailed from the v13 base (unprotected plain cells outside the R78-2 rim band and the Stage G
          feather band);
  ADQ-72  the Riftlands floor released and carved (LP; v5's wall ring / rim band / steep / crater / channel rules);
  ADQ-73  per-row defaults (carried through the district recipes);
  R82-3/4 pre-relief + multi-scale dissection, fans at mountain exits, valley floors, looping meanders with oxbows,
          LAKE BEDS as a separate render field, DELTAS at the large mouths (declared heuristics, no sediment budget).
The mountain sub-stage of the pilot (micro scale, S1 fabric, S5 ridge) is RETIRED (architecture §F): the mountain-stage
cells (Stage D domain) and the glacial pass's cells are HELD here, as are protected cells (cliffs R23-3, passes,
channels, the Riftlands walls, water). Drainage is routed over the whole sheet, so the mountains' rivers cross the plains.

    python l3_plains_stage_v1.py --slug lp --field <Stage C dir> --lem <Stage D dir> --glacial <Stage E dir> --out <new dir>
Outputs <slug>_elev_v17.npy, <slug>_lake_bed.npy (depth below the surface, m), <slug>_heights_v17.json, a sheet plate.
"""
import argparse
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_carve_families_v2 as FAM
import cearoi_channels_v1 as CH
import cearoi_districts_loader_v1 as DL
import cearoi_erosion_v6 as E5
import cearoi_f5_metrics_v1 as F5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_noise_v1 as NZ
import cearoi_operators_v1 as OPS
import cearoi_seeds_v1 as SS
import cearoi_sheet_geom_v2 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SEED = 20260918
BLOCK = 96
A_AMP = 1.0                 # ADQ-55: C2
PLAINS_B = 3.0              # ADQ-55: plains lever
CONSERVE_T_M = 25.0         # ADQ-70
SCALES = [("coarse", 4000.0, 0.55, 1.0), ("mid", 400.0, 0.30, 0.5), ("fine", 40.0, 0.15, 0.25)]
RIFT_FLOOR = dict(depth=40.0, prerelief=14.0, width=8.0, floor_frac=0.5, fabric=8.0, ridge=0.0)
EXTRA_DEPTH_CAP = {8: 120.0, 9: 120.0, 7: 0.0}          # v1: valleys / corridors inside ranges (declared)
EXTRA_PRERELIEF = {11: 1.0}                              # v1: margins beyond the R91 reach are plain-like
DELTA_Q = 5000.0            # m3/s: L8 river class 4+ (R82-4 "the large mouths")
DELTA_SLOPE = 0.12          # m per km across the delta plain
QUIET_CAP_MULT = 2.0        # quiet-class trunk depth cap after B = 2 x the partition cap (plains 180 m)
PRERELIEF_FLOOR_PX = [0]      # v2: count of floored cells (reported)
V13_FADE_PX = 12            # ~25 km: the plains meet the mountain stage at the record base level
CLS = dict(ocean=0, fjord=1, lake=2, channel=3, range=4, lone=5, hill=6, pass_authored=7, valley=8, pass_corridor=9,
           rift=10, margin=11, plain=12)


def blocks_to_px(blk, H, W):
    a = np.kron(blk, np.ones((BLOCK, BLOCK), blk.dtype))
    return np.pad(a, ((0, max(0, H - a.shape[0])), (0, max(0, W - a.shape[1]))), mode="edge")[:H, :W]


def smoothstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def network(z, geom, outlets, weights):
    H, W = z.shape
    gyy = np.ascontiguousarray(geom["gyy"], np.float32).ravel(); gxy = np.ascontiguousarray(geom["gxy"], np.float32).ravel()
    gyx = np.ascontiguousarray(geom["gyx"], np.float32).ravel(); gxx = np.ascontiguousarray(geom["gxx"], np.float32).ravel()
    area = np.ascontiguousarray(geom["area_km2"], np.float64).ravel()
    seeds = np.ascontiguousarray(outlets)
    zf = E5.fill_epsilon(z.astype(np.float64), seeds, 1e-4, np.ones(8, np.float64), False)
    recv, dist = E5.steepest_receivers(zf, seeds.ravel(), gyy, gxy, gyx, gxx, H, W, False)
    order = np.argsort(zf, kind="stable").astype(np.int32)
    acc = np.zeros(H * W, np.float64)
    E5.accumulate_area(order, recv, (area * weights.ravel()), acc)
    return zf, recv, np.asarray(dist), acc.reshape(H, W)


def recipe_fields(dist_px, cls, protect):
    H, W = cls.shape
    keys = ("depth", "prerelief", "width", "floor_frac")
    luts = {k: np.zeros(17, np.float32) for k in keys}
    mean_lut = np.zeros(17, bool)
    for code in range(17):
        r = FAM.recipe_for(code)
        for k in keys:
            luts[k][code] = float(r[k])
        mean_lut[code] = bool(r["meander"])
    fields = {k: ndimage.gaussian_filter(luts[k][dist_px], 24) for k in keys}
    meander = mean_lut[dist_px]
    capd = np.full((H, W), 1e9, np.float32)
    for c, v in {**FAM.PARTITION_DEPTH_CAP, **EXTRA_DEPTH_CAP}.items():
        capd[cls == c] = v
    fields["depth"] = np.minimum(fields["depth"], capd)
    rift = cls == CLS["rift"]
    for k in keys:
        fields[k] = np.where(rift, np.float32(RIFT_FLOOR[k]), fields[k]).astype(np.float32)
    meander = meander | rift
    pre_share = np.zeros((H, W), np.float32)
    for c, v in {**FAM.PARTITION_PRERELIEF, **EXTRA_PRERELIEF}.items():
        pre_share[cls == c] = v
    fields["prerelief"] = np.where(rift, fields["prerelief"], fields["prerelief"] * pre_share)
    # v2 (R93-1): plains / unreached margins in mountain districts get the intermontane pre-relief floor and may meander
    im_ = FAM.recipe_for(13)
    mtn_d_ = [c_ for c_ in range(1, 17) if float(FAM.recipe_for(c_)['prerelief']) == 0.0]   # mountain districts (recipe pre-relief 0)
    low_ = np.isin(cls, (11, 12)) & np.isin(dist_px, mtn_d_) & (fields['prerelief'] < float(im_['prerelief']))
    fields['prerelief'] = np.where(low_, np.float32(im_['prerelief']), fields['prerelief'])
    meander = meander | (low_ & bool(im_['meander']))
    PRERELIEF_FLOOR_PX[0] = int(low_.sum())
    qm = np.isin(cls, FAM.QUIET_CLS + (11,))
    fields["prerelief"] = np.where(qm, fields["prerelief"] * PLAINS_B, fields["prerelief"])
    fields["depth"] = np.where(qm, np.minimum(fields["depth"] * PLAINS_B, QUIET_CAP_MULT * capd), fields["depth"])
    quiet = qm & ~protect
    return fields, meander, quiet


def prerelief(z, amp_field, protect, water, step, *keys):
    H, W = z.shape
    scale_px = max(4.0, 120.0 / step)
    f = NZ.value_noise((H, W), scale_px, *keys, "prerelief", octaves=5, persistence=0.55)
    f = f - f.mean(); f = f / max(float(f.std()) * 2.5, 1e-9)
    d = ndimage.distance_transform_edt(~(protect | water))
    taper = np.clip(d / 6.0, 0.0, 1.0)
    dz = amp_field * f * taper
    dz[protect] = 0.0
    return (z.astype(np.float64) + dz).astype(np.float32), float(np.abs(dz).max())


def dissect(z, z_orig, acc, recv, depth_field, width_field, floor_frac, acc0, dshare, wshare, protect, land_floor, a):
    H, W = z.shape
    rel = acc / acc0
    chan = (rel >= 1.0) & ~protect
    if not chan.any():
        return z, chan, 0.0
    dch = depth_field * a * dshare * np.clip(rel ** 0.35, 0, 1)
    wch = np.maximum(1.0, width_field * wshare * np.clip(rel, 1, 64) ** 0.25)
    dist, (iy, ix) = ndimage.distance_transform_edt(~chan, return_indices=True)
    d_near = dch[iy, ix]; w_near = wch[iy, ix]; ff = floor_frac[iy, ix]
    del iy, ix
    t = np.clip(dist / np.maximum(w_near, 1e-6), 0, 1)
    prof = np.where(t < ff, 1.0, ((1.0 - t) / np.maximum(1.0 - ff, 1e-6)) ** 1.6)
    cut = np.where(dist <= w_near, d_near * prof, 0.0)
    del dist, t, prof, d_near, w_near, ff
    cut[protect] = 0.0
    z64 = z.astype(np.float64)
    out = z64 - cut
    out = np.where(land_floor & (out < 1.0), np.minimum(z64, 1.0), out)
    rr = recv.reshape(H, W); valid = rr >= 0
    flat = out.ravel()
    rz = np.where(valid.ravel(), flat[np.clip(rr.ravel(), 0, H * W - 1)], -1e9)
    lim = np.minimum(rz - 0.1, z64.ravel())
    m = (~protect.ravel()) & (flat < lim) & (cut.ravel() > 0)
    flat[m] = lim[m]
    out = np.minimum(flat.reshape(H, W), z_orig.astype(np.float64) + 1e-6)
    return out.astype(np.float32), chan, float(cut.max())


def fans(z, cls, mtn, acc, recv, protect, acc_mid, a, *keys):
    """Alluvial fans where a trunk leaves the mountain stage onto the plain: a declared lift <= 25 m x a at the apex."""
    H, W = z.shape
    rr = recv.ravel(); ok = rr >= 0
    donors = np.zeros(H * W, bool)
    src = np.nonzero(ok & mtn.ravel() & (acc.ravel() >= acc_mid))[0]
    donors[rr[src]] = True
    apex = donors.reshape(H, W) & (cls == CLS["plain"]) & ~protect
    ys, xs = np.nonzero(apex)
    if ys.size == 0:
        return z, 0
    rng = SS.rng(SEED, "stageF-fans", *keys)
    lift = np.zeros((H, W), np.float32)
    for y, x in zip(ys, xs):
        r = float(np.clip(8 + 4 * np.log2(max(acc[y, x] / acc_mid, 1.0)), 8, 40)) * float(rng.uniform(0.97, 1.03))
        h0 = 25.0 * a * float(rng.uniform(0.97, 1.03))
        ya, yb = max(0, int(y - r)), min(H, int(y + r + 1)); xa, xb = max(0, int(x - r)), min(W, int(x + r + 1))
        yy, xx = np.mgrid[ya:yb, xa:xb]
        d = np.hypot(yy - y, xx - x) / r
        f = np.where(d < 1, h0 * (1 - d) ** 2, 0.0).astype(np.float32)
        sub = lift[ya:yb, xa:xb]
        np.maximum(sub, f, out=sub)
    lift[protect | (cls != CLS["plain"])] = 0.0
    return (z.astype(np.float64) + lift).astype(np.float32), int(ys.size)


def meander_loops(z, chan_mid, cls, zf, recv, dist_m, protect, meander_ok, step, a, *keys):
    """Re-draw low-gradient plain trunks as looping courses with oxbows (R82-3); per-reach bounding boxes."""
    H, W = z.shape
    rr = recv.reshape(H, W)
    ok = rr >= 0
    zfl = zf.ravel()
    slope = np.zeros(H * W)
    o = ok.ravel()
    slope[o] = (zfl[o] - zfl[rr.ravel()[o]]) / np.maximum(dist_m.ravel()[o], 1.0)
    slope = slope.reshape(H, W)
    low = chan_mid & meander_ok & np.isin(cls, (CLS["plain"], CLS["rift"])) & (slope < 0.0008) & ~protect
    del slope
    lab, n = ndimage.label(low, np.ones((3, 3), bool))
    out = z.astype(np.float64)
    valid = ~protect & ~np.isin(cls, (0, 1, 2, 3))
    rng = SS.rng(SEED, "stageF-meander", *keys)
    reaches = []
    sizes = ndimage.sum(low, lab, range(1, n + 1)) if n else []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None or sizes[i - 1] < 60:
            continue
        pad = 30
        y0, y1 = max(0, sl[0].start - pad), min(H, sl[0].stop + pad); x0, x1 = max(0, sl[1].start - pad), min(W, sl[1].stop + pad)
        comp = lab[y0:y1, x0:x1] == i
        try:
            path = CH._farthest_pair_path(comp)
        except Exception:
            continue
        if path is None or len(path) < 12:
            continue
        path = np.asarray(path, np.float64)
        L = float(np.sum(np.hypot(*np.diff(path, axis=0).T)))
        width_px = max(1.0, 1.5 * a)
        corridor = float(np.clip(0.06 * L, 4.0, 18.0))
        so = out[y0:y1, x0:x1]; sv = valid[y0:y1, x0:x1]; sp = protect[y0:y1, x0:x1]
        hh, ww = so.shape
        course = CH.meander_course(path, SEED, (*keys, "reach", i), corridor, width_px, terrain=so, valid=sv, h=3.0, n_waves=7)
        yy = np.clip(np.rint(course[:, 0]).astype(int), 0, hh - 1); xx = np.clip(np.rint(course[:, 1]).astype(int), 0, ww - 1)
        prof = so[yy, xx] - (3.0 + 4.0 * a)
        prof = np.minimum.accumulate(prof) if so[yy[0], xx[0]] >= so[yy[-1], xx[-1]] else np.minimum.accumulate(prof[::-1])[::-1]
        okc = ~sp[yy, xx]
        np.minimum.at(so, (yy[okc], xx[okc]), prof[okc])
        cm = np.zeros((hh, ww), bool); cm[yy[okc], xx[okc]] = True
        wid = int(round(width_px - 1))
        if wid >= 1:
            dil = ndimage.binary_dilation(cm, iterations=wid)
            bank = dil & ~cm & ~sp
            _, (iy, ix) = ndimage.distance_transform_edt(~cm, return_indices=True)
            so[bank] = np.minimum(so[bank], so[iy, ix][bank] + 1.0)
        n_ox = int(rng.poisson(L * step / 60.0)) if len(yy) >= 12 else 0
        for _ in range(n_ox):
            k = int(rng.integers(3, len(yy) - 3))
            t = course[k + 2] - course[k - 2]; t = t / max(np.hypot(*t), 1e-9)
            nrm = np.array([-t[1], t[0]]) * (1 if rng.random() < 0.5 else -1)
            c = course[k] + nrm * corridor * 1.4
            r = corridor * 0.9
            ang0 = np.arctan2(-nrm[0], -nrm[1])
            for ang in np.linspace(ang0 - 1.2, ang0 + 1.2, int(6 * r)):
                py, px = int(round(c[0] + r * np.sin(ang))), int(round(c[1] + r * np.cos(ang)))
                if 0 <= py < hh and 0 <= px < ww and not sp[py, px] and sv[py, px]:
                    so[py, px] = so[py, px] - 2.0
        L2 = float(np.sum(np.hypot(*np.diff(course, axis=0).T)))
        reaches.append(dict(reach=i, px=int(comp.sum()), sinuosity_d8=round(L / max(float(np.hypot(*(path[-1] - path[0]))), 1.0), 3),
                            sinuosity_meandered=round(L2 / max(float(np.hypot(*(course[-1] - course[0]))), 1.0), 3), oxbows=n_ox))
    return out.astype(np.float32), reaches


def conserve_block_means(z, z0, protect, step, block_km=64.0):
    H, W = z.shape
    b = max(4, int(round(block_km / step)))
    hb, wb = -(-H // b), -(-W // b)
    dz = np.zeros((hb * b, wb * b)); cnt = np.zeros((hb * b, wb * b))
    dz[:H, :W] = np.where(protect, 0.0, z.astype(np.float64) - z0); cnt[:H, :W] = (~protect)
    S = dz.reshape(hb, b, wb, b).sum(axis=(1, 3)); C = cnt.reshape(hb, b, wb, b).sum(axis=(1, 3))
    del dz, cnt
    mean_b = np.where(C > 0, S / np.maximum(C, 1), 0.0)
    before = float(np.abs(mean_b).max())
    yy = (np.arange(H) + 0.5) / b - 0.5; xx = (np.arange(W) + 0.5) / b - 0.5
    out = z.astype(np.float64)
    free = ~protect
    for it in range(8):                                 # v1: iterate (the sigma-1 smoothing diluted isolated deficits)
        ex = np.sign(mean_b) * np.maximum(np.abs(mean_b) - CONSERVE_T_M, 0.0)
        if np.abs(ex).max() < 1.0:
            break
        for r0 in range(0, H, 512):                     # bilinear block-centre correction, row blocks
            Y, X = np.meshgrid(yy[r0:r0 + 512], xx, indexing="ij")
            corr = ndimage.map_coordinates(ex, [Y, X], order=1, mode="nearest")
            sub = out[r0:r0 + 512]; fr = free[r0:r0 + 512]
            sub[fr] -= corr[fr]
        dz = np.zeros((hb * b, wb * b)); dz[:H, :W] = np.where(protect, 0.0, out - z0)
        S = dz.reshape(hb, b, wb, b).sum(axis=(1, 3)); del dz
        mean_b = np.where(C > 0, S / np.maximum(C, 1), 0.0)
    return out.astype(np.float32), before


def lake_beds(lake_id, cls, valley_lake, terminal_lake, area_km2, *keys):
    H, W = cls.shape
    depth = np.zeros((H, W), np.float32)
    bodies = (lake_id > 0) | (cls == CLS["lake"])
    lab, n = ndimage.label(bodies)
    rng = SS.rng(SEED, "lake-beds", *keys)
    kinds = {"terminal": 0, "valley": 0, "open": 0}
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        m = lab[sl] == i
        A = float(area_km2[sl][m].sum())
        d = ndimage.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]
        R = max(float(d[m].max()), 1.0)
        bowl = np.clip(1.0 - ((R - d) / R) ** 2, 0.0, 1.0)
        if terminal_lake[sl][m].mean() > 0.5:
            dmax, bowl = 2.0, np.ones_like(bowl); kinds["terminal"] += 1
        elif valley_lake[sl][m].mean() > 0.5:
            dmax = min(20.0, 0.8 * np.sqrt(A)); kinds["valley"] += 1
        else:
            dmax = 0.8 * np.sqrt(A) * float(rng.uniform(0.97, 1.03)); kinds["open"] += 1
        sub = depth[sl]; sub[m] = (dmax * bowl)[m]
    return depth, n, kinds


def deltas(z, cls, lake_id, protect, Q, rclass, end_mask, step, dy, dx, *keys):
    """R82-4: deltas at the large mouths (L8 river class >= 4, Q >= 5,000 m3/s). The shoreline is the partition's (not
    moved): the land within R of the mouth is graded to a delta plain (water level + 0.5 m + 0.12 m/km), fading at R and
    never touching ground > 60 m above the plain (bluffs), with seeded distributaries cut to the water."""
    H, W = z.shape
    sea = np.isin(cls, (0, 1)); lake = (cls == 2) | (lake_id > 0); water = sea | lake
    near_w = ndimage.distance_transform_edt(~water) <= 3
    mouths_m = (rclass >= 4) & near_w & ~water & end_mask
    labd, n = ndimage.label(ndimage.binary_dilation(mouths_m, iterations=3), np.ones((3, 3), bool))
    lab = np.where(mouths_m, labd, 0)
    rng = SS.rng(SEED, "stageF-deltas", *keys)
    out = z.astype(np.float64)
    recs = []
    wd, (wy, wx) = ndimage.distance_transform_edt(~water, return_indices=True)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        m = lab[sl] == i
        ys, xs = np.nonzero(m); ys = ys + sl[0].start; xs = xs + sl[1].start
        q = Q[ys, xs]; j = int(np.argmax(q)); qm = float(q[j])
        if qm < DELTA_Q:
            continue
        my, mx = int(ys[j]), int(xs[j])
        ty, tx = int(wy[my, mx]), int(wx[my, mx])
        into_lake = bool(lake[ty, tx])
        zw = float(z[ty, tx]) if into_lake else 0.0
        R = float(np.clip(15.0 * (qm / DELTA_Q) ** 0.4, 10.0, 80.0)) * (0.6 if into_lake else 1.0)
        rp = int(np.ceil(R / min(dy, dx))) + 2
        ya, yb, xa, xb = max(0, my - rp), min(H, my + rp + 1), max(0, mx - rp), min(W, mx + rp + 1)
        YY, XX = np.mgrid[ya:yb, xa:xb]
        dkm = np.hypot((YY - ty) * dy, (XX - tx) * dx)
        sub = out[ya:yb, xa:xb]; sp = protect[ya:yb, xa:xb] | water[ya:yb, xa:xb]
        plane = zw + 0.5 + DELTA_SLOPE * dkm
        above = sub - plane
        w = smoothstep((R - dkm) / (0.35 * R)) * np.clip(1.0 - (above - 30.0) / 30.0, 0.0, 1.0)
        w[sp] = 0.0
        # keep only the lobe connected to the mouth through graded land
        lobe, _ = ndimage.label(w > 0.05)
        lid = lobe[my - ya, mx - xa]
        if lid == 0:
            continue
        w = np.where(lobe == lid, w, 0.0)
        sub -= w * np.maximum(above, 0.0)
        # distributaries: from an apex 0.7 R inland along the mouth->land axis
        land_c = np.array([np.average(YY[w > 0.5], weights=None) if (w > 0.5).any() else my,
                           np.average(XX[w > 0.5]) if (w > 0.5).any() else mx], np.float64)
        axis = np.array([land_c[0] - ty, land_c[1] - tx], np.float64); axis /= max(np.hypot(*axis), 1e-9)
        apex = np.array([ty, tx], np.float64) + axis * (0.7 * R / (0.5 * (dy + dx)))
        n_d = int(3 + np.clip(2 * np.log10(qm / DELTA_Q), 0, 3) + rng.integers(0, 3))
        depth_d = 2.0 + 2.0 * (qm / DELTA_Q) ** 0.2
        for _ in range(n_d):
            ang = np.arctan2(-axis[0], -axis[1]) + np.radians(rng.uniform(-55, 55))
            p = apex.copy()
            for _s in range(int(3 * R / min(dy, dx))):
                ang += np.radians(rng.normal(0, 12))
                p += np.array([np.sin(ang), np.cos(ang)])
                iy_, ix_ = int(round(p[0])), int(round(p[1]))
                if not (ya <= iy_ < yb and xa <= ix_ < xb):
                    break
                if water[iy_, ix_]:
                    break
                if not sp[iy_ - ya, ix_ - xa]:
                    sub[iy_ - ya, ix_ - xa] = min(sub[iy_ - ya, ix_ - xa], max(zw + 0.1, plane[iy_ - ya, ix_ - xa] - depth_d))
        recs.append(dict(y=my, x=mx, q_m3s=round(qm), into="lake" if into_lake else "sea", radius_km=round(R, 1),
                         graded_px=int((w > 0.05).sum()), distributaries=n_d))
    return out.astype(np.float32), recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--field", required=True)
    ap.add_argument("--lem", required=True)
    ap.add_argument("--glacial", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    slug, out = a.slug, Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    t0 = time.perf_counter()
    log = []

    def say(s):
        print(s, flush=True); log.append(f"{time.perf_counter() - t0:7.0f}s {s}")
    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")
    lemrep = json.loads((Path(a.lem) / "report.json").read_text(encoding="utf-8"))
    y0w, x0w, hw, ww = lemrep["window"]
    sw = (slice(y0w, y0w + hw), slice(x0w, x0w + ww))
    protC, outl = F["protect"][sw], F["outlets"][sw].copy()
    part = lemrep["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz")
    Hf, Wf = P["cls"].shape
    if (hw, ww) != (Hf, Wf):
        outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    cls, lake_id = P["cls"][sw], P["lake_id"][sw]
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[sw].astype(np.float32)
    dom = np.load(Path(a.lem) / f"{slug}_lem_domain.npy")
    zE = np.load(Path(a.glacial) / f"{slug}_glacial.npy").astype(np.float32)
    touched = np.load(Path(a.glacial) / f"{slug}_glacial_touched.npy")
    H, W = cls.shape
    h13 = RF / {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(slug, "heights_v13_20260920_v3")
    aux = np.load(h13 / f"{slug}_elev_v13_aux.npz")
    chan_mask = aux["chan_mask"][sw]; cliff = aux["cliff_arcs"][sw]
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cyl, cxl = nt.lat_affine()
    WH, WW = nt.world_shape
    lat = c0 + np.add.outer(cyl * np.arange(y0w, y0w + H, dtype=np.float64), cxl * np.arange(x0w, x0w + W, dtype=np.float64))
    geom = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
    del lat
    dy, dx = nt.mean_step_km(); step = float(0.5 * (dy + dx))
    # ---- the Riftlands floor release (LP; carve v5's rules on the full sheet)
    released = np.zeros((H, W), bool)
    rim_band = np.zeros((H, W), bool)
    if slug == "lp":
        cz = np.load(SG.canyon_path(), allow_pickle=False)
        cshape = tuple(int(v) for v in cz["shape"])
        canyon = np.unpackbits(cz["canyon"])[: cshape[0] * cshape[1]].reshape(cshape).astype(bool)[sw]
        crater = np.zeros((H, W), bool)
        for c in json.loads(SG.elev_path("lp").with_suffix(".json").read_text(encoding="utf-8"))["craters"]:
            a_, b_, c2, d_ = c["window"]
            a_, c2, b_, d_ = a_ - y0w, c2 - y0w, b_ - x0w, d_ - x0w
            crater[max(a_ - 6, 0):max(c2 + 7, 0), max(b_ - 6, 0):max(d_ + 7, 0)] = True
        wall_ring = canyon & ~ndimage.binary_erosion(canyon, iterations=8)
        z15 = np.load(RF / "heights_v15_20260921_v1/lp_elev_v15.npy", mmap_mode="r")
        z16 = np.load(SG.elev_path("lp"), mmap_mode="r")
        rim_band = np.asarray(z15[sw]) != np.asarray(z16[sw])
        gy_, gx_ = np.gradient(z_rec.astype(np.float64))
        steep = np.hypot(gy_, gx_) > (0.08 * 2000.0)
        del gy_, gx_
        released = (cls == CLS["rift"]) & protC & ~wall_ring & ~rim_band & ~steep & ~crater & ~chan_mask
        del canyon, wall_ring, steep
    protF = (protC & ~released) | dom | touched
    water = np.isin(cls, (0, 1, 2))
    say(f"held {int(protF.sum())} px (mountain stage {int(dom.sum())}, glacial {int(touched.sum())}); rift floor released {int(released.sum())}")
    # ---- plains from the v13 base (ADQ-71), outside the rim band and the Stage G feather band
    z13 = np.load(h13 / f"{slug}_elev_v13.npy")[sw].astype(np.float32)
    z_pre = np.load(SG.elev_path(slug), mmap_mode="r")
    feather_band = np.asarray(z_pre[sw]) != z_rec
    from_v13 = (cls == CLS["plain"]) & ~protF & ~rim_band & ~feather_band
    # the v13 re-detail fades to the record within V13_FADE_PX of the held mountain stage (the ranges grew on the record plains)
    wfade = np.clip(1.0 - ndimage.distance_transform_edt(~(dom | touched)) / V13_FADE_PX, 0.0, 1.0)
    zs = np.where(from_v13, z13 + (zE - z13) * wfade, zE).astype(np.float32)
    del wfade
    del z13, feather_band
    if released.any():
        m = released.astype(np.float64)
        num = ndimage.gaussian_filter(zs.astype(np.float64) * m, 3.0); den = ndimage.gaussian_filter(m, 3.0)
        zs = np.where(released, np.where(den > 1e-3, num / np.maximum(den, 1e-3), zs), zs).astype(np.float32)
        del num, den, m
    # ---- districts, runoff, recipes
    dist_px = blocks_to_px(DL.load_districts(slug, purpose="terrain")["district"].astype(np.uint8), Hf, Wf)[sw]
    l8 = np.load(RF / f"l8_routing_20260924_v16_p2d_{slug}/{slug}_l8.npz", mmap_mode="r")
    rf = np.asarray(l8["runoff_mm_yr"][sw], np.float64)
    rmean = max(float(np.nanmean(rf[~water])), 1e-6)
    weights = np.where(np.isnan(rf), 1.0, np.clip(rf / rmean, 0.1, 3.0))
    del rf
    fields, meander_ok, quiet = recipe_fields(dist_px, cls, protF)
    land_floor = ~(cls == CLS["rift"])
    outlets = outl.copy()
    if released.any():
        for c in json.loads(SG.elev_path("lp").with_suffix(".json").read_text(encoding="utf-8"))["craters"]:
            a_, b_, c2, d_ = c["window"]
            a_, c2, b_, d_ = a_ - y0w, c2 - y0w, b_ - x0w, d_ - x0w
            if c2 >= 0 and d_ >= 0 and a_ < H and b_ < W:
                outlets[max(a_, 0):c2 + 1, max(b_, 0):d_ + 1] = True
    keys = (slug, "stageF_v1")
    rep = dict(amplitude_a=A_AMP, plains_B=PLAINS_B)
    # 1 pre-relief (the plains uplift), quiet classes
    z1, pmax = prerelief(zs, fields["prerelief"] * A_AMP, protF, water, step, *keys)
    rep["prerelief_max_m"] = round(pmax, 1)
    say(f"pre-relief max {pmax:.1f} m")
    z = z1
    mtn = dom | touched
    cuts = []
    zf_mid = recv_mid = dist_mid = chan_mid = chan_fine = None
    for sname, acc0, dshare, wshare in SCALES:
        zf, recv, dist_m, acc = network(z, geom, outlets, weights)
        if sname == "fine":
            z, nf = fans(z, cls, mtn, acc, recv, protF, SCALES[1][1], A_AMP, *keys)
            rep["fans"] = nf
            zf, recv, dist_m, acc = network(z, geom, outlets, weights)
        z, chan, cmax = dissect(z, z1, acc, recv, fields["depth"], fields["width"], fields["floor_frac"], acc0, dshare, wshare,
                                protF, land_floor, A_AMP)
        cuts.append(dict(scale=sname, acc0_km2=acc0, channel_px=int(chan.sum()), max_cut_m=round(cmax, 1)))
        say(f"dissection {sname}: {int(chan.sum())} channel px, max cut {cmax:.1f} m")
        if sname == "mid":
            chan_mid = chan; zf_mid, recv_mid, dist_mid = zf, recv, dist_m
        if sname == "fine":
            chan_fine = chan
        del acc
    rep["dissection"] = cuts
    z, _ = OPS.op_floor(z, chan_fine, protF, 3.0, 8.0, 1.5, *keys)
    z, reaches = meander_loops(z, chan_mid, cls, zf_mid, recv_mid, dist_mid, protF, meander_ok, step, A_AMP, *keys)
    del zf_mid, recv_mid, dist_mid
    rep["meander_reaches"] = len(reaches)
    rep["sinuosity_meandered_p50"] = float(np.median([r["sinuosity_meandered"] for r in reaches])) if reaches else None
    rep["sinuosity_d8_p50"] = float(np.median([r["sinuosity_d8"] for r in reaches])) if reaches else None
    rep["oxbows"] = int(sum(r["oxbows"] for r in reaches))
    say(f"meanders: {len(reaches)} reaches, sinuosity p50 {rep['sinuosity_meandered_p50']}")
    z = np.where(land_floor & ~water & ~protF & (z < 0.5), np.maximum(z, np.minimum(zs, 0.5)), z).astype(np.float32)   # land floor
    # soft conservation of the plains' block means (ADQ-70) against the record
    z, bm_before = conserve_block_means(z, zE, protF, step)
    rep["block64_mean_dz_max_before_conservation_m"] = round(bm_before, 1)
    # deltas at the large mouths (after conservation: declared local lowlands)
    Q = np.nan_to_num(np.asarray(l8["Q_ann_m3s"][sw], np.float32), nan=0.0)
    rclass = np.asarray(l8["river_class"][sw])
    # river ends: class >= 4 cells whose L8 receiver is an outlet code (< 0) or now water (partition v17)
    fy, fx = np.nonzero(rclass >= 4)
    t_ = np.asarray(l8["rcv"])[np.ravel_multi_index((fy + y0w, fx + x0w), (Hf, Wf))]
    ty_, tx_ = np.divmod(np.maximum(t_, 0), Wf)
    ty_ -= y0w; tx_ -= x0w
    inside = (t_ >= 0) & (ty_ >= 0) & (ty_ < H) & (tx_ >= 0) & (tx_ < W)
    endm = t_ < 0
    endm[inside] |= water[ty_[inside], tx_[inside]]
    end_mask = np.zeros((H, W), bool); end_mask[fy[endm], fx[endm]] = True
    z, drec = deltas(z, cls, lake_id, protF, Q, rclass, end_mask, step, dy, dx, *keys)
    z = np.where(land_floor & ~water & ~protF & (z < 0.5), np.maximum(z, np.minimum(zs, 0.5)), z).astype(np.float32)
    del Q
    rep["deltas"] = drec
    say(f"deltas: {len(drec)}")
    # protection restore (bit-exact)
    z = z.astype(np.float32)
    z[protF] = zE[protF]
    # lake beds (separate render field)
    lb, n_lakes, kinds = lake_beds(lake_id, cls, np.asarray(l8["valley_lake"][sw]), np.asarray(l8["terminal_lake"][sw]),
                                   np.asarray(geom["area_km2"]), *keys)
    rep["lake_beds"] = dict(bodies=n_lakes, kinds=kinds, max_depth_m=round(float(lb.max()), 1))
    # ---- gates and measures
    dzr = z.astype(np.float64) - z_rec
    g = dict(protected_bitexact=bool(np.array_equal(z[protF], zE[protF])),
             record_protection_bitexact=bool(np.array_equal(z[protC & ~released], z_rec[protC & ~released])),
             chan_bed_bitexact=bool(np.array_equal(z[chan_mask], z_rec[chan_mask])),
             cliffs_bitexact=bool(np.array_equal(z[cliff], z_rec[cliff])),
             no_nan=bool(np.isfinite(z).all()),
             land_above_sea=bool((z[~water & ~(cls == CLS["rift"])] >= np.minimum(z_rec[~water & ~(cls == CLS["rift"])], 0.0) - 1e-3).all()))
    net, _ = F5.network_stats(z, geom, outlets, 40.0)
    g["outlet_connected"] = net["outlet_connected_frac"] >= 0.999
    rep["network_40km2"] = net
    qmask = quiet & ~protF
    rep["plains_band_relief_m"] = dict(record=F5.band_rms(z_rec, step, ((2, 6), (6, 15), (15, 40)), qmask),
                                       v17=F5.band_rms(z, step, ((2, 6), (6, 15), (15, 40)), qmask)) if qmask.sum() > 5000 else None
    bpx = max(4, int(round(64.0 / step)))
    bm = ndimage.uniform_filter(np.where(water, 0.0, dzr), bpx)
    qf = qmask.astype(np.float64)
    bq = ndimage.uniform_filter(np.where(qmask, dzr, 0.0), bpx) / np.maximum(ndimage.uniform_filter(qf, bpx), 1e-9)
    okb = qmask & (ndimage.uniform_filter(qf, bpx) > 0.25)
    rep["block64_mean_change_vs_record_m"] = dict(plains_only_absmax=round(float(np.abs(bq[okb]).max()), 1) if okb.any() else None,
                                                  plains_only_p99=round(float(np.percentile(np.abs(bq[okb]), 99)), 1) if okb.any() else None,
                                                  all_land_min=round(float(bm[~water].min()), 1), all_land_max=round(float(bm[~water].max()), 1))
    lifts = dzr[~protF & ~water]
    rep["plains_dz_vs_record_m"] = dict(max_lift=round(float(lifts.max()), 1), max_cut=round(float(-lifts.min()), 1)) if lifts.size else None
    # cliffs (R23-3): share of the sea coastline, drop to the sea
    sea = np.isin(cls, (0, 1))
    coast = ~sea & ndimage.binary_dilation(sea, np.ones((3, 3), bool))
    cc = coast & ndimage.binary_dilation(cliff, iterations=1)
    top = ndimage.maximum_filter(np.where(sea, -1e9, z), size=5)
    rep["cliffs_R23_3"] = dict(cliff_px=int(cliff.sum()), coast_px=int(coast.sum()), coastline_share=round(float(cc.sum() / max(coast.sum(), 1)), 4),
                               drop_m=dict(p10=round(float(np.percentile(top[cc], 10)), 1), p50=round(float(np.median(top[cc])), 1),
                                           p90=round(float(np.percentile(top[cc], 90)), 1)) if cc.any() else None)
    report = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()),
                  authority="ADQ-98 GO; the author 2026-09-25 ('build full sheet, include plains uplifts, cliffs, carving, and all'); "
                            "ADQ-55 B 3, ADQ-70/71/72/73 (R85); R82-3/4; architecture §F",
                  inputs=dict(field=Path(a.field).name, lem=Path(a.lem).name, glacial=Path(a.glacial).name, partition=part,
                              v13=h13.name, l8=f"l8_routing_20260924_v16_p2d_{slug}", districts="loader chain (terrain)"),
                  params=dict(prerelief_floor='intermontane recipe (v2)', prerelief_floored_px=PRERELIEF_FLOOR_PX[0], a=A_AMP, B=PLAINS_B, conserve_tolerance_m=CONSERVE_T_M, scales=SCALES, rift_floor=RIFT_FLOOR,
                              extra_depth_cap=EXTRA_DEPTH_CAP, extra_prerelief=EXTRA_PRERELIEF, delta_q_m3s=DELTA_Q,
                              delta_slope_m_per_km=DELTA_SLOPE, families="cearoi_carve_families_v2", seeds=list(keys),
                              retired="micro scale, S1 fabric, S5 ridge (architecture §F)"),
                  window=[y0w, x0w, hw, ww], held_px=int(protF.sum()), from_v13_px=int(from_v13.sum()), released_rift_floor_px=int(released.sum()),
                  stage=rep, gates=g, all_green=all(g.values()), log=log, seconds=round(time.perf_counter() - t0, 1),
                  meander_reach_list=reaches[:200])
    out.mkdir(parents=True)
    np.save(out / f"{slug}_elev_v17.npy", z)
    np.save(out / f"{slug}_lake_bed.npy", lb)
    (out / f"{slug}_heights_v17.json").write_text(json.dumps(report, indent=1, default=float), encoding="utf-8")
    f = max(1, int(np.ceil(max(H, W) / 1400)))
    def hs(zz, st):
        gy, gx = np.gradient(zz.astype(np.float64), st * 1000.0)
        a_, h_ = np.radians(315.0), np.radians(45.0)
        v = (np.sin(h_) + np.cos(h_) * (gx * np.cos(a_) - gy * np.sin(a_))) / np.sqrt(1 + gx ** 2 + gy ** 2)
        return (np.clip(v, 0, 1) * 255).astype(np.uint8)
    ims = []
    for zz in (z_rec, z):
        rgb = np.stack([hs(zz[::f, ::f], step * f)] * 3, -1); rgb[water[::f, ::f]] = (150, 180, 210); ims.append(rgb)
    cv = Image.new("RGB", (2 * ims[0].shape[1] + 10, ims[0].shape[0] + 40), (240, 240, 240)); d = ImageDraw.Draw(cv)
    d.text((6, 6), f"heights v17 {slug}: record (v17d) | v17 full build (D mountains + E glacial + F plains), fixed light 1/{f}; "
                   f"gates {'GREEN' if report['all_green'] else g}", fill=(10, 10, 10))
    cv.paste(Image.fromarray(ims[0]), (0, 40)); cv.paste(Image.fromarray(ims[1]), (ims[0].shape[1] + 10, 40))
    cv.save(out / f"{slug}_v17_sheet_plate.png")
    print(json.dumps(dict(gates=g, stage={k: v for k, v in rep.items() if k not in ("deltas",)}, deltas=len(drec),
                          cliffs=rep["cliffs_R23_3"], seconds=report["seconds"]), indent=0, default=float)[:3000])


if __name__ == "__main__":
    main()
