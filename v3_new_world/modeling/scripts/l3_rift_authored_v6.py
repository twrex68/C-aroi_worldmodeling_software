#!/usr/bin/env python3
"""
l3_rift_authored_v6.py -- v5 with the remap weight FLAT between the old rim and the target, so the old edge lands ON the
target. v1-v5 peaked the weight at the OLD rim, so at the new edge w < 1 and bulges fell short (the SW lobe was ~30-40 px
shy of the yellow line). Now w = 1 on [min(R_old, R_tgt), max(R_old, R_tgt)], tapering linearly to 0 over B_in inward
and B_out outward. Fold-free limits:
  bulge u > 0: u <= min(0.9 B_in, 0.8 room_out), outer taper B_out = room_out - u (so it ends before any mountain);
  pull-in u < 0: |u| <= 0.9 B_out with B_out <= room_out; anything beyond goes to the v4 vacated strip.
The v5 fill zones (strip + slivers) are blended with a 3-px Gaussian so the nearest-land fill leaves no comb streaks.
Outputs: heights_v16_20260923_v12/, partition_20260923_v16/, lp_rift_canyon_20260923_v13.npz.

l3_rift_authored_v5.py -- v4 + two clean-ups seen on the v4 check plate:
  (1) SLIVERS: floor pixels left outside the author's line (plus 2 px) inside the band, e.g. the NW wedges where
      the strip stepped between rays, become land, taking the height and class of the nearest non-floor pixel
      (EDT). Frozen pass corridors (class 7/9) are never touched: the authored passes still cut the rim.
  (2) STRIP HEIGHTS: mirrored strip heights are capped at the rim-terrace height at the clipped edge + 150 m, so
      mirrored mountain-foot samples (v4: 1,050 px) cannot drop mountain-like bumps against the floor.
Outputs: heights_v16_20260923_v11/, partition_20260923_v15/, lp_rift_canyon_20260923_v12.npz.

l3_rift_authored_v4.py -- v3 + the VACATED STRIP. On the rays where the author's line pulls the rim in further than
the room before a true mountain allows (v3: 6.9% of rays, WSW, up to 67 px short), the strip between the authored
edge R_new and the clipped remapped edge becomes LAND. Heights, class and canyon/t are MIRRORED outward across the
clipped edge (the rim terrace and the mountain foot), so the strip gets real foot-slope texture and class. The floor
ends on the author's line; no mountain pixel moves (asserted). Outputs: heights_v16_20260923_v10/,
partition_20260923_v14/, lp_rift_canyon_20260923_v11.npz.

l3_rift_authored_v3.py -- v2 with HILLS FREE TO DEFORM. v2 still clipped 19.5% of rays (all west/north-west):
its mountain freeze included the hill class (6), and hill fringe pixels touch the v15 rim there (zero room).
The author's region overlaps no range/lone pixel, only 303 hill px. Hills are rough-country variance, not
mountains (R7, R19), so v3 freezes only range 4, lone 5, pass_authored 7, valley 8, pass_corridor 9.
Outputs: heights_v16_20260923_v9/, partition_20260923_v13/, lp_rift_canyon_20260923_v10.npz.

l3_rift_authored_v2.py -- v1 with a LINEAR band taper. v1's cosine taper limits a pull-in to 2B/pi of the room before
the mountains, and clipped 25% of rays (max 67 px, p95 47 px off the yellow line) on the west, where the author's
line pulls the rim well inward near the range. A linear taper has the smallest possible maximum slope (1/B), so the
fold-free limits become |u| < 0.9 B_out for a pull-in and u < 0.9 B_in for a bulge (plus u <= 0.8 B_out: a bulge
never reaches a mountain). Outputs: heights_v16_20260923_v8/, partition_20260923_v12/, lp_rift_canyon_20260923_v9.npz.

l3_rift_authored_v1.py -- the Riftlands floor outline AUTHORED by the author (R78-2).

The author, on the v6 rim plate: "use the outline in yellow on Rift outline_lp_rift_organic_diff_plate.png in
the rf1 intermediates folder". The yellow closed line, drawn on the RIGHT panel of
heights_v16_20260923_v6/lp_rift_organic_diff_plate.png, becomes the rift FLOOR outline (the plate's red line
is the floor outline, z < -100 m). This is authored geometry: no added noise and no retreat rule.

    python l3_rift_authored_v1.py --outline "<path to the author's PNG>"

Plate geometry (from l3_rift_organic_v6.py, deterministic): LP window y0 = int(cy - R0 - 280),
x0 = int(cx - R0 - 280), size 1389 x 1389 native px, rendered at 1/2 scale (695 px). The right panel
starts at x = 695 + 12.
Native (y, x) = (y0 + 2 py, x0 + 2 (px - 707)).

Method (fold-free radial remap from v15, as l3_rift_organic_v6):
  * The yellow line is extracted (R > 200, G > 160, B < 110, R - B > 130), closed and filled. It is mapped to
    native px and its boundary smoothed at 2 px. Its outer radius per angle is R_new(theta).
  * R_old(theta) is the v15 filled floor outline. u = R_new - R_old.
  * Half-bands are fitted to the terrain (first 3-px-dilated mountain pixel along each ray, both sides) and
    widened to what u needs: B >= pi |u| / (2 x 0.85), in [130, 320] px.
  * u is clipped to the fold-free range and to 0.8 x B_out outward. Any clipped rays are REPORTED as the
    deviation from the yellow line.
  * z16(r, th) = z15(r - u w(r, th), th). The same remap is applied to the rift class and the canyon mask/t.
  * Assertions: every mountain pixel, the Sil craters and everything outside the band are bit-identical.
Outputs: heights_v16_20260923_v7/, partition_20260923_v11/, lp_rift_canyon_20260923_v8.npz, check plate.
"""
import argparse
import json
import shutil
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_render_v1 as RD
import cearoi_sheet_geom_v1 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB = PROJECT / "Review/overlays and ai output"
MTN_CLS = (4, 5, 7, 8, 9)            # hills (6) may deform (R7/R19: variance, not mountains)
H_IN = RF / "heights_v15_20260921_v1/lp_elev_v15.npy"
P_IN = RF / "partition_20260920_v3/lp_partition.npz"
C_IN = RF / "lp_rift_canyon_20260920_v1.npz"
OUT_H = RF / "heights_v16_20260923_v12"
OUT_P = RF / "partition_20260923_v16"
OUT_C = RF / "lp_rift_canyon_20260923_v13.npz"
NA = 4096
B_MIN, B_MAX, MTN_MARGIN = 130.0, 320.0, 5.0
PANEL_W, GAP = 695, 12


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outline", required=True)
    a = ap.parse_args()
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
    y0, y1, x0, x1 = int(cy - R0 - 280), int(cy + R0 + 280), int(cx - R0 - 280), int(cx + R0 + 280)
    assert (y1 - y0, x1 - x0) == (1389, 1389), (y1 - y0, x1 - x0)
    # ---- the author's yellow line ------------------------------------------------------------
    im = np.asarray(Image.open(a.outline).convert("RGB")).astype(int)
    right = im[:PANEL_W, PANEL_W + GAP:PANEL_W + GAP + PANEL_W]
    Rr, Gg, Bb = right[..., 0], right[..., 1], right[..., 2]
    yel = (Rr > 200) & (Gg > 160) & (Bb < 110) & (Rr - Bb > 130)
    line = ndimage.binary_dilation(yel, iterations=2)
    region = ndimage.binary_fill_holes(line)
    lab, n = ndimage.label(region)
    k = lab[int(round((cy - y0) / 2)), int(round((cx - x0) / 2))]
    assert k > 0, "the yellow outline does not enclose the rift centre"
    region = ndimage.binary_erosion(lab == k, iterations=2)
    nat = np.kron(region.astype(np.float32), np.ones((2, 2), np.float32))[:1389, :1389]
    nat = ndimage.gaussian_filter(nat, 2.0) > 0.5
    zw = z[y0:y1, x0:x1].astype(np.float64)
    clsw = cls[y0:y1, x0:x1]
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    r = np.hypot(Y - cy, X - cx)
    th = np.arctan2(Y - cy, X - cx)

    def floor_mask(zz):
        f = zz < -100.0
        lb, _ = ndimage.label(f)
        return ndimage.binary_fill_holes(lb == lb[int(round(cy)) - y0, int(round(cx)) - x0])

    def radius_per_angle(m):
        e = m & ~ndimage.binary_erosion(m)
        an = np.arctan2(Y[e] - cy, X[e] - cx); rr = np.hypot(Y[e] - cy, X[e] - cx)
        bins = ((an + np.pi) / (2 * np.pi) * NA).astype(int) % NA
        out = np.full(NA, np.nan)
        np.maximum.at(out, bins, rr) if False else None
        o = np.full(NA, -1.0)
        np.maximum.at(o, bins, rr)
        o[o < 0] = np.nan
        idx = np.arange(NA)
        ok = ~np.isnan(o)
        return np.interp(idx, idx[ok], o[ok], period=NA)
    f15 = floor_mask(zw)
    R_old = radius_per_angle(f15)
    R_new = radius_per_angle(nat)
    # star-shapedness of the authored region along rays
    ang = (np.arange(NA) + 0.5) / NA * 2 * np.pi - np.pi
    nonstar = 0
    for kk in range(0, NA, 8):
        rr_k = np.arange(0, R_new[kk] + 1)
        iy = np.clip(np.rint(cy + rr_k * np.sin(ang[kk]) - y0).astype(int), 0, 1388)
        ix = np.clip(np.rint(cx + rr_k * np.cos(ang[kk]) - x0).astype(int), 0, 1388)
        nonstar += int((~nat[iy, ix]).sum() > 2)
    u_req = ndimage.gaussian_filter1d(R_new - R_old, 1.0, mode="wrap")
    mtn = np.isin(clsw, MTN_CLS)
    mtn_d = ndimage.binary_dilation(mtn, iterations=3)
    steps = np.arange(0.0, B_MAX + MTN_MARGIN + 1.0)

    def first_hit(sign):
        b = np.full(NA, B_MAX)
        for kk, aa in enumerate(ang):
            rr_k = R_old[kk] + sign * steps
            iy = np.clip(np.rint(cy + rr_k * np.sin(aa) - y0).astype(int), 0, 1388)
            ix = np.clip(np.rint(cx + rr_k * np.cos(aa) - x0).astype(int), 0, 1388)
            hit = np.nonzero(mtn_d[iy, ix])[0]
            if hit.size:
                b[kk] = steps[hit[0]] - MTN_MARGIN
        return np.clip(ndimage.minimum_filter1d(b, size=NA // 90, mode="wrap"), 0.0, B_MAX)
    bo_m, bi_m = first_hit(+1.0), first_hit(-1.0)
    need = np.clip(np.abs(u_req) / 0.9 * 1.05, B_MIN, B_MAX)
    b_in = np.minimum(bi_m, np.maximum(need, B_MIN))
    room = bo_m
    hi_u = np.minimum(0.9 * b_in, 0.8 * room)
    lo_u = -0.9 * np.minimum(room, np.maximum(need, B_MIN))
    u = np.clip(u_req, lo_u, hi_u)
    b_out = np.where(u >= 0, np.clip(room - u, 1.0, B_MAX), np.minimum(room, np.maximum(np.abs(u) / 0.9 * 1.05, B_MIN)))
    dev = np.abs(u - u_req)
    ti = (th + np.pi) / (2 * np.pi) * NA
    per = lambda v: np.interp(ti, np.arange(NA + 1), np.r_[v, v[0]])
    bo_px, bi_px = per(b_out), per(b_in)
    Rold_px = per(R_old)
    Rtgt_px = per(R_old + u)
    lo_e, hi_e = np.minimum(Rold_px, Rtgt_px), np.maximum(Rold_px, Rtgt_px)
    with np.errstate(divide="ignore", invalid="ignore"):
        taper = np.where(r < lo_e, np.clip(1.0 + (r - lo_e) / np.maximum(bi_px, 1e-6), 0.0, 1.0),
                         np.where(r > hi_e, np.clip(1.0 - (r - hi_e) / np.maximum(bo_px, 1e-6), 0.0, 1.0), 1.0))
    taper = np.nan_to_num(taper)
    uu = per(u) * taper
    rs = r - uu
    yy, xx = cy + rs * np.sin(th) - y0, cx + rs * np.cos(th) - x0
    act = taper > 0
    bad = act & mtn
    if bad.any():
        raise AssertionError(f"{int(bad.sum())} mountain px inside the band")
    zn = np.where(act, ndimage.map_coordinates(zw, [yy, xx], order=1, mode="nearest"), zw)
    cls_n = np.where(act, ndimage.map_coordinates(clsw.astype(float), [yy, xx], order=0, mode="nearest").astype(np.uint8), clsw)
    can_n = np.where(act, ndimage.map_coordinates(canyon[y0:y1, x0:x1].astype(float), [yy, xx], order=0, mode="nearest") > 0.5, canyon[y0:y1, x0:x1])
    tq_n = np.where(act, np.rint(ndimage.map_coordinates(tq[y0:y1, x0:x1].astype(float), [yy, xx], order=1, mode="nearest")).astype(np.uint8), tq[y0:y1, x0:x1])
    # ---- v4: vacated strip on rays clipped short of the authored line (pull-ins beyond the room)
    short = (u_req < u - 1.0)
    short_px = per(short.astype(float)) > 0.5
    R_edge_c = per(R_old + u)
    Rn_px = per(R_new)
    strip = short_px & (r > Rn_px) & (r <= R_edge_c + 1.0) & act
    mt_strip = 0
    if strip.any():
        r_mir = R_edge_c + (R_edge_c - r) + 2.0                   # mirror outward across the clipped edge
        my = cy + r_mir * np.sin(th) - y0
        mx = cx + r_mir * np.cos(th) - x0
        zm = ndimage.map_coordinates(zn, [my, mx], order=1, mode="nearest")
        cm = ndimage.map_coordinates(cls_n.astype(float), [my, mx], order=0, mode="nearest").astype(np.uint8)
        tm = np.rint(ndimage.map_coordinates(tq_n.astype(float), [my, mx], order=1, mode="nearest")).astype(np.uint8)
        mt_strip = int(np.isin(cm[strip], MTN_CLS).sum())
        ey = cy + (R_edge_c + 3.0) * np.sin(th) - y0
        ex = cx + (R_edge_c + 3.0) * np.cos(th) - x0
        z_edge = ndimage.map_coordinates(zn, [ey, ex], order=1, mode="nearest")
        zm = np.minimum(zm, z_edge + 150.0)                          # v5: no mirrored mountain bumps
        zn = np.where(strip, np.maximum(zm, -99.0), zn)
        cls_n = np.where(strip, np.where(np.isin(cm, MTN_CLS), 11, cm), cls_n)
        can_n = np.where(strip, False, can_n)
        tq_n = np.where(strip, tm, tq_n)
    strip_px = int(strip.sum())
    # v5: slivers -- floor left outside the authored line (+2 px) inside the band -> nearest land
    fl_now = floor_mask(zn)
    nat_d = ndimage.binary_dilation(nat, iterations=2)
    passes = np.isin(cls_n, (7, 9))
    sliver = fl_now & ~nat_d & act & ~passes
    if sliver.any():
        landish = ~fl_now
        _, (iy_, ix_) = ndimage.distance_transform_edt(~landish, return_indices=True)
        zn = np.where(sliver, zn[iy_, ix_], zn)
        cls_n = np.where(sliver, cls_n[iy_, ix_], cls_n)
        can_n = np.where(sliver, False, can_n)
        tq_n = np.where(sliver, tq_n[iy_, ix_], tq_n)
    sliver_px = int(sliver.sum())
    fillz = (strip | sliver)
    if fillz.any():
        zb = ndimage.gaussian_filter(zn, 3.0)
        wgt = ndimage.gaussian_filter(fillz.astype(float), 2.0)
        blend = np.clip(wgt * 1.5, 0, 1) * ndimage.binary_dilation(fillz, iterations=4) * ~np.isin(cls_n, MTN_CLS) * act   # never outside the band
        zn = np.where(~floor_mask(zn), zn * (1 - blend) + zb * blend, zn)
    f16 = floor_mask(zn)
    a15, a16, a_auth = int(f15.sum()), int(f16.sum()), int(nat.sum())
    c15, c16 = int((clsw == 10).sum()), int((cls_n == 10).sum())
    R_got = radius_per_angle(f16)
    match = np.abs(R_got - R_new)
    z16 = z.copy(); z16[y0:y1, x0:x1] = zn.astype(z.dtype)
    cls16 = cls.copy(); cls16[y0:y1, x0:x1] = cls_n
    can16 = canyon.copy(); can16[y0:y1, x0:x1] = can_n
    tq16 = tq.copy(); tq16[y0:y1, x0:x1] = tq_n
    outside = np.ones_like(z, bool); outside[y0:y1, x0:x1] = ~act
    assert np.array_equal(z16[outside], z[outside]) and np.array_equal(cls16[outside], cls[outside])
    m_all = np.isin(cls, MTN_CLS)
    assert np.array_equal(z16[m_all], z[m_all]) and np.array_equal(cls16[m_all], cls[m_all]), "mountains changed"
    js = json.loads((RF / "heights_v15_20260921_v1/lp_elev_v15.json").read_text(encoding="utf-8"))
    for c_ in js["craters"]:
        wy0, wx0, wy1, wx1 = c_["window"]
        assert np.array_equal(z16[wy0:wy1 + 1, wx0:wx1 + 1], z[wy0:wy1 + 1, wx0:wx1 + 1]), c_["name"]
    OUT_H.mkdir(); OUT_P.mkdir()
    np.save(OUT_H / "lp_elev_v16.npy", z16)
    np.save(OUT_H / "authored_floor_outline_native.npy", np.packbits(nat))
    meta = dict(producer=Path(__file__).name, slug="lp", generation=OUT_H.name, date=str(date.today()),
                authority="R78-2 (the author: use the yellow outline on 'Rift outline_lp_rift_organic_diff_plate.png')",
                base=str(H_IN.relative_to(RF)), craters=js["craters"], authored_outline_png=str(Path(a.outline).resolve()),
                window_yx=[y0, x0, y1, x1], plate_scale=2,
                method=dict(kind="fold-free radial remap v15 -> authored floor outline, LINEAR taper", b_min_max_px=[B_MIN, B_MAX],
                            u_req_px_min_max=[round(float(u_req.min()), 1), round(float(u_req.max()), 1)],
                            clipped_rays_frac=round(float((dev > 1.0).mean()), 4), clip_dev_px_max=round(float(dev.max()), 1),
                            non_star_rays_sampled=nonstar, vacated_strip_px=strip_px, sliver_px_filled=sliver_px,
                            strip_mirror_hit_mountain_class_px=mt_strip),
                area=dict(floor_px_v15=a15, authored_region_px=a_auth, floor_px_v16=a16,
                          floor_change_vs_v15_pct=round(100 * (a16 / a15 - 1), 2), authored_vs_v15_pct=round(100 * (a_auth / a15 - 1), 2),
                          rift_class_px_v15=c15, rift_class_px_v16=c16, rift_class_change_pct=round(100 * (c16 / c15 - 1), 2)),
                match_to_yellow_px=dict(p50=round(float(np.median(match)), 1), p95=round(float(np.percentile(match, 95)), 1),
                                        max=round(float(match.max()), 1)),
                checks=dict(outside_band_bit_identical=True, mountains_bit_identical=True, sil_crater_windows_bit_identical=True))
    (OUT_H / "lp_elev_v16.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    shutil.copy2(a.outline, OUT_H / "author_rift_outline_input.png")
    P["cls"] = cls16
    Pm = json.loads(str(P["_meta"])); Pm.update(producer=Path(__file__).name, generation=OUT_P.name, date=str(date.today()),
                                                derived_from="partition_20260920_v3/lp_partition.npz",
                                                change="rift class (10) remapped to the authored floor outline (R78-2); all else identical")
    P["_meta"] = np.array(json.dumps(Pm))
    np.savez_compressed(OUT_P / "lp_partition.npz", **P)
    (OUT_P / "lp_partition.json").write_text(json.dumps(Pm, indent=1), encoding="utf-8")
    Cm = json.loads(str(Cz["_meta"])) if "_meta" in Cz else {}
    Cm.update(producer=Path(__file__).name, date=str(date.today()), derived_from="lp_rift_canyon_20260920_v1.npz",
              change="canyon mask + t field remapped to the authored floor outline (R78-2)")
    np.savez_compressed(OUT_C, canyon=np.packbits(can16, axis=None), t_q8=tq16, shape=np.array(z.shape), _meta=np.array(json.dumps(Cm)))
    OUT_C.with_suffix(".json").write_text(json.dumps(dict(Cm, canyon_px_v1=int(canyon.sum()), canyon_px_new=int(can16.sum())), indent=1),
                                          encoding="utf-8")
    step = float(np.mean(SG.sheet_geom("lp").mean_step_km()))
    img = RD.render(zn[::2, ::2], step * 2)
    e16 = (f16 & ~ndimage.binary_erosion(f16))[::2, ::2]
    img[ndimage.binary_dilation(e16)] = (200, 30, 30)
    img[yel] = (240, 210, 0)
    out = np.full((img.shape[0] + 50, img.shape[1], 3), 250, np.uint8); out[:img.shape[0]] = img
    pim = Image.fromarray(out); d = ImageDraw.Draw(pim)
    d.text((8, img.shape[0] + 6), f"R78-2 authored outline: yellow = the author's line, red = the v16 floor outline. Match p50 {meta['match_to_yellow_px']['p50']} / "
                                  f"p95 {meta['match_to_yellow_px']['p95']} native px.", fill=(20, 20, 20))
    d.text((8, img.shape[0] + 26), f"floor area {meta['area']['floor_change_vs_v15_pct']:+.2f}% vs v15; mountains, Sil craters and all pixels outside the band unchanged. North up.",
           fill=(20, 20, 20))
    pp = OUT_H / "lp_rift_authored_check_plate.png"
    pim.save(pp)
    PUB.mkdir(parents=True, exist_ok=True)
    shutil.copy2(pp, PUB / "R78-2_lp_rift_authored_check_plate_v6.png")
    print(f"R78-2 v6 done: slivers {sliver_px:,} px; vacated strip {strip_px:,} px (mirror hit mountain-class {mt_strip}); u required {u_req.min():.0f}..{u_req.max():.0f} px, clipped rays {100*(dev>1).mean():.1f}% (max dev {dev.max():.0f} px); "
          f"non-star rays {nonstar}; floor {a15:,} -> {a16:,} ({100*(a16/a15-1):+.2f}%), authored region {100*(a_auth/a15-1):+.2f}% vs v15; "
          f"match to yellow p50 {np.median(match):.1f} / p95 {np.percentile(match,95):.1f} / max {match.max():.1f} px")


if __name__ == "__main__":
    main()
