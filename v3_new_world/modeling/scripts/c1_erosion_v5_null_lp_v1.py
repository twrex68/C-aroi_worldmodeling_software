#!/usr/bin/env python3
"""
c1_erosion_v5_null_lp_v1.py -- architecture §B null regression on the FULL LP sheet: engine v5 with every new
option off (uplift None, ceiling None, acc_crit 0, stop None) must reproduce engine v4 bit-for-bit on the heights
v14 LP re-pilot inputs (l3_lp_repilot_v1: v13 heights + the S1 fabric seed, the R36 class-K field, D 2e-3,
dt 2e4, 10 steps, drain mode, the re-pilot's protect / outlets / affine geometry).

    python c1_erosion_v5_null_lp_v1.py --out <new dir>

Writes report.json (the equality verdict, max |v4 - v13 input|, timings of both engines). No heights are kept
(the v4 result is by construction the pre-clamp v14 intermediate, already reproduced by the v14 generation).
"""
import argparse
import json
import time
from datetime import date
from pathlib import Path

import numpy as np

import cearoi_districts_loader_v1 as L
import cearoi_erosion_v4 as E4
import cearoi_erosion_v5 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_operators_v1 as OPS
import l3_detail_candidates_v1 as R1
import l3_detail_round2_v1 as R2

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SLUG, BLOCK = "lp", 96


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    out = Path(ap.parse_args().out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    t0 = time.perf_counter()
    dl = L.load_districts(SLUG, purpose="terrain")
    hts, part = RF / "heights_v13_20260920_v3", RF / "partition_20260920_v3"
    z0 = np.load(hts / f"{SLUG}_elev_v13.npy").astype(np.float32)
    aux = np.load(hts / f"{SLUG}_elev_v13_aux.npz", allow_pickle=False)
    pz = np.load(part / f"{SLUG}_partition.npz", allow_pickle=False)
    cls, lake_id = pz["cls"], pz["lake_id"]
    H, W = z0.shape
    protect = (aux["protect"] > 0) | np.isin(cls, (0, 1, 2, 3)) | (lake_id > 0)
    outlets = np.isin(cls, (0, 1))
    dist_px = np.kron(dl["district"], np.ones((BLOCK, BLOCK), np.uint8))
    pad_h, pad_w = H - dist_px.shape[0], W - dist_px.shape[1]
    if pad_h or pad_w:
        dist_px = np.pad(dist_px, ((0, max(0, pad_h)), (0, max(0, pad_w))), mode="edge")
    dist_px = dist_px[:H, :W]
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{SLUG}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine()
    lat = c0 + np.add.outer(cy * np.arange(H, dtype=np.float64), cx * np.arange(W, dtype=np.float64))
    WH, WW = nt.world_shape
    geom = E4.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
    del lat
    step = float(np.mean(nt.mean_step_km()))
    amp = R1.class_field(dist_px, R2.AMP2, z0.shape)
    kf = R1.class_field(dist_px, R2.K2, z0.shape, smooth_px=48)
    z1, _ = OPS.op_fabric(z0, amp * 0.6, 8.0, step, "lp-repilot", protect=protect)
    del amp
    prm = dict(K=kf.astype(np.float64), D=2.0e-3, n_steps=10, dt=2.0e4)
    ta = time.perf_counter()
    a, ra = E4.erode(z1, geom=geom, protect=protect.astype(np.uint8), outlets=outlets, params=prm, fill_mode="drain")
    tb = time.perf_counter()
    b, rb = E5.erode(z1, geom=geom, protect=protect.astype(np.uint8), outlets=outlets, params=prm, fill_mode="drain")
    tc = time.perf_counter()
    same = bool(np.array_equal(a, b))
    strip = lambda st: [{k: v for k, v in s.items() if k != "seconds"} for s in st]
    same_steps = strip(ra["steps"]) == strip(rb["steps"])
    out.mkdir(parents=True)
    rep = dict(producer=Path(__file__).name, date=str(date.today()),
               authority="architecture §B null regression (R84-2, R85-3)",
               inputs=dict(heights="heights_v13_20260920_v3/lp", partition="partition_20260920_v3/lp",
                           recipe="l3_lp_repilot_v1 (fabric seed 0.6x, R36 class-K, D 2e-3, dt 2e4, 10 steps, drain)"),
               bit_exact_z=same, bit_exact_step_records=same_steps,
               max_abs_change_vs_input_m=round(float(np.abs(a - z1).max()), 3),
               seconds=dict(v4=round(tb - ta, 1), v5=round(tc - tb, 1), total=round(tc - t0, 1)),
               v4_warm_step_s=ra["seconds_warm_step"], v5_warm_step_s=rb["seconds_warm_step"])
    (out / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))
    if not (same and same_steps):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
