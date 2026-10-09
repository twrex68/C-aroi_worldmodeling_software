"""Agent K (v4b): the STRAIGHT-CHANNEL measure -- D8 channels (draining >= ACC km2 on the surface's own routing: priority
flood + steepest-descent receivers, cearoi_route_v2) that keep ONE direction for >= 20 / 40 cells (km) in a row, per island;
and the closed depressions of a surface (priority flood). A natural network rarely runs 20 km dead straight at 1 km.
    python k64_straight_runs.py <partition dir> <out json> <label>=<surface npy> [<label>=<surface npy> ...]
       [--window y0 x0 h w]   (restrict to a window: a Stage D window run)"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(os.environ.get("CEAROI_PROJECT", r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"))
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_route_v2 as RT  # noqa: E402

args = sys.argv[1:]
win = None
if "--window" in args:
    i = args.index("--window"); win = tuple(int(v) for v in args[i + 1:i + 5]); args = args[:i] + args[i + 5:]
PART, OUTJ = Path(args[0]), Path(args[1])
SURF = [a.split("=", 1) for a in args[2:]]
SLUG = "farhold_group"
ACC = 50.0
DIRS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
P = np.load(PART / f"{SLUG}_partition.npz")
isl_f = P["island_id"]; land_f = P["cls"] > 0
sl = (slice(win[0], win[0] + win[2]), slice(win[1], win[1] + win[3])) if win else (slice(None), slice(None))
isl = isl_f[sl]; land = land_f[sl]
H, W = land.shape
out = {}
for lab_, path in SURF:
    z_ = np.load(path, mmap_mode="r")
    z = (z_ if (win and z_.shape == (win[2], win[3])) else z_[sl]).astype(np.float64)   # a window run's array is already the window
    outl = RT.outlets(land) if win is None else (RT.outlets(land) | (land & ~ndimage.binary_erosion(np.ones_like(land), iterations=1)))
    nog = np.zeros_like(land)
    Fz, parent, order, seen = RT.priority_flood(z, land, outl, nog, nog)
    rcv = RT.receivers(Fz, parent, land, outl, 1.0, 1.0)
    Fz = np.asarray(Fz).reshape(H, W)
    ordk, acyc = RT.kahn_order(rcv, land.ravel())
    acc = np.zeros(H * W)
    for i in ordk:
        acc[i] += 1.0
        if rcv[i] >= 0:
            acc[rcv[i]] += acc[i]
    acc = acc.reshape(H, W)
    r = np.asarray(rcv).reshape(H, W)
    yy, xx = np.mgrid[0:H, 0:W]
    ry = np.where(r >= 0, r // W, -1); rx = np.where(r >= 0, r % W, -1)
    dy_ = np.where(r >= 0, ry - yy, 9); dx_ = np.where(r >= 0, rx - xx, 9)
    chan = land & (acc >= ACC) & (r >= 0)
    runs_all = np.zeros((H, W), np.int32)
    for (a, b) in DIRS:
        m = chan & (dy_ == a) & (dx_ == b)
        run = m.astype(np.int32)
        # run[c] = run[c - d] + 1 along the direction (iterate: at most a few hundred passes)
        for _ in range(400):
            prev = np.zeros_like(run)
            ys0, ys1 = max(0, a), H + min(0, a); xs0, xs1 = max(0, b), W + min(0, b)
            prev[ys0:ys1, xs0:xs1] = run[ys0 - a:ys1 - a, xs0 - b:xs1 - b]
            new = np.where(m, prev + 1, 0)
            if np.array_equal(new, run):
                break
            run = new
        runs_all = np.maximum(runs_all, run)
    dep = np.where(land, Fz - z, 0.0)
    res = {}
    for i in sorted(int(v) for v in np.unique(isl[land])):
        mi = isl == i
        rr = runs_all[mi]
        dm = mi & (dep > 1.0)
        lab_d, nd = ndimage.label(dm, np.ones((3, 3), bool))
        sz = np.bincount(lab_d.ravel())[1:] if nd else np.array([0])
        top = []
        for _ in range(3):
            k = np.unravel_index(int(np.argmax(np.where(mi, runs_all, 0))), runs_all.shape)
            if runs_all[k] < 20:
                break
            top.append(dict(end_rc_frame=[int(k[0] + (win[0] if win else 0)), int(k[1] + (win[1] if win else 0))], run_km=int(runs_all[k])))
            runs_all_k = runs_all.copy()
            runs_all[max(0, k[0] - 60):k[0] + 61, max(0, k[1] - 60):k[1] + 61] = 0
        res[i] = dict(straight_runs_ge20=int((rr >= 20).sum()), straight_runs_ge40=int((rr >= 40).sum()), longest=int(rr.max()) if rr.size else 0,
                      top=top, depressions_gt1m_km2=int(dm.sum()), depressions_ge500km2=int((sz >= 500).sum()), largest_depression_km2=int(sz.max()))
    out[lab_] = res
    print(lab_, json.dumps({k: {kk: v[kk] for kk in ('straight_runs_ge20', 'straight_runs_ge40', 'longest', 'depressions_ge500km2', 'largest_depression_km2')} for k, v in res.items()}))
OUTJ.write_text(json.dumps(out, indent=1), encoding="utf-8")
