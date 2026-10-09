"""R25-2 diff plates: heights v12.4 (signed-off) vs v13 (S7 repair generation), LP.

Same anchor sites as the R21 package, with the S7-10 figure corrections:
  * v12.4 (gray) and v13 (blue) overlaid in every transect;
  * horizontal axes in kilometres (Jacobian-true native step lengths, S7-03);
  * anchor labels updated to R22 (LP-252 is a modest RANGE -> 3,300; E is a tiered
    lone with the ~2,250 target) instead of the dissolved micro-range band;
  * dedicated water-scale panels (0-400 m) for the Carrand transect;
  * NEW: longitudinal profiles along the REALIZED channels (ADQ-4 deliverable):
    Saral -> Carrand and the lake-2 -> sea channel, lake endpoints marked.
Outputs into the v13 generation dir; published copies to Review/overlays and ai
output/ (R16-6). Read-only over both height generations.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_native_geom_v1 as G

V12 = PROJECT / "v3_new_world/modeling/intermediates/rf1/heights_v12_20260919_v4"
V13 = PROJECT / "v3_new_world/modeling/intermediates/rf1/heights_v13_20260919_v2"
PART = PROJECT / "v3_new_world/modeling/intermediates/rf1/partition_20260919_v2"
RANGES = PROJECT / "v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3"
REFIT = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918"
PUB = PROJECT / "Review/overlays and ai output"
S8 = np.ones((3, 3), bool)


def font(sz, bold=True):
    return ImageFont.truetype(
        f"C:/Windows/Fonts/{'arialbd' if bold else 'arial'}.ttf", sz)


def hypso(h, water):
    x = np.clip(h / 8424.0, 0, 1)
    r = np.interp(x, [0, .04, .18, .45, .75, 1], [96, 120, 168, 196, 232, 255])
    g = np.interp(x, [0, .04, .18, .45, .75, 1], [148, 168, 176, 156, 226, 255])
    b = np.interp(x, [0, .04, .18, .45, .75, 1], [96, 96, 110, 120, 224, 255])
    rgb = np.stack([r, g, b], -1).astype(np.uint8)
    rgb[water] = (70, 130, 200)
    rgb[(h < 0) & ~water] = (120, 90, 140)
    return rgb


def shade(h):
    gy, gx = np.gradient(h.astype(np.float32), 8.0)
    s = 0.75 + 0.25 * (gx - gy) / np.maximum(4.0, np.abs(gx) + np.abs(gy))
    return np.clip(ndimage.gaussian_filter(s, 1.2), 0.55, 1.1)


def main():
    slug = "lp"
    h12 = np.load(V12 / f"{slug}_elev_v12.npy", allow_pickle=False)
    h13 = np.load(V13 / f"{slug}_elev_v13.npy", allow_pickle=False)
    rep13 = json.loads((V13 / f"{slug}_elev_v13.json").read_text(encoding="utf-8"))
    p = np.load(PART / f"{slug}_partition.npz", allow_pickle=False)
    cls, lake_id = p["cls"], p["lake_id"]
    z = np.load(RANGES / f"{slug}_ranges.npz", allow_pickle=False)
    owner, range_mnt = z["owner"], z["range_mnt"]
    lone_all = z["lone_mnt"] | z["amb_mnt"]
    H, W = h13.shape
    nt = G.NativeTransform.from_json(REFIT / slug / "candidate_transform.json")
    ns_km, ew_km = nt.mean_step_km()

    # ---- overview pair + signed difference ---------------------------------------------
    Q = 6
    water_q = (cls[::Q, ::Q] == 0) | (cls[::Q, ::Q] == 1) | (cls[::Q, ::Q] == 2)
    panes = []
    for hh, tag in ((h12, "v12.4 (R21/R23 signed off)"), (h13, "v13 (S7 repairs)")):
        hq = hh[::Q, ::Q]
        img = (hypso(hq, water_q).astype(np.float32)
               * shade(hq)[..., None]).clip(0, 255).astype(np.uint8)
        panes.append((tag, Image.fromarray(img)))
    dq = (h13[::Q, ::Q] - h12[::Q, ::Q]).astype(np.float32)
    dmax = 400.0
    dn = np.clip(dq / dmax, -1, 1)
    dr = np.where(dn >= 0, 255, 255 * (1 + dn))
    dg = 255 * (1 - np.abs(dn) * 0.55)
    db = np.where(dn <= 0, 255, 255 * (1 - dn))
    dimg = np.stack([dr, dg, db], -1).astype(np.uint8)
    dimg[water_q] = (225, 228, 232)
    panes.append(("difference v13 - v12.4 (red +, blue -, +/-400 m clip)",
                  Image.fromarray(dimg)))
    pw, ph = panes[0][1].size
    board = Image.new("RGB", (pw * 3 + 48, ph + 96), (245, 240, 230))
    d = ImageDraw.Draw(board)
    d.text((16, 10), "LP heights — R25-2 diff plate 1/3: overview", font=font(26),
           fill=(0, 0, 0))
    d.text((16, 44), "Same partition, calibration and authored classes; v13 adds "
                     "stable seeds, exact latitude, realized meandering channels "
                     "(R25-4), rough continuum, skirt feather.",
           font=font(15, False), fill=(60,) * 3)
    for i, (tag, im) in enumerate(panes):
        board.paste(im, (12 + i * (pw + 12), 84))
        d.text((12 + i * (pw + 12), 66), tag, font=font(15), fill=(0, 0, 0))
    board.save(V13 / "lp_v13_diff_overview.png")

    # ---- transect panels ----------------------------------------------------------------
    def line_profile(hh, y0, x0, y1, x1, n=900):
        ys = np.linspace(y0, y1, n).astype(int).clip(0, H - 1)
        xs = np.linspace(x0, x1, n).astype(int).clip(0, W - 1)
        km = np.hypot((ys - ys[0]) * ns_km, (xs - xs[0]) * ew_km)
        return km, hh[ys, xs]

    secs = []
    r6 = (owner == 6) & range_mnt
    ys, xs = np.nonzero(r6)
    cy = int(ys.mean())
    coords = (cy, xs.min() - 260, cy, xs.max() + 260)
    secs.append(("ANCHOR-B  lp range 6 (envelope 6,740 m)", coords, (0, 9000)))
    ll, ln = ndimage.label(lone_all, S8)
    for tag, comp, pad in [
            ("LP-252 — authored modest RANGE, envelope ~3,300 m (R22-2/ADQ-14; "
             "micro-range band dissolved)", 252, 420),
            ("ANCHOR-E  tiered lone (~2,250 m target, R22 four-tier system)", 98, 420)]:
        m = ll == comp
        if m.any():
            ys, xs = np.nonzero(m)
            cy = int(ys.mean())
            secs.append((tag, (cy, xs.min() - pad, cy, xs.max() + pad), (0, 9000)))
    b1 = lake_id == 1
    ys, xs = np.nonzero(b1)
    cy = int(ys.mean())
    car = (cy, max(0, xs.min() - 1500), cy, min(W - 1, xs.max() + 2200))
    secs.append(("W-E transect through the Carrand Sea — full scale", car, (0, 9000)))
    secs.append(("W-E transect through the Carrand Sea — WATER SCALE (0-400 m): "
                 "lake level vs banks", car, (0, 400)))

    # longitudinal profiles along the REALIZED v13 channels (ADQ-4)
    lolo = []
    for r in rep13["reaches"]:
        if r["kind"] != "channel":
            continue
        ids = tuple(r["comp_ids"])
        if ids == (1,):
            lolo.append(("LONGITUDINAL — realized Saral -> Carrand channel "
                         f"(src {r['src_level']} m -> dst {r['dst_level']} m, "
                         f"sinuosity {r['sinuosity']:.2f})", r, (0, 400)))
        if ids == (2,):
            lolo.append(("LONGITUDINAL — realized lake-2 -> sea channel "
                         f"(src {r['src_level']} m -> 0, sinuosity "
                         f"{r['sinuosity']:.2f})", r, (0, 400)))

    PW, PH, pad_ = 1700, 240, 26
    n_pan = len(secs) + len(lolo)
    fig = Image.new("RGB", (PW, n_pan * (PH + 70) + 130), (245, 240, 230))
    d = ImageDraw.Draw(fig)
    d.text((pad_, 10), "LP — R25-2 diff plate 2/3: transects (v12.4 gray, v13 blue)",
           font=font(26), fill=(0, 0, 0))
    d.text((pad_, 46), "Horizontal axes in km (Jacobian-true). Water panels use a "
                       "0-400 m scale so levels are visible (S7-10 correction).",
           font=font(16, False), fill=(60,) * 3)
    y0 = 106
    for title, coords, (lo, hi) in secs:
        km12, p12 = line_profile(h12, *coords)
        km13, p13 = line_profile(h13, *coords)
        x0, x1 = pad_ + 70, PW - pad_
        y1 = y0 + PH
        d.rectangle([x0, y0, x1, y1], outline=0, width=2, fill=(252, 250, 244))
        step = 2000 if hi > 1000 else 100
        for mlev in range(lo, hi + 1, step):
            yy = y1 - (mlev - lo) / (hi - lo) * PH
            d.line([x0, yy, x1, yy], fill=(215, 210, 200))
            d.text((x0 - 64, yy - 8), f"{mlev:,}", font=font(13, False), fill=(80,) * 3)
        if hi >= 8424:
            yy = y1 - (8424 - lo) / (hi - lo) * PH
            d.line([x0, yy, x1, yy], fill=(200, 30, 30), width=2)
        kmax = max(km12.max(), 1e-9)
        for frac in (0, .25, .5, .75, 1.0):
            xx = x0 + frac * (x1 - x0)
            d.text((xx - 18, y1 + 4), f"{frac * kmax:,.0f} km",
                   font=font(12, False), fill=(90,) * 3)
        for prof, col, wd in ((p12, (150, 150, 150), 2), (p13, (25, 60, 160), 3)):
            pts = [(x0 + kk / kmax * (x1 - x0),
                    y1 - (np.clip(pp, lo, hi) - lo) / (hi - lo) * PH)
                   for kk, pp in zip(km12, prof)]
            d.line(pts, fill=col, width=wd)
        d.text((x0, y0 - 24), title, font=font(18), fill=(0, 0, 0))
        y0 += PH + 70
    for title, r, (lo, hi) in lolo:
        course = np.array(r["course_yx"])
        prof = np.array(r["profile_m"])
        seg = np.hypot(np.diff(course[:, 0]) * ns_km, np.diff(course[:, 1]) * ew_km)
        km = np.concatenate([[0.0], np.cumsum(seg)])
        yy_ = course[:, 0].astype(int).clip(0, H - 1)
        xx_ = course[:, 1].astype(int).clip(0, W - 1)
        terr12 = h12[yy_, xx_]
        x0, x1 = pad_ + 70, PW - pad_
        y1 = y0 + PH
        d.rectangle([x0, y0, x1, y1], outline=0, width=2, fill=(252, 250, 244))
        for mlev in range(lo, hi + 1, 100):
            yyp = y1 - (mlev - lo) / (hi - lo) * PH
            d.line([x0, yyp, x1, yyp], fill=(215, 210, 200))
            d.text((x0 - 64, yyp - 8), f"{mlev:,}", font=font(13, False), fill=(80,) * 3)
        kmax = max(km.max(), 1e-9)
        for frac in (0, .25, .5, .75, 1.0):
            xx = x0 + frac * (x1 - x0)
            d.text((xx - 18, y1 + 4), f"{frac * kmax:,.0f} km",
                   font=font(12, False), fill=(90,) * 3)
        for vals, col, wd in ((terr12, (150, 150, 150), 2), (prof, (25, 60, 160), 3)):
            pts = [(x0 + kk / kmax * (x1 - x0),
                    y1 - (np.clip(vv, lo, hi) - lo) / (hi - lo) * PH)
                   for kk, vv in zip(km, vals)]
            d.line(pts, fill=col, width=wd)
        for xx, lab in ((x0, "source surface"), (x1 - 130, "receiving surface")):
            d.text((xx, y0 + 6), lab, font=font(13, False), fill=(25, 60, 160))
        d.text((x0, y0 - 24), title, font=font(18), fill=(0, 0, 0))
        y0 += PH + 70
    fig.save(V13 / "lp_v13_diff_transects.png")

    # ---- channel course plate (3/3): drawn ink vs realized, both closeups --------------
    Q2 = 2
    for name, box in (("saral", (2000, 1900, 4600, 3000)),
                      ("lake2sea", (6300, 1900, 7600, 2900))):
        x0b, y0b, x1b, y1b = box
        hq = h13[y0b:y1b, x0b:x1b][::Q2, ::Q2]
        wq = ((cls[y0b:y1b, x0b:x1b][::Q2, ::Q2] == 0)
              | (cls[y0b:y1b, x0b:x1b][::Q2, ::Q2] == 1)
              | (lake_id[y0b:y1b, x0b:x1b][::Q2, ::Q2] > 0))
        img = (hypso(hq, wq).astype(np.float32)
               * shade(hq)[..., None]).clip(0, 255).astype(np.uint8)
        ink = (cls[y0b:y1b, x0b:x1b][::Q2, ::Q2] == 3)
        img[ink] = (225, 120, 100)
        aux = np.load(V13 / "lp_elev_v13_aux.npz", allow_pickle=False)
        cm = aux["chan_mask"][y0b:y1b, x0b:x1b][::Q2, ::Q2]
        img[cm] = (20, 40, 140)
        im = Image.fromarray(img)
        d2 = ImageDraw.Draw(im)
        d2.rectangle([6, 6, 620, 54], fill=(255, 255, 255), outline=0)
        d2.text((12, 10), f"{name}: drawn ink (salmon) vs realized v13 channel "
                          "(dark blue)", font=font(16), fill=(0, 0, 0))
        d2.text((12, 32), "R25-4: drawn path = general direction; realized course "
                          "meanders with terrain", font=font(13, False), fill=(60,) * 3)
        im.save(V13 / f"lp_v13_channel_{name}.png")

    for f_ in ("lp_v13_diff_overview.png", "lp_v13_diff_transects.png",
               "lp_v13_channel_saral.png", "lp_v13_channel_lake2sea.png"):
        shutil.copy2(V13 / f_, PUB / f_)
    print("DIFF_PLATES_OK", V13)


if __name__ == "__main__":
    main()
