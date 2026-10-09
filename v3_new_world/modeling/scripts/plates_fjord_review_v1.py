#!/usr/bin/env python3
"""
plates_fjord_review_v1.py -- the R94 fjord-upland REVIEW plate (the author's fidelity specification, point 10):

  A  the build (final surface) at physical proportions beside the Norway ETOPO 2022 window at the SAME km/px, tint and
     light (quantitative reference);
  B  the author's three Scandinavia images, labelled as illustrative posters: not scale-matched and no elevation read
     from them;
  C  the mean and high-point (p99) PROFILES along the region's axis t for every stage (the pre-carve start, Stage D,
     Stage E, the final surface) against the ruled R94 profile (average 2,000 / heights 2,500 m at the centre, 1,500 /
     2,000 at |t| = 1/3, 700 / 1,000 at the ends) and against the taper-weighted per-cell targets. The reading of
     "average" as the FINAL mean (the fit) and the pre-carve plateau are both drawn, so the pre-carve / final ambiguity
     is visible;
  D  valley CROSS-SECTIONS: build transects (Stage D and Stage E / final) beside Norway transects (ETOPO) at one
     horizontal and vertical scale, so the glacial U-trough and fluvial V geometry can be compared.

    python plates_fjord_review_v1.py --slug lp --origin Y0 X0 --field <Stage C> --regions <fjord regions dir>
        --start <D lem_start.npy> --lem <D lem.npy> --glacial <E npy> --final <npy> --partition <dir> --out <new dir>
        [--crop Y X H W] [--transect "name|y0|x0|y1|x1" ...] [--km-px 0.9] [--title TEXT]
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import c1_dem_anchors_v1 as DA
import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFDIR = PROJECT / "Review/3rd party Reference images/topography and bathymetry"
F12 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 12)
F14 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 14)
FJ_MEAN, FJ_PEAK, FJ_T = (2000.0, 1500.0, 700.0), (2500.0, 2000.0, 1000.0), (0.0, 1.0 / 3.0, 1.0)
NORWAY_TRANSECTS = (("Sognefjord 61.1N", 61.10, 4.9, 8.2), ("Nordfjord 61.9N", 61.90, 4.9, 7.6), ("Hardangerfjord 60.3N", 60.30, 5.2, 7.2))
STAGE_COL = {"pre-carve start": (150, 150, 150), "Stage D": (60, 120, 200), "Stage E": (30, 160, 90), "final": (200, 60, 40)}


def tint_shade(z, water, px_km):
    gy, gx = np.gradient(z.astype(np.float64), px_km * 1000.0)
    a, h = np.radians(315.0), np.radians(45.0)
    s = np.clip((np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1)
    x = np.clip(z / 3000.0, 0, 1)
    r = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [70, 110, 160, 200, 185, 235, 255])
    g = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [130, 160, 180, 180, 150, 225, 255])
    b = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [80, 90, 110, 120, 125, 220, 255])
    rgb = np.stack([r, g, b], -1) * (0.45 + 0.75 * s[..., None])
    rgb[water] = (120, 160, 205)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def phys(zn, water, nt, y0, x0, kmpx, WH, WW):
    """Native window -> square km pixels (each native row with its own E-W step)."""
    c0, cy, cx = nt.lat_affine()
    H, W = zn.shape
    lat = c0 + cy * (np.arange(H) + y0) + cx * (x0 + W / 2.0)
    g = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat[:, None])
    sy = float(np.median(np.hypot(g["gyy"], g["gxy"])))
    sx = np.hypot(np.asarray(g["gyx"], np.float64), np.asarray(g["gxx"], np.float64))[:, 0]
    Ho, Wo = int(H * sy / kmpx), int(W * float(sx.max()) / kmpx)
    yo = (np.arange(Ho) + 0.5) * kmpx / sy - 0.5
    sxr = np.interp(yo, np.arange(H), sx)
    xo = (np.arange(Wo)[None, :] - Wo / 2.0 + 0.5) * kmpx / sxr[:, None] + W / 2.0 - 0.5
    yy = np.broadcast_to(yo[:, None], xo.shape)
    inside = (xo >= 0) & (xo <= W - 1)
    zp = ndimage.map_coordinates(zn.astype(np.float64), [yy, xo], order=1, mode="nearest")
    wp = ndimage.map_coordinates(water.astype(np.float32), [yy, xo], order=0, mode="nearest") > 0.5
    return zp, wp, inside, sy, sx


def chart(w, h, title, xlab, ylab, xr, yr, series, hlines=(), note=""):
    """series: list of (label, xs, ys, rgb, dashed)."""
    im = Image.new("RGB", (w, h), (252, 252, 250)); d = ImageDraw.Draw(im)
    L, R, T, B = 58, 14, 26, 40
    d.text((L, 6), title, font=F14, fill=(10, 10, 10))
    d.rectangle([L, T, w - R, h - B], outline=(90, 90, 90))

    def px(x, y):
        return (L + (x - xr[0]) / (xr[1] - xr[0]) * (w - L - R), h - B - (y - yr[0]) / (yr[1] - yr[0]) * (h - T - B))
    for yv in np.linspace(yr[0], yr[1], 6):
        _, yy = px(xr[0], yv); d.line([L, yy, w - R, yy], fill=(225, 225, 225)); d.text((4, yy - 6), f"{yv:,.0f}", font=F12, fill=(60, 60, 60))
    for xv in np.linspace(xr[0], xr[1], 5):
        xx, _ = px(xv, yr[0]); d.text((xx - 10, h - B + 4), f"{xv:g}", font=F12, fill=(60, 60, 60))
    d.text((w // 2 - 40, h - 18), xlab, font=F12, fill=(40, 40, 40)); d.text((4, T - 16), ylab, font=F12, fill=(40, 40, 40))
    ly = T + 4
    for lab, xs, ys, col, dashed in series:
        pts = [px(float(a_), float(b_)) for a_, b_ in zip(xs, ys) if np.isfinite(b_)]
        for i in range(len(pts) - 1):
            if dashed and i % 2:
                continue
            d.line([pts[i], pts[i + 1]], fill=col, width=2)
        d.line([w - R - 190, ly + 6, w - R - 170, ly + 6], fill=col, width=3); d.text((w - R - 165, ly), lab, font=F12, fill=(20, 20, 20)); ly += 14
    if note:
        d.text((L + 4, h - B - 16), note, font=F12, fill=(120, 30, 30))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--origin", nargs=2, type=int, default=[0, 0])
    ap.add_argument("--field", required=True)
    ap.add_argument("--regions", required=True)
    ap.add_argument("--start", required=True)
    ap.add_argument("--lem", required=True)
    ap.add_argument("--glacial", required=True)
    ap.add_argument("--final", required=True)
    ap.add_argument("--partition", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--crop", nargs=4, type=int, default=None)
    ap.add_argument("--transect", action="append", default=[])
    ap.add_argument("--km-px", type=float, default=0.9)
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    y0w, x0w = a.origin
    Z = {k: np.load(p).astype(np.float64) for k, p in (("pre-carve start", a.start), ("Stage D", a.lem), ("Stage E", a.glacial), ("final", a.final))}
    H, W = Z["final"].shape
    sw = (slice(y0w, y0w + H), slice(x0w, x0w + W))
    P = np.load(RF / a.partition / f"{a.slug}_partition.npz")
    cls, lid = P["cls"][sw], P["lake_id"][sw]
    water = np.isin(cls, (0, 1, 2)) | (lid > 0)
    F = np.load(Path(a.field) / f"{a.slug}_uplift_field.npz")
    upl, umean, upeak = F["upl_type"][sw], F["upl_mean"][sw], F["upl_peak"][sw]
    FR = np.load(Path(a.regions) / f"{a.slug}_fjord_regions.npz")
    tt, ww = FR["t"][sw].astype(np.float64), FR["w"][sw].astype(np.float64)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{a.slug}/candidate_transform.json")
    WH, WW = nt.world_shape
    fj = (upl == 1) & ~water
    rep = dict(producer=Path(__file__).name, slug=a.slug, inputs=dict(start=a.start, lem=a.lem, glacial=a.glacial, final=a.final, field=a.field, regions=a.regions),
               origin=[y0w, x0w], shape=[H, W], km_px=a.km_px)
    # ---- C: profiles along t
    edges = np.linspace(-1, 1, 33); cen = 0.5 * (edges[1:] + edges[:-1])
    bi = np.clip(np.digitize(tt, edges) - 1, 0, 31)
    prof = {}
    for k, z in Z.items():
        mn, p99 = np.full(32, np.nan), np.full(32, np.nan)
        for b in range(32):
            m = fj & (bi == b)
            if m.sum() >= 200:
                mn[b] = z[m].mean(); p99[b] = np.percentile(z[m], 99)
        prof[k] = (mn, p99)
    tgt_mean, tgt_peak = np.full(32, np.nan), np.full(32, np.nan)
    for b in range(32):
        m = fj & (bi == b)
        if m.sum() >= 200:
            tgt_mean[b] = umean[m].mean(); tgt_peak[b] = np.percentile(upeak[m], 99)
    from scipy.interpolate import PchipInterpolator
    at = np.abs(cen)
    Mr = PchipInterpolator(FJ_T, FJ_MEAN)(at); Pr = PchipInterpolator(FJ_T, FJ_PEAK)(at)
    have = np.isfinite(prof["final"][0])
    xr = (float(cen[have].min()) - 0.05, float(cen[have].max()) + 0.05) if have.any() else (-1, 1)
    ser_m = [("ruled average M(t)", cen, Mr, (0, 0, 0), False), ("taper-weighted target mean", cen, tgt_mean, (0, 0, 0), True)]
    ser_p = [("ruled heights P(t)", cen, Pr, (0, 0, 0), False), ("taper-weighted target p99", cen, tgt_peak, (0, 0, 0), True)]
    for k, (mn, p99) in prof.items():
        ser_m.append((k, cen, mn, STAGE_COL[k], k == "pre-carve start"))
        ser_p.append((k, cen, p99, STAGE_COL[k], k == "pre-carve start"))
    ymax = float(np.nanmax([np.nanmax(v[1]) for v in prof.values()] + [3000.0]))
    chM = chart(700, 300, "C1  mean elevation of the fjord upland by position t along the axis", "t (window part of the region)", "m",
                xr, (0.0, ymax * 1.05), ser_m, note="read: 'average' = the FINAL mean (the fit); the dashed grey line is the pre-carve plateau")
    chP = chart(700, 300, "C2  high points (p99) by position t", "t", "m", xr, (0.0, ymax * 1.05), ser_p)
    rep["profiles"] = {k: dict(mean=[None if not np.isfinite(v) else round(float(v), 1) for v in mn], p99=[None if not np.isfinite(v) else round(float(v), 1) for v in p99])
                       for k, (mn, p99) in prof.items()}
    rep["profiles"]["t_centres"] = [round(float(v), 4) for v in cen]
    rep["profiles"]["target_mean"] = [None if not np.isfinite(v) else round(float(v), 1) for v in tgt_mean]
    rep["profiles"]["target_p99"] = [None if not np.isfinite(v) else round(float(v), 1) for v in tgt_peak]
    # ---- A: map crops at equal km/px
    cy0, cx0, ch, cw = a.crop if a.crop else (y0w, x0w, H, W)
    zc = Z["final"][cy0 - y0w:cy0 - y0w + ch, cx0 - x0w:cx0 - x0w + cw]
    wc = water[cy0 - y0w:cy0 - y0w + ch, cx0 - x0w:cx0 - x0w + cw]
    zp, wp, inside, sy, sx = phys(zc, wc, nt, cy0, cx0, a.km_px, WH, WW)
    im_b = tint_shade(zp, wp, a.km_px); im_b[~inside] = (230, 230, 230)
    e = np.load(RF / "etopo2022_windows_20260924_v1/norway_fjords.npz")
    ez = DA.resample(e["z"].astype(np.float64), float(np.mean(e["lat"])), a.km_px)
    im_n = tint_shade(np.maximum(ez, 0.0), ez <= 0.0, a.km_px)
    # ---- D: cross-sections
    secs = []
    for spec in a.transect:
        name, ys, xs, ye, xe = spec.split("|")
        ys, xs, ye, xe = (int(v) - o for v, o in zip((ys, xs, ye, xe), (y0w, x0w, y0w, x0w)))
        n = int(max(abs(ye - ys), abs(xe - xs)) * 4) + 2
        yy = np.linspace(ys, ye, n); xx = np.linspace(xs, xe, n)
        lat = nt.lat_affine()[0] + nt.lat_affine()[1] * (yy + y0w) + nt.lat_affine()[2] * (xx + x0w)
        g = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat[:, None])
        sy_ = np.hypot(np.asarray(g["gyy"], np.float64), np.asarray(g["gxy"], np.float64))[:, 0]
        sx_ = np.hypot(np.asarray(g["gyx"], np.float64), np.asarray(g["gxx"], np.float64))[:, 0]
        dk = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(yy) * sy_[1:], np.diff(xx) * sx_[1:]))])
        vals = {k: ndimage.map_coordinates(Z[k], [yy, xx], order=1) for k in ("Stage D", "Stage E", "final")}
        secs.append((f"build {name}", dk, vals))
    ncell_n = 0.926
    for name, la, lo0, lo1 in NORWAY_TRANSECTS:
        iy = int(np.argmin(np.abs(e["lat"] - la)))
        ix0, ix1 = int(np.argmin(np.abs(e["lon"] - lo0))), int(np.argmin(np.abs(e["lon"] - lo1)))
        prof_n = e["z"][iy, ix0:ix1 + 1].astype(np.float64)
        dk = np.arange(prof_n.size) * ncell_n * np.cos(np.radians(la))
        secs.append((f"Norway {name} (ETOPO)", dk, {"ETOPO": prof_n}))
    sec_ims = []
    xmax = max(float(s[1][-1]) for s in secs) if secs else 100.0
    for name, dk, vals in secs:
        ser = []
        for k, v in vals.items():
            col = STAGE_COL.get(k, (40, 40, 40))
            ser.append((k, dk, v, col, False))
        sec_ims.append(chart(460, 220, f"D  {name}", "km", "m", (0.0, xmax), (-200.0, 3200.0), ser))
    # ---- compose
    TW = 700
    def fitw(im, w_):
        im = Image.fromarray(im) if isinstance(im, np.ndarray) else im
        sc = w_ / im.width
        return im.resize((w_, max(1, int(im.height * sc))), Image.LANCZOS)
    A1 = fitw(im_b, 460); A2 = fitw(im_n, 460)
    posters = []
    for fn in ("scandinavia 1.jpg", "scandinavia 2.jpg", "scandinavia 3.jpg"):
        try:
            posters.append(fitw(Image.open(REFDIR / fn).convert("RGB"), 300))
        except Exception:
            pass
    rows_h = max(A1.height, A2.height) + 40
    ph = max((p_.height for p_ in posters), default=0) + 40
    sh = ((len(sec_ims) + 2) // 3) * 230 + 30
    Wt = max(3 * 470 + 20, 2 * TW + 30)
    cv = Image.new("RGB", (Wt, 50 + rows_h + ph + 320 + sh), (244, 244, 240)); d = ImageDraw.Draw(cv)
    d.text((10, 10), a.title or f"R94 fjord upland review ({a.slug})", font=F14, fill=(10, 10, 10))
    y = 40
    d.text((10, y), f"A  build final, physical proportions, {a.km_px} km/px (native cell {sx.min():.2f}-{sx.max():.2f} E-W x {sy:.2f} km N-S)", font=F12, fill=(10, 10, 10))
    d.text((480, y), f"A  Norway ETOPO 2022 (59.5-64N, 4.5-10.5E) at {a.km_px} km/px, same tint and light", font=F12, fill=(10, 10, 10))
    cv.paste(A1, (10, y + 16)); cv.paste(A2, (480, y + 16))
    y += rows_h
    d.text((10, y), "B  the author's Scandinavia images: ILLUSTRATIVE POSTERS (own scale, exaggerated light; no elevation is read from them)", font=F12, fill=(120, 30, 30))
    x = 10
    for p_ in posters:
        cv.paste(p_, (x, y + 16)); x += p_.width + 10
    y += ph
    cv.paste(chM, (10, y)); cv.paste(chP, (TW + 20, y))
    y += 320
    for i, im in enumerate(sec_ims):
        cv.paste(im, (10 + (i % 3) * 470, y + (i // 3) * 230))
    out.mkdir(parents=True)
    cv.save(out / f"{a.slug}_fjord_review.png")
    (out / "fjord_review.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(out / f"{a.slug}_fjord_review.png")


if __name__ == "__main__":
    main()
