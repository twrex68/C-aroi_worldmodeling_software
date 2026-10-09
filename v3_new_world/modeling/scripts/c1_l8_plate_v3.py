#!/usr/bin/env python3
"""
c1_l8_plate_v3.py -- v2 + cearoi_sheet_geom_v1 (Polnaria plates).

c1_l8_plate_v2.py -- v1 + VALLEY LAKES (breached mountain valleys' floor lakes, driver v7+) drawn in the
ruled-lake blue, and breached-valley outlines optional. v1 cannot read them.

c1_l8_plate_v1.py -- L8 review plate for one routed sheet (R28 1:1 plate rule; master prompt §7
render discipline: hypsometric tint x hillshade base).

    python c1_l8_plate_v1.py --gen l8_routing_20260923_v5_p5 --slug ela_tarem --scale 3

Layers: house relief (cearoi_render_v1.render); land draining to an ENDORHEIC terminal (dest_kind 2)
washed ochre; terminal lakes (hypsometric extent) salt-teal; ruled lakes blue; rivers from the
annual discharge, max-pooled per block, coloured and widened by class (5 / 50 / 500 / 5,000 /
50,000 m3/s). A legend strip carries the sheet's numbers from the routing report.
Writes <gen>/<slug>_l8_plate.png and a copy to Review/overlays and ai output/ (R16 convention).
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_native_geom_v1 as G
import cearoi_render_v1 as RD
import cearoi_sheet_geom_v2 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFIT = RF / "c1/refit_drymatched_20260918"
PUB = PROJECT / "Review/overlays and ai output"
RIVER_COL = {1: (120, 170, 215), 2: (70, 130, 200), 3: (35, 95, 185), 4: (20, 60, 160), 5: (10, 30, 120)}


def elev_path(slug):
    if slug == "lp":
        return RF / "heights_v15_20260921_v1/lp_elev_v15.npy"
    if slug == "ela_tarem":
        return RF / "heights_v14_20260921_v2/ela_tarem_elev_v14.npy"
    return RF / f"heights_v14_20260920_v1/{slug}_elev_v14.npy"


def pool(a, f, fn):
    H, W = a.shape
    h, w = H // f, W // f
    b = a[:h * f, :w * f].reshape(h, f, w, f)
    return fn(fn(b, axis=3), axis=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gen", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--scale", type=int, default=3)
    a = ap.parse_args()
    GEN = RF / a.gen
    out = GEN / f"{a.slug}_l8_plate.png"
    if out.exists():
        raise SystemExit("REFUSED: plate exists")
    f = a.scale
    L8 = np.load(GEN / f"{a.slug}_l8.npz")
    rep = json.loads((GEN / f"{a.slug}_l8_report.json").read_text(encoding="utf-8"))
    z = np.load(SG.elev_path(a.slug)).astype(np.float32)
    P = np.load(SG.partition_path(a.slug))
    cls, lake = P["cls"], P["lake_id"]
    nt = SG.sheet_geom(a.slug)
    dy, dx = nt.mean_step_km()
    zs = pool(z, f, np.mean)
    cls_s = pool(cls.astype(np.int16), f, np.min)
    lake_s = pool(lake.astype(np.int16), f, np.max)
    img = RD.render(zs, (dy + dx) / 2 * f, cls=cls_s, lake_id=None).astype(np.float64)
    dk = pool(L8["dest_kind"].astype(np.int16), f, np.max)
    endo = dk == 2
    img[endo] = img[endo] * 0.6 + np.array([214, 160, 70]) * 0.4
    tl = pool(L8["terminal_lake"].astype(np.int16), f, np.max) > 0
    img[tl] = (122, 176, 168)
    img[lake_s > 0] = RD.LAKE
    if "valley_lake" in L8.files:
        vl = pool(L8["valley_lake"].astype(np.int16), f, np.max) > 0
        img[vl] = (120, 170, 214)
    rcl = pool(L8["river_class"].astype(np.int16), f, np.max)
    for c in range(1, 6):
        m = rcl >= c
        if c >= 3:
            m = ndimage.binary_dilation(m, iterations=c - 2)
        img[m & (lake_s == 0)] = RIVER_COL[c]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    W_, H_ = im.size
    strip = 150
    canvas = Image.new("RGB", (W_, H_ + strip), (250, 250, 247))
    canvas.paste(im, (0, 0))
    d = ImageDraw.Draw(canvas)
    lnd, res, rv = rep["land"], rep["reservoirs"], rep["rivers_top"]
    mb = rep["checks"]["mass_km3"]
    lines = [f"L8 pilot -- {a.slug} -- {a.gen}   (R74-1..4; heights untouched; 1 px = {f} native px)",
             f"land runoff ratio {lnd['runoff_ratio']:.3f}   endorheic (water balance) {lnd['endorheic_pct']:.1f}% of land   "
             f"reservoirs {res['n']:,}: {res['spill']:,} spill / {res['endorheic']:,} endorheic",
             f"largest mouth {rv[0]['q_m3s']:,.0f} m3/s at {rv[0]['lat']:.1f}, {rv[0]['lon']:.1f} (phases {rv[0]['q_min_phase']:,.0f}-{rv[0]['q_max_phase']:,.0f})   "
             f"mass km3/yr: in {mb['runoff_in']:,.0f} = sea {mb['sea']:,.0f} + terminal {mb['terminal']:,.0f} + reservoir evap {mb['reservoir_evap']:,.0f}",
             "ruled lakes: " + "; ".join(f"{t['lakes']} out {t['outflow_m3s']:,.0f} m3/s{' DEFICIT' if t['FLAG'] else ''}" for t in rep["ruled_lakes"])]
    for k, s in enumerate(lines):
        d.text((12, H_ + 10 + 22 * k), s, fill=(30, 30, 30))
    x0 = 12
    for c, lab in zip(range(1, 6), ["5", "50", "500", "5,000", "50,000 m3/s"]):
        d.rectangle([x0, H_ + 118, x0 + 26, H_ + 132], fill=RIVER_COL[c]); d.text((x0 + 32, H_ + 118), lab, fill=(30, 30, 30)); x0 += 110
    for col, lab in [((214, 160, 70), "endorheic catchment"), ((122, 176, 168), "terminal lake"), (RD.LAKE, "ruled lake"), ((120, 170, 214), "valley lake (breached)")]:
        d.rectangle([x0, H_ + 118, x0 + 26, H_ + 132], fill=col); d.text((x0 + 32, H_ + 118), lab, fill=(30, 30, 30)); x0 += 170
    canvas.save(out)
    PUB.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out, PUB / f"{a.gen}_{a.slug}_l8_plate.png")
    print(f"wrote {out.relative_to(PROJECT)} ({W_}x{H_ + strip}) and the Review copy")


if __name__ == "__main__":
    main()
