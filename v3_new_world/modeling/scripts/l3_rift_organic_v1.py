#!/usr/bin/env python3
"""
l3_rift_organic_v1.py -- LP Riftlands ORGANIC RIM (R78-1, 2026-09-23), before L8 routes LP.

The author: "in a prior iteration we gave some fractal edging to the riftlands so it wasn't a exact circle
that looked artificial, can we do so here to give it a more natural/organic shape without impacting the
size more then ~5% before we run hydrology on LP?"

Prior work (measured): v13's R9 rim noise (RIFT_EDGE_FRAC 0.09 on the signed distance, ONE scale r/6)
survives in v15 -- floor-outline radius std 2.55% (383-442 px about 417) -- but a single long wavelength
gives a few smooth lobes that still read as a circle.

Method: a seeded multi-octave 2-D DOMAIN WARP in a band around the rim, h16(p) = h15(p + D(p)):
  * D = sum over octaves (160/80/40/20/10 px) of two smoothed-white-noise fields (y, x), each octave
    weighted (scale/160)^0.8, the sum scaled to std AMP_FRAC x R (4% of the 417-px radius);
  * weight w = cosine taper to 0 at |r - R| = BAND_PX (80 px), times (1 - smoothed mountain mask:
    range/lone/hill/passes/valley), so authored mountains (Num Ri) do not move; w = 0 everywhere else;
  * the floor, canyon walls and rim lift move TOGETHER (textures stay coherent); bilinear resampling;
  * fold check: min det(I + grad D) must stay > 0.3, else the amplitude is scaled down and retried;
  * area check: the connected floor (z < -100 m) and the rift class must stay within +/-5% (target ~0);
  * the SAME warp is applied to the partition's cls (nearest) and to the R35-1 canyon mask + t field.
Pixels outside the band are BIT-IDENTICAL to v15 (asserted). Sil craters (r <= 175 px) are untouched.
Seeds: cearoi_seeds_v1, project seed 20260918, keys ("lp", "rift_organic", axis, octave).

Outputs (new generations; originals kept):
  heights_v16_20260923_v1/lp_elev_v16.npy + lp_elev_v16.json
  partition_20260923_v5/lp_partition.npz (+ .json)
  lp_rift_canyon_20260923_v2.npz (+ .json)
  heights_v16_20260923_v1/lp_rift_organic_diff_plate.png (+ Review copy)
"""
import json
import shutil
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_render_v1 as RD
import cearoi_seeds_v1 as SS
import cearoi_sheet_geom_v1 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB = PROJECT / "Review/overlays and ai output"
SEED = 20260918
OCT_PX = (160, 80, 40, 20, 10)
AMP_FRAC = 0.04
BAND_PX = 80
MTN_CLS = (4, 5, 6, 7, 8, 9)
H_IN = RF / "heights_v15_20260921_v1/lp_elev_v15.npy"
P_IN = RF / "partition_20260920_v3/lp_partition.npz"
C_IN = RF / "lp_rift_canyon_20260920_v1.npz"
OUT_H = RF / "heights_v16_20260923_v1"
OUT_P = RF / "partition_20260923_v5"
OUT_C = RF / "lp_rift_canyon_20260923_v2.npz"


def floor_area(zw, cy, cx):
    f = zw < -100.0
    lab, _ = ndimage.label(f)
    k = lab[int(round(cy)), int(round(cx))]
    return int((lab == k).sum()) if k else int(f.sum())


