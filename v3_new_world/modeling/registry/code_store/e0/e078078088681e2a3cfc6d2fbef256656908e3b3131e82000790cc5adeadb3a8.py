#!/usr/bin/env python3
"""
l3_mountain_lem_v18.py -- v16 with --plateau-hill-base-fit (D27, third step): each plateau hill's grown relief is rescaled
about a per-cell base (the plateau level of the raise plus the plateau fit's change) to the stamp's authored relief, as
ordinary hills are rescaled about their start (R19). v17 (one base per component) is not carried: it dragged components
that span plateau and plain below their start. Default OFF = v16 bit-for-bit. Tile signature unchanged.

l3_mountain_lem_v16.py -- v14 with the D27 repair behind --plateau-hill-ceiling: the plateau hills (hill stamps lifted onto a
transient upland) take a ceiling lifted with their start, following the plateau fit, and the class-6 soft knee; the v12 code
lifted their start but left the R19 cap of the record, so the guard clamp held about half of their cells flat on it
(ET v4 19,109 cells, LP v5 32,564). Default OFF = v14 bit-for-bit. The tile signature is unchanged (v13/v14 tiles resume).
(v15, the unused "start above target" rule, is not carried.)

l3_mountain_lem_v14.py -- v13 with the one-summit rule applied to plateau lones too (LP v4 kept two twin-topped
plateau lones).

l3_mountain_lem_v13.py -- v12 with a SOFT CEILING (no flat summit mesas; --hard-ceiling = v12), the R99 INNER
GORGE of the canyon plateaus (--no-gorge = v12), and FAMILY ROUGHNESS v2 (--family-rough-v 2: start relief and
lithologic variation, no uplift variation; v1 = v12).

l3_mountain_lem_v12.py -- v11 with the TRANSIENT UPLAND MODE (R94/R95/R98 "raise, then carve"): upland cells start on
a raised pre-carve surface and are carved for their own time T by a time-compressed landscape model (no ring
scarps at lone footprints); --upland-mode grow = v11.

l3_mountain_lem_v11.py -- v10 with the group tiles run in parallel worker processes (--workers), atomic
checkpoints, and a rebuilt pool after a host crash (defect D8). The per-tile arithmetic is v10's.

l3_mountain_lem_v10.py -- v9 + the UPLAND REGIONS fit (R94 fjord coasts, R95 lone clusters, R98 islands: mean /
peak targets, soft knee), lone summits from Stage C v9 lone_target, and chunked checkpoints for long tiles.

l3_mountain_lem_v9.py -- v8 with the isotropic tiles resampled to the FINER axis (maximum native detail, R93-4;
--iso-mode coarse = v8) and --family-carve CODE:ACC:DMULT[:KMULT] overrides (the fjord calibration, R93-1).

l3_mountain_lem_v8.py -- v7 with lone identity enforced: secondary tops within 1 m of a lone's summit and > 5 km
from it are lowered to summit - 1 m (a twin-peaked Ela Tarem lone broke the one-summit gate).

l3_mountain_lem_v7.py -- v6 with the domain floor capped at the ceiling (a Riftlands hill at record -176 m was lifted to
+1 m above its -76 m cap on the LP sheet run, the one ceiling-gate failure of mountain_lem_20260925_v1_lp).

l3_mountain_lem_v6.py -- Stage D on the FULL SHEET (ADQ-98 GO; the author 2026-09-25: "build full sheet, include plains
uplifts, cliffs, carving, and all"). v5's physics (engine v6, per-type carving fields, balance stop, per-range linear
rescale to the envelope with the [0.2, 5] clip, ceilings, gates), with:

 1. THE LEM DOMAIN = the uplifted mountain-stage cells: range, lone, hill and the R91 margin classes (4, 5, 6, 11),
    unprotected, u > 0. Every other cell (plains, valleys, pass corridors, the Riftlands, cliffs, water) is HELD at its
    record height as the mountains' base level: the plains are Stage F's (ADQ-70/71: re-detailed from v13 with soft
    conservation), and the v5 sweep windows' free erosion of plains (60 Myr of stream power with no uplift) is not a
    plains model;
 2. GROUP TILING (exact under 1): the domain is split into groups, 8-connected after a GROUP_PX dilation, so distinct
    groups are > 2 GROUP_PX apart with only held ground between them and drain independently. A group whose bbox
    exceeds SMALL_PX runs in its own tile (bbox + BUFFER_PX of held ground; the tile border drains); smaller groups are
    bucketed per BUCKET_PX cell. Other groups' cells inside a tile are held; only the tile's own cells are written back.
    Each tile stops at ITS OWN balance (crest p99 growth < 0.1% per step over 10 steps; >= 20 steps). Tiles checkpoint
    to --work and a rerun resumes (the host is unstable: memory note host-tooling-pitfalls);
 3. the R91 margins (class 11) take the rescale factor of their nearest range component, about their own start; each
    HILL component (R19: variance on the local mean) is rescaled so its p99 meets its record p99, then the hill cap;
 4. gates and metrics on the full sheet as v5, plus the tile ledger;
 5. ISOTROPIC TILES: the native cell is up to ~2.4:1 at high latitude (LP north 0.93 x 2.25 km) and the channel network
    combs E-W on it; each tile whose aspect is >= ISO_MIN runs on a grid resampled E-W to its N-S cell length (the
    physical resolution is the coarser axis anyway) and returns by linear interpolation along x.

    python l3_mountain_lem_v6.py --slug lp --field <Stage C v6 dir> --out <new dir> [--work <dir>]
        --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 [--window Y0 X0 H W] [--tag name]
Outputs <slug>_lem.npy (full sheet), <slug>_lem_domain.npy (bool), report.json (+ tiles), plate PNG.
"""
import argparse
import json
import os
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import c1_dem_anchors_v1 as DA
import cearoi_erosion_v6 as E5
import cearoi_f5_metrics_v1 as F5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_noise_v1 as NZ

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
ANCH = RF / "dem_anchors_20260924_v1/anchors.json"
FAM_ANCHOR = {1: "alps", 8: "norway_fjords", 10: "himalaya_front", 11: "andes_central", 2: "appalachian_vr",
              3: "allegheny_plateau", 16: "basin_and_range", 4: "ethiopian_rift", 5: "colorado_plateau", 9: "maine_coast"}
BANDS = ((2, 6), (6, 15), (15, 40))
DOMAIN_CLS = (4, 5, 6, 11)
GROUP_PX = 4
BUFFER_PX = 24
SMALL_PX = 192
BUCKET_PX = 512
ISO_MIN = 1.25            # tiles whose cell aspect (N-S / E-W) is >= this run on an isotropic E-W-resampled grid
SUMMIT_BAND_M, SUMMIT_SEP_KM = 1.0, 5.0   # v8: lone identity
CHUNK_STEPS, CHUNK_MIN_CELLS = 50, 1500000   # v10: long tiles checkpoint every 50 steps
UPL_T_MYR = {1: 35.0, 2: 8.0, 3: 4.0, 4: 25.0}   # v12: transient carving time (fjord, lone cluster, island, canyon plateau); fjord 35 = the LP calibration against the Norway window
LONE_T_MIN_MYR = 20.0                      # v12: a lone standing on a plateau is carved for at least this long (its radial ravines; at 2 Myr it stayed a smooth dome)
FJ_E_COMP = 1.10                           # v12: fjord groups fit to 1.10 x the ruled mean: Stage E's troughs then lower the mean 8-12% (pf3 review), so the FINAL meets R94
FAM_ROUGH = {3: (40.0, 0.30), 5: (30.0, 0.25), 18: (30.0, 0.25)}   # v12: families without a directional fabric (dissected, plateau, volcanic): seeded start relief (m) and uplift variation, so the network does not freeze onto straight D8 lines (ET-R07 plate)
UPL_U_FRAC = 0.06                         # v12: rock uplift kept during the transient (fraction of Stage C's upland uplift)
UPL_Q0, UPL_QA = {1: 0.95, 2: 0.75}, 0.5  # v12: the pre-carve plateau sits Q0 of the way from the record to the ruled high points,
                                          #      +- QA x Stage C's local upland shape (coastal ramp, noise, stamp massifs)
UPL_ISL_PRE = 0.85                        # v12: island pre-carve high point / ruled peak
PASS_COL_FRAC = 0.9                        # v12: a released pass starts as a col at this fraction of the local plateau raise
STRATA_N, STRATA_RISE, STRATA_BLEND = 5, 0.35, 0.55   # v12: canyon-plateau benches (flat-lying strata): steps, riser share, blend
FJ_R_FAST_KM, FJ_R_SLOW_KM, FJ_BETA = 4.0, 40.0, 0.2   # v12: fjord plateau rise from its water: a steep coastal rise and a gentle
                                          #      regional dome, so every point drains toward its nearest water
FJ_NOISE = ((25.0, 0.25), (8.0, 0.012))    # v12: seeded plateau undulation: a 25 km distance warp and a light 8 km relief
FJ_WARP_BIG = (60.0, 0.30)                 # v12: a larger distance warp (km, amplitude) that gathers catchments; --fj-warp
UPL_BG_KM, LONE_BG_KM = 30.0, 10.0        # v12: local-mean scale of the upland shape; the plateau under a lone
CEIL_KNEE = {4: (600.0, 0.15), 11: (600.0, 0.15), 6: (60.0, 0.5)}   # v13: soft ceiling by class: (band max m, band share of the headroom)
GORGE_KW, GORGE_W = 4.4, (3.0, 10.0)      # v13: gorge half-width km per km of depth (Grand Canyon ~16 km rim to rim at 1.8 km); clip km
GORGE_KNOTS = ((0.0, 0.0), (0.10, 0.26), (0.40, 0.34), (0.52, 0.60), (0.72, 0.70), (0.84, 0.92), (1.0, 1.0))   # v13: wall profile (distance share, height share): inner gorge, platform, cliff, slope, cliff, rim
FAM_ROUGH2 = {3: (40.0, 0.0, 0.5), 5: (30.0, 0.0, 0.0), 18: (30.0, 0.0, 0.0)}   # v13: family roughness v2 (start m, uplift var, erodibility var)
HILL_CLIP = (0.002, 5.0)   # hills: the free relief runs 5-20x the authored hill relief (scratch test); linear, exact for n = 1


