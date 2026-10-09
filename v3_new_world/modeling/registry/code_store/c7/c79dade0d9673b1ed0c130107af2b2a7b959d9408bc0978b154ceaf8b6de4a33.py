"""agent_G step 1 plate: LP's rollout fjord upland (whole sheet; interior and coast) against Norway ETOPO at LP's sampling --
relief by scale (p50, p90), the smooth share, the DoG bands and the coherence, from comparator_lp_norway.json; plus LP and
Norway interior crops at 1 km/px, same tint and light, with 4x zooms."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure_lib as ML  # noqa: E402
import plates_fjord_review_v1 as PF  # noqa: E402

F12 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 12)
F14 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 14)
F18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
RF = ML.RF
d = json.loads((HERE / "comparator_lp_norway.json").read_text(encoding="utf-8"))
rows = d["rows"]


def chart(wd, ht, ttl, yr, series, xt):
    im = Image.new("RGB", (wd, ht), (252, 252, 250)); dr = ImageDraw.Draw(im)
    L, R, T, B = 60, 12, 28, 40
    dr.text((L, 6), ttl, font=F14, fill=(10, 10, 10)); dr.rectangle([L, T, wd - R, ht - B], outline=(90, 90, 90))
    xr = (-0.2, len(xt) - 0.8)

    def px(x, y):
        return (L + (x - xr[0]) / (xr[1] - xr[0]) * (wd - L - R), ht - B - (y - yr[0]) / (yr[1] - yr[0]) * (ht - T - B))
    for yv in np.linspace(yr[0], yr[1], 7):
        _, yy = px(xr[0], yv); dr.line([L, yy, wd - R, yy], fill=(228, 228, 228)); dr.text((4, yy - 7), f"{yv:,.0f}", font=F12, fill=(60, 60, 60))
    for i, xl in enumerate(xt):
        xx, _ = px(i, yr[0]); dr.text((xx - 14, ht - B + 6), xl, font=F12, fill=(60, 60, 60))
    dr.text((wd // 2 - 40, ht - 18), "window side", font=F12, fill=(40, 40, 40))
    ly = T + 4
    for lab, ys, col, wdt in series:
        pts = [px(i, v) for i, v in enumerate(ys) if v is not None]
        for i in range(len(pts) - 1):
            dr.line([pts[i], pts[i + 1]], fill=col, width=wdt)
        for p in pts:
            dr.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=col)
        dr.line([L + 10, ly + 7, L + 32, ly + 7], fill=col, width=3); dr.text((L + 36, ly), lab, font=F12, fill=(20, 20, 20)); ly += 14
    return im


SER = [("LP Stage D (lem v2)", (200, 150, 70), 2), ("LP Stage E (glacial v2)", (150, 100, 40), 2), ("LP final (integrity v2)", (90, 50, 10), 3)]
NOR = [k for k in rows if k.startswith("Norway ETOPO @ LP")][0].split(" | ")[0]
NOR2 = [k for k in rows if k.startswith("Norway ETOPO @ 30s")][0].split(" | ")[0]
xt = [f"{v:g} km" for v in ML.REL_KM]
charts = []
for mk in ("interior", "coast"):
    for q in ("p50", "p90"):
        ser = [(lab, [rows[f"{lab} | {mk}"][f"relief_{v:g}km_{q}"] for v in ML.REL_KM], col, w) for lab, col, w in SER]
        ser.append((NOR + " (same sampling)", [rows[f"{NOR} | {mk}"][f"relief_{v:g}km_{q}"] for v in ML.REL_KM], (0, 0, 0), 3))
        ser.append((NOR2 + " (information)", [rows[f"{NOR2} | {mk}"][f"relief_{v:g}km_{q}"] for v in ML.REL_KM], (130, 130, 130), 1))
        ym = max(max(v for v in s[1] if v is not None) for s in ser) * 1.1
        charts.append(chart(600, 320, f"LP fjord upland {mk.upper()}: relief by scale, {q}", (0, ym), ser, xt))
# LP / Norway interior crops (1 km/px) and 4x zooms
nt = ML.nt_of("lp")
MK = np.load(HERE / "lp_masks.npz")
inter = MK["interior"]
k = ndimage.uniform_filter(inter.astype(np.float32), 200)
cy, cx = np.unravel_index(np.argmax(k), k.shape)
y0, x0 = max(0, cy - 200), max(0, cx - 200)
sw = (slice(y0, y0 + 400), slice(x0, x0 + 400))
sy_r, sx_r = ML.row_steps(nt, y0, 400, x0 + 200)
wat = MK["water"][sw]
tiles = []
for lab, p in (("LP Stage D", RF / "mountain_lem_20260927_v2_lp" / "lp_lem.npy"), ("LP final", RF / "drainage_integrity_20260927_v2_lp" / "lp_elev_integrity.npy")):
    z = np.asarray(np.load(p, mmap_mode="r")[sw], np.float64)
    zi, (wi,), ins = ML.to_iso(z, float(np.median(sy_r)), sx_r, 1.0, [wat])
    im = PF.tint_shade(zi, wi, 1.0); im[~ins] = (232, 232, 232)
    zz, (wz,), iz = ML.to_iso(z, float(np.median(sy_r)), sx_r, 0.25, [wat])
    c0 = (zz.shape[0] // 2 - 200, zz.shape[1] // 2 - 200)
    imz = PF.tint_shade(zz[c0[0]:c0[0] + 400, c0[1]:c0[1] + 400], wz[c0[0]:c0[0] + 400, c0[1]:c0[1] + 400], 0.25)
    tiles.append((f"{lab}: y{y0} x{x0} 400x400 native, 1 km/px", Image.fromarray(im)))
    tiles.append((f"{lab}: 4x zoom (100 km, centre)", Image.fromarray(imz)))
syn, sxn = float(np.median(sy_r)), float(np.median(sx_r))
zn, land = ML.norway_native(syn, sxn)
zi, (wi,), ins = ML.to_iso(zn, syn, np.full(zn.shape[0], sxn), 1.0, [~land])
tiles.append((f"Norway ETOPO at LP's sampling ({syn:.2f} x {sxn:.2f} km), 1 km/px", Image.fromarray(PF.tint_shade(zi, wi, 1.0))))
nm = ML.norway_masks(zn, land, syn, sxn)
zz, (wz,), iz = ML.to_iso(zn, syn, np.full(zn.shape[0], sxn), 0.25, [~land, ])
fi = ML.to_iso(zn, syn, np.full(zn.shape[0], sxn), 0.25, [nm["interior"]])[1][0]
kk = ndimage.uniform_filter(fi.astype(np.float32), 400); zm = ndimage.uniform_filter(zz, 400)
cc = np.unravel_index(np.argmax(np.where(kk >= 0.9 * kk.max(), zm, -1e9)), kk.shape)
a0, b0 = int(np.clip(cc[0] - 200, 0, zz.shape[0] - 400)), int(np.clip(cc[1] - 200, 0, zz.shape[1] - 400))
tiles.append(("Norway interior (highest 100 km box), 4x", Image.fromarray(PF.tint_shade(zz[a0:a0 + 400, b0:b0 + 400], wz[a0:a0 + 400, b0:b0 + 400], 0.25))))
gap = 10
Wt = max(sum(t[1].width + gap for t in tiles) + gap, 2 * (600 + gap) + gap)
Ht = 40 + max(t[1].height for t in tiles) + 30 + 2 * 330 + 260
cv = Image.new("RGB", (Wt, Ht), (244, 244, 240)); dr = ImageDraw.Draw(cv)
dr.text((gap, 8), "R104-8 step 1 -- the comparator: LP's rollout fjord upland (mountain_lem / glacial / drainage_integrity 20260927_v2_lp) vs Norway ETOPO at the same sampling", font=F18, fill=(10, 10, 10))
x = gap
for lab, im in tiles:
    dr.text((x, 40), lab, font=F12, fill=(10, 10, 10)); cv.paste(im, (x, 56)); x += im.width + gap
y = 56 + max(t[1].height for t in tiles) + 20
for i, im in enumerate(charts):
    cv.paste(im, (gap + (i % 2) * (600 + gap), y + (i // 2) * 330))
tx = gap + 2 * (600 + gap) + 10
lines = ["interior = upl_type 1, w >= 0.8, > 30 km from water (LP 1,182,310 cells);", "Norway interior = land >= 30 km from the sea, >= 30 km from the window edge.", ""]
for k_ in ("LP Stage D (lem v2) | interior", "LP final (integrity v2) | interior", f"{NOR} | interior"):
    r = rows[k_]
    lines.append(k_.split(" | ")[0] + ":")
    lines.append(f"  smooth (5x5 < 10 m) {r['smooth_share_native_5cell_lt10m']:.3f}; bands 2-6/6-15/15-40 {r['band_2-6km_rms']:g}/{r['band_6-15km_rms']:g}/{r['band_15-40km_rms']:g} m;")
    lines.append(f"  hull30 {r['hull30_mean']:g} m; coherence (rough) {r['coh_rough_p50']}; rough share {r['rough_share']}")
dr.multiline_text((tx, y), "\n".join(lines), font=F12, fill=(20, 20, 20), spacing=4)
out = HERE / "plates" / "R104-8_step1_comparator_LP_vs_Norway.png"
cv.save(out)
print(out, cv.size)
