#!/usr/bin/env python3
"""
l3_drainage_integrity_v1.py -- the DRAINAGE-INTEGRITY stage after Stage F (the author's fidelity specification, point 8:
"a network connected only after depression filling does not establish that the displayed terrain contains its river
valley"). The window QA of 2026-09-25 measured closed depressions on 12% of the record's land (inherited: L8 breached
679k cells to route pass 2), 11% after Stage D and 21% after Stage F.

    python l3_drainage_integrity_v1.py --slug lp --heights <Stage F npy> [--origin Y0 X0] --partition <dir>
        --field <Stage C dir> --out <new dir>

1. Outlets: the sea and drawn fjords, the sheet edge, and the L8 TERMINAL SINKS (rcv == -2: endorheic terminal lakes and
   the Riftlands aquifer terminals, R80). In a window run, each endorheic / Riftlands basin (L8 dest_kind 2 / 3) whose
   terminal lies outside the window gets its lowest cell as a stand-in sink (reported).
2. Tiny pits (a depression whose deepest point is <= PIT_FILL_M below its spill) are FILLED to the spill (noise, not
   landform).
3. Every other depression is BREACHED: flow is routed on the epsilon-filled surface, and every path is walked downstream
   (a compiled kernel, cells in descending conditioned height) lowering any rise so the raw surface falls monotonically
   (>= EPS_PER_KM per km) toward the outlet -- a notch through the barrier. Locked cells are never lowered: water, and
   the record protections (lakes, authored channels, passes, the Riftlands walls and rim, the R23-3 cliff arcs,
   craters). A cut deeper than MAX_CUT_M is capped and the depression left for review (named in the report).
4. The notches are WIDENED into valleys: every cell within the half-width w = clip(VW x depth, 1 cell, W_MAX_KM) of a
   notch is lowered toward the notch floor with a V profile (only lowering, never a locked cell), so a breach reads as a
   gorge or a valley, not a one-cell slot.
Outputs <slug>_elev_integrity.npy (the new raw terrain), <slug>_integrity_cut.npy (lowering, m), report.json, a plate.
"""
import argparse
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PIT_FILL_M, EPS_PER_KM, MAX_CUT_M, VW, W_MAX_KM = 3.0, 0.2, 150.0, 8.0, 6.0


