#!/usr/bin/env python3
"""
l3_rift_organic_v6.py -- v5 with a NATURAL SPECTRUM. v5's near-flat spectrum (exponent 0.2) with 10/20-px octaves
boosted made needle spikes and radial streaks (a sunburst, perimeter 2,629 -> 5,079 px) -- not organic. v6:
octaves 650/325/200/120/70/40/24 px, exponent 0.55 (coastline-like: detail falls off with scale), AMP_FRAC 0.10
(more departure from a circle), NW boost x1.6 on the 40-120 px bays/promontories, u lightly smoothed.
Terrain-fitted bands, retreat from mountains and all assertions as v5.
Outputs: heights_v16_20260923_v6/, partition_20260923_v10/, lp_rift_canyon_20260923_v7.npz.

l3_rift_organic_v5.py -- R78-1 organic Riftlands rim, ROUGHER (author on the v4 plate: "rougher, allow it to
deform from a circle slightly more. stronger fine-scale bays and promontories (still within the 5% size cap).
especially in north west quadrant").

Differences from v4 (same fold-free radial remap z16(r, th) = z15(r - u(th) w(r, th), th)):
  * TERRAIN-FITTED BAND instead of frozen sectors. v4 froze whole angular sectors wherever mountains touched
    the band, which froze the NW (on LP north is up, west is left; 14-36% of the NW band is mountain). v5's
    outer half-band B_out(th) runs only from the rim to the first mountain pixel along the ray (minus 5 px,
    within [25, 130] px, min-filtered over angle), so no mountain pixel is ever inside the band. The inner
    half-band B_in = 130 px lies on the floor.
  * Fold-free per ray: -0.85 (2 B_out / pi) <= u <= min(0.85 (2 B_in / pi), 0.8 B_out) -- a floor bulge never
    reaches the mountain foot.
  * Stronger fractal: AMP_FRAC 0.09 of R (was 0.06), spectrum exponent 0.2 (was 0.3), octaves
    650/325/160/80/40/20/10 px; the fine octaves (<= 80 px) get x1.6 in the NW quadrant (smooth +/-20 deg).
  * Mean of u re-centred by bisection: floor area within +/-1% (cap 5%).
  * NEW ASSERTION: every mountain-class pixel is bit-identical (heights and class).
  * (edited before its first successful run -- the first three attempts stopped at the mountain assertion
    and wrote nothing) BOTH half-bands are terrain-fitted: B_in(th) and B_out(th) run to the first pixel of a
    3-px-dilated mountain mask along each ray, inward and outward. The author, mid-build: "crater rim should
    deform away from mountains". Where a mountain is near (B < 130 px), outward bulges are forbidden and an
    inward bias RETREAT_PX x (1 - B/130) pushes the rim back from it. The area offset is applied only where
    no mountain is near.
Outputs: heights_v16_20260923_v5/, partition_20260923_v9/, lp_rift_canyon_20260923_v6.npz, diff plate.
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
WAVE_PX = (650, 325, 200, 120, 70, 40, 24)
SPEC_EXP = 0.55
AMP_FRAC = 0.10
NW_BOOST, NW_EDGE_DEG = 1.6, 20.0
B_IN, B_OUT_MAX, B_OUT_MIN, MTN_MARGIN = 130.0, 130.0, 0.0, 5.0   # B may reach 0: no band where a mountain meets the rim
RETREAT_PX = 30.0
MTN_CLS = (4, 5, 6, 7, 8, 9)
H_IN = RF / "heights_v15_20260921_v1/lp_elev_v15.npy"
P_IN = RF / "partition_20260920_v3/lp_partition.npz"
C_IN = RF / "lp_rift_canyon_20260920_v1.npz"
OUT_H = RF / "heights_v16_20260923_v6"
OUT_P = RF / "partition_20260923_v10"
OUT_C = RF / "lp_rift_canyon_20260923_v7.npz"
NA = 4096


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
    pad = int(B_OUT_MAX) + 150
    y0, y1, x0, x1 = int(cy - R0 - pad), int(cy + R0 + pad), int(cx - R0 - pad), int(cx + R0 + pad)
    sl = (slice(y0, y1), slice(x0, x1))
    zw = z[sl].astype(np.float64)
    clsw = cls[sl]
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    r = np.hypot(Y - cy, X - cx)
    th = np.arctan2(Y - cy, X - cx)

    def floor_mask(zz):
        f = zz < -100.0
        lb, _ = ndimage.label(f)
        return ndimage.binary_fill_holes(lb == lb[int(round(cy)) - y0, int(round(cx)) - x0])

    f15 = floor_mask(zw)
    e15 = f15 & ~ndimage.binary_erosion(f15)
    an_ = np.arctan2(Y[e15] - cy, X[e15] - cx); rr_ = np.hypot(Y[e15] - cy, X[e15] - cx)
    id_ = np.digitize(an_, np.linspace(-np.pi, np.pi, 721))
    R = float(np.mean([rr_[id_ == i].max() for i in range(1, 721) if (id_ == i).any()]))
    ang = np.linspace(-np.pi, np.pi, NA, endpoint=False)
    # ---- terrain-fitted outer half-band: distance from the rim to the first mountain pixel per ray
    mtn = np.isin(clsw, MTN_CLS)
    mtn_d = ndimage.binary_dilation(mtn, iterations=3)
    steps = np.arange(0.0, B_OUT_MAX + MTN_MARGIN + 1.0)

    def first_hit(sign):
        b = np.full(NA, B_OUT_MAX)
        for k, a in enumerate(ang):
            rr_k = R + sign * steps
            iy = np.clip(np.rint(cy + rr_k * np.sin(a) - y0).astype(int), 0, mtn.shape[0] - 1)
            ix = np.clip(np.rint(cx + rr_k * np.cos(a) - x0).astype(int), 0, mtn.shape[1] - 1)
            hit = np.nonzero(mtn_d[iy, ix])[0]
            if hit.size:
                b[k] = steps[hit[0]] - MTN_MARGIN
        b = ndimage.minimum_filter1d(b, size=NA // 90, mode="wrap")
        return np.clip(b, B_OUT_MIN, B_OUT_MAX)
    b_out = first_hit(+1.0)
    b_in = first_hit(-1.0)
    near = np.clip(1.0 - np.minimum(b_out, b_in) / B_OUT_MAX, 0.0, 1.0)      # 0 = no mountain near, 1 = touching
    near = ndimage.gaussian_filter1d(near, NA / 360 * 4, mode="wrap")
    # ---- fractal rim displacement u(theta), NW boost on the fine octaves
    deg = np.degrees(ang)
    nw = np.clip(np.minimum(deg + 180.0, -90.0 - deg) / NW_EDGE_DEG, 0.0, 1.0)     # 1 inside (-180, -90)
    nw = ndimage.gaussian_filter1d(nw, NA / 360 * NW_EDGE_DEG / 2, mode="wrap")
    circ = 2 * np.pi * R
    u = np.zeros(NA)
    for lam in WAVE_PX:
        wn = SS.rng(SEED, "lp", "rift_organic_v6", int(lam)).standard_normal(NA)
        f = ndimage.gaussian_filter1d(wn, (lam / circ) * NA / 4.0, mode="wrap")
        boost = 1.0 + (NW_BOOST - 1.0) * nw if 40 <= lam <= 120 else 1.0
        u += (lam / WAVE_PX[0]) ** SPEC_EXP * boost * f / f.std()
    u = ndimage.gaussian_filter1d(u, 2.0, mode="wrap")
    u = u / u.std() * (AMP_FRAC * R)
    u = u - RETREAT_PX * near * (1.0 + 0.5 * np.abs(u) / (AMP_FRAC * R))      # deform AWAY from mountains
    lo_u = -np.minimum(0.85 * 2 * b_out / np.pi, 0.8 * b_in)
    hi_u = np.minimum(0.85 * 2 * b_in / np.pi, 0.8 * b_out) * (1.0 - near) ** 2   # no bulge toward a near mountain
    ti = (th + np.pi) / (2 * np.pi) * NA
    bo_px = np.interp(ti, np.arange(NA + 1), np.r_[b_out, b_out[0]])
    bi_px = np.interp(ti, np.arange(NA + 1), np.r_[b_in, b_in[0]])
    dr = r - R
    with np.errstate(divide="ignore", invalid="ignore"):
        taper = np.where(dr < 0, np.where(-dr < bi_px, 0.5 * (1 + np.cos(np.pi * dr / np.maximum(bi_px, 1e-6))), 0.0),
                         np.where(dr < bo_px, 0.5 * (1 + np.cos(np.pi * dr / np.maximum(bo_px, 1e-6))), 0.0))
    taper = np.nan_to_num(taper)

    def remap(off):
        uc = np.clip(u + off * (1.0 - near), lo_u, hi_u)
        uu = np.interp(ti, np.arange(NA + 1), np.r_[uc, uc[0]]) * taper
        rs = r - uu
        return uc, cy + rs * np.sin(th) - y0, cx + rs * np.cos(th) - x0

    a15 = int(f15.sum())
    lo, hi = -0.5 * AMP_FRAC * R, 0.5 * AMP_FRAC * R
    for _ in range(22):
        mid = 0.5 * (lo + hi)
        uc, yy, xx = remap(mid)
        zn = np.where(taper > 0, ndimage.map_coordinates(zw, [yy, xx], order=1, mode="nearest"), zw)
        a = int(floor_mask(zn).sum())
        if a > a15:
            hi = mid
        else:
            lo = mid
        if abs(a / a15 - 1) < 0.002:
            break
    off = mid
    uc, yy, xx = remap(off)
    act = taper > 0
    zn = np.where(act, ndimage.map_coordinates(zw, [yy, xx], order=1, mode="nearest"), zw)
    cls_n = np.where(act, ndimage.map_coordinates(clsw.astype(float), [yy, xx], order=0, mode="nearest").astype(np.uint8), clsw)
    can_n = np.where(act, ndimage.map_coordinates(canyon[sl].astype(float), [yy, xx], order=0, mode="nearest") > 0.5, canyon[sl])
    tq_n = np.where(act, np.rint(ndimage.map_coordinates(tq[sl].astype(float), [yy, xx], order=1, mode="nearest")).astype(np.uint8), tq[sl])
    # mountains must be untouched (heights and class)
    bad = act & mtn
    if bad.any():
        by_, bx_ = np.nonzero(bad)
        raise AssertionError(f"{int(bad.sum())} mountain px inside the band; r {r[bad].min():.0f}-{r[bad].max():.0f} (R {R:.0f}), "
                             f"theta {np.degrees(th[bad]).min():.0f}..{np.degrees(th[bad]).max():.0f} deg")
    f16 = floor_mask(zn)
    a16 = int(f16.sum())
    c15, c16 = int((clsw == 10).sum()), int((cls_n == 10).sum())
    dA, dC = a16 / a15 - 1, c16 / c15 - 1
    assert abs(dA) <= 0.05 and abs(dC) <= 0.05, (dA, dC)

    def outline(m):
        e = m & ~ndimage.binary_erosion(m)
        an = np.arctan2(Y[e] - cy, X[e] - cx); rr = np.hypot(Y[e] - cy, X[e] - cx)
        idx = np.digitize(an, np.linspace(-np.pi, np.pi, 721))
        rm = np.array([rr[idx == i].max() for i in range(1, 721) if (idx == i).any()])
        nwm = (np.degrees(an) > -180) & (np.degrees(an) < -90)
        return dict(radius_std_pct=round(float(100 * rm.std() / rm.mean()), 2), rmin=round(float(rm.min()), 1),
                    rmax=round(float(rm.max()), 1), perimeter_px=int(e.sum()), perimeter_NW_px=int(nwm.sum()))
    o15, o16 = outline(f15), outline(f16)
    z16 = z.copy(); z16[sl] = zn.astype(z.dtype)
    cls16 = cls.copy(); cls16[sl] = cls_n
    can16 = canyon.copy(); can16[sl] = can_n
    tq16 = tq.copy(); tq16[sl] = tq_n
    outside = np.ones_like(z, bool); outside[sl] = ~act
    assert np.array_equal(z16[outside], z[outside]) and np.array_equal(cls16[outside], cls[outside])
    m_all = np.isin(cls, MTN_CLS)
    assert np.array_equal(z16[m_all], z[m_all]) and np.array_equal(cls16[m_all], cls[m_all]), "mountains changed"
    js = json.loads((RF / "heights_v15_20260921_v1/lp_elev_v15.json").read_text(encoding="utf-8"))
    for c_ in js["craters"]:
        wy0, wx0, wy1, wx1 = c_["window"]
        assert np.array_equal(z16[wy0:wy1 + 1, wx0:wx1 + 1], z[wy0:wy1 + 1, wx0:wx1 + 1]), c_["name"]
    OUT_H.mkdir(); OUT_P.mkdir()
    np.save(OUT_H / "lp_elev_v16.npy", z16)
    meta = dict(producer=Path(__file__).name, slug="lp", generation=OUT_H.name, date=str(date.today()),
                authority="R78-1 + the author on the v4 plate (rougher; more deformation; fine bays/promontories; NW especially) + mid-build: crater rim deforms AWAY from mountains",
                base=str(H_IN.relative_to(RF)), craters=js["craters"],
                method=dict(kind="fold-free radial remap, terrain-fitted band", wavelengths_px=WAVE_PX, spectrum_exp=SPEC_EXP,
                            amp_frac_of_R=AMP_FRAC, nw_boost=NW_BOOST, u_std_px=round(float(uc.std()), 2),
                            u_min_max_px=[round(float(uc.min()), 1), round(float(uc.max()), 1)], area_offset_px=round(float(off), 3),
                            b_in_px_min_median_max=[round(float(b_in.min()), 1), round(float(np.median(b_in)), 1), round(float(b_in.max()), 1)],
                            b_out_px_min_median_max=[round(float(b_out.min()), 1), round(float(np.median(b_out)), 1), round(float(b_out.max()), 1)],
                            retreat_from_mountains_px=RETREAT_PX, near_mountain_sector_frac=round(float((near > 0.2).mean()), 3),
                            mountain_margin_px=MTN_MARGIN, rim_radius_px=round(R, 1), centre_yx=[round(cy, 1), round(cx, 1)], seed=SEED,
                            seed_keys=["lp", "rift_organic_v6", "<wavelength px>"], seed_schema=SS.SEED_SCHEMA),
                area=dict(floor_px_v15=a15, floor_px_v16=a16, floor_change_pct=round(100 * dA, 2),
                          rift_class_px_v15=c15, rift_class_px_v16=c16, rift_class_change_pct=round(100 * dC, 2)),
                outline=dict(v15=o15, v16=o16),
                checks=dict(outside_band_bit_identical=True, mountains_bit_identical=True, sil_crater_windows_bit_identical=True))
    (OUT_H / "lp_elev_v16.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    P["cls"] = cls16
    Pm = json.loads(str(P["_meta"])); Pm.update(producer=Path(__file__).name, generation=OUT_P.name, date=str(date.today()),
                                                derived_from="partition_20260920_v3/lp_partition.npz",
                                                change="rift class (10) remapped with heights_v16_20260923_v5; all else identical")
    P["_meta"] = np.array(json.dumps(Pm))
    np.savez_compressed(OUT_P / "lp_partition.npz", **P)
    (OUT_P / "lp_partition.json").write_text(json.dumps(Pm, indent=1), encoding="utf-8")
    Cm = json.loads(str(Cz["_meta"])) if "_meta" in Cz else {}
    Cm.update(producer=Path(__file__).name, date=str(date.today()), derived_from="lp_rift_canyon_20260920_v1.npz",
              change="canyon mask + t field remapped with heights_v16_20260923_v5 (R78-1)")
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
    d.text((8, a_.shape[0] + 6), f"v15 (left): outline radius std {o15['radius_std_pct']}%, perimeter {o15['perimeter_px']} px", fill=(20, 20, 20))
    d.text((a_.shape[1] + gap + 8, a_.shape[0] + 6), f"v16 v6 (right): radius std {o16['radius_std_pct']}%, perimeter {o16['perimeter_px']} px", fill=(20, 20, 20))
    d.text((8, a_.shape[0] + 26), f"R78-1 rougher rim: floor area {100*dA:+.2f}%, rift class {100*dC:+.2f}%; NW fine octaves x{NW_BOOST}; every mountain pixel, "
                                  f"the Sil craters and all pixels outside the band unchanged. North up. Red = floor outline.", fill=(20, 20, 20))
    pp = OUT_H / "lp_rift_organic_diff_plate.png"
    im.save(pp)
    PUB.mkdir(parents=True, exist_ok=True)
    shutil.copy2(pp, PUB / "R78-1_lp_rift_organic_diff_plate_v6.png")
    print(f"R78-1 v6 done: R {R:.1f}; u std {uc.std():.1f} px ({uc.min():.1f}/{uc.max():.1f}); b_out {b_out.min():.0f}-{b_out.max():.0f} px; "
          f"floor {a15:,} -> {a16:,} ({100*dA:+.2f}%), rift class {100*dC:+.2f}%; radius std {o15['radius_std_pct']} -> {o16['radius_std_pct']}%, "
          f"perimeter {o15['perimeter_px']} -> {o16['perimeter_px']} px")


if __name__ == "__main__":
    main()
