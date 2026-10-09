#!/usr/bin/env python3
"""
c1_alignment_baseline_v1.py -- the EARTH BASELINE for the routing QA's grid-alignment index and drainage density
(the author's fidelity specification, point 13: "Freeze proposed new tolerances from reference/pilot evidence before
using them to declare success").

The same measurement as c1_terrain_routing_qa_v1/v2 section 7:
- an epsilon priority-flood fill, D8 steepest receivers and area accumulation;
- potential lines at A0 km2;
- chords 6 cells along the flow;
- the share of chord bearings within +-2.5 deg of the raster axes and diagonals, over the uniform expectation.

It runs on every ETOPO 2022 anchor window (rf1/etopo2022_windows_20260924_v1), resampled isotropically to each
--km-px. The drainage density (km of potential line per km2 of land at A0) is reported too. D8 quantisation gives
natural terrain an index above 1, and this run measures how much.

    python c1_alignment_baseline_v1.py --out <new dir> [--km-px 1.0 2.0] [--a0-km2 10]
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np

import c1_dem_anchors_v1 as DA
import cearoi_erosion_v6 as E5

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"


def measure(z, s_km, a0):
    H, W = z.shape
    land = z > 0.0
    outlets = ~land
    outlets[0, :] = outlets[-1, :] = outlets[:, 0] = outlets[:, -1] = True
    zc = np.asarray(E5.fill_epsilon(z.astype(np.float64), np.ascontiguousarray(outlets), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)
    one = np.full(H * W, s_km, np.float32); zero = np.zeros(H * W, np.float32)
    recv, dist = E5.steepest_receivers(zc.ravel(), outlets.ravel(), one, zero, zero, one, H, W, False)
    recv = np.asarray(recv)
    order = np.argsort(zc.ravel(), kind="stable").astype(np.int32)
    acc = np.zeros(H * W); E5.accumulate_area(order, recv, np.full(H * W, s_km * s_km), acc)
    pot = (acc >= a0) & land.ravel()
    samp = np.nonzero(pot)[0]
    rng = np.random.default_rng(7)
    if samp.size > 200000:
        samp = rng.choice(samp, 200000, replace=False)
    ang = []
    for c in samp:
        t = c; k = 0
        while k < 6 and recv[t] >= 0:
            t = recv[t]; k += 1
        if k < 6:
            continue
        ya, xa = divmod(int(c), W); yb, xb = divmod(int(t), W)
        ang.append(np.degrees(np.arctan2(-(yb - ya), (xb - xa))) % 180.0)
    ang = np.asarray(ang)
    near = np.zeros(ang.size, bool)
    for ad in (0.0, 45.0, 90.0, 135.0):
        near |= np.abs(((ang - ad) + 90.0) % 180.0 - 90.0) <= 2.5
    expected = 4 * 5.0 / 180.0
    seg = np.asarray(dist)[pot & (recv >= 0)] / 1000.0
    dens = float(seg.sum()) / max(float(land.sum()) * s_km * s_km, 1e-9)
    return dict(chords=int(ang.size), raster_axis_share=round(float(near.mean()), 4) if ang.size else None,
                index=round(float(near.mean()) / expected, 3) if ang.size else None, density_km_per_km2=round(dens, 4),
                land_frac=round(float(land.mean()), 3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--km-px", nargs="*", type=float, default=[1.0, 2.0])
    ap.add_argument("--a0-km2", type=float, default=10.0)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    wdir = RF / "etopo2022_windows_20260924_v1"
    res = {}
    for f in sorted(wdir.glob("*.npz")):
        e = np.load(f)
        res[f.stem] = {}
        for s in a.km_px:
            z = DA.resample(e["z"].astype(np.float64), float(np.mean(e["lat"])), s)
            res[f.stem][f"{s:g}km"] = measure(z, s, a.a0_km2)
        print(f.stem, res[f.stem], flush=True)
    idx = {s: [v[f"{s:g}km"]["index"] for v in res.values() if v[f"{s:g}km"]["index"] is not None] for s in a.km_px}
    summary = {f"{s:g}km": dict(index_min=round(min(v), 3), index_p50=round(float(np.median(v)), 3), index_max=round(max(v), 3)) for s, v in idx.items()}
    out.mkdir(parents=True)
    (out / "alignment_baseline.json").write_text(json.dumps(dict(producer=Path(__file__).name, date=str(date.today()), a0_km2=a.a0_km2,
                                                                 source="etopo2022_windows_20260924_v1", windows=res, summary=summary,
                                                                 note="D8 on isotropic resamples of Earth DEMs; the QA index of a build is compared with this band"),
                                                            indent=1), encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