def hs_fixed(z, step_km, exag=1.0):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0 / exag)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return (np.clip(s, 0, 1) * 255).astype(np.uint8)


def make_tiles(dom, H, W):
    """Groups -> tiles. Returns (lab, tile_of_group, tiles[list of dict(bbox, groups)])."""
    near = ndimage.distance_transform_edt(~dom) <= GROUP_PX
    lab, n = ndimage.label(near, np.ones((3, 3), bool))
    lab = np.where(dom, lab, 0).astype(np.int32)
    objs = ndimage.find_objects(lab)
    tiles, buckets = [], {}
    tile_of_group = np.full(n + 1, -1, np.int32)
    for g, sl in enumerate(objs, 1):
        if sl is None:
            continue
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if (y1 - y0) > SMALL_PX or (x1 - x0) > SMALL_PX:
            tiles.append(dict(bbox=[y0, y1, x0, x1], groups=[g]))
        else:
            key = ((y0 + y1) // 2 // BUCKET_PX, (x0 + x1) // 2 // BUCKET_PX)
            b = buckets.setdefault(key, dict(bbox=[y0, y1, x0, x1], groups=[]))
            b["groups"].append(g)
            b["bbox"] = [min(b["bbox"][0], y0), max(b["bbox"][1], y1), min(b["bbox"][2], x0), max(b["bbox"][3], x1)]
    tiles += [buckets[k] for k in sorted(buckets)]
    for t, tl in enumerate(tiles):
        y0, y1, x0, x1 = tl["bbox"]
        tl["bbox"] = [max(0, y0 - BUFFER_PX), min(H, y1 + BUFFER_PX), max(0, x0 - BUFFER_PX), min(W, x1 + BUFFER_PX)]
        tile_of_group[tl["groups"]] = t
    return lab, tile_of_group, tiles


def _savez_atomic(path, **kw):
    '''v11: write to a temporary name, then rename (a crash cannot leave a half-written checkpoint).'''
    tmp = path.with_name(path.stem + '_tmp.npz')
    np.savez(tmp, **kw)
    os.replace(tmp, path)


def _grow(z_in, geom_, prot_, outl_, K_, D_, U_, acc_, track_, part_path, sig, max_steps, dt, no_stop=False):
    '''v10: engine run; big tiles in CHUNK_STEPS chunks with a partial checkpoint after each chunk.'''
    hist_ = []; done = 0; zc = z_in; stopped = None; rep_ = None
    if part_path.exists():
        try:
            pp = np.load(part_path)
            if str(pp['sig']) == sig and pp['z'].shape == z_in.shape:
                zc = pp['z']; done = int(pp['done']); hist_ = [float(v_) for v_ in pp['hist']]
        except Exception:
            zc = z_in; done = 0; hist_ = []
    chunk = CHUNK_STEPS if z_in.size >= CHUNK_MIN_CELLS else max_steps
    while done < max_steps:
        n_ = min(chunk, max_steps - done)
        flag = [False]

        def stop_(s, zz_, rec_, base=done):
            hist_.append(rec_.get('crest_p99_m', 0.0))
            if base + s < 20:
                return False
            g_ = (hist_[-1] - hist_[-11]) / max(abs(hist_[-11]), 1.0) / 10.0
            if g_ < 1e-3:
                flag[0] = True
                return True
            return False
        zc, rep_ = E5.erode(zc, geom=geom_, protect=prot_, outlets=outl_, params=dict(K=K_, D=D_, n_steps=n_, dt=dt),
                            fill_mode='drain', uplift=U_, acc_crit_km2=acc_, stop=None if no_stop else stop_, track_mask=track_)
        done += int(rep_.get('lem', {}).get('steps_run') or n_)
        if flag[0]:
            stopped = done
            break
        if chunk < max_steps and done < max_steps:
            _savez_atomic(part_path, z=zc, done=done, hist=np.array(hist_), sig=sig)
    rep_ = dict(rep_ or {}); rep_['lem'] = dict(steps_run=done, stopped_at=stopped)
    rep_.setdefault('seconds_warm_step', None)
    if part_path.exists():
        part_path.unlink()
    return zc, rep_


def _tile_job(job):
    '''v11: one group tile (v10's loop body): isotropic resample, engine run, return to the native grid, checkpoint.'''
    ts = time.perf_counter()
    ti = job['ti']; y0, y1, x0, x1 = job['bbox']; y0w, x0w = job['origin']
    c0, cy, cx = job['lat_affine']; J = job['J']; dlat_km, dlon_km = job['dl']
    zs_t, km_t, dmf_t, u_t, accf_t, own, outl_t, cls_t = (job[k] for k in ('zs', 'km', 'dmf', 'u', 'accf', 'own', 'outl', 'cls'))
    kalp, Dd, u0, acc_scale, dt, max_steps, iso_mode, sig = (job[k] for k in ('kalp', 'D', 'u0', 'acc_scale', 'dt', 'max_steps', 'iso_mode', 'sig'))
    no_stop = bool(job.get('no_stop', False))
    max_steps = int(job.get('n_steps', max_steps)); us_ = float(job.get('upl_scale', 1.0))
    if us_ != 1.0 and job.get('ulm') is not None:
        ulm_ = job['ulm']
        km_t = np.where(ulm_, km_t * us_, km_t); dmf_t = np.where(ulm_, dmf_t * us_, dmf_t); u_t = np.where(ulm_, u_t * us_, u_t)
    work = Path(job['work']); ck = work / f'tile_{ti:04d}.npz'; part = work / f'tile_{ti:04d}_part.npz'
    lat = c0 + np.add.outer(cy * np.arange(y0 + y0w, y1 + y0w, dtype=np.float64), cx * np.arange(x0 + x0w, x1 + x0w, dtype=np.float64))
    geom = E5.geom_from_affine(J, dlat_km, dlon_km, lat)
    pt = ~own
    ot = outl_t.copy(); ot[0, :] = ot[-1, :] = ot[:, 0] = ot[:, -1] = True
    ot &= ~own | np.isin(cls_t, (0, 1, 2))
    if job.get('trunk') is not None:
        ot |= job['trunk'] & ~own             # v12: the canyon trunk river is base level for the plateau (antecedent)
    if not ot.any():
        ot[0, 0] = True
    len_y = float(np.median(np.hypot(geom['gyy'], geom['gxy']))); len_x = float(np.median(np.hypot(geom['gyx'], geom['gxx'])))
    fiso = len_y / max(len_x, 1e-9)
    Ht, Wt = own.shape
    if fiso >= ISO_MIN and Ht >= 16 and iso_mode == 'fine':
        Hc = max(8, int(round(Ht * fiso))); fy = Hc / Ht
        yc_n = (np.arange(Hc) + 0.5) / fy - 0.5
        r0 = np.clip(np.floor(yc_n).astype(int), 0, Ht - 1); r1 = np.clip(r0 + 1, 0, Ht - 1); wr = np.clip(yc_n - r0, 0, 1)[:, None]
        rnn = np.clip(np.rint(yc_n).astype(int), 0, Ht - 1)

        def up(arr):
            b = np.asarray(arr, np.float64)
            return b[r0] * (1 - wr) + b[r1] * wr
        own_c = own[rnn]
        ot_c = ot[rnn].copy(); ot_c[0, :] = ot_c[-1, :] = ot_c[:, 0] = ot_c[:, -1] = True
        ot_c &= ~own_c | np.isin(cls_t[rnn], (0, 1, 2))
        zs_c = np.where(own_c, up(zs_t), zs_t[rnn]).astype(np.float32)
        lat_c = c0 + np.add.outer(cy * (yc_n + y0 + y0w), cx * np.arange(x0 + x0w, x1 + x0w, dtype=np.float64))
        g_c = E5.geom_from_affine(J, dlat_km, dlon_km, lat_c)
        geom_c = dict(gyy=np.ascontiguousarray(g_c['gyy'] / fy), gxy=np.ascontiguousarray(g_c['gxy'] / fy),
                      gyx=np.ascontiguousarray(g_c['gyx']), gxx=np.ascontiguousarray(g_c['gxx']),
                      area_km2=np.ascontiguousarray(np.asarray(g_c['area_km2']) / fy))
        ztc, rep = _grow(zs_c, geom_c, (~own_c).astype(np.uint8), ot_c, kalp * up(km_t), Dd * up(dmf_t),
                         u0 * np.where(own_c, up(u_t), 0.0), acc_scale * up(accf_t), own_c, part, sig, max_steps, dt, no_stop)
        yn_c = (np.arange(Ht) + 0.5) * fy - 0.5
        q0 = np.clip(np.floor(yn_c).astype(int), 0, Hc - 1); q1 = np.clip(q0 + 1, 0, Hc - 1); vq = np.clip(yn_c - q0, 0, 1)[:, None]
        zb = ndimage.gaussian_filter1d(ztc.astype(np.float64), 0.5 * fy, axis=0, mode='nearest')
        zt = (zb[q0] * (1 - vq) + zb[q1] * vq).astype(np.float32)
    elif fiso >= ISO_MIN and Wt >= 16:
        Wc = max(8, int(round(Wt / fiso))); fx = Wc / Wt
        xc_n = (np.arange(Wc) + 0.5) / fx - 0.5
        i0 = np.clip(np.floor(xc_n).astype(int), 0, Wt - 1); i1 = np.clip(i0 + 1, 0, Wt - 1); wgt = np.clip(xc_n - i0, 0, 1)
        inn = np.clip(np.rint(xc_n).astype(int), 0, Wt - 1)

        def dn(arr):
            b = ndimage.gaussian_filter1d(np.asarray(arr, np.float64), 0.5 * (1.0 / fx), axis=1, mode='nearest')
            return b[:, i0] * (1 - wgt) + b[:, i1] * wgt
        own_c = own[:, inn]
        ot_c = ot[:, inn].copy(); ot_c[0, :] = ot_c[-1, :] = ot_c[:, 0] = ot_c[:, -1] = True
        ot_c &= ~own_c | np.isin(cls_t[:, inn], (0, 1, 2))
        zs_c = np.where(own_c, dn(zs_t), zs_t[:, inn]).astype(np.float32)
        geom_c = dict(gyy=np.ascontiguousarray(geom['gyy'][:, inn]), gxy=np.ascontiguousarray(geom['gxy'][:, inn]),
                      gyx=np.ascontiguousarray(geom['gyx'][:, inn] / fx), gxx=np.ascontiguousarray(geom['gxx'][:, inn] / fx),
                      area_km2=np.ascontiguousarray(np.asarray(geom['area_km2'])[:, inn] / fx))
        ztc, rep = _grow(zs_c, geom_c, (~own_c).astype(np.uint8), ot_c, kalp * dn(km_t), Dd * dn(dmf_t),
                         u0 * np.where(own_c, dn(u_t), 0.0), acc_scale * dn(accf_t), own_c, part, sig, max_steps, dt, no_stop)
        xn_c = (np.arange(Wt) + 0.5) * fx - 0.5
        j0 = np.clip(np.floor(xn_c).astype(int), 0, Wc - 1); j1 = np.clip(j0 + 1, 0, Wc - 1); v = np.clip(xn_c - j0, 0, 1)
        ztc = ztc.astype(np.float64)
        zt = (ztc[:, j0] * (1 - v) + ztc[:, j1] * v).astype(np.float32)
    else:
        zt, rep = _grow(zs_t, geom, pt.astype(np.uint8), ot, kalp * km_t.astype(np.float64), (Dd * dmf_t).astype(np.float64),
                        u0 * u_t.astype(np.float64), (acc_scale * accf_t).astype(np.float64), own, part, sig, max_steps, dt, no_stop)
        fiso = 1.0 if fiso < ISO_MIN else fiso
    L = rep.get('lem', {})
    meta = dict(tile=ti, bbox=[int(v) for v in (y0 + y0w, y1 + y0w, x0 + x0w, x1 + x0w)], groups=job['n_groups'],
                own_px=int(own.sum()), tile_px=int(own.size), steps=L.get('steps_run'), stopped_at=L.get('stopped_at'),
                sig=sig, no_stop=no_stop, iso_factor=round(fiso, 3), iso_mode=iso_mode, resampled=bool(fiso >= ISO_MIN and min(Ht, Wt) >= 16),
                seconds=round(time.perf_counter() - ts, 1), warm_step=rep['seconds_warm_step'], pid=os.getpid())
    _savez_atomic(ck, z=zt, bbox=np.array([y0, y1, x0, x1]), meta=json.dumps(meta))
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--field", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", default=None)
    ap.add_argument("--window", nargs=4, type=int, default=None)
    ap.add_argument("--kalp", type=float, default=1.25e-3)
    ap.add_argument("--u0", type=float, default=6e-4)
    ap.add_argument("--acc-scale", type=float, default=1.0)
    ap.add_argument("--D", type=float, default=0.3)
    ap.add_argument("--dt", type=float, default=1e5)
    ap.add_argument("--max-steps", type=int, default=600)
    ap.add_argument("--tag", default="")
    ap.add_argument("--iso-mode", choices=("fine", "coarse"), default="fine")
    ap.add_argument("--workers", type=int, default=6, help="v11: parallel tile processes (1 = sequential)")
    ap.add_argument("--upland-mode", choices=("transient", "grow"), default="transient", help="v12: raise-then-carve uplands (grow = v11)")
    ap.add_argument("--upl-t", default="", help="v12: carving time override, e.g. 1:4,2:2,3:2 (Myr by upland type)")
    ap.add_argument("--upland-steps", type=int, default=0, help="v12: steps for tiles >= 90% upland (0 = max-steps); their upland clock is rescaled so T holds")
    ap.add_argument("--fj-warp", default="", help="v12: the large fjord-plateau distance warp KM:AMP (default off)")
    ap.add_argument("--family-rough", action="store_true", help="v12: seeded start relief for the dissected / plateau / volcanic families")
    ap.add_argument("--family-carve", nargs="*", default=[], help="CODE:ACC:DMULT[:KMULT]")
    ap.add_argument("--hard-ceiling", action="store_true", help="v13 null path: clamp at the ceiling (v12; flat summit mesas)")
    ap.add_argument("--plateau-hill-ceiling", action="store_true", help="v16 (D27): lift the plateau hills' ceiling with their start, follow the plateau fit, soft knee (off = v14)")
    ap.add_argument("--plateau-hill-base-fit", action="store_true", help="v18 (D27): rescale the plateau hills' grown relief about their per-cell plateau base to the authored hill relief (off = v16)")
    ap.add_argument("--no-gorge", action="store_true", help="v13 null path: no inner gorge on the canyon trunks (v12)")
    ap.add_argument("--family-rough-v", type=int, default=1, choices=(1, 2), help="v13: family roughness version (1 = v12; 2 = no uplift variation, lithologic variation)")
    a = ap.parse_args()
    slug, out = a.slug, Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    work = Path(a.work) if a.work else out.parent / f"_work_{out.name}"
    work.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")
    Hf, Wf = F["u_shape"].shape
    if a.window:
        y0w, x0w, h, w = a.window
        y1w, x1w = min(Hf, y0w + h), min(Wf, x0w + w)
    else:
        y0w, x0w, y1w, x1w = 0, 0, Hf, Wf
    sw = (slice(y0w, y1w), slice(x0w, x1w))
    u = F["u_shape"][sw]; km = F["k_mult"][sw]
    zs = F["z_start"][sw].astype(np.float32); ceil = F["ceiling"][sw].astype(np.float64)
    fam = F["family"][sw]; prot = F["protect"][sw].copy(); outl = F["outlets"][sw].copy()
    accf = F["acc_crit_km2"][sw]; dmf = F["d_mult"][sw]
    upl = F["upl_type"][sw] if "upl_type" in F.files else None                      # v10: Stage C v9 upland regions
    ugrp = F["upl_group"][sw] if upl is not None else None
    umean = F["upl_mean"][sw] if upl is not None else None
    upeak = F["upl_peak"][sw] if upl is not None else None
    ltgt = F["lone_target"][sw] if "lone_target" in F.files else None
    pcol = F["pass_col"][sw] if "pass_col" in F.files else None             # v12: Stage C v10 passes released as plateau cols
    ctrunk = F["canyon_trunk"][sw] if "canyon_trunk" in F.files else None    # v12: Stage C v11 canyon trunks (base level)
    cbase = F["canyon_base"][sw] if "canyon_base" in F.files else None
    chgt = F["canyon_h"][sw] if "canyon_h" in F.files else None
    H, W = u.shape
    if a.window:
        outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    table = json.loads((Path(a.field) / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
    part = table["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls = P["cls"][sw]
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[sw].astype(np.float32)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine()
    WH, WW = nt.world_shape
    J = nt.jacobian()
    dlat_km, dlon_km = (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG
    step = float(np.mean(nt.mean_step_km()))
    extra = F["lem_extra"][sw] if "lem_extra" in F.files else np.zeros_like(prot)   # Stage C v6: enclosed plain holes (R91)
    dom = ~prot & (u > 0) & (np.isin(cls, DOMAIN_CLS) | extra)
    fam_over = []
    if a.family_carve:
        accf = accf.astype(np.float32).copy(); dmf = dmf.astype(np.float32).copy(); km = km.astype(np.float32).copy()
        for spec in a.family_carve:
            parts = [float(v) for v in spec.split(':')]
            code_, acc_, dm_ = int(parts[0]), parts[1], parts[2]
            kmul_ = parts[3] if len(parts) > 3 else 1.0
            sel_ = dom & (fam == code_) & np.isin(cls, (4, 5))
            accf[sel_] = acc_; dmf[sel_] = dm_; km[sel_] = km[sel_] * kmul_
            fam_over.append(dict(family=code_, acc_crit_km2=acc_, d_mult=dm_, k_scale=kmul_, px=int(sel_.sum())))
        print('family-carve overrides:', fam_over, flush=True)
    # ---- v12: TRANSIENT UPLANDS (R94/R95/R98: raise the surface, then carve into it) ------------------------------------
    upl_tr = None; tr_report = None; zs_fit = None; lab_l0 = None; plateau_lones = None; canyon_rep = None
    phc_hills = None; phc_rep = None    # v16 (D27): the plateau hills whose ceiling was lifted
    phc_bgp = None; phc_efs = None      # v18 (D27): the per-cell base of the plateau hills (raise level + plateau fit change)
    if upl is not None and a.upland_mode == 'transient':
        u = np.array(u, np.float32); km = np.array(km, np.float32); dmf = np.array(dmf, np.float32)
        UM = dom & (upl > 0)
        upl_tr = UM
        if UM.any():
            T_run = a.max_steps * a.dt / 1e6
            zs0 = zs.copy(); zs_fit = zs0             # the fit scales about the RECORD start (the raise is part of the landscape)
            sg_ = max(1.0, UPL_BG_KM / step)
            den_ = ndimage.gaussian_filter(UM.astype(np.float32), sg_)
            ubar = ndimage.gaussian_filter(np.where(UM, u, 0.0).astype(np.float32), sg_) / np.maximum(den_, 1e-6)
            shape_ = u / np.maximum(ubar, 1e-6)
            pre = zs.copy()
            T_my = dict(UPL_T_MYR)
            for kv_ in [q_ for q_ in a.upl_t.split(',') if q_]:
                k_, v_ = kv_.split(':'); T_my[int(k_)] = float(v_)
            m1 = UM & (upl == 1)
            if m1.any():
                # fjord plateau: a steep rise from the nearest water (fjords, sea, lakes) and a gentle regional dome, with
                # seeded undulation on the full sheet grid (window runs see the same noise) and the drawn stamps as massifs
                wat_ = np.isin(cls, (0, 1, 2))
                _, (wy_, wx_) = ndimage.distance_transform_edt(~wat_, return_indices=True)
                lat_r = c0 + cy * (np.arange(H) + y0w) + cx * (x0w + W / 2.0)
                g_r = E5.geom_from_affine(J, dlat_km, dlon_km, lat_r[:, None])
                sy_ = np.hypot(np.asarray(g_r['gyy'], np.float64), np.asarray(g_r['gxy'], np.float64))[:, 0]
                sx_ = np.hypot(np.asarray(g_r['gyx'], np.float64), np.asarray(g_r['gxx'], np.float64))[:, 0]
                Yr = np.arange(H)[:, None]
                dw_ = np.hypot((Yr - wy_) * sy_[:, None], (np.arange(W)[None, :] - wx_) * sx_[:, None])
                del wy_, wx_
                nzs_ = []
                for sc_km, amp in FJ_NOISE:
                    f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_km / step), slug, 'lem_v12', 'fjord_plateau', int(sc_km), octaves=3)[sw].astype(np.float32)
                    nzs_.append(amp * np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5))
                wbig_ = FJ_WARP_BIG if not a.fj_warp else tuple(float(v_) for v_ in a.fj_warp.split(':'))
                if wbig_[1] > 0:
                    fb_ = NZ.value_noise((Hf, Wf), max(2.0, wbig_[0] / step), slug, 'lem_v12', 'fjord_plateau_big', int(wbig_[0]), octaves=2)[sw].astype(np.float32)
                    nzs_[0] = nzs_[0] + wbig_[1] * np.clip((fb_ - fb_.mean()) / max(float(fb_.std()), 1e-9), -2.5, 2.5)
                    del fb_
                dw_ = dw_ * np.maximum(1.0 + nzs_[0], 0.2)     # the warps bend the distance (a monotone-safe undulation)
                rr_ = (1 - FJ_BETA) * (1 - np.exp(-dw_ / FJ_R_FAST_KM)) + FJ_BETA * (1 - np.exp(-dw_ / FJ_R_SLOW_KM))
                nz_ = nzs_[1]
                st_ = ndimage.gaussian_filter(np.isin(cls, (5, 6)).astype(np.float32), max(1.0, 15.0 / step))
                st_ = st_ / max(float(st_.max()), 1e-6)
                q1 = np.clip(UPL_Q0[1] * rr_ * (1.0 + nz_) + 0.05 * st_, 0.0, 1.0)
                pre[m1] = zs[m1] + np.maximum(upeak[m1] - zs[m1], 0.0) * q1[m1]
                del dw_, rr_, nz_, st_, q1
            for tcode in (2,):
                mt = UM & (upl == tcode)
                if mt.any():
                    # a light seeded undulation (12 km, 4 km) so the carved channels wander (on the smooth ramp they ran as
                    # parallel straight scratches, prototype pet4)
                    un_ = np.zeros((H, W), np.float32)
                    for sc_km, amp in ((12.0, 0.06), (4.0, 0.03)):
                        f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_km / step), slug, 'lem_v12', 'upland_rough', int(sc_km), octaves=2)[sw].astype(np.float32)
                        un_ += amp * np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5)
                    pre[mt] = zs[mt] + np.maximum(upeak[mt] - zs[mt], 0.0) * np.clip(UPL_Q0[tcode] + UPL_QA * (shape_[mt] - 1.0) + un_[mt], 0.0, 1.0)
                    del un_
            mi = UM & (upl == 3)
            if mi.any():
                gi = ugrp[mi]; ui = u[mi]
                gmax = np.zeros(int(gi.max()) + 1, np.float32); np.maximum.at(gmax, gi, ui)
                pre[mi] = zs[mi] + np.maximum(UPL_ISL_PRE * upeak[mi] - zs[mi], 0.0) * (ui / np.maximum(gmax[gi], 1e-6))
            n_pcol = 0
            if pcol is not None:
                pc_ = UM & pcol
                pre[pc_] = zs[pc_] + (pre[pc_] - zs[pc_]) * PASS_COL_FRAC
                n_pcol = int(pc_.sum())
            zs = np.where(UM, np.maximum(zs, pre), zs).astype(np.float32)
            # lones touching an upland stand on the plateau: the start under the stamp is at least the local plateau
            lab_l0, n_l0 = ndimage.label(cls == 5, np.ones((3, 3), bool))
            lone_up = 0; lm = np.zeros((H, W), bool); plateau_lones = None
            sl_ = max(1.0, LONE_BG_KM / step)
            num_ = ndimage.gaussian_filter(np.where(UM, zs, 0.0).astype(np.float32), sl_)
            dd_ = ndimage.gaussian_filter(UM.astype(np.float32), sl_)
            bgp = np.where(dd_ > 1e-3, num_ / np.maximum(dd_, 1e-3), zs)
            del num_, dd_
            if n_l0:
                touch = np.zeros(n_l0 + 1, bool)
                near_up = ndimage.binary_dilation(UM, np.ones((3, 3), bool), 3)
                touch[np.unique(lab_l0[near_up & (lab_l0 > 0)])] = True
                touch[0] = False
                lm = touch[lab_l0] & dom
                if lm.any():
                    zs = np.where(lm, np.maximum(zs, np.minimum(bgp, np.where(np.isfinite(ceil), ceil, np.inf) - 1.0)), zs).astype(np.float32)
                    # the lone stands on the plateau as its RECORD cone, from the plateau up to its target summit
                    for li_, sll_ in enumerate(ndimage.find_objects(lab_l0), 1):
                        if sll_ is None or not touch[li_]:
                            continue
                        mm_ = (lab_l0[sll_] == li_) & dom[sll_]
                        if mm_.sum() < 3:
                            continue
                        edge_ = mm_ & ~ndimage.binary_erosion(mm_)
                        zr_ = z_rec[sll_].astype(np.float64)
                        rb_ = float(np.median(zr_[edge_])) if edge_.any() else float(zr_[mm_].min()); rt_ = float(zr_[mm_].max())
                        tg_ = float((ltgt[sll_][mm_].max() if ltgt is not None else rt_))
                        shp_ = np.clip((zr_ - rb_) / max(rt_ - rb_, 1.0), 0.0, 1.0)
                        bg_ = bgp[sll_].astype(np.float64)
                        cone_ = bg_ + shp_ * np.maximum(tg_ - 1.0 - bg_, 0.0)
                        zsub_ = zs[sll_]
                        zsub_[mm_] = np.maximum(zsub_[mm_], cone_[mm_]).astype(np.float32)
                    plateau_lones = touch.copy()
                    lone_up = int(touch.sum())
            # plateau HILLS: hill stamps touching an upland stand on the plateau with their authored relief and share
            # its clock (outside the upland mask they grew on the fast clock and were then fitted back to their record
            # heights: kilometre-deep pits in the plateau, prototype pf2)
            lab_h0, n_h0 = ndimage.label(cls == 6, np.ones((3, 3), bool))
            n_hup = 0
            if n_h0:
                near_h = ndimage.binary_dilation(UM, np.ones((3, 3), bool), 3)
                th_ = np.zeros(n_h0 + 1, bool); th_[np.unique(lab_h0[near_h & (lab_h0 > 0)])] = True; th_[0] = False
                hm_ = th_[lab_h0] & dom & ~UM
                if hm_.any():
                    hb_ = np.asarray(ndimage.minimum(z_rec, lab_h0, np.arange(n_h0 + 1)), np.float32)
                    zs_before_ = zs.copy() if a.plateau_hill_ceiling else None
                    zs = np.where(hm_, np.maximum(zs, bgp + np.maximum(z_rec - hb_[lab_h0], 0.0)), zs).astype(np.float32)
                    if a.plateau_hill_ceiling:
                        # v16 (D27): the R19 cap (record + 100 m) rises with the start, by the same amount; the plateau hills
                        # keep their authored headroom above their raised start instead of being clamped onto the old cap
                        phc_lift_ = np.where(hm_ & np.isfinite(ceil), np.maximum(zs.astype(np.float64) - zs_before_.astype(np.float64), 0.0), 0.0)
                        ceil = ceil + phc_lift_
                        phc_hills = hm_.copy()
                        phc_bgp = np.asarray(bgp, np.float64).copy()      # v18: the per-cell plateau level under the raise
                        phc_rep = dict(px=int(hm_.sum()), components=int(th_.sum()),
                                       lift_m=dict(p50=round(float(np.median(phc_lift_[hm_])), 1), p90=round(float(np.percentile(phc_lift_[hm_], 90)), 1), max=round(float(phc_lift_[hm_].max()), 1)))
                        del phc_lift_
                    del zs_before_
                    lm = lm | hm_
                    n_hup = int(th_.sum())
                del near_h
            ft = np.ones((H, W), np.float32)
            for tcode, Tm in T_my.items():
                ft[UM & (upl == tcode)] = Tm / T_run
            if lm.any():
                # lones on a plateau run on the plateau's clock (the nearest upland cell's time), so their footprint
                # erodes with its surroundings: no moat ring at the stamp edge
                _, (ny_, nx_) = ndimage.distance_transform_edt(~UM, return_indices=True)
                ft[lm] = ft[ny_[lm], nx_[lm]]
                lone_lm = lm & (cls == 5)
                ft[lone_lm] = np.maximum(ft[lone_lm], LONE_T_MIN_MYR / T_run)
                del ny_, nx_
                UL = UM | lm
            else:
                UL = UM
            km = np.where(UL, km * ft, km).astype(np.float32)
            dmf = np.where(UL, dmf * ft, dmf).astype(np.float32)
            u = np.where(UL, u * UPL_U_FRAC * ft, u).astype(np.float32)
            upl_tr = UL
            ceil = np.where(UM & np.isfinite(ceil), np.maximum(ceil, zs + 1.0), ceil)
            tr_report = dict(mode='transient', T_myr=T_my, T_run_myr=T_run, fjord_ramp_km=[FJ_R_FAST_KM, FJ_R_SLOW_KM, FJ_BETA], fjord_noise=FJ_NOISE, u_frac=UPL_U_FRAC, q0=UPL_Q0, qa=UPL_QA, island_pre=UPL_ISL_PRE,
                             lones_on_plateau=lone_up, hills_on_plateau=n_hup, pass_col_px=n_pcol, pass_col_frac=PASS_COL_FRAC)
            for tcode, tname in ((1, 'fjord'), (2, 'lone_cluster'), (3, 'island')):
                mt = UM & (upl == tcode)
                if mt.any():
                    tr_report[tname] = dict(px=int(mt.sum()), record_mean=round(float(zs0[mt].mean()), 1), precarve_mean=round(float(zs[mt].mean()), 1),
                                            target_mean=round(float(umean[mt].mean()), 1), precarve_p99=round(float(np.percentile(zs[mt], 99)), 1),
                                            target_peak_p99=round(float(np.percentile(upeak[mt], 99)), 1), time_factor=round(T_my[tcode] / T_run, 5))
            print('v12 transient uplands:', tr_report, flush=True)
            del den_, ubar, shape_, pre, ft
    # v12: FAMILY ROUGHNESS for the families without a directional fabric (the dissected ranges combed into straight D8
    # scratches on their smooth start, ET-R07): seeded 3-12 km start relief and uplift variation, full-sheet noise
    fam_rough_rep = {}
    if a.family_rough:
        zs = np.array(zs, np.float32); u = np.array(u, np.float32)
        nzr = None
        nzk = None
        for fcode, spec_fr in (FAM_ROUGH if a.family_rough_v == 1 else FAM_ROUGH2).items():
            amp_m, uvar = spec_fr[0], spec_fr[1]; kvar = spec_fr[2] if len(spec_fr) > 2 else 0.0
            mf = dom & (fam == fcode) & ~((upl > 0) if upl is not None else False)
            if not mf.any():
                continue
            if nzr is None:
                nzr = []
                for sc_km in (12.0, 6.0, 3.0):
                    f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_km / step), slug, 'lem_v12', 'family_rough', int(sc_km), octaves=2)[sw].astype(np.float32)
                    nzr.append(np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5))
            rel_ = 0.5 * nzr[0] + 0.3 * nzr[1] + 0.2 * nzr[2]
            zs[mf] = zs[mf] + amp_m * rel_[mf]
            if uvar > 0:
                u[mf] = u[mf] * np.clip(1.0 + uvar * nzr[0][mf], 0.3, 2.0)
            if kvar > 0:          # v13: lithologic variation of erodibility (16/8/4 km)
                if nzk is None:
                    nzk = np.zeros((H, W), np.float32); wk_ = 0.0
                    for i_k, sc_k in enumerate((16.0, 8.0, 4.0)):
                        f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_k / step), slug, 'lem_v13', 'family_k', int(sc_k), octaves=2)[sw].astype(np.float32)
                        nzk += (0.5 ** i_k) * (f_ - f_.mean()) / max(float(f_.std()), 1e-9); wk_ += 0.25 ** i_k
                    nzk = np.clip(nzk / np.sqrt(wk_), -2.5, 2.5)
                km = np.array(km, np.float32)
                km[mf] = km[mf] * np.exp(kvar * nzk[mf])
            fam_rough_rep[int(fcode)] = dict(px=int(mf.sum()), start_amp_m=amp_m, uplift_var=uvar, k_var=kvar, version=a.family_rough_v)
        del nzr
        print('v12 family roughness:', fam_rough_rep, flush=True)
    lab, tog, tiles = make_tiles(dom, H, W)
    print(f"domain {int(dom.sum())} px ({dom.mean():.3f} of the sheet) in {int(lab.max())} groups -> {len(tiles)} tiles; "
          f"tile px total {sum((t['bbox'][1] - t['bbox'][0]) * (t['bbox'][3] - t['bbox'][2]) for t in tiles)}", flush=True)
    z = zs.copy()
    ledger = []
    sig = f"{Path(a.field).resolve()}|{a.kalp}|{a.u0}|{a.D}|{a.acc_scale}|{a.dt}|{a.max_steps}|{ISO_MIN}|{y0w},{x0w}|{a.iso_mode}|{sorted(a.family_carve)}|upl:{a.upland_mode}:{a.upl_t}:{a.upland_steps}:{a.fj_warp}{('|fr:%d' % a.family_rough_v) if a.family_rough else ''}"
    # v11: the tiles run in parallel worker processes (--workers). Each tile is independent (exact under the group tiling),
    # writes its own checkpoint, and a broken pool (a host crash) is rebuilt with its unfinished tiles resubmitted.
    todo = []
    for ti, tl in enumerate(tiles):
        y0, y1, x0, x1 = tl['bbox']
        ck = work / f'tile_{ti:04d}.npz'
        if ck.exists():
            try:
                d_ = np.load(ck)
                if tuple(d_['bbox']) == (y0, y1, x0, x1) and json.loads(str(d_['meta'])).get('sig', sig) == sig:
                    continue
            except Exception:
                pass
        todo.append(ti)
    geo_job = dict(origin=(y0w, x0w), lat_affine=(c0, cy, cx), J=J, dl=(dlat_km, dlon_km), kalp=a.kalp, D=a.D, u0=a.u0,
                   acc_scale=a.acc_scale, dt=a.dt, max_steps=a.max_steps, iso_mode=a.iso_mode, sig=sig, work=str(work))

    def tile_steps(ti, sl, own):
        '''v12: a tile that is >= 90% upland runs --upland-steps with its upland clock rescaled (T holds).'''
        if upl_tr is None or a.upland_steps <= 0 or a.upland_steps >= a.max_steps or not own.any():
            return dict(n_steps=a.max_steps, upl_scale=1.0, ulm=None)
        fr_ = float((upl_tr[sl] & own).sum()) / float(own.sum())
        if fr_ < 0.9:
            return dict(n_steps=a.max_steps, upl_scale=1.0, ulm=None)
        return dict(n_steps=a.upland_steps, upl_scale=a.max_steps / a.upland_steps, ulm=np.ascontiguousarray(upl_tr[sl]))

    def make_job(ti):
        y0, y1, x0, x1 = tiles[ti]['bbox']
        sl = (slice(y0, y1), slice(x0, x1))
        own = (tog[lab[sl]] == ti) & (lab[sl] > 0)
        return dict(geo_job, ti=ti, bbox=(y0, y1, x0, x1), n_groups=len(tiles[ti]['groups']), own=own,
                    zs=np.ascontiguousarray(zs[sl]), km=np.ascontiguousarray(km[sl]), dmf=np.ascontiguousarray(dmf[sl]),
                    u=np.ascontiguousarray(u[sl]), accf=np.ascontiguousarray(accf[sl]), outl=np.ascontiguousarray(outl[sl]),
                    cls=np.ascontiguousarray(cls[sl]), no_stop=bool(upl_tr is not None and (upl_tr[sl] & own).any()),
                    trunk=(np.ascontiguousarray(ctrunk[sl]) if ctrunk is not None and ctrunk[sl].any() else None),
                    **tile_steps(ti, sl, own))

    def size_of(ti):
        y0, y1, x0, x1 = tiles[ti]['bbox']
        return (y1 - y0) * (x1 - x0)
    todo.sort(key=lambda ti: -size_of(ti))
    print(f'tiles to run {len(todo)} of {len(tiles)} (the rest resume from checkpoints); workers {a.workers}', flush=True)

    def note(meta):
        if meta['own_px'] > 20000 or meta['tile'] % 25 == 0:
            print(f"  tile {meta['tile'] + 1}/{len(tiles)}: {meta['own_px']} own px in {meta['tile_px']}, steps {meta['steps']}, "
                  f"{meta['seconds']} s (elapsed {time.perf_counter() - t0:.0f} s)", flush=True)
    pool_breaks = 0
    if a.workers <= 1:
        for ti in todo:
            note(_tile_job(make_job(ti)))
    else:
        pending = list(todo)
        while pending:
            try:
                with ProcessPoolExecutor(max_workers=a.workers) as ex:
                    queue = list(pending); running = {}
                    while queue or running:
                        while queue and len(running) < 2 * a.workers:
                            ti = queue.pop(0)
                            running[ex.submit(_tile_job, make_job(ti))] = ti
                        done_, _ = wait(list(running), return_when=FIRST_COMPLETED)
                        for f_ in done_:
                            ti = running.pop(f_)
                            note(f_.result())
                            pending.remove(ti)
            except BrokenProcessPool as e_:
                pool_breaks += 1
                print(f'  worker pool broke ({pool_breaks}): {e_!r}; {len(pending)} tiles resubmitted', flush=True)
                if pool_breaks > 12:
                    raise
    for ti, tl in enumerate(tiles):
        y0, y1, x0, x1 = tl['bbox']
        sl = (slice(y0, y1), slice(x0, x1))
        own = (tog[lab[sl]] == ti) & (lab[sl] > 0)
        d_ = np.load(work / f'tile_{ti:04d}.npz')
        z[sl][own] = d_['z'][own]
        ledger.append(json.loads(str(d_['meta'])))
    t_grow = time.perf_counter() - t0
    z_raw = z.copy()                                   # v12: the landscape model before the fits
    zz = z.astype(np.float64)
    # ---- per-range rescale to the envelope; margins with their nearest range; lones to their record summit
    scale_rec = []
    lab_r, n_r = ndimage.label(cls == 4, np.ones((3, 3), bool))
    r_of = np.ones(n_r + 1)
    for i, slr in enumerate(ndimage.find_objects(lab_r), 1):
        if slr is None:
            continue
        m = (lab_r[slr] == i) & ~prot[slr] & dom[slr]
        if m.sum() < 50:
            continue
        cap_i = ceil[slr][m]; fin = np.isfinite(cap_i)
        if not fin.any():
            continue
        target = float(np.median(cap_i[fin])); bl = float(zs[slr][m].min())
        zi = zz[slr]
        ach = float(np.percentile(zi[m], 99))
        if (ach - bl) < 0.10 * (target - bl):
            scale_rec.append(dict(comp=i, px=int(m.sum()), base=round(bl), p99_free=round(ach), envelope=round(target), scale=None,
                                  flag="free relief < 10% of target: unscaled"))
            continue
        r = float(np.clip((target - bl) / max(ach - bl, 1.0), 0.2, 5.0))
        zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * r + np.minimum(zi[m] - bl, 0.0)
        r_of[i] = r
        scale_rec.append(dict(comp=i, px=int(m.sum()), base=round(bl), p99_free=round(ach), envelope=round(target), scale=round(r, 3)))
    marg = dom & (cls == 11) & ((upl == 0) if upl is not None else True)
    marg_scale = None
    if marg.any() and n_r:
        _, (iy, ix) = ndimage.distance_transform_edt(lab_r == 0, return_indices=True)
        rn = r_of[lab_r[iy[marg], ix[marg]]]
        del iy, ix
        zz[marg] = zs[marg] + np.maximum(zz[marg] - zs[marg], 0.0) * rn + np.minimum(zz[marg] - zs[marg], 0.0)
        marg_scale = dict(p10=round(float(np.percentile(rn, 10)), 3), p50=round(float(np.median(rn)), 3), p90=round(float(np.percentile(rn, 90)), 3))
    # ---- v10: UPLAND REGIONS (R94 fjord coasts, R95 lone clusters, R98 islands): fit each group to its target ----------
    # fjord / lone-cluster groups: the group MEAN meets the mean of upl_mean; islands: the group p99 meets upl_peak. The
    # per-group scale factors are smoothed across groups (15 km) so the fjord bands leave no seams; then a SOFT KNEE brings
    # every cell under upl_peak (from 80% of the span upward: rounded summits, never a flat cap); two corrective passes
    # re-meet the means the knee lowered. Linear about the start (exact for n = 1).
    upl_report = None
    if upl is not None:
        U = dom & (upl > 0)
        if U.any():
            gid = ugrp[U]; tyu = upl[U]
            zu = zz[U].astype(np.float64); zsu = (zs_fit if zs_fit is not None else zs)[U].astype(np.float64)   # v12
            tm = umean[U].astype(np.float64); tp = upeak[U].astype(np.float64)
            if upl_tr is not None:   # v12: the fjord mean pre-compensated for Stage E (FJ_E_COMP), the knee still caps at the ruled heights
                tm = np.where(tyu == 1, np.minimum(tm * FJ_E_COMP, 0.97 * tp), tm)
            order_ = np.argsort(gid, kind="stable")
            gs_, st_, ct_ = np.unique(gid[order_], return_index=True, return_counts=True)
            sig_u = max(1.0, 15.0 / step)
            den_u = ndimage.gaussian_filter(U.astype(np.float32), sig_u)

            def spread(vals):
                rc_ = np.zeros((H, W), np.float32); rc_[U] = vals[np.searchsorted(gs_, gid)]
                num_ = ndimage.gaussian_filter(rc_, sig_u)
                return np.where(den_u > 1e-6, num_ / np.maximum(den_u, 1e-6), 1.0)[U]

            def knee(v, zsv, cap):
                k0 = zsv + 0.8 * (cap - zsv)
                span = np.maximum(cap - k0, 1e-3)
                return np.where(v > k0, k0 + span * np.tanh((v - k0) / span), v)
            r_g = np.ones(gs_.size)
            for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                idx = order_[s0:s0 + c0_]
                if tyu[idx[0]] == 4:                      # v12: canyon plateaus keep their explicit plateau
                    r_g[j] = 1.0; continue
                if tyu[idx[0]] == 3:
                    base = float(np.percentile(zsu[idx], 5)); ach = float(np.percentile(zu[idx], 99)); tgt = float(tp[idx].max())
                    r_g[j] = (tgt - base) / max(ach - base, 1.0)
                else:
                    r_g[j] = (tm[idx].mean() - zsu[idx].mean()) / max(zu[idx].mean() - zsu[idx].mean(), 1.0)
            r_g = np.clip(r_g, 0.02, 20.0)
            rs = spread(r_g)
            zu2 = knee(zsu + np.maximum(zu - zsu, 0.0) * rs + np.minimum(zu - zsu, 0.0), zsu, tp)
            for _ in range(2):
                adj = np.ones(gs_.size)
                for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                    idx = order_[s0:s0 + c0_]
                    if tyu[idx[0]] in (3, 4):
                        continue
                    b_ = zsu[idx].mean()
                    adj[j] = np.clip((tm[idx].mean() - b_) / max(zu2[idx].mean() - b_, 1.0), 0.5, 2.0)
                ra = spread(adj)
                zu2 = knee(zsu + np.maximum(zu2 - zsu, 0.0) * ra + np.minimum(zu2 - zsu, 0.0), zsu, tp)
            zz[U] = zu2
            if upl_tr is not None:
                # v12: plateau stamps (lones and hills touching an upland) take the plateau's own height change,
                # added (a multiplicative fit about their low record start dropped their flanks by up to 2 km)
                LM = upl_tr & ~U & dom
                if LM.any():
                    dzu = zu - zsu; eff = zu2 - zu
                    ef_ = np.zeros((H, W), np.float32); ef_[U] = eff
                    wt_ = np.zeros((H, W), np.float32); wt_[U] = 1.0
                    sg2 = max(1.0, LONE_BG_KM / step)
                    efs = ndimage.gaussian_filter(ef_, sg2) / np.maximum(ndimage.gaussian_filter(wt_, sg2), 1e-6)
                    zz[LM] = zz[LM] + efs[LM]
                    if a.plateau_hill_ceiling and phc_hills is not None:
                        # v16 (D27): the plateau hills' ceiling follows the plateau's fitted height change, as their surface just did
                        LMh_ = LM & phc_hills & np.isfinite(ceil)
                        if a.plateau_hill_base_fit:
                            phc_efs = np.zeros((H, W), np.float64); phc_efs[LM] = efs[LM]     # v18
                        if LMh_.any():
                            ceil[LMh_] = ceil[LMh_] + efs[LMh_].astype(np.float64)
                            phc_rep['fit_follow_m'] = dict(px=int(LMh_.sum()), p50=round(float(np.median(efs[LMh_])), 1), p10=round(float(np.percentile(efs[LMh_], 10)), 1), p90=round(float(np.percentile(efs[LMh_], 90)), 1))
                        del LMh_
                    del dzu, eff, ef_, wt_, efs
            if cbase is not None and chgt is not None and (U & (upl == 4)).any():
                # v12: STRATA BENCHES on the canyon plateaus: flat-lying layers make benches a function of elevation;
                # the plateau top (q = 1) and the trunk floor are unchanged, the walls take STRATA_N steps
                C4 = U & (upl == 4) & (chgt > 0)
                q_ = np.clip((zz[C4] - cbase[C4]) / np.maximum(chgt[C4], 1.0), 0.0, 1.0)
                t_ = q_ * STRATA_N; fl_ = np.floor(t_); fr_ = t_ - fl_
                sm_ = np.clip((fr_ - (1.0 - STRATA_RISE)) / STRATA_RISE, 0.0, 1.0); sm_ = sm_ * sm_ * (3 - 2 * sm_)
                qb_ = np.minimum((fl_ + sm_) / STRATA_N, 1.0)
                zz[C4] = cbase[C4] + chgt[C4] * ((1.0 - STRATA_BLEND) * q_ + STRATA_BLEND * qb_)
                cv4 = np.maximum(zs[C4] - z_raw[C4], 0.0)
                canyon_rep = dict(px=int(C4.sum()), carved_m=dict(p50=round(float(np.median(cv4)), 1), p90=round(float(np.percentile(cv4, 90)), 1),
                                  max=round(float(cv4.max()), 1)), share_carved_gt_300m=round(float((cv4 > 300).mean()), 4),
                                  strata=dict(n=STRATA_N, rise=STRATA_RISE, blend=STRATA_BLEND))
                print('v12 canyon plateaus:', canyon_rep, flush=True)
                # v13: THE INNER GORGE (R99; defect D18). The landscape model carves the side canyons down to the trunk, but
                # the trunk is a held course one cell wide: at 1.9 km the systems read as raised tablelands with no trench
                # (the S12 review against the Colorado Plateau ETOPO at the same km/px, where the Grand Canyon is a sinuous
                # band 2-6 px wide). After the fit and the benches each trunk is cut into a GORGE: the floor on the trunk's
                # graded profile; a half-width of GORGE_KW km per km of depth (the Grand Canyon: ~16 km rim to rim at 1.8 km),
                # clipped to GORGE_W; a stepped wall (an inner gorge, a sloped platform, two cliff bands, the rim slope;
                # GORGE_KNOTS, monotone) whose bench positions wander +-8% (x2.5 sd) along the course; up to the local rim, the
                # uncarved plateau start smoothed over the plateau cells. It only lowers, and only plateau cells.
                gorge_rep = None
                if ctrunk is not None and ctrunk.any() and not a.no_gorge:
                    from scipy.interpolate import PchipInterpolator
                    dyk_, dxk_ = nt.mean_step_km()
                    near_ = ndimage.binary_dilation(C4, iterations=int(np.ceil(GORGE_W[1] / min(dyk_, dxk_))) + 2)
                    trk_ = ctrunk & near_
                    if trk_.any():
                        dtr_, (iyt_, ixt_) = ndimage.distance_transform_edt(~trk_, sampling=(dyk_, dxk_), return_indices=True)
                        zfl_ = zz[iyt_, ixt_]
                        del iyt_, ixt_
                        sgr_ = max(1.0, 6.0 / step)
                        wr_ = ndimage.gaussian_filter(C4.astype(np.float32), sgr_)
                        rim_ = ndimage.gaussian_filter(np.where(C4, zs, 0.0).astype(np.float32), sgr_) / np.maximum(wr_, 1e-6)
                        dep_ = np.maximum(rim_ - zfl_, 0.0)
                        wg_ = np.clip(GORGE_KW * dep_ / 1000.0, GORGE_W[0], GORGE_W[1])
                        nb_ = NZ.value_noise((Hf, Wf), max(2.0, 25.0 / step), slug, 'lem_v13', 'gorge_bench', octaves=2)[sw].astype(np.float64)
                        nb_ = np.clip((nb_ - nb_.mean()) / max(float(nb_.std()), 1e-9), -2.5, 2.5)
                        fpr_ = PchipInterpolator(np.array([k_[0] for k_ in GORGE_KNOTS]), np.array([k_[1] for k_ in GORGE_KNOTS]))
                        t_g = np.clip(dtr_ / np.maximum(wg_, 1e-3) * (1.0 + 0.08 * nb_), 0.0, 1.0)
                        gz_ = zfl_ + dep_ * fpr_(t_g)
                        G_ = C4 & (dtr_ < wg_ * 1.25)
                        low_ = G_ & (gz_ < zz)
                        lw_ = (zz - gz_)[low_]
                        zz[low_] = gz_[low_]
                        gorge_rep = dict(trunk_px=int(trk_.sum()), corridor_px=int(G_.sum()), lowered_px=int(low_.sum()),
                                         depth_m_p50_max=[round(float(np.median(dep_[trk_ | G_])), 1), round(float(dep_[G_].max()), 1)] if G_.any() else None,
                                         halfwidth_km_p10_p50_p90=[round(float(np.percentile(wg_[G_], q)), 2) for q in (10, 50, 90)] if G_.any() else None,
                                         lowered_m_p50_p90_max=[round(float(np.median(lw_)), 1), round(float(np.percentile(lw_, 90)), 1), round(float(lw_.max()), 1)] if lw_.size else None,
                                         kw_km_per_km=GORGE_KW, w_clip_km=GORGE_W, knots=GORGE_KNOTS)
                        print('v13 inner gorge:', gorge_rep, flush=True)
                        del dtr_, zfl_, wr_, rim_, dep_, wg_, nb_, t_g, gz_, G_, low_
                if canyon_rep is not None:
                    canyon_rep['gorge_v13'] = gorge_rep
            upl_report = {}
            for tcode, tname in ((1, "fjord"), (2, "lone_cluster"), (3, "island")):
                mm = tyu == tcode
                if not mm.any():
                    continue
                errs, over = [], 0
                for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                    idx = order_[s0:s0 + c0_]
                    if tyu[idx[0]] != tcode:
                        continue
                    if tcode == 3:
                        errs.append(abs(float(np.percentile(zu2[idx], 99)) - float(tp[idx].max())) / max(float(tp[idx].max()), 1.0))
                    else:
                        errs.append(abs(zu2[idx].mean() - tm[idx].mean()) / max(tm[idx].mean(), 1.0))
                over = int((zu2[mm] > tp[mm] + 0.01).sum())
                upl_report[tname] = dict(px=int(mm.sum()), groups=int(len(errs)), rel_err_p50=round(float(np.median(errs)), 4) if errs else None,
                                         rel_err_p95=round(float(np.percentile(errs, 95)), 4) if errs else None, cells_over_peak=over,
                                         scale_p10_p50_p90=[round(float(np.percentile(rs[mm], q)), 3) for q in (10, 50, 90)])
            print("v10 uplands:", upl_report, flush=True)
            del zu, zsu, tm, tp, zu2, rs, den_u
    lab_l, n_l = ndimage.label(cls == 5, np.ones((3, 3), bool))
    lobj = ndimage.find_objects(lab_l)
    n_sec = 0
    for i, sll in enumerate(lobj, 1):
        if sll is None:
            continue
        m = (lab_l[sll] == i) & ~prot[sll]
        if m.sum() < 5:
            continue
        zi = zz[sll]
        top = float(ltgt[sll][m].max()) if ltgt is not None else float(z_rec[sll][m].max())   # v10: R94-raised summits
        plat_ = upl_tr is not None and bool(upl_tr[sll][m].any())
        if plat_:   # v12: a plateau lone: additive summit correction, nil at its footprint edge, exact at the summit
            ed_ = m & ~ndimage.binary_erosion(m)
            bl = float(np.median(zi[ed_])) if ed_.any() else float(zi[m].min()); ach = float(zi[m].max())
            q_ = np.clip((zi[m] - bl) / max(ach - bl, 1.0), 0.0, 1.0)
            zi[m] = zi[m] + (top - ach) * q_ ** 1.5
            bl = ach = 0.0     # no multiplicative rescale below
        else:
            bl = float(zs[sll][m].min()); ach = float(zi[m].max())
        if ach - bl > 1.0:
            rl = float(np.clip((top - bl) / (ach - bl), HILL_CLIP[0], 5.0))   # lones: the free relief can exceed 5x the record (family acc)
            zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * rl + np.minimum(zi[m] - bl, 0.0)
        if ach - bl > 1.0 or plat_:
            # v8: one summit per lone (R22): secondary tops within SUMMIT_BAND_M of the top and > SUMMIT_SEP_KM away are lowered
            # (v14: plateau lones too -- they skip the linear rescale above)
            t_ = float(zi[m].max())
            iy_, ix_ = np.unravel_index(np.argmax(np.where(m, zi, -np.inf)), zi.shape)
            yy_, xx_ = np.nonzero(m & (zi >= t_ - SUMMIT_BAND_M))
            far_ = np.hypot(yy_ - iy_, xx_ - ix_) * step > SUMMIT_SEP_KM
            if far_.any():
                zi[yy_[far_], xx_[far_]] = t_ - SUMMIT_BAND_M
                n_sec += int(far_.sum())
    # hills (R19: variance on the local mean): each hill component's grown relief is rescaled so its p99 meets the
    # component's record p99 (the authored hill height), about the component start; then the hill cap (record + 100)
    lab_h, n_h = ndimage.label((cls == 6) & dom & ((upl == 0) if upl is not None else True) & ((~upl_tr) if upl_tr is not None else True), np.ones((3, 3), bool))   # v12: not the plateau hills
    hill_scale = []
    for i, slh in enumerate(ndimage.find_objects(lab_h), 1):
        if slh is None:
            continue
        m = lab_h[slh] == i
        if m.sum() < 5:
            continue
        zi = zz[slh]
        bl = float(zs[slh][m].min()); tgt = float(np.percentile(z_rec[slh][m], 99)); ach = float(np.percentile(zi[m], 99))
        if ach - bl > 1.0 and tgt > bl:
            r = float(np.clip((tgt - bl) / (ach - bl), HILL_CLIP[0], HILL_CLIP[1]))
            zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * r + np.minimum(zi[m] - bl, 0.0)
            hill_scale.append(r)
    # v18 (D27, third step): the PLATEAU hills are rescaled about a PER-CELL base -- the plateau level of the raise (bgp)
    # plus the plateau fit's change (efs) -- so that each component's p99 relief above the base meets the stamp's authored
    # relief (record p99 - record minimum); cells below the base are untouched (the ordinary-hill rule on the plateau)
    phb_rep = None
    if a.plateau_hill_ceiling and a.plateau_hill_base_fit and phc_hills is not None and phc_bgp is not None:
        base_ = phc_bgp + (phc_efs if phc_efs is not None else 0.0)
        lab_ph, n_ph = ndimage.label(phc_hills & dom, np.ones((3, 3), bool))
        phb_scale = []; phb_rel = []; phb_grown = []
        for i, slp in enumerate(ndimage.find_objects(lab_ph), 1):
            if slp is None:
                continue
            m = lab_ph[slp] == i
            if m.sum() < 5:
                continue
            zi = zz[slp]; bi = base_[slp]
            grown = float(np.percentile((zi - bi)[m], 99))
            rel_rec = float(np.percentile(z_rec[slp][m], 99) - z_rec[slp][m].min())
            if grown > 1.0 and rel_rec > 1.0:
                r = float(np.clip(rel_rec / grown, HILL_CLIP[0], HILL_CLIP[1]))
                zi[m] = np.where(zi[m] > bi[m], bi[m] + (zi[m] - bi[m]) * r, zi[m])
                phb_scale.append(r); phb_rel.append(rel_rec); phb_grown.append(grown)
        phb_rep = dict(components=int(n_ph), fitted=len(phb_scale),
                       scale_p10_p50_p90=[round(float(np.percentile(phb_scale, q)), 3) for q in (10, 50, 90)] if phb_scale else None,
                       grown_relief_m_p10_p50_p90=[round(float(np.percentile(phb_grown, q)), 1) for q in (10, 50, 90)] if phb_grown else None,
                       authored_relief_m_p10_p50_p90=[round(float(np.percentile(phb_rel, q)), 1) for q in (10, 50, 90)] if phb_rel else None)
        print('v18 plateau-hill base fit (D27):', phb_rep, flush=True)
        del base_
    # v13: a SOFT CEILING. The envelope fit maps the p99 of the free relief to the range ceiling, and the clamp below
    # held the top 1% of every range flat on it (white summit mesas), and ~9% of hill cells flat on the R19 cap. Cells
    # within a band of their ceiling now approach it on a tanh knee; the clamp below only guards.
    knee_rep = None
    if not a.hard_ceiling:
        knee_rep = {}
        fin_c = np.isfinite(ceil)
        nup = ((upl == 0) if upl is not None else np.ones_like(dom)) & ((~upl_tr) if upl_tr is not None else np.ones_like(dom))
        for kc, (bmax, bfrac) in CEIL_KNEE.items():
            mk = dom & (cls == kc) & fin_c & nup
            if kc == 6 and a.plateau_hill_ceiling and phc_hills is not None:
                mk = mk | (dom & phc_hills & fin_c)     # v16 (D27): the plateau hills take the hill knee, not the guard clamp alone
            if not mk.any():
                continue
            c_ = ceil[mk]; v_ = zz[mk]; s_ = zs[mk].astype(np.float64)
            band = np.clip(bfrac * (c_ - s_), 1.0, bmax)
            k0 = c_ - band
            hi = v_ > k0
            zz[mk] = np.where(hi, k0 + band * np.tanh((v_ - k0) / band), v_)
            knee_rep[int(kc)] = dict(px=int(mk.sum()), in_band=int(hi.sum()), band_m_p50=round(float(np.median(band)), 1),
                                     over_before=int((v_ >= c_ - 5.0).sum()))
        print('v13 soft ceiling:', knee_rep, flush=True)
    zz = np.minimum(zz, np.where(np.isfinite(ceil), ceil, np.inf))
    z = zz.astype(np.float32)
    z[~dom] = zs[~dom]
    fl_ = np.minimum(zs[dom], 1.0)                     # floor: min(start, 1 m) ...
    cd_ = ceil[dom]
    fl_ = np.where(np.isfinite(cd_), np.minimum(fl_, cd_), fl_).astype(np.float32)   # ... never above the ceiling (Riftlands hills sit below sea level)
    z[dom] = np.maximum(z[dom], fl_)
    # ---- gates and metrics
    g = {}
    g["protection_bit_exact"] = bool(np.array_equal(z[prot], zs[prot]))
    g["held_bit_exact"] = bool(np.array_equal(z[~dom], zs[~dom]))
    fin = np.isfinite(ceil)
    g["ceiling_zero_exceedance"] = bool((z[fin] <= ceil[fin].astype(np.float32) + 1e-3).all())
    atc = []
    for i, slr in enumerate(ndimage.find_objects(lab_r), 1):
        if slr is None:
            continue
        m = (lab_r[slr] == i) & ~prot[slr] & fin[slr]
        if m.sum() < 200:
            continue
        sh = float((z[slr][m] >= ceil[slr][m] - 5.0).mean())
        atc.append(dict(comp=i, px=int(m.sum()), at_ceiling_share=round(sh, 4)))
    g["at_ceiling_share_lt_5pct"] = all(r_["at_ceiling_share"] < 0.05 for r_ in atc)
    summit_bad, summit_list = 0, []
    for i, sll in enumerate(lobj, 1):
        if sll is None:
            continue
        m = (lab_l[sll] == i) & ~prot[sll]
        if m.sum() < 20:
            continue
        zi = z[sll]
        top = float(zi[m].max())
        ty_, tx_ = np.nonzero(m & (zi >= top - 0.5))
        iy_, ix_ = np.unravel_index(np.argmax(np.where(m, zi, -np.inf)), zi.shape)
        spread_km = float(np.max(np.hypot(ty_ - iy_, tx_ - ix_))) * step if ty_.size else 0.0
        tref = float(ltgt[sll][m].max()) if ltgt is not None else float(z_rec[sll][m].max())
        bad = spread_km > 5.0 or abs(top - tref) > 1.0
        summit_bad += int(bad)
        if bad:
            summit_list.append(dict(lone=i, y=int(sll[0].start + iy_ + y0w), x=int(sll[1].start + ix_ + x0w), top=round(top, 1),
                                    record=round(float(z_rec[sll][m].max()), 1), spread_km=round(spread_km, 1)))
    g["one_summit_per_lone"] = summit_bad == 0
    lat_full = c0 + np.add.outer(cy * np.arange(y0w, y1w, dtype=np.float64), cx * np.arange(x0w, x1w, dtype=np.float64))
    geom_full = E5.geom_from_affine(J, dlat_km, dlon_km, lat_full)
    del lat_full
    net, _ = F5.network_stats(z, geom_full, outl, 40.0)
    del geom_full
    g["outlet_connected"] = net["outlet_connected_frac"] >= 0.999
    anchors = json.loads(ANCH.read_text(encoding="utf-8"))
    sc = min(DA.SCALES_KM, key=lambda s_: abs(s_ - step))
    mtm = np.isin(cls, (4, 5)) & dom
    fam_bands = {}
    n30 = max(3, int(round(30.0 / step)) | 1)
    clo_new = ndimage.grey_closing(z, size=(n30, n30)).astype(np.float64) - z
    clo_rec = ndimage.grey_closing(z_rec, size=(n30, n30)).astype(np.float64) - z_rec
    for code, win in FAM_ANCHOR.items():
        m = mtm & (fam == code)
        if m.sum() < 2000:
            continue
        b_new = F5.band_rms(z, step, BANDS, m); b_rec = F5.band_rms(z_rec, step, BANDS, m)
        b_anc = anchors["windows"][win]["scales"][str(sc)]["relief_core"]["band_rms_m"]
        fam_bands[win] = {k: dict(record=round(b_rec[k], 1), lem=round(b_new[k], 1), earth=b_anc.get(k),
                                  lem_over_earth=round(b_new[k] / b_anc[k], 2) if b_anc.get(k) else None) for k in b_new}
        h_anc = anchors["windows"][win]["scales"][str(sc)]["relief_core"].get("hull_deficit_30km_m")
        h_new, h_rec = float(clo_new[m].mean()), float(clo_rec[m].mean())
        fam_bands[win]["hull_deficit_30km"] = dict(record=round(h_rec, 1), lem=round(h_new, 1), earth=h_anc,
                                                   lem_over_earth=round(h_new / h_anc, 2) if h_anc else None)
        fam_bands[win]["px"] = int(m.sum())
    del clo_new, clo_rec
    mbands = {}
    hm = dom & (cls == 6) & fin
    g_hill_atc = round(float((z[hm] >= ceil[hm] - 5.0).mean()), 4) if hm.any() else None
    if phc_rep is not None and phc_hills is not None:
        ph_ = phc_hills & dom & np.isfinite(ceil)
        phc_rep['final'] = dict(px=int(ph_.sum()), on_cap_0p5m=int((z[ph_] >= ceil[ph_].astype(np.float32) - 0.5).sum()),
                                within_5m_share=round(float((z[ph_] >= ceil[ph_].astype(np.float32) - 5.0).mean()), 4) if ph_.any() else None)
        print('v16 plateau-hill ceiling (D27):', phc_rep, flush=True)
    for nm, mm in (("margins_R91", marg), ("hills", dom & (cls == 6))):
        if mm.sum() > 2000:
            mbands[nm] = dict(px=int(mm.sum()), record=F5.band_rms(z_rec, step, BANDS, mm), lem=F5.band_rms(z, step, BANDS, mm),
                              mean_rise_m=round(float((z[mm] - z_rec[mm]).mean()), 1))
    bpx = max(4, int(round(64.0 / step)))
    dz = np.where(dom, z.astype(np.float64) - z_rec, 0.0)
    bm = ndimage.uniform_filter(dz, bpx)
    rngm = (cls == 4) & dom
    carve_rep = None
    if upl_tr is not None and upl_tr.any():
        cv_ = np.maximum(zs - z_raw, 0.0)[upl_tr]
        carve_rep = dict(carved_m=dict(p50=round(float(np.median(cv_)), 1), p90=round(float(np.percentile(cv_, 90)), 1),
                                      p99=round(float(np.percentile(cv_, 99)), 1), max=round(float(cv_.max()), 1)),
                         share_gt_100m=round(float((cv_ > 100).mean()), 4), share_gt_500m=round(float((cv_ > 500).mean()), 4),
                         share_gt_1000m=round(float((cv_ > 1000).mean()), 4), mean_start=round(float(zs[upl_tr].mean()), 1),
                         mean_lem=round(float(z_raw[upl_tr].mean()), 1), mean_final=round(float(z[upl_tr].mean()), 1))
        print('v12 upland carve:', carve_rep, flush=True)
    report = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()), tag=a.tag,
                  authority="ADQ-98 GO; the author 2026-09-25 ('build full sheet ... and all'); R84-2, R85, R90, R91",
                  field=Path(a.field).name, partition=part, window=[y0w, x0w, y1w - y0w, x1w - x0w], step_km=round(step, 4),
                  params=dict(kalp=a.kalp, u0=a.u0, acc_scale=a.acc_scale, D_alpine=a.D, dt=a.dt, max_steps=a.max_steps,
                              iso_min=ISO_MIN, iso_mode=a.iso_mode, family_carve=fam_over, hill_clip=HILL_CLIP, group_px=GROUP_PX, buffer_px=BUFFER_PX, small_px=SMALL_PX, bucket_px=BUCKET_PX,
                              domain_classes=DOMAIN_CLS, held="everything outside the domain (plains = Stage F)"),
                  domain_px=int(dom.sum()), groups=int(lab.max()), tiles=len(tiles),
                  steps=dict(p50=float(np.median([t_["steps"] for t_ in ledger])), max=int(max(t_["steps"] for t_ in ledger)),
                             capped=int(sum(1 for t_ in ledger if t_["stopped_at"] is None))),
                  seconds=dict(grow=round(t_grow, 1), total=round(time.perf_counter() - t0, 1)),
                  rescale=scale_rec, margin_rescale=marg_scale,
                  hill_rescale=dict(n=len(hill_scale), p10=round(float(np.percentile(hill_scale, 10)), 3), p50=round(float(np.median(hill_scale)), 3), p90=round(float(np.percentile(hill_scale, 90)), 3)) if hill_scale else None, at_ceiling=atc, lone_summit_violations=summit_bad,
                  lone_summit_list=summit_list[:50], network=net,
                  family_bands_vs_earth=fam_bands, anchor_scale_km=sc, margin_hill_bands=mbands,
                  block64_mean_change_m=dict(p50=round(float(np.percentile(bm[mtm], 50)), 1) if mtm.any() else None,
                                             min=round(float(bm[mtm].min()), 1) if mtm.any() else None),
                  range_mean_m=dict(record=round(float(z_rec[rngm].mean()), 1), lem=round(float(z[rngm].mean()), 1)) if rngm.any() else None,
                  hill_at_cap_share=g_hill_atc, plateau_hill_ceiling_v16=phc_rep, plateau_hill_base_fit_v18=phb_rep, soft_ceiling_v13=knee_rep, uplands_v10=upl_report, upland_transient_v12=tr_report, upland_carve_v12=carve_rep, canyon_plateaus_v12=canyon_rep, family_roughness_v12=fam_rough_rep, parallel_v11=dict(workers=a.workers, pool_breaks=pool_breaks), lone_secondary_tops_lowered=n_sec, gates=g, all_green=all(g.values()), tile_ledger=ledger)
    out.mkdir(parents=True)
    np.save(out / f"{slug}_lem.npy", z)
    np.save(out / f"{slug}_lem_domain.npy", dom)
    np.save(out / f"{slug}_lem_start.npy", zs)          # v12: the (pre-carve) start
    np.save(out / f"{slug}_lem_raw.npy", z_raw)         # v12: the landscape model before the rescales and fits
    (out / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    f4 = max(1, int(np.ceil(max(H, W) / 1400)))
    zr4 = z_rec[::f4, ::f4]; z4 = z[::f4, ::f4]
    A_, B_ = hs_fixed(zr4, step * f4), hs_fixed(z4, step * f4)
    wat = np.isin(cls[::f4, ::f4], (0, 1, 2))
    tiles_im = []
    for im in (A_, B_):
        rgb = np.stack([im] * 3, -1); rgb[wat] = (150, 180, 210); tiles_im.append(rgb)
    cv = Image.new("RGB", (2 * tiles_im[0].shape[1] + 10, tiles_im[0].shape[0] + 40), (240, 240, 240)); d = ImageDraw.Draw(cv)
    d.text((6, 6), f"Stage D full sheet {slug} {a.tag}: record | LEM (fixed light, 1/{f4}); gates {'GREEN' if report['all_green'] else g}", fill=(10, 10, 10))
    cv.paste(Image.fromarray(tiles_im[0]), (0, 40)); cv.paste(Image.fromarray(tiles_im[1]), (tiles_im[0].shape[1] + 10, 40))
    cv.save(out / f"{slug}_lem_sheet_plate.png")
    print(json.dumps({k: report[k] for k in ("domain_px", "groups", "tiles", "steps", "seconds", "gates", "range_mean_m", "margin_rescale",
                                               "block64_mean_change_m")}, indent=0))
    print(json.dumps(fam_bands, indent=0)[:2500])


if __name__ == "__main__":
    main()