@njit(cache=True)
def carve_paths(order_desc, recv, z, z0, locked, dist_m, eps_per_m, max_cut):
    n_cut = 0
    for i in range(order_desc.size):
        c = order_desc[i]
        r = recv[c]
        if r < 0 or locked[r]:
            continue
        lim = z[c] - eps_per_m * dist_m[c]
        if z[r] > lim:
            new = lim
            if z0[r] - new > max_cut:
                new = z0[r] - max_cut
            if new < z[r]:
                z[r] = new
                n_cut += 1
    return n_cut


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--heights", required=True)
    ap.add_argument("--origin", nargs=2, type=int, default=[0, 0])
    ap.add_argument("--partition", required=True)
    ap.add_argument("--field", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    t0 = time.perf_counter()
    z0 = np.load(a.heights).astype(np.float64)
    H, W = z0.shape
    y0w, x0w = a.origin
    sw = (slice(y0w, y0w + H), slice(x0w, x0w + W))
    P = np.load(RF / a.partition / f"{a.slug}_partition.npz")
    cls, lake_id = P["cls"][sw], P["lake_id"][sw]
    Hf, Wf = P["cls"].shape
    sea = np.isin(cls, (0, 1)); lake = (cls == 2) | (lake_id > 0); land = ~sea & ~lake
    h13 = RF / {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(a.slug, "heights_v13_20260920_v3")
    aux = np.load(h13 / f"{a.slug}_elev_v13_aux.npz")
    recprot = (aux["protect"][sw] & np.uint8(0xBF)) > 0            # record protections (the margin bit released, R91)
    Fld = np.load(Path(a.field) / f"{a.slug}_uplift_field.npz")
    locked = sea | lake | recprot | np.isin(cls, (3,))
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{a.slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
    lat = c0 + np.add.outer(cy * np.arange(y0w, y0w + H, dtype=np.float64), cx * np.arange(x0w, x0w + W, dtype=np.float64))
    geom = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
    del lat
    dy, dx = nt.mean_step_km()
    # 1 outlets and sanctioned sinks
    l8 = np.load(RF / f"l8_routing_20260924_v16_p2d_{a.slug}/{a.slug}_l8.npz", mmap_mode="r")
    rcvF = np.asarray(l8["rcv"])
    ys_, xs_ = np.mgrid[y0w:y0w + H, x0w:x0w + W]
    rc_w = rcvF[(ys_ * Wf + xs_).ravel()].reshape(H, W)
    del ys_, xs_
    dk_w = np.asarray(l8["dest_kind"][sw])
    sinks = (rc_w == -2) & land
    stand_in = 0
    windowed = (H, W) != (Hf, Wf)
    if windowed:
        for kind in (2, 3):
            lab_k, n_k = ndimage.label(land & (dk_w == kind), np.ones((3, 3), bool))
            for i, sl in enumerate(ndimage.find_objects(lab_k), 1):
                if sl is None:
                    continue
                m = lab_k[sl] == i
                if (sinks[sl] & m).any():
                    continue
                zz = np.where(m, z0[sl], np.inf)
                iy, ix = np.unravel_index(np.argmin(zz), zz.shape)
                sinks[sl[0].start + iy, sl[1].start + ix] = True
                stand_in += 1
    outlets = sea.copy(); outlets[0, :] = outlets[-1, :] = outlets[:, 0] = outlets[:, -1] = True
    outlets |= sinks
    gyy32 = np.ascontiguousarray(geom["gyy"], np.float32).ravel(); gxy32 = np.ascontiguousarray(geom["gxy"], np.float32).ravel()
    gyx32 = np.ascontiguousarray(geom["gyx"], np.float32).ravel(); gxx32 = np.ascontiguousarray(geom["gxx"], np.float32).ravel()
    area = np.asarray(geom["area_km2"], np.float64)

    def condition(zz):
        return np.asarray(E5.fill_epsilon(zz, np.ascontiguousarray(outlets), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)
    # 2 fill tiny pits
    zc = condition(z0)
    dep = zc - z0
    lab_d, n_d = ndimage.label((dep > 0.01) & land, np.ones((3, 3), bool))
    z = z0.copy()
    small_filled = 0
    if n_d:
        mxd = np.asarray(ndimage.maximum(dep, lab_d, np.arange(n_d + 1)))
        small = mxd <= PIT_FILL_M
        small[0] = False
        sm = small[lab_d] & ~locked
        z[sm] = zc[sm]
        small_filled = int(small[1:].sum())
    pre_n, pre_area = n_d, float(area[(dep > 0.5) & land].sum())
    # 3 breach along the routed paths
    zc = condition(z)
    recv, dist = E5.steepest_receivers(zc.ravel(), outlets.ravel(), gyy32, gxy32, gyx32, gxx32, H, W, False)
    order_desc = np.argsort(-zc.ravel(), kind="stable").astype(np.int64)
    zf = z.ravel().copy()
    n_cut = carve_paths(order_desc, np.asarray(recv).astype(np.int64), zf, z0.ravel(), locked.ravel(), np.asarray(dist, np.float64),
                        EPS_PER_KM / 1000.0, MAX_CUT_M)
    z = zf.reshape(H, W)
    notch = (z0 - z) > 1.0
    # 4 widen the notches into valleys
    widened = 0
    if notch.any():
        depth_n = np.where(notch, z0 - z, 0.0)
        dl, (iy, ix) = ndimage.distance_transform_edt(~notch, sampling=(dy, dx), return_indices=True)
        dn = depth_n[iy, ix]; fn = z[iy, ix]
        del iy, ix
        hw = np.clip(VW * dn / 1000.0, min(dy, dx), W_MAX_KM)
        t_ = dl / np.maximum(hw, 1e-6)
        prof = np.clip((t_ - 0.15) / 0.85, 0.0, 1.0) ** 1.2
        zw = fn + (z - fn) * prof
        wm = (t_ < 1.0) & ~notch & ~locked & land & (zw < z) & (z > fn)
        z = np.where(wm, zw, z)
        widened = int(wm.sum())
        del dl, dn, fn, hw, t_, prof, zw
    # residual depressions after the pass
    zc2 = condition(z)
    dep2 = zc2 - z
    res = (dep2 > 0.5) & land
    lab_r, n_r = ndimage.label(res, np.ones((3, 3), bool))
    worst = []
    if n_r:
        vol = ndimage.sum(dep2 * area * 1e6, lab_r, np.arange(1, n_r + 1))
        mxr = ndimage.maximum(dep2, lab_r, np.arange(1, n_r + 1))
        ar = ndimage.sum(area, lab_r, np.arange(1, n_r + 1))
        com = ndimage.center_of_mass(res, lab_r, np.arange(1, n_r + 1))
        for j in np.argsort(-np.asarray(vol))[:40]:
            worst.append(dict(y=int(com[j][0]) + y0w, x=int(com[j][1]) + x0w, area_km2=round(float(ar[j]), 1),
                              max_depth_m=round(float(mxr[j]), 1), volume_km3=round(float(vol[j]) / 1e9, 3)))
    cut = (z0 - z).astype(np.float32)
    dom_c = np.zeros((H, W), bool)
    rep = dict(producer=Path(__file__).name, slug=a.slug, date=str(date.today()), heights=a.heights, origin=[y0w, x0w],
               authority="the author's fidelity specification (2026-09-25), point 8", partition=a.partition,
               params=dict(pit_fill_m=PIT_FILL_M, eps_per_km=EPS_PER_KM, max_cut_m=MAX_CUT_M, valley_width_factor=VW, w_max_km=W_MAX_KM),
               outlets=dict(sea_px=int(sea.sum()), terminal_sinks=int((rc_w == -2).sum()), window_stand_in_sinks=stand_in),
               before=dict(depressions=int(pre_n), filled_km2=round(pre_area)),
               small_pits_filled=small_filled, cells_cut=int(n_cut), notch_px=int(notch.sum()), widened_px=widened,
               cut_m=dict(p50=round(float(np.median(cut[notch])), 1) if notch.any() else 0.0, p99=round(float(np.percentile(cut[notch], 99)), 1) if notch.any() else 0.0,
                          max=round(float(cut.max()), 1), volume_km3=round(float((cut * area * 1e6).sum()) / 1e9, 3)),
               after=dict(depressions=int(n_r), filled_km2=round(float(area[res].sum())), share_of_land=round(float(area[res].sum()) / max(float(area[land].sum()), 1e-9), 5),
                          worst=worst),
               locked_px=int(locked.sum()), locked_bitexact=bool(np.array_equal(z[locked], z0[locked])),
               seconds=round(time.perf_counter() - t0, 1))
    out.mkdir(parents=True)
    np.save(out / f"{a.slug}_elev_integrity.npy", z.astype(np.float32))
    np.save(out / f"{a.slug}_integrity_cut.npy", cut)
    (out / "integrity.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    f = max(1, int(np.ceil(max(H, W) / 1200)))
    c_ = cut[::f, ::f]
    gy_, gx_ = np.gradient(z[::f, ::f], dy * 1000 * f, dx * 1000 * f)
    s_ = np.clip((0.7071 + 0.7071 * (gx_ * 0.7071 + gy_ * 0.7071)) / np.sqrt(1 + gx_ ** 2 + gy_ ** 2), 0, 1)
    rgb = (np.stack([s_] * 3, -1) * 230).astype(np.uint8)
    rgb[(sea | lake)[::f, ::f]] = (150, 180, 215)
    cm = ndimage.maximum_filter(c_, size=2) > 1.0
    rgb[cm] = (230, 90, 30)
    rm = ndimage.maximum_filter(res[::f, ::f].astype(np.uint8), size=2).astype(bool)
    rgb[rm] = (200, 0, 200)
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    d.text((6, 6), f"drainage integrity {a.slug}: orange = breach cuts (valleys through barriers), magenta = residual depressions", fill=(255, 255, 0))
    im.save(out / f"{a.slug}_integrity_plate.png")
    print(json.dumps({k_: rep[k_] for k_ in ("before", "small_pits_filled", "cells_cut", "notch_px", "widened_px", "cut_m", "after", "locked_bitexact", "seconds")}, default=str)[:2500])


if __name__ == "__main__":
    main()
