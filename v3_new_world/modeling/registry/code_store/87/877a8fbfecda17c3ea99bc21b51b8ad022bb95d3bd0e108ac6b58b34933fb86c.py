"""agent C: the fjord-regions v2 plate -- (top) the whole LP sheet at 1/8: v1 | v2 regions coloured by t (hue: centre
bright, ends dark, R94 |t|) x w (taper), the extension outlined; (middle) the LP-3 box at native/2: v2's w, the new
Stage C upl_type, the new upl_mean - record; (bottom) a N-S cross-section through LP-3: record, v5 and new upl_mean /
upl_peak, w (right axis), and a strip of the new upl_type.
    python plate_fjord_v2.py <col> <row0> <row1> <out.png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

AC = Path(__file__).resolve().parent
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
col, r0, r1, outp = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
P = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz"); cls = P["cls"]; lake = P["lake_id"] > 0
water = np.isin(cls, (0, 1, 2)) | lake
zr = np.load(RF / "partition_20260924_v17d_lp" / "lp_elev_feathered.npy").astype(np.float32)
v1 = np.load(RF / "fjord_regions_20260926_v1_lp" / "lp_fjord_regions.npz"); v2 = np.load(AC / "fjord_regions_v2_ext_lp" / "lp_fjord_regions.npz")
E = v2["extension"]
N = np.load(AC / "stageC_v17_lp_new" / "lp_uplift_field.npz"); V = np.load(RF / "uplift_field_20260926_v5_lp" / "lp_uplift_field.npz")


def tw_rgb(reg, t, w, f):
    s = (slice(0, None, f), slice(0, None, f))
    rg, tt, ww, wa, cl = reg[s], t[s], w[s], water[s], cls[s]
    rgb = np.full(rg.shape + (3,), 205, np.uint8); rgb[wa] = (170, 195, 220)
    rgb[np.isin(cl, (4, 5, 6)) & ~wa] = (150, 130, 110)
    sel = rg > 0
    tc = 1.0 - np.abs(tt[sel])
    rgb[sel] = np.stack([60 + 195 * tc * ww[sel], 90 + 60 * ww[sel], 200 - 120 * tc], -1).astype(np.uint8)
    return rgb


def ramp(v, lo, hi):
    t = np.clip((v - lo) / max(hi - lo, 1e-9), 0, 1)
    k = [(0.0, (48, 18, 59)), (0.2, (70, 100, 220)), (0.4, (40, 180, 200)), (0.6, (120, 220, 90)), (0.8, (250, 190, 40)), (1.0, (180, 20, 10))]
    return np.stack([np.interp(t, [a for a, _ in k], [c[i] for _, c in k]) for i in range(3)], -1).astype(np.uint8)


f = 8
A = tw_rgb(v1["region"], v1["t"], v1["w"], f); B = tw_rgb(v2["region"], v2["t"], v2["w"], f)
ys, xs = np.nonzero(E); by0, by1, bx0, bx1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
for im in (A, B):
    pim = None
Bi = Image.fromarray(B); d = ImageDraw.Draw(Bi); d.rectangle([bx0 // f, by0 // f, bx1 // f, by1 // f], outline=(220, 0, 220), width=2)
d.line([(col // f, r0 // f), (col // f, r1 // f)], fill=(0, 0, 0), width=1)
Ai = Image.fromarray(A)
# LP-3 box panels at native/2
q = 2
sb = (slice(by0, by1, q), slice(bx0, bx1, q))
wv = v2["w"][sb]; tn = N["upl_type"][sb]; wat = water[sb]
p1 = (np.stack([wv] * 3, -1) * 255).astype(np.uint8); p1[wat] = (120, 160, 205)
e_ = E[sb] & ~ndimage.binary_erosion(E[sb]); p1[e_] = (220, 0, 220)
p2 = np.full(wv.shape + (3,), 235, np.uint8); p2[tn == 1] = (90, 170, 90); p2[tn == 3] = (200, 180, 120); p2[tn == 2] = (240, 150, 60); p2[tn == 4] = (120, 60, 160)
p2[np.isin(cls[sb], (4,))] = (80, 80, 80); p2[cls[sb] == 5] = (0, 0, 0); p2[wat] = (120, 160, 205)
p3 = ramp(np.where(tn > 0, (N["upl_mean"] - zr)[sb], 0.0), 0, 800); p3[wat] = (120, 160, 205); p3[cls[sb] == 5] = (0, 0, 0)
for p_ in (p1, p2, p3):
    p_[:, max(0, (col - bx0) // q)] = (0, 0, 0)
# section
yy = np.arange(r0, r1); xx = np.full(yy.shape, col)
dist = (yy - r0) * 2.2462
prof = dict(rec=zr[yy, xx].astype(np.float64), m_new=N["upl_mean"][yy, xx].astype(np.float64), p_new=N["upl_peak"][yy, xx].astype(np.float64),
            m_v5=V["upl_mean"][yy, xx].astype(np.float64), p_v5=V["upl_peak"][yy, xx].astype(np.float64), w=v2["w"][yy, xx].astype(np.float64),
            t_new=N["upl_type"][yy, xx], t_v5=V["upl_type"][yy, xx], wat=water[yy, xx])
for k in ("m_new", "p_new"):
    prof[k] = np.where(prof["t_new"] > 0, prof[k], np.nan)
for k in ("m_v5", "p_v5"):
    prof[k] = np.where(prof["t_v5"] > 0, prof[k], np.nan)
Wc, Hc = 1300, 380
top = float(np.nanmax([np.nanmax(prof["rec"]), np.nanmax(prof["p_new"]), np.nanmax(np.nan_to_num(prof["p_v5"], nan=0))])) + 100; bot = min(0.0, float(prof["rec"].min()))
sec = Image.new("RGB", (Wc, Hc + 40), (255, 255, 255)); ds = ImageDraw.Draw(sec)
L_, R_, T_, B_ = 60, Wc - 60, 30, Hc - 20
ds.rectangle([L_, T_, R_, B_], outline=(0, 0, 0))
ds.text((L_, 6), f"N-S section, column {col}, rows {r0}-{r1} ({dist[-1]:.0f} km, north left): record grey; new upl_mean red, upl_peak orange; v5 upl_mean blue, upl_peak light blue; w green (right axis 0..1); z {bot:.0f}..{top:.0f} m", font=f14, fill=(0, 0, 0))


def XY(v, scale=None):
    X = L_ + dist / max(dist[-1], 1) * (R_ - L_)
    Y = (B_ - (v - bot) / max(top - bot, 1) * (B_ - T_)) if scale is None else (B_ - v * (B_ - T_))
    return X, Y


def line(v, colr, wd=1, scale=None):
    X, Y = XY(v, scale)
    seg = []
    for xv, yv in zip(X, Y):
        if np.isfinite(yv):
            seg.append((float(xv), float(yv)))
        elif len(seg) > 1:
            ds.line(seg, fill=colr, width=wd); seg = []
        else:
            seg = []
    if len(seg) > 1:
        ds.line(seg, fill=colr, width=wd)


line(prof["rec"], (150, 150, 150)); line(prof["p_v5"], (140, 180, 240)); line(prof["m_v5"], (40, 80, 220), 2)
line(prof["p_new"], (250, 150, 30)); line(prof["m_new"], (210, 30, 30), 2); line(prof["w"], (30, 160, 60), 1, scale=1)
X, _ = XY(prof["rec"])
colmap = {0: (235, 235, 235), 1: (90, 170, 90), 2: (240, 150, 60), 3: (200, 180, 120), 4: (120, 60, 160)}
for i in range(len(X) - 1):
    c_ = (120, 160, 205) if prof["wat"][i] else colmap.get(int(prof["t_new"][i]), (0, 0, 0))
    ds.rectangle([float(X[i]), B_ + 4, float(X[i + 1]), B_ + 14], fill=c_)
ds.text((L_, B_ + 18), "strip: new upl_type (green fjord, orange region, tan island, grey none; blue water)", font=f14, fill=(0, 0, 0))
# assemble
w1_, h1_ = Ai.size
pw, ph = p1.shape[1], p1.shape[0]
Wt = max(2 * w1_ + 30, 3 * pw + 40, Wc + 20)
Ht = h1_ + 30 + ph + 30 + Hc + 60 + 30
cv = Image.new("RGB", (Wt, Ht), (250, 250, 250)); dc = ImageDraw.Draw(cv)
dc.text((10, 4), "LP fjord regions: v1 (left) | v2 with LP-3 extension (right, magenta box), colour = R94 |t| (centre bright, ends dark) x w", font=f14, fill=(0, 0, 0))
cv.paste(Ai, (10, 24)); cv.paste(Bi, (20 + w1_, 24))
y2 = 24 + h1_ + 10
dc.text((10, y2), f"LP-3 box rows {by0}-{by1}, cols {bx0}-{bx1} at 1/{q}: v2 w (0 black..1 white; footprint edge magenta) | new Stage C upl_type | new upl_mean - record (0..800 m); section column black", font=f14, fill=(0, 0, 0))
for i, p_ in enumerate((p1, p2, p3)):
    cv.paste(Image.fromarray(p_), (10 + i * (pw + 10), y2 + 20))
cv.paste(sec, (10, y2 + 20 + ph + 10))
cv.save(outp)
nf = ~np.isnan(prof["m_new"])
print("wrote", outp, cv.size, "section: w max", round(float(prof["w"].max()), 3), "new upl_mean range on section", [round(float(np.nanmin(prof["m_new"])), 1), round(float(np.nanmax(prof["m_new"])), 1)] if nf.any() else None)
