#!/usr/bin/env python3
"""
l3_range_promote_v1.py -- R90-3 (ADQ-94 confirmed): promote the author-confirmed missed ranges from lone stamps to RANGES.

    python l3_range_promote_v1.py --slug ela_tarem --part <partition dir> --clusters <lone-cluster candidates dir>
        --promote C01:6:cordillera:seaward C02:7:dissected:none --out-part <new partition dir> --out-ranges <new ranges dir>

Each --promote item is CAND:NEW_RANGE_ID:TYPE:FRONT (FRONT = 'seaward' | 'none' | a bearing in degrees).
For each: the candidate cluster's lone pixels (class 5) become class 4 range pixels; the ranges file gains the owner id
(owner, range_mnt; lone_mnt cleared there) and a meta row. Width uses the circled-range instrument
(l3_ranges_from_circles_v1: width_px = 2 x max inscribed distance of the ink; stamps = width_px / characteristic stamp
width). The envelope uses the v13 ladder (KNOTS_W 0.20/0.91/3.74/4.51 stamps -> 3,300/4,640/6,740/8,424 m) x the R23-1
seeded jitter (keys slug, 'env', range id; +-3%). Heights are NOT changed here (Stage C builds the range from its start).
Outputs: <slug>_partition.npz (+ .json) in --out-part (heights copied unchanged beside it as <slug>_elev_feathered.npy),
<slug>_ranges.npz in --out-ranges, and promotion.json (per new range: px, width, envelope, geometry for the atlas, the
ruled type and front for Stage C).
"""
import argparse
import json
import shutil
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

