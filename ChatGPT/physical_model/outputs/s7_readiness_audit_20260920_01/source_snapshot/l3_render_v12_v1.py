"""Render the v12 pilot field + REAL cross-sections at the anchor sites (ADQ-3 package).

Outputs into heights_v12_20260919_v4/: a hypsometric+hillshade overview and a profile
figure with actual field transects (anchor B range, C2 micro-cluster, E lone, a W-E
transect through the Carrand Sea, and a N-S transect through the falls). Published copies
to Review/overlays and ai output/ (R16-6).
"""
import json, shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
RUN = PROJECT / "v3_new_world/modeling/intermediates/rf1/heights_v12_20260919_v4"
PART = PROJECT / "v3_new_world/modeling/intermediates/rf1/partition_20260919_v2"
RANGES = PROJECT / "v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3"
PUB = PROJECT / "Review/overlays and ai output"
S8 = np.ones((3, 3), bool)


def font(sz, bold=True):
    return ImageFont.truetype(f"C:/Windows/Fonts/{'arialbd' if bold else 'arial'}.ttf", sz)


def hypso(h, water):
    x = np.clip(h / 8424.0, 0, 1)
    r = np.interp(x, [0, .04, .18, .45, .75, 1], [96, 120, 168, 196, 232, 255])
    g = np.interp(x, [0, .04, .18, .45, .75, 1], [148, 168, 176, 156, 226, 255])
    b = np.interp(x, [0, .04, .18, .45, .75, 1], [96, 96, 110, 120, 224, 255])
    rgb = np.stack([r, g, b], -1).astype(np.uint8)
    rgb[water] = (70, 130, 200)
    rgb[(h < 0) & ~water] = (120, 90, 140)     # rift floor below sea level
    return rgb


