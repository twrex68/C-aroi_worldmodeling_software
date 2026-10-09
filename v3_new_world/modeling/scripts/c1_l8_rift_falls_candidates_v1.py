#!/usr/bin/env python3
"""
c1_l8_rift_falls_candidates_v1.py -- R80: candidate FALLS / PASS sites on the Riftlands rim, for the author to choose.

The rim has no authored pass corridor touching it (the nearest pass, class 9, is 112 px out in the NNE range at 2,070 m).
Following the author ("a few penetrate in stunning falls near areas where the rim is lower/eroded, these are also the
usual locations where there are passes"), this finds the LOW, ERODED places on the rim:
  * rim crest per direction: along 1,440 rays from the interior boundary outward (0-120 px), the crest = max height,
    with its position;
  * candidates = local minima of the crest over +/-8 deg of arc, with the outside flow arriving at the rim foot there
    (max annual Q within 12 px outside the wall, from the v12 LP routing);
  * ranking: crest drop below the rim median (lower = better), then the arriving flow.
Writes rf1/l8_rift_falls_candidates_20260923_v1/candidates.json + a numbered locator plate (+ Review copy).
Nothing is wired in until the author chooses.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_render_v1 as RD
import cearoi_sheet_geom_v2 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
OUT = RF / "l8_rift_falls_candidates_20260923_v1"
PUB = PROJECT / "Review/overlays and ai output"
L8 = RF / "l8_routing_20260923_v12_r4_lp/lp_l8.npz"
NA = 1440


def main():
    if OUT.exists():
        raise SystemExit("REFUSED: exists")
    P = np.load(SG.partition_path("lp"))
    cls, land = P["cls"], P["land_final"].astype(bool)
    z = np.load(SG.elev_path("lp")).astype(np.float64)
    Q = np.load(L8)["Q_ann_m3s"]
    interior = ndimage.binary_fill_holes((cls == 10) & land)
    ys, xs = np.nonzero(interior)
    cy, cx = float(ys.mean()), float(xs.mean())
    edge = interior & ~ndimage.binary_erosion(interior)
    ey, ex = np.nonzero(edge)
    ea = np.arctan2(ey - cy, ex - cx)
    er = np.hypot(ey - cy, ex - cx)
    bins = ((ea + np.pi) / (2 * np.pi) * NA).astype(int) % NA
    rb = np.full(NA, -1.0); np.maximum.at(rb, bins, er)
    ok = rb > 0
    rb = np.interp(np.arange(NA), np.arange(NA)[ok], rb[ok], period=NA)
    ang = (np.arange(NA) + 0.5) / NA * 2 * np.pi - np.pi
    steps = np.arange(0, 121)
    crest = np.zeros(NA); cyx = np.zeros((NA, 2), int); qin = np.zeros(NA); fyx = np.zeros((NA, 2), int)
    for k, a in enumerate(ang):
        rr = rb[k] + steps
        iy = np.clip(np.rint(cy + rr * np.sin(a)).astype(int), 0, z.shape[0] - 1)
        ix = np.clip(np.rint(cx + rr * np.cos(a)).astype(int), 0, z.shape[1] - 1)
        zz = np.where(land[iy, ix], z[iy, ix], -1e9)
        j = int(np.argmax(zz[:80])) if (zz[:80] > -1e8).any() else 0
        crest[k] = zz[j]; cyx[k] = (iy[j], ix[j])
        foot = slice(3, 16)
        qq = Q[iy[foot], ix[foot]]
        qin[k] = float(qq.max()); jj = int(np.argmax(qq)); fyx[k] = (iy[foot][jj], ix[foot][jj])
    med = float(np.median(crest))
    w = int(NA * 8 / 360)
    lmin = crest == ndimage.minimum_filter1d(crest, size=2 * w + 1, mode="wrap")
    geo = SG.sheet_geom("lp")
    cands = []
    for k in np.nonzero(lmin)[0]:
        la, lo = geo.latlon(float(cyx[k][0]), float(cyx[k][1]))
        floor_z = float(np.percentile(z[interior & (np.hypot(*(np.mgrid[0:1, 0:1])) >= 0)][::97], 5)) if False else None
        cands.append(dict(theta_deg=round(float(np.degrees(ang[k])), 1), crest_m=round(float(crest[k]), 0),
                          below_median_m=round(med - float(crest[k]), 0), inflow_m3s=round(float(qin[k]), 1),
                          crest_yx=[int(cyx[k][0]), int(cyx[k][1])], foot_yx=[int(fyx[k][0]), int(fyx[k][1])],
                          lat=round(float(la), 2), lon=round(float(lo), 2)))
    cands.sort(key=lambda c: (-c["below_median_m"], -c["inflow_m3s"]))
    for i, c in enumerate(cands, 1):
        c["id"] = i
    fz = z[interior]
    floor_p5 = float(np.percentile(fz, 5))
    for c in cands:
        c["drop_to_floor_m"] = round(c["crest_m"] - floor_p5, 0)
    OUT.mkdir()
    (OUT / "candidates.json").write_text(json.dumps(dict(
        producer=Path(__file__).name, authority="R80 (author: falls where the rim is lower/eroded; also the passes)",
        rim_crest_median_m=med, floor_p5_m=floor_p5, n=len(cands), candidates=cands), indent=1), encoding="utf-8")
    pad = 220
    y0, y1, x0, x1 = int(ys.min() - pad), int(ys.max() + pad), int(xs.min() - pad), int(xs.max() + pad)
    step = float(np.mean(geo.mean_step_km()))
    img = RD.render(z[y0:y1:2, x0:x1:2], step * 2, cls=cls[y0:y1:2, x0:x1:2])
    rv = (Q[y0:y1:2, x0:x1:2] >= 50) & land[y0:y1:2, x0:x1:2]
    img[rv] = (40, 90, 190)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    for c in cands[:12]:
        yy, xx = (c["crest_yx"][0] - y0) / 2, (c["crest_yx"][1] - x0) / 2
        d.ellipse([xx - 9, yy - 9, xx + 9, yy + 9], outline=(230, 20, 20), width=3)
        d.text((xx + 11, yy - 7), f"{c['id']}", fill=(160, 0, 0))
    lines = [f"R80 candidate falls/pass sites on the Riftlands rim (red circles = lowest rim saddles; blue = rivers >= 50 m3/s). North up. Rim crest median {med:.0f} m."]
    for c in cands[:12]:
        lines.append(f"{c['id']}: crest {c['crest_m']:.0f} m ({c['below_median_m']:+.0f} below median), outside flow at the rim foot {c['inflow_m3s']:,.0f} m3/s, "
                     f"drop to floor ~{c['drop_to_floor_m']:.0f} m, {c['lat']}N {c['lon']}E")
    canvas = Image.new("RGB", (im.size[0], im.size[1] + 16 * len(lines) + 12), (250, 250, 247))
    canvas.paste(im, (0, 0)); d2 = ImageDraw.Draw(canvas)
    for i, s_ in enumerate(lines):
        d2.text((8, im.size[1] + 6 + 16 * i), s_, fill=(20, 20, 20))
    pp = OUT / "rift_falls_candidates_plate.png"
    canvas.save(pp)
    PUB.mkdir(parents=True, exist_ok=True)
    shutil.copy2(pp, PUB / "R80_rift_falls_candidates_plate.png")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