def main():
    for p in (OUT_H, OUT_P, OUT_C):
        if p.exists():
            raise SystemExit(f"REFUSED: {p.name} exists")
    z = np.load(H_IN)
    P = dict(np.load(P_IN))
    cls = P["cls"]
    Cz = dict(np.load(C_IN))
    Hh, Ww = z.shape
    canyon = np.unpackbits(Cz["canyon"])[:Hh * Ww].reshape(Hh, Ww).astype(bool)
    tq = Cz["t_q8"]
    ys, xs = np.nonzero(cls == 10)
    cy, cx = float(ys.mean()), float(xs.mean())
    pad = BAND_PX + 120
    R0 = float(np.sqrt((cls == 10).sum() / np.pi))
    y0, y1 = int(cy - R0 - pad), int(cy + R0 + pad)
    x0, x1 = int(cx - R0 - pad), int(cx + R0 + pad)
    sl = (slice(y0, y1), slice(x0, x1))
    zw = z[sl].astype(np.float64)
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    r = np.hypot(Y - cy, X - cx)
    # rim radius = mean radius of the v15 floor outline
    f15 = zw < -100.0
    lab, _ = ndimage.label(f15)
    f15 = lab == lab[int(round(cy)) - y0, int(round(cx)) - x0]
    edge = f15 & ~ndimage.binary_erosion(f15)
    R = float(np.hypot(Y[edge] - cy, X[edge] - cx).mean())
    taper = np.where(np.abs(r - R) < BAND_PX, 0.5 * (1 + np.cos(np.pi * (r - R) / BAND_PX)), 0.0)
    mtn = np.isin(cls[sl], MTN_CLS).astype(np.float64)
    mtn_s = np.clip(ndimage.gaussian_filter(ndimage.binary_dilation(mtn > 0, iterations=10).astype(float), 5.0) * 1.5, 0, 1)
    w = taper * (1.0 - mtn_s)
    shp = zw.shape
    D = []
    for ax in ("y", "x"):
        acc = np.zeros(shp)
        for o in OCT_PX:
            f = ndimage.gaussian_filter(SS.rng(SEED, "lp", "rift_organic", ax, o).standard_normal(shp), o / 3.0)
            acc += (o / OCT_PX[0]) ** 0.8 * f / f.std()
        D.append(acc)
    norm = np.sqrt(np.mean((D[0] ** 2 + D[1] ** 2)[taper > 0.5]) / 2.0)
    amp = AMP_FRAC * R
    for attempt in range(8):
        dy = D[0] / norm * amp * w
        dx = D[1] / norm * amp * w
        gyy, gyx = np.gradient(dy); gxy, gxx = np.gradient(dx)
        det = (1 + gyy) * (1 + gxx) - gyx * gxy
        if det.min() > 0.3:
            break
        amp *= 0.8
    zn = ndimage.map_coordinates(zw, [Y - y0 + dy, X - x0 + dx], order=1, mode="nearest")
    zn = np.where(w > 0, zn, zw)
    cls_n = ndimage.map_coordinates(cls[sl].astype(np.float64), [Y - y0 + dy, X - x0 + dx], order=0, mode="nearest").astype(np.uint8)
    cls_n = np.where(w > 0, cls_n, cls[sl])
    can_n = ndimage.map_coordinates(canyon[sl].astype(np.float64), [Y - y0 + dy, X - x0 + dx], order=0, mode="nearest") > 0.5
    can_n = np.where(w > 0, can_n, canyon[sl])
    tq_n = np.rint(ndimage.map_coordinates(tq[sl].astype(np.float64), [Y - y0 + dy, X - x0 + dx], order=1, mode="nearest")).astype(np.uint8)
    tq_n = np.where(w > 0, tq_n, tq[sl])
    a15, a16 = floor_area(zw, cy - y0, cx - x0), floor_area(zn, cy - y0, cx - x0)
    c15, c16 = int((cls[sl] == 10).sum()), int((cls_n == 10).sum())
    dA_floor, dA_cls = a16 / a15 - 1, c16 / c15 - 1
    assert abs(dA_floor) <= 0.05 and abs(dA_cls) <= 0.05, (dA_floor, dA_cls)
    # outline roughness before/after
    f16 = zn < -100.0
    lab2, _ = ndimage.label(f16)
    f16 = lab2 == lab2[int(round(cy)) - y0, int(round(cx)) - x0]

    def outline(m):
        e = m & ~ndimage.binary_erosion(m)
        ang = np.arctan2(Y[e] - cy, X[e] - cx); rr = np.hypot(Y[e] - cy, X[e] - cx)
        idx = np.digitize(ang, np.linspace(-np.pi, np.pi, 721))
        rmax = np.array([rr[idx == i].max() for i in range(1, 721) if (idx == i).any()])
        perim = int(e.sum())
        return dict(radius_std_pct=round(float(100 * rmax.std() / rmax.mean()), 2), rmin=round(float(rmax.min()), 1),
                    rmax=round(float(rmax.max()), 1), perimeter_px=perim)
    o15, o16 = outline(f15), outline(f16)
    z16 = z.copy(); z16[sl] = zn.astype(z.dtype)
    cls16 = cls.copy(); cls16[sl] = cls_n
    can16 = canyon.copy(); can16[sl] = can_n
    tq16 = tq.copy(); tq16[sl] = tq_n
    outside = np.ones_like(z, bool); outside[sl] = w <= 0
    assert np.array_equal(z16[outside], z[outside]) and np.array_equal(cls16[outside], cls[outside])
    js = json.loads((RF / "heights_v15_20260921_v1/lp_elev_v15.json").read_text(encoding="utf-8"))
    for c_ in js["craters"]:
        (wy0, wx0, wy1, wx1) = c_["window"]
        assert np.array_equal(z16[wy0:wy1 + 1, wx0:wx1 + 1], z[wy0:wy1 + 1, wx0:wx1 + 1]), c_["name"]
    OUT_H.mkdir(); OUT_P.mkdir()
    np.save(OUT_H / "lp_elev_v16.npy", z16)
    meta = dict(producer=Path(__file__).name, slug="lp", generation=OUT_H.name, date=str(date.today()),
                authority="R78-1 (author: organic Riftlands rim, size within ~5%, before LP hydrology)",
                base=str(H_IN.relative_to(RF)), craters=js["craters"],
                method=dict(kind="band-limited seeded 2-D domain warp", octaves_px=OCT_PX, weight_exp=0.8,
                            amp_frac_of_R=AMP_FRAC, amp_px_used=round(amp, 2), band_px=BAND_PX, rim_radius_px=round(R, 1),
                            centre_yx=[round(cy, 1), round(cx, 1)], mountain_classes_frozen=MTN_CLS,
                            min_det_jacobian=round(float(det.min()), 3), seed=SEED,
                            seed_keys=["lp", "rift_organic", "<axis y|x>", "<octave px>"], seed_schema=SS.SEED_SCHEMA),
                area=dict(floor_px_v15=a15, floor_px_v16=a16, floor_change_pct=round(100 * dA_floor, 2),
                          rift_class_px_v15=c15, rift_class_px_v16=c16, rift_class_change_pct=round(100 * dA_cls, 2)),
                outline=dict(v15=o15, v16=o16),
                checks=dict(outside_band_bit_identical=True, sil_crater_windows_bit_identical=True),
                supersedes_for_lp_hydrology=str(H_IN.relative_to(RF)))
    (OUT_H / "lp_elev_v16.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    P["cls"] = cls16
    Pm = json.loads(str(P["_meta"])); Pm.update(producer=Path(__file__).name, generation=OUT_P.name, date=str(date.today()),
                                                derived_from="partition_20260920_v3/lp_partition.npz",
                                                change="rift class (10) warped with the heights_v16 rim warp; all else identical")
    P["_meta"] = np.array(json.dumps(Pm))
    np.savez_compressed(OUT_P / "lp_partition.npz", **P)
    (OUT_P / "lp_partition.json").write_text(json.dumps(Pm, indent=1), encoding="utf-8")
    Cm = json.loads(str(Cz["_meta"])) if "_meta" in Cz else {}
    Cm.update(producer=Path(__file__).name, date=str(date.today()), derived_from="lp_rift_canyon_20260920_v1.npz",
              change="canyon mask + t field warped with the heights_v16 rim warp (R78-1)")
    np.savez_compressed(OUT_C, canyon=np.packbits(can16, axis=None), t_q8=tq16, shape=np.array(z.shape), _meta=np.array(json.dumps(Cm)))
    OUT_C.with_suffix(".json").write_text(json.dumps(dict(Cm, canyon_px_v1=int(canyon.sum()), canyon_px_v2=int(can16.sum())), indent=1),
                                          encoding="utf-8")
    # diff plate: v15 | v16 side by side, relief, window at full res / 2
    step = np.mean(SG.sheet_geom("lp").mean_step_km())
    a_ = RD.render(zw[::2, ::2], step * 2); b_ = RD.render(zn[::2, ::2], step * 2)
    for im_, m_ in ((a_, f15[::2, ::2]), (b_, f16[::2, ::2])):
        e = m_ & ~ndimage.binary_erosion(m_)
        im_[e] = (200, 30, 30)
    gap = 12
    canvas = np.full((a_.shape[0] + 60, a_.shape[1] * 2 + gap, 3), 250, np.uint8)
    canvas[:a_.shape[0], :a_.shape[1]] = a_; canvas[:a_.shape[0], a_.shape[1] + gap:] = b_
    im = Image.fromarray(canvas); d = ImageDraw.Draw(im)
    d.text((8, a_.shape[0] + 6), f"v15 (left)  floor outline radius std {o15['radius_std_pct']}%, perimeter {o15['perimeter_px']} px", fill=(20, 20, 20))
    d.text((a_.shape[1] + gap + 8, a_.shape[0] + 6), f"v16 (right)  radius std {o16['radius_std_pct']}%, perimeter {o16['perimeter_px']} px", fill=(20, 20, 20))
    d.text((8, a_.shape[0] + 26), f"R78-1 organic rim: floor area {100*dA_floor:+.2f}%, rift class {100*dA_cls:+.2f}%; mountains, craters and all "
                                  f"pixels beyond +/-{BAND_PX} px of the rim unchanged. Red = floor outline (z < -100 m).", fill=(20, 20, 20))
    pp = OUT_H / "lp_rift_organic_diff_plate.png"
    im.save(pp)
    PUB.mkdir(parents=True, exist_ok=True)
    shutil.copy2(pp, PUB / "R78-1_lp_rift_organic_diff_plate.png")
    print(f"R78-1 done: amp {amp:.1f} px, min det {det.min():.3f}; floor {a15:,} -> {a16:,} px ({100*dA_floor:+.2f}%), "
          f"rift class {100*dA_cls:+.2f}%; outline radius std {o15['radius_std_pct']}% -> {o16['radius_std_pct']}%, "
          f"perimeter {o15['perimeter_px']} -> {o16['perimeter_px']} px")


if __name__ == "__main__":
    main()
