#!/usr/bin/env python3
"""
l3_rift_organic_v4.py -- v3 with a FLATTER rim spectrum. v3 moved the outline only at the big-lobe scale
(radius std 2.59 -> 4.74%, perimeter 2,629 -> 2,635 px): with spectrum exponent 0.7 the 40-px bays were
~2.5 px deep, so the rim read as a blob. v4: exponent 0.3 and an extra 20-px octave, so bays and promontories
appear at every scale. Outputs: heights_v16_20260923_v4/, partition_20260923_v8/, lp_rift_canyon_20260923_v5.npz.

l3_rift_organic_v3.py -- v2 with the RIM RADIUS fixed. v2 took R as the mean radius of ALL floor-mask edge pixels,
including the rims of raised islands inside the badlands floor texture, so R = 332 px instead of ~417: the
remap band sat inside the floor and the true rim lay at the faded edge (outline std only 2.59 -> 2.92%).
v3 fills the floor mask's holes and takes R from the outer outline (max radius per angle, averaged); band
+/-100 px. Outputs: heights_v16_20260923_v3/, partition_20260923_v7/, lp_rift_canyon_20260923_v4.npz.

l3_rift_organic_v2.py -- R78-1 organic Riftlands rim, second method.

WHY v2. v1's band-limited 2-D domain warp had to keep det(I + grad D) > 0.3 to avoid folding the terrain,
which forced its amplitude from 16.7 px down to 3.5 px: the outline stayed a circle (radius std 2.59% ->
2.60%). A smooth invertible warp cannot make wiggles taller than about a tenth of their wavelength.

METHOD (radial remap, fold-free by construction). Around the rift centre, each ray is remapped
monotonically:  z16(r, th) = z15(r - u(th) * w(r), th),  w = cosine taper to 0 at |r - R| = BAND_PX.
The floor, canyon wall and rim lift move together along the ray, so their profile is preserved. Because
dr'/dr = 1 - u w' > 0 for |u| < 2 BAND_PX / pi, no ray can fold.
  u(th): periodic fractal on the circle, the sum of Fourier-like octaves with wavelengths 650 / 325 / 160 /
  80 / 40 px along the rim. Each octave is smoothed periodic white noise, amplitude A x (lambda/650)^0.7
  (bays and promontories at every scale), scaled so the rim amplitude std is AMP_FRAC x R (6%).
  u = 0 in angular sectors where mountains (range/lone/hill/passes/valley) sit in the band (Num Ri stays),
  with a smooth fade.
  The mean of u is re-centred by bisection so the floor area stays within +/-1% (the cap is 5%).
The same remap is applied to the rift class (nearest) and the R35-1 canyon mask + t field. Outside the
band: bit-identical (asserted). Sil craters (r <= 175 px): untouched (asserted).
Seeds: cearoi_seeds_v1, project seed 20260918, keys ("lp", "rift_organic_v2", octave).
Outputs: heights_v16_20260923_v2/, partition_20260923_v6/, lp_rift_canyon_20260923_v3.npz, diff plate.
v1's outputs (heights_v16_20260923_v1 etc.) are kept as the record of the ineffective method.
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
WAVE_PX = (650, 325, 160, 80, 40, 20)
SPEC_EXP = 0.3
AMP_FRAC = 0.06
BAND_PX = 100
MTN_CLS = (4, 5, 6, 7, 8, 9)
H_IN = RF / "heights_v15_20260921_v1/lp_elev_v15.npy"
P_IN = RF / "partition_20260920_v3/lp_partition.npz"
C_IN = RF / "lp_rift_canyon_20260920_v1.npz"
OUT_H = RF / "heights_v16_20260923_v4"
OUT_P = RF / "partition_20260923_v8"
OUT_C = RF / "lp_rift_canyon_20260923_v5.npz"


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
    R0 = float(np.sqrt((cls == 10).sum() / np.pi))
    pad = BAND_PX + 140
    y0, y1, x0, x1 = int(cy - R0 - pad), int(cy + R0 + pad), int(cx - R0 - pad), int(cx + R0 + pad)
    sl = (slice(y0, y1), slice(x0, x1))
    zw = z[sl].astype(np.float64)
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    r = np.hypot(Y - cy, X - cx)
    th = np.arctan2(Y - cy, X - cx)
    f15 = zw < -100.0
    lab, _ = ndimage.label(f15)
    f15 = lab == lab[int(round(cy)) - y0, int(round(cx)) - x0]
    f15 = ndimage.binary_fill_holes(f15)
    e15 = f15 & ~ndimage.binary_erosion(f15)
    an_ = np.arctan2(Y[e15] - cy, X[e15] - cx); rr_ = np.hypot(Y[e15] - cy, X[e15] - cx)
    id_ = np.digitize(an_, np.linspace(-np.pi, np.pi, 721))
    R = float(np.mean([rr_[id_ == i].max() for i in range(1, 721) if (id_ == i).any()]))
    circ = 2 * np.pi * R
    NA = 4096
    ang = np.linspace(-np.pi, np.pi, NA, endpoint=False)
    u = np.zeros(NA)
    for lam in WAVE_PX:
        sig = (lam / circ) * NA / 4.0
        wn = SS.rng(SEED, "lp", "rift_organic_v2", int(lam)).standard_normal(NA)
        f = ndimage.gaussian_filter1d(wn, sig, mode="wrap")
        u += (lam / WAVE_PX[0]) ** SPEC_EXP * f / f.std()
    # mountain sectors: fraction of band pixels that are mountain classes, per angle
    band = np.abs(r - R) < BAND_PX
    mt = np.isin(cls[sl], MTN_CLS) & band
    bi = ((th[band] + np.pi) / (2 * np.pi) * NA).astype(int) % NA
    n_b = np.bincount(bi, minlength=NA).astype(float)
    m_b = np.bincount(bi, weights=mt[band].astype(float), minlength=NA)
    frac = ndimage.gaussian_filter1d(m_b / np.maximum(n_b, 1), NA / 180, mode="wrap")
    keep = np.clip(1.0 - frac / 0.02, 0.0, 1.0)             # any real mountain presence -> freeze
    keep = ndimage.gaussian_filter1d(keep, NA / 120, mode="wrap")
    u = u / u.std() * (AMP_FRAC * R)
    umax = 2 * BAND_PX / np.pi * 0.85
    u = np.clip(u, -umax, umax) * keep
    ti = ((th + np.pi) / (2 * np.pi) * NA)
    taper = np.where(np.abs(r - R) < BAND_PX, 0.5 * (1 + np.cos(np.pi * (r - R) / BAND_PX)), 0.0)

    def remap(off):
        uu = np.interp(ti, np.arange(NA + 1), np.r_[u + off, u[0] + off]) * taper
        rs = r - uu
        yy = cy + rs * np.sin(th) - y0
        xx = cx + rs * np.cos(th) - x0
        return uu, yy, xx

    def floor_px(zz):
        f = zz < -100.0
        lb, _ = ndimage.label(f)
        return int(ndimage.binary_fill_holes(lb == lb[int(round(cy)) - y0, int(round(cx)) - x0]).sum())
    a15 = floor_px(zw)
    lo, hi = -0.3 * AMP_FRAC * R, 0.3 * AMP_FRAC * R
    for _ in range(18):                                     # centre the mean so the area is preserved
        mid = 0.5 * (lo + hi)
        uu, yy, xx = remap(mid)
        zn = ndimage.map_coordinates(zw, [yy, xx], order=1, mode="nearest")
        a = floor_px(np.where(taper > 0, zn, zw))
        if a > a15:
            hi = mid
        else:
            lo = mid
        if abs(a / a15 - 1) < 0.002:
            break
    off = mid
    uu, yy, xx = remap(off)
    act = taper > 0
    zn = np.where(act, ndimage.map_coordinates(zw, [yy, xx], order=1, mode="nearest"), zw)
    cls_n = np.where(act, ndimage.map_coordinates(cls[sl].astype(float), [yy, xx], order=0, mode="nearest").astype(np.uint8), cls[sl])
    can_n = np.where(act, ndimage.map_coordinates(canyon[sl].astype(float), [yy, xx], order=0, mode="nearest") > 0.5, canyon[sl])
    tq_n = np.where(act, np.rint(ndimage.map_coordinates(tq[sl].astype(float), [yy, xx], order=1, mode="nearest")).astype(np.uint8), tq[sl])
    a16 = floor_px(zn)
    c15, c16 = int((cls[sl] == 10).sum()), int((cls_n == 10).sum())
    dA, dC = a16 / a15 - 1, c16 / c15 - 1
    assert abs(dA) <= 0.05 and abs(dC) <= 0.05, (dA, dC)
    f16 = zn < -100.0
    lb2, _ = ndimage.label(f16)
    f16 = ndimage.binary_fill_holes(lb2 == lb2[int(round(cy)) - y0, int(round(cx)) - x0])

    def outline(m):
        e = m & ~ndimage.binary_erosion(m)
        an = np.arctan2(Y[e] - cy, X[e] - cx); rr = np.hypot(Y[e] - cy, X[e] - cx)
        idx = np.digitize(an, np.linspace(-np.pi, np.pi, 721))
        rm = np.array([rr[idx == i].max() for i in range(1, 721) if (idx == i).any()])
        return dict(radius_std_pct=round(float(100 * rm.std() / rm.mean()), 2), rmin=round(float(rm.min()), 1),
                    rmax=round(float(rm.max()), 1), perimeter_px=int(e.sum()))
    o15, o16 = outline(f15), outline(f16)
    z16 = z.copy(); z16[sl] = zn.astype(z.dtype)
    cls16 = cls.copy(); cls16[sl] = cls_n
    can16 = canyon.copy(); can16[sl] = can_n
    tq16 = tq.copy(); tq16[sl] = tq_n
    outside = np.ones_like(z, bool); outside[sl] = ~act
    assert np.array_equal(z16[outside], z[outside]) and np.array_equal(cls16[outside], cls[outside])
    js = json.loads((RF / "heights_v15_20260921_v1/lp_elev_v15.json").read_text(encoding="utf-8"))
    for c_ in js["craters"]:
        wy0, wx0, wy1, wx1 = c_["window"]
        assert np.array_equal(z16[wy0:wy1 + 1, wx0:wx1 + 1], z[wy0:wy1 + 1, wx0:wx1 + 1]), c_["name"]
    OUT_H.mkdir(); OUT_P.mkdir()
    np.save(OUT_H / "lp_elev_v16.npy", z16)
    meta = dict(producer=Path(__file__).name, slug="lp", generation=OUT_H.name, date=str(date.today()),
                authority="R78-1 (author: organic Riftlands rim, size within ~5%, before LP hydrology)",
                base=str(H_IN.relative_to(RF)), craters=js["craters"], supersedes_method="v1 (warp amp 3.5 px) and v2 (rim radius mis-measured, 332 vs ~417 px)",
                method=dict(kind="fold-free radial remap z(r - u(theta) w(r), theta)", wavelengths_px=WAVE_PX, spectrum_exp=SPEC_EXP,
                            amp_frac_of_R=AMP_FRAC, amp_std_px=round(float(u.std()), 2), u_min_max_px=[round(float(u.min()), 1), round(float(u.max()), 1)],
                            area_offset_px=round(float(off), 3), band_px=BAND_PX, rim_radius_px=round(R, 1), centre_yx=[round(cy, 1), round(cx, 1)],
                            mountain_sectors_frozen_frac=round(float((keep < 0.5).mean()), 3), seed=SEED,
                            seed_keys=["lp", "rift_organic_v2", "<wavelength px> (same noise as v2)"], seed_schema=SS.SEED_SCHEMA),
                area=dict(floor_px_v15=a15, floor_px_v16=a16, floor_change_pct=round(100 * dA, 2),
                          rift_class_px_v15=c15, rift_class_px_v16=c16, rift_class_change_pct=round(100 * dC, 2)),
                outline=dict(v15=o15, v16=o16), checks=dict(outside_band_bit_identical=True, sil_crater_windows_bit_identical=True))
    (OUT_H / "lp_elev_v16.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    P["cls"] = cls16
    Pm = json.loads(str(P["_meta"])); Pm.update(producer=Path(__file__).name, generation=OUT_P.name, date=str(date.today()),
                                                derived_from="partition_20260920_v3/lp_partition.npz",
                                                change="rift class (10) remapped with the heights_v16_20260923_v2 rim; all else identical")
    P["_meta"] = np.array(json.dumps(Pm))
    np.savez_compressed(OUT_P / "lp_partition.npz", **P)
    (OUT_P / "lp_partition.json").write_text(json.dumps(Pm, indent=1), encoding="utf-8")
    Cm = json.loads(str(Cz["_meta"])) if "_meta" in Cz else {}
    Cm.update(producer=Path(__file__).name, date=str(date.today()), derived_from="lp_rift_canyon_20260920_v1.npz",
              change="canyon mask + t field remapped with the heights_v16_20260923_v2 rim (R78-1)")
    np.savez_compressed(OUT_C, canyon=np.packbits(can16, axis=None), t_q8=tq16, shape=np.array(z.shape), _meta=np.array(json.dumps(Cm)))
    OUT_C.with_suffix(".json").write_text(json.dumps(dict(Cm, canyon_px_v1=int(canyon.sum()), canyon_px_new=int(can16.sum())), indent=1),
                                          encoding="utf-8")
    step = float(np.mean(SG.sheet_geom("lp").mean_step_km()))
    a_ = RD.render(zw[::2, ::2], step * 2); b_ = RD.render(zn[::2, ::2], step * 2)
    for im_, m_ in ((a_, f15[::2, ::2]), (b_, f16[::2, ::2])):
        e = m_ & ~ndimage.binary_erosion(m_)
        im_[e] = (200, 30, 30)
    gap = 12
    canvas = np.full((a_.shape[0] + 60, a_.shape[1] * 2 + gap, 3), 250, np.uint8)
    canvas[:a_.shape[0], :a_.shape[1]] = a_; canvas[:a_.shape[0], a_.shape[1] + gap:] = b_
    im = Image.fromarray(canvas); d = ImageDraw.Draw(im)
    d.text((8, a_.shape[0] + 6), f"v15 (left): floor outline radius std {o15['radius_std_pct']}%, perimeter {o15['perimeter_px']} px", fill=(20, 20, 20))
    d.text((a_.shape[1] + gap + 8, a_.shape[0] + 6), f"v16 (right): radius std {o16['radius_std_pct']}%, perimeter {o16['perimeter_px']} px", fill=(20, 20, 20))
    d.text((8, a_.shape[0] + 26), f"R78-1 organic rim (radial remap): floor area {100*dA:+.2f}%, rift class {100*dC:+.2f}%; mountain sectors, Sil craters "
                                  f"and everything beyond +/-{BAND_PX} px of the rim unchanged. Red = floor outline (z < -100 m).", fill=(20, 20, 20))
    pp = OUT_H / "lp_rift_organic_diff_plate.png"
    im.save(pp)
    PUB.mkdir(parents=True, exist_ok=True)
    shutil.copy2(pp, PUB / "R78-1_lp_rift_organic_diff_plate_v4.png")
    print(f"R78-1 v4 done: R {R:.1f} px; u std {u.std():.1f} px (min {u.min():.1f} / max {u.max():.1f}); floor {a15:,} -> {a16:,} px ({100*dA:+.2f}%), "
          f"rift class {100*dC:+.2f}%; outline radius std {o15['radius_std_pct']}% -> {o16['radius_std_pct']}%, "
          f"perimeter {o15['perimeter_px']} -> {o16['perimeter_px']} px")


if __name__ == "__main__":
    main()