import cearoi_seeds_v1 as SS
import cearoi_sheet_geom_v2 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SEED = 20260918
KNOTS_W = np.array([0.20, 0.91, 3.74, 4.51]); KNOTS_H = np.array([3300.0, 4640.0, 6740.0, 8424.0]); CEIL = 8424.0
CODE = {"alpine": 1, "dissected": 3, "rift": 4, "fjord": 8, "himalayan": 10, "cordillera": 11, "old_glaciated": 17, "volcanic": 18}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--part", required=True)
    ap.add_argument("--clusters", required=True)
    ap.add_argument("--promote", nargs="+", required=True)
    ap.add_argument("--out-part", required=True)
    ap.add_argument("--out-ranges", required=True)
    a = ap.parse_args()
    slug = a.slug
    op, orr = Path(a.out_part), Path(a.out_ranges)
    for o in (op, orr):
        if o.exists():
            raise SystemExit(f"REFUSED: {o} exists")
    P = dict(np.load(Path(a.part) / f"{slug}_partition.npz"))
    cls = P["cls"].copy()
    R = dict(np.load(RF / f"ranges_20260918_v3/{slug}_ranges.npz"))
    rmeta = json.loads(str(R["_meta"]))
    stamp_w = float(rmeta["characteristic_stamp_width_px"])
    lab = np.load(Path(a.clusters) / f"{slug}_lone_clusters.npz")["label"]
    cands = {g["cand"]: g for g in json.loads((Path(a.clusters) / "candidates.json").read_text(encoding="utf-8"))["sheets"][slug]["groups"]}
    g = SG.sheet_geom(slug); dy, dx = g.mean_step_km()
    sea = np.isin(cls, (0, 1))
    _, (iy, ix) = ndimage.distance_transform_edt(~sea, return_indices=True)
    owner, rmnt, lmnt = R["owner"].copy(), R["range_mnt"].copy(), R["lone_mnt"].copy()
    rows = []
    for item in a.promote:
        cand, rid, typ, front = item.split(":")
        rid = int(rid)
        if rid in [int(r["range_id"]) for r in rmeta["ranges"]] or (owner == rid).any():
            raise SystemExit(f"REFUSED: range id {rid} already exists on {slug}")
        m = (lab == cands[cand]["label"]) & (cls == 5)
        ys, xs = np.nonzero(m)
        sl = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
        width_px = 2.0 * float(ndimage.distance_transform_edt(m[sl]).max())
        w_st = width_px / stamp_w
        env = float(min(np.clip(np.interp(w_st, KNOTS_W, KNOTS_H), KNOTS_H[0], CEIL) * SS.jit_factor(SEED, slug, "env", rid, amp=0.03), CEIL))
        cy, cx = float(ys.mean()), float(xs.mean())
        lat, lon = g.latlon(np.array([cy]), np.array([cx]))
        Yk, Xk = (ys - cy) * dy, (xs - cx) * dx
        wv, vv = np.linalg.eigh(np.cov(np.vstack([Xk, -Yk]))); ax = vv[:, 1]
        axis = (np.degrees(np.arctan2(ax[0], ax[1])) + 360) % 180
        sy_, sx_ = iy[int(round(cy)), int(round(cx))], ix[int(round(cy)), int(round(cx))]
        ve, vn = (sx_ - cx) * dx, -(sy_ - cy) * dy
        side = ve * (-ax[1]) + vn * ax[0]
        nb = (np.degrees(np.arctan2(-ax[1], ax[0])) + 360) % 360
        seaward = nb if side > 0 else (nb + 180) % 360
        fb = None if front == "none" else (round(float(seaward), 1) if front == "seaward" else float(front))
        cls[m] = 4; owner[m] = rid; rmnt[m] = True; lmnt[m] = False
        rows.append(dict(range_id=rid, cand=cand, px=int(m.sum()), width_px=round(width_px, 1), width_in_stamps=round(w_st, 2),
                         envelope_m=round(env, 1), centroid_yx=[round(cy), round(cx)], lat=round(float(lat[0]), 2), lon=round(float(lon[0]), 2),
                         axis_bearing_deg=round(float(axis), 1), seaward_flank_bearing_deg=round(float(seaward), 1),
                         type=typ, family_code=CODE[typ], front_bearing_deg=fb))
        rmeta["ranges"].append(dict(range_id=rid, width_px=round(width_px, 1), width_in_stamps=round(w_st, 2),
                                    promoted_from=f"lone cluster {cand} (R90-3)", mountain_px=int(m.sum())))
    op.mkdir(parents=True); orr.mkdir(parents=True)
    Pm = json.loads(str(P["_meta"]))
    Pm.update(producer=Path(__file__).name, generation=op.name, date=str(date.today()), derived_from=Path(a.part).name,
              authority="R90-3 (ADQ-94 confirmed)", change=f"lone stamps promoted to ranges: {[r['cand'] + '->R' + str(r['range_id']) for r in rows]}")
    P.update(cls=cls, _meta=np.array(json.dumps(Pm)))
    np.savez_compressed(op / f"{slug}_partition.npz", **P)
    (op / f"{slug}_partition.json").write_text(json.dumps(Pm, indent=1), encoding="utf-8")
    shutil.copy2(Path(a.part) / f"{slug}_elev_feathered.npy", op / f"{slug}_elev_feathered.npy")
    rmeta.update(generation=orr.name, promoted=[r["range_id"] for r in rows], promoted_authority="R90-3")
    R.update(owner=owner, range_mnt=rmnt, lone_mnt=lmnt, _meta=np.array(json.dumps(rmeta)))
    np.savez_compressed(orr / f"{slug}_ranges.npz", **R)
    (op / "promotion.json").write_text(json.dumps(dict(producer=Path(__file__).name, slug=slug, date=str(date.today()),
                                                       authority="R90-3", ranges=rows), indent=1), encoding="utf-8")
    for r in rows:
        print(slug, r["cand"], "-> R%02d" % r["range_id"], r["px"], "px, width", r["width_in_stamps"], "stamps, envelope", r["envelope_m"], "m,", r["type"], "front", r["front_bearing_deg"])


if __name__ == "__main__":
    main()
