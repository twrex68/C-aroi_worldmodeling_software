"""R24 erosion-pilot sign-off plates: LP v13 (pre) vs pilot v13e (post).

Same structure as the confirmed R25-2 package (R26): overview pair + signed
difference, anchor transects (pre gray / post blue, km axes), plus
erosion-specific closeups: a range flank (dendritic texture), the Saral channel
crossing (protected course intact), the rift (floor/rim intact), and a coast
stretch (cliff arcs intact). Published to Review/overlays and ai output/.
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

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
GEN = RF / "heights_v13_20260920_v3"
PIL_ = RF / "erosion_lp_pilot_20260920_v1"
PART = RF / "partition_20260920_v3"
RANGES = RF / "ranges_20260918_v3"
REFIT = RF / "c1/refit_drymatched_20260918"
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
    pre = np.load(GEN / "lp_elev_v13.npy", allow_pickle=False)
    post = np.load(PIL_ / "lp_elev_v13e.npy", allow_pickle=False)
    rep = json.loads((PIL_ / "lp_pilot_report.json").read_text(encoding="utf-8"))
    p = np.load(PART / "lp_partition.npz", allow_pickle=False)
    cls, lake_id = p["cls"], p["lake_id"]
    aux = np.load(GEN / "lp_elev_v13_aux.npz", allow_pickle=False)
    chan_mask = aux["chan_mask"]
    z = np.load(RANGES / "lp_ranges.npz", allow_pickle=False)
    owner, range_mnt = z["owner"], z["range_mnt"]
    H, W = pre.shape
    nt = G.NativeTransform.from_json(REFIT / "lp/candidate_transform.json")
    ns_km, ew_km = nt.mean_step_km()
    med = rep["crest_diagnostic"]["combined"]

    # ---- plate 1: overview pair + difference ---------------------------------------
    Q = 6
    wq = (cls[::Q, ::Q] == 0) | (cls[::Q, ::Q] == 1) | (cls[::Q, ::Q] == 2)
    panes = []
    for hh, tag in ((pre, "v13 pre-erosion (R26 baseline)"),
                    (post, "PILOT v13e — R24 moderate erosion")):
        hq = hh[::Q, ::Q]
        img = (hypso(hq, wq).astype(np.float32)
               * shade(hq)[..., None]).clip(0, 255).astype(np.uint8)
        panes.append((tag, Image.fromarray(img)))
    dq = (post[::Q, ::Q].astype(np.float32) - pre[::Q, ::Q])
    dn = np.clip(dq / 400.0, -1, 1)
    dimg = np.stack([np.where(dn >= 0, 255, 255 * (1 + dn)),
                     255 * (1 - np.abs(dn) * 0.55),
                     np.where(dn <= 0, 255, 255 * (1 - dn))], -1).astype(np.uint8)
    dimg[wq] = (225, 228, 232)
    panes.append(("difference post - pre (red +, blue -, +/-400 m)",
                  Image.fromarray(dimg)))
    pw, ph = panes[0][1].size
    board = Image.new("RGB", (pw * 3 + 48, ph + 100), (245, 240, 230))
    d = ImageDraw.Draw(board)
    d.text((16, 8), "LP EROSION PILOT — R24 visual sign-off, plate 1/3",
           font=font(26), fill=(0, 0, 0))
    d.text((16, 44), f"Crest lowering median {med['median']:.1%} "
                     f"(p10 {med['p10']:.1%} / p90 {med['p90']:.1%}; R24 band "
                     "8-12%) · protected classes bit-exact · say yes, or name "
                     "what to change", font=font(16, False), fill=(60,) * 3)
    for i, (tag, im) in enumerate(panes):
        board.paste(im, (12 + i * (pw + 12), 88))
        d.text((12 + i * (pw + 12), 68), tag, font=font(15), fill=(0, 0, 0))
    board.save(PIL_ / "lp_pilot_overview.png")

    # ---- plate 2: transects at the SAME anchor sites --------------------------------
    def line_profile(hh, y0, x0, y1, x1, n=900):
        ys = np.linspace(y0, y1, n).astype(int).clip(0, H - 1)
        xs = np.linspace(x0, x1, n).astype(int).clip(0, W - 1)
        km = np.hypot((ys - ys[0]) * ns_km, (xs - xs[0]) * ew_km)
        return km, hh[ys, xs]

    secs = []
    r6 = (owner == 6) & range_mnt
    ys, xs = np.nonzero(r6)
    cy = int(ys.mean())
    secs.append(("ANCHOR-B  lp range 6 — pre (gray) vs eroded (blue)",
                 (cy, xs.min() - 260, cy, xs.max() + 260), (0, 9000)))
    lone_all = z["lone_mnt"] | z["amb_mnt"]
    ll, ln = ndimage.label(lone_all, S8)
    for tag, comp, pad in [("LP-252 authored modest range", 252, 420),
                           ("ANCHOR-E tiered lone", 98, 420)]:
        m = ll == comp
        if m.any():
            ys, xs = np.nonzero(m)
            cy = int(ys.mean())
            secs.append((tag, (cy, xs.min() - pad, cy, xs.max() + pad),
                         (0, 9000)))
    b1 = lake_id == 1
    ys, xs = np.nonzero(b1)
    cy = int(ys.mean())
    secs.append(("W-E through the Carrand Sea — WATER SCALE (protected: "
                 "must be identical)", (cy, max(0, xs.min() - 1500), cy,
                                        min(W - 1, xs.max() + 2200)), (0, 400)))

    PW, PH, pad_ = 1700, 240, 26
    fig = Image.new("RGB", (PW, len(secs) * (PH + 70) + 120), (245, 240, 230))
    d = ImageDraw.Draw(fig)
    d.text((pad_, 10), "LP EROSION PILOT — plate 2/3: anchor transects",
           font=font(26), fill=(0, 0, 0))
    y0 = 96
    for title, coords, (lo, hi) in secs:
        km12, p12 = line_profile(pre, *coords)
        _, p13 = line_profile(post, *coords)
        x0, x1 = pad_ + 70, PW - pad_
        y1 = y0 + PH
        d.rectangle([x0, y0, x1, y1], outline=0, width=2, fill=(252, 250, 244))
        step = 2000 if hi > 1000 else 100
        for mlev in range(lo, hi + 1, step):
            yy = y1 - (mlev - lo) / (hi - lo) * PH
            d.line([x0, yy, x1, yy], fill=(215, 210, 200))
            d.text((x0 - 64, yy - 8), f"{mlev:,}", font=font(13, False),
                   fill=(80,) * 3)
        kmax = max(km12.max(), 1e-9)
        for frac in (0, .5, 1.0):
            d.text((x0 + frac * (x1 - x0) - 18, y1 + 4),
                   f"{frac * kmax:,.0f} km", font=font(12, False), fill=(90,) * 3)
        for prof, col, wd in ((p12, (150, 150, 150), 2), (p13, (25, 60, 160), 3)):
            pts = [(x0 + kk / kmax * (x1 - x0),
                    y1 - (np.clip(pp, lo, hi) - lo) / (hi - lo) * PH)
                   for kk, pp in zip(km12, prof)]
            d.line(pts, fill=col, width=wd)
        d.text((x0, y0 - 24), title, font=font(18), fill=(0, 0, 0))
        y0 += PH + 70
    fig.save(PIL_ / "lp_pilot_transects.png")

    # ---- plate 3: closeups -----------------------------------------------------------
    Q2 = 2
    boards = []
    for name, box in (("range flank (dendritic)", (1500, 4300, 2300, 5100)),
                      ("Saral channel crossing", (2100, 2400, 2700, 3200)),
                      ("rift full basin", (2400, 4700, 3500, 5800)),
                      ("coast + cliffs", (4200, 1200, 5000, 2000))):
        y0b, x0b, y1b, x1b = box
        row = []
        for hh in (pre, post):
            hq = hh[y0b:y1b, x0b:x1b][::Q2, ::Q2]
            wq2 = ((cls[y0b:y1b, x0b:x1b][::Q2, ::Q2] == 0)
                   | (cls[y0b:y1b, x0b:x1b][::Q2, ::Q2] == 1)
                   | (lake_id[y0b:y1b, x0b:x1b][::Q2, ::Q2] > 0))
            img = (hypso(hq, wq2).astype(np.float32)
                   * shade(hq)[..., None]).clip(0, 255).astype(np.uint8)
            img[chan_mask[y0b:y1b, x0b:x1b][::Q2, ::Q2]] = (20, 40, 140)
            row.append(img)
        boards.append((name, np.concatenate(row, axis=1)))
    wmax = max(b.shape[1] for _, b in boards)
    total_h = sum(b.shape[0] + 40 for _, b in boards) + 60
    canvas = Image.new("RGB", (wmax + 24, total_h), (245, 240, 230))
    d = ImageDraw.Draw(canvas)
    d.text((12, 8), "LP EROSION PILOT — plate 3/3: closeups (left pre, "
                    "right eroded)", font=font(24), fill=(0, 0, 0))
    yy0 = 48
    for name, b in boards:
        canvas.paste(Image.fromarray(b), (12, yy0 + 26))
        d.text((12, yy0 + 2), name, font=font(17), fill=(0, 0, 0))
        yy0 += b.shape[0] + 40
    canvas.save(PIL_ / "lp_pilot_closeups.png")

    for f_ in ("lp_pilot_overview.png", "lp_pilot_transects.png",
               "lp_pilot_closeups.png"):
        shutil.copy2(PIL_ / f_, PUB / f_)
    print("PILOT_PLATES_OK", PIL_)


if __name__ == "__main__":
    main()