def shade(h, ew_px=1.0):
    gy, gx = np.gradient(h.astype(np.float32), 8.0)
    s = 0.75 + 0.25 * (gx - gy) / np.maximum(4.0, np.abs(gx) + np.abs(gy))
    return np.clip(ndimage.gaussian_filter(s, 1.2), 0.55, 1.1)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    slug = ap.parse_args().slug
    h = np.load(RUN / f"{slug}_elev_v12.npy", allow_pickle=False)
    rep = json.loads((RUN / f"{slug}_elev_v12.json").read_text(encoding="utf-8"))
    p = np.load(PART / f"{slug}_partition.npz", allow_pickle=False)
    cls, lake_id = p["cls"], p["lake_id"]
    z = np.load(RANGES / f"{slug}_ranges.npz", allow_pickle=False)
    owner, range_mnt = z["owner"], z["range_mnt"]
    lone_all = z["lone_mnt"] | z["amb_mnt"]
    H, W = h.shape

    # ---- overview render ---------------------------------------------------------------
    Q = 4
    hq = h[::Q, ::Q]
    water = (cls[::Q, ::Q] == 0) | (cls[::Q, ::Q] == 1) | (cls[::Q, ::Q] == 2)
    img = (hypso(hq, water).astype(np.float32) * shade(hq)[..., None]).clip(0, 255)
    im = Image.fromarray(img.astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, 1140, 74], fill=(255, 255, 255), outline=0)
    d.text((18, 14), f"{slug} v12 — approved calibration on the canonical partition "
                     "(R20/R21). Pre-erosion by design.", font=font(24), fill=(0, 0, 0))
    d.text((18, 46), f"max {rep['stats']['max_m']:,} m  ·  lone max "
                     f"{rep['lone_summit_max']:,} m (tier caps 3,185/3,800/4,300/5,000, R22)  ·  "
                     f"{rep['authored_classes_applied']['range']} authored ranges / {rep['authored_classes_applied']['lone']+rep['authored_classes_applied']['lones']} authored lones", font=font(17, False),
           fill=(0, 0, 0))
    im.save(RUN / f"{slug}_v12_overview.png")
    shutil.copy2(RUN / f"{slug}_v12_overview.png", PUB / f"{slug}_v12_overview.png")
    if slug != "lp":                       # cross-sections are the LP anchor package
        print("RENDER_OK", slug)
        return

    # ---- real cross-sections -----------------------------------------------------------
    def line_profile(y0, x0, y1, x1, n=900):
        ys = np.linspace(y0, y1, n).astype(int).clip(0, H - 1)
        xs = np.linspace(x0, x1, n).astype(int).clip(0, W - 1)
        km = np.hypot((ys - ys[0]) * 2.256, (xs - xs[0]) * 1.65) / 1.0
        return km / km.max(), h[ys, xs]

    secs = []
    r6 = (owner == 6) & range_mnt                               # anchor B
    ys, xs = np.nonzero(r6)
    cy, cx = int(ys.mean()), int(xs.mean())
    secs.append(("ANCHOR-B  lp range 6 (envelope 6,740 m)",
                 line_profile(cy, xs.min() - 260, cy, xs.max() + 260)))
    ll, ln = ndimage.label(lone_all, S8)
    for tag, comp, pad in [("ANCHOR-C2  micro-range cluster (\u2192 ~2,950 m)", 252, 420),
                           ("ANCHOR-E  modest lone (\u2192 ~2,250 m)", 98, 420)]:
        m = ll == comp
        if m.any():
            ys, xs = np.nonzero(m)
            cy = int(ys.mean())
            secs.append((tag, line_profile(cy, xs.min() - pad, cy, xs.max() + pad)))
    b1 = lake_id == 1                                           # Carrand transect
    ys, xs = np.nonzero(b1)
    cy = int(ys.mean())
    secs.append(("W\u2013E transect through the Carrand Sea (level "
                 f"{rep['lakes'][0]['level_m']} m, R12)",
                 line_profile(cy, max(0, xs.min() - 1500), cy,
                              min(W - 1, xs.max() + 2200))))
    st = json.loads((PROJECT / "ChatGPT/physical_model/outputs/"
                     "inner_foothills_v4_20260918_01/lp/intermediates/rf1/"
                     "lp_rf1_stats.json").read_text(encoding="utf-8"))
    fx, fy = st["falls_xy"]
    secs.append(("N\u2013S transect through the falls (Osul/Wuran staircase side)",
                 line_profile(max(0, fy - 1600), fx, min(H - 1, fy + 1600), fx)))

    PW, PH, pad = 1700, 240, 26
    fig = Image.new("RGB", (PW, len(secs) * (PH + 66) + 120), (245, 240, 230))
    d = ImageDraw.Draw(fig)
    d.text((pad, 10), "LP v12 — REAL cross-sections from the produced field (ADQ-3 "
                      "visual sign-off)", font=font(26), fill=(0, 0, 0))
    d.text((pad, 46), "Vertical scale identical in every panel: 0\u20138,424 m (ceiling "
                      "red). Say yes, or name the panel and what to change.",
           font=font(16, False), fill=(60, 60, 60))
    y0 = 100
    for title, (t, prof) in secs:
        x0, x1 = pad + 64, PW - pad
        y1 = y0 + PH
        d.rectangle([x0, y0, x1, y1], outline=0, width=2, fill=(252, 250, 244))
        for mlev in range(0, 9000, 2000):
            yy = y1 - mlev / 9000 * PH
            d.line([x0, yy, x1, yy], fill=(215, 210, 200))
            d.text((x0 - 60, yy - 8), f"{mlev:,}", font=font(13, False), fill=(80,) * 3)
        yy = y1 - 8424 / 9000 * PH
        d.line([x0, yy, x1, yy], fill=(200, 30, 30), width=2)
        pts = [(x0 + tt * (x1 - x0), y1 - np.clip(pp, -400, 9000) / 9000 * PH)
               for tt, pp in zip(t, prof)]
        d.line(pts, fill=(60, 60, 65), width=3)
        d.text((x0, y0 - 24), title, font=font(19), fill=(0, 0, 0))
        y0 += PH + 66
    fig.save(RUN / "lp_v12_cross_sections.png")

    for f_ in ("lp_v12_overview.png", "lp_v12_cross_sections.png"):
        shutil.copy2(RUN / f_, PUB / f_)
    print("RENDER_OK", RUN)


if __name__ == "__main__":
    main()
