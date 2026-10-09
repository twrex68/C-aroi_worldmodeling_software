"""agent C: fjord regions v2 | v3 on the LP-3 box (w, Stage C upl_type, upl_mean - record; rows: v2 run, v3 run) and two
sections -- N-S at column <col> and E-W at row <row> (across the Carrand's east shore through the extension): record,
upl_mean / upl_peak of the v2 and v3 Stage C fields, w of v2 and v3 (right axis), strips of the v3 upl_type and water.
    python plate_fjord_v3.py <col> <row> <out.png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

AC = Path(__file__).resolve().parent
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
col, row, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
P = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz"); cls = P["cls"]; lake = P["lake_id"] > 0
water = np.isin(cls, (0, 1, 2)) | lake
zr = np.load(RF / "partition_20260924_v17d_lp" / "lp_elev_feathered.npy").astype(np.float32)
R = {"v2": np.load(AC / "fjord_regions_v2_ext_lp" / "lp_fjord_regions.npz"), "v3": np.load(AC / "fjord_regions_v3_ext_lp" / "lp_fjord_regions.npz")}
S = {"v2": np.load(AC / "stageC_v17_lp_new" / "lp_uplift_field.npz"), "v3": np.load(AC / "stageC_v17_lp_v3" / "lp_uplift_field.npz")}
y0, y1, x0, x1 = 1934, 2670, 3629, 4309
q = 2
sb = (slice(y0, y1, q), slice(x0, x1, q))


def ramp(v, lo, hi):
    t = np.clip((v - lo) / max(hi - lo, 1e-9), 0, 1)
    k = [(0.0, (48, 18, 59)), (0.2, (70, 100, 220)), (0.4, (40, 180, 200)), (0.6, (120, 220, 90)), (0.8, (250, 190, 40)), (1.0, (180, 20, 10))]
    return np.stack([np.interp(t, [a for a, _ in k], [c[i] for _, c in k]) for i in range(3)], -1).astype(np.uint8)


panels = []
for k in ("v2", "v3"):
    wv = R[k]["w"][sb]; E = R[k]["extension"][sb]; tn = S[k]["upl_type"][sb]; wat = water[sb]
    p1 = (np.stack([wv] * 3, -1) * 255).astype(np.uint8); p1[wat] = (120, 160, 205)
    p1[E & ~ndimage.binary_erosion(E)] = (220, 0, 220)
    p2 = np.full(wv.shape + (3,), 235, np.uint8); p2[tn == 1] = (90, 170, 90); p2[tn == 3] = (200, 180, 120); p2[tn == 2] = (240, 150, 60)
    p2[cls[sb] == 5] = (0, 0, 0); p2[wat] = (120, 160, 205)
    p3 = ramp(np.where(tn > 0, (S[k]["upl_mean"] - zr)[sb], 0.0), 0, 800); p3[wat] = (120, 160, 205); p3[cls[sb] == 5] = (0, 0, 0)
    for p_ in (p1, p2, p3):
        p_[:, (col - x0) // q] = (0, 0, 0); p_[(row - y0) // q, :] = (0, 0, 0)
    panels.append((k, (p1, p2, p3)))


def section(kind):
    if kind == "ns":
        yy = np.arange(y0, y1); xx = np.full(yy.shape, col); dist = (yy - y0) * 2.2462
        title = f"N-S section, column {col}, rows {y0}-{y1} (north left)"
    else:
        xx = np.arange(x0, x1); yy = np.full(xx.shape, row); dist = (xx - x0) * 1.843
        title = f"E-W section, row {row}, columns {x0}-{x1} (west left)"
    pr = dict(rec=zr[yy, xx].astype(np.float64), wat=water[yy, xx], t3=S["v3"]["upl_type"][yy, xx])
    for k in ("v2", "v3"):
        tk = S[k]["upl_type"][yy, xx]
        pr["m" + k] = np.where(tk > 0, S[k]["upl_mean"][yy, xx], np.nan).astype(np.float64)
        pr["p" + k] = np.where(tk > 0, S[k]["upl_peak"][yy, xx], np.nan).astype(np.float64)
        pr["w" + k] = R[k]["w"][yy, xx].astype(np.float64)
    Wc, Hc = 1300, 360
    top = float(np.nanmax([np.nanmax(pr["rec"]), np.nanmax(pr["pv2"]), np.nanmax(pr["pv3"])])) + 100; bot = min(0.0, float(pr["rec"].min()))
    im = Image.new("RGB", (Wc, Hc + 36), (255, 255, 255)); ds = ImageDraw.Draw(im)
    L_, R_, T_, B_ = 60, Wc - 60, 30, Hc - 20
    ds.rectangle([L_, T_, R_, B_], outline=(0, 0, 0))
    ds.text((L_, 6), f"{title}, {dist[-1]:.0f} km: record grey; v2 upl_mean blue / peak light blue; v3 upl_mean red / peak orange; w v2 dark green, v3 light green (0..1); z {bot:.0f}..{top:.0f} m", font=f14, fill=(0, 0, 0))

    def line(v, colr, wd=1, frac=False):
        X = L_ + dist / max(dist[-1], 1) * (R_ - L_)
        Y = (B_ - v * (B_ - T_)) if frac else (B_ - (v - bot) / max(top - bot, 1) * (B_ - T_))
        seg = []
        for xv, yv in zip(X, Y):
            if np.isfinite(yv):
                seg.append((float(xv), float(yv)))
            else:
                if len(seg) > 1:
                    ds.line(seg, fill=colr, width=wd)
                seg = []
        if len(seg) > 1:
            ds.line(seg, fill=colr, width=wd)
    line(pr["rec"], (150, 150, 150)); line(pr["pv2"], (140, 180, 240)); line(pr["mv2"], (40, 80, 220), 2)
    line(pr["pv3"], (250, 150, 30)); line(pr["mv3"], (210, 30, 30), 2)
    line(pr["wv2"], (20, 110, 40), 1, True); line(pr["wv3"], (120, 220, 120), 2, True)
    X = L_ + dist / max(dist[-1], 1) * (R_ - L_)
    cm = {0: (235, 235, 235), 1: (90, 170, 90), 2: (240, 150, 60), 3: (200, 180, 120)}
    for i in range(len(X) - 1):
        c_ = (120, 160, 205) if pr["wat"][i] else cm.get(int(pr["t3"][i]), (0, 0, 0))
        ds.rectangle([float(X[i]), B_ + 4, float(X[i + 1]), B_ + 14], fill=c_)
    ds.text((L_, B_ + 16), "strip: v3 Stage C upl_type (green fjord, tan island, orange region, grey none; blue water)", font=f14, fill=(0, 0, 0))
    return im, pr


ns, pns = section("ns"); ew, pew = section("ew")
pw, ph = panels[0][1][0].shape[1], panels[0][1][0].shape[0]
Wt = max(3 * pw + 40, 1320); Ht = 30 + 2 * (ph + 26) + ns.size[1] + ew.size[1] + 30
cv = Image.new("RGB", (Wt, Ht), (250, 250, 250)); dc = ImageDraw.Draw(cv)
dc.text((10, 6), f"LP-3 box rows {y0}-{y1}, cols {x0}-{x1} at 1/{q}: w (footprint edge magenta) | Stage C upl_type | upl_mean - record (0..800 m); top v2, bottom v3; black lines = the sections", font=f14, fill=(0, 0, 0))
y = 28
for k, ps in panels:
    dc.text((10, y), f"fjord regions {k} (+ Stage C v17, regions file v2)", font=f14, fill=(0, 0, 0))
    for i, p_ in enumerate(ps):
        cv.paste(Image.fromarray(p_), (10 + i * (pw + 10), y + 18))
    y += ph + 26
cv.paste(ns, (10, y)); cv.paste(ew, (10, y + ns.size[1]))
cv.save(outp)
print("wrote", outp, cv.size)
print("E-W row classes (runs):", [(int(x0 + i), int(c)) for i, c in enumerate(cls[row, x0:x1]) if i == 0 or c != cls[row, x0 + i - 1]][:30])
