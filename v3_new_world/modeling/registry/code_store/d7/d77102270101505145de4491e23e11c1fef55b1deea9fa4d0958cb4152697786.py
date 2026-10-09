"""agent_G step 3 plates (R104-8): one Kethara window -- record | v27 | v28 variants at 1:1 physical scale (tinted hillshade,
the fjord review's tint (0-3,000 m) and fixed light, 1 km/px) beside Norway ETOPO resampled to the build's own native sampling
at the same km/px; an E-W and a N-S transect through the window's fjord interior (or across the coast) beside Norway transects
at one scale; 4x zooms (0.25 km/px, 100 km boxes) on the interior; the relief-by-scale chart (build vs Norway vs LP).

    python plate_window.py OUT.png TITLE MEASURE.json FOCUS(interior|coast) LABEL=RUN[:surface.npy] ...
"""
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
PAL = [(90, 90, 90), (40, 90, 200), (230, 120, 20), (30, 150, 70), (150, 60, 170), (210, 40, 40), (20, 170, 190), (160, 120, 40)]
KMPX, ZKM, ZOOM = 1.0, 100.0, 4

out = Path(sys.argv[1]); title = sys.argv[2]; mjson = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")); focus = sys.argv[4]
specs = []
DISP = {}
for s in sys.argv[5:]:
    lab, _, rest = s.partition("=")
    if "~" in lab:
        lab, disp_ = lab.split("~", 1); DISP[lab] = disp_
    run, _, surf = rest.partition(":")
    specs.append((lab, run, surf))
slug = "kethara"
nt = ML.nt_of(slug)
MK = np.load(HERE / "kethara_masks.npz")
rep0 = json.loads((HERE / "runs" / specs[0][1] / "report.json").read_text(encoding="utf-8"))
y0, x0, h, w = rep0["window"]
sw = (slice(y0, y0 + h), slice(x0, x0 + w))
sy_r, sx_r = ML.row_steps(nt, y0, h, x0 + w / 2.0)
sy = float(np.median(sy_r)); sxm = float(np.median(sx_r))
P = np.load(RF / "partition_20260924_v17d_kethara" / "kethara_partition.npz")
water = np.isin(P["cls"][sw], (0, 1, 2)) | (P["lake_id"][sw] > 0)
zrec = np.load(RF / "partition_20260924_v17d_kethara" / "kethara_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
fmask = MK["interior"][sw] if focus == "interior" else ((np.load(RF / "uplift_field_20260927_v1_kethara" / "kethara_uplift_field.npz")["upl_type"][sw] == 1) & (MK["dw"][sw] <= 30.0) & ~water)
panels = [("record (partition v17d, feathered)", zrec)]
for lab, run, surf in specs:
    panels.append((DISP.get(lab, lab), np.load(HERE / "runs" / run / (surf or f"{slug}_lem.npy")).astype(np.float64) if not surf.startswith("/") and ":" not in surf[:3] else np.load(surf).astype(np.float64)))
isos = []
for lab, z in panels:
    zi, (wi, fi), ins = ML.to_iso(z, sy, sx_r, KMPX, [water, fmask])
    isos.append((lab, zi, wi, fi, ins))
# the focus: the transect rows / columns and the zoom box (in iso pixels), from the focus mask
fi = isos[0][3] & isos[0][4]
er = ndimage.binary_erosion(fi, iterations=3)
rows_c = er.sum(axis=1); cols_c = er.sum(axis=0)
half = int(ZKM / KMPX / 2)
Hi, Wi = isos[0][1].shape
share = ndimage.uniform_filter((er if er.any() else fi).astype(np.float32), 2 * half)
edge_ = int(30.0 / KMPX) + half                          # the box >= 30 km inside the window (the window runs drain to their border)
share[:edge_] = 0; share[-edge_:] = 0; share[:, :edge_] = 0; share[:, -edge_:] = 0
cand = np.argwhere(share >= 0.95 * share.max())
zc = tuple(int(v) for v in cand[np.argmin(np.hypot(cand[:, 0] - Hi / 2.0, cand[:, 1] - Wi / 2.0))])   # the densest box nearest the centre
zb = (int(np.clip(zc[0] - half, 0, Hi - 2 * half)), int(np.clip(zc[1] - half, 0, Wi - 2 * half)))
ty, tx = zb[0] + half, zb[1] + half                      # the transects run through the zoom box centre
# Norway at the build's native sampling -> the same iso scale
zn, land = ML.norway_native(sy, sxm)
nm = ML.norway_masks(zn, land, sy, sxm)
zni, (wni, fni), insn = ML.to_iso(zn, sy, np.full(zn.shape[0], sxm), KMPX, [~land, nm[focus]])
Hn, Wn = zni.shape
fnk = ndimage.uniform_filter((fni & insn).astype(np.float32), int(ZKM / KMPX))
zmk = ndimage.uniform_filter(np.where(insn, zni, 0.0), int(ZKM / KMPX))
sel_ = fnk >= (0.9 if focus == "interior" else 0.5) * fnk.max()
nzc = np.unravel_index(np.argmax(np.where(sel_, zmk, -1e9)), fnk.shape)   # the HIGHEST box of the focus (the fjeld, like the upland)
nzb = (int(np.clip(nzc[0] - half, 0, Hn - 2 * half)), int(np.clip(nzc[1] - half, 0, Wn - 2 * half)))
nty = nzb[0] + half
lat_of = lambda r: 64.0 - 4.5 * (r + 0.5) / Hn
lon_of = lambda c: 4.5 + 6.0 * (c + 0.5) / Wn
sogn = int(round((64.0 - 61.1) / 4.5 * Hn))


def map_img(zi, wi, ins, box=None, lines=None):
    im = PF.tint_shade(zi, wi, KMPX); im[~ins] = (232, 232, 232)
    img = Image.fromarray(im); d = ImageDraw.Draw(img)
    for (kind, v, col) in (lines or []):
        if kind == "row":
            d.line([0, v, img.width, v], fill=col, width=1)
        else:
            d.line([v, 0, v, img.height], fill=col, width=1)
    if box:
        d.rectangle([box[1], box[0], box[1] + 2 * half, box[0] + 2 * half], outline=(0, 0, 0), width=2)
    return img


def zoom_img(z_native, water_native, sy_, sx_rows, box_iso, kmpx_map=KMPX):
    """re-render the box at KMPX/ZOOM km/px from the native surface (linear), the same tint and light."""
    zi, (wi,), ins = ML.to_iso(z_native, sy_, sx_rows, KMPX / ZOOM, [water_native])
    y0_, x0_ = box_iso[0] * ZOOM, box_iso[1] * ZOOM
    n_ = 2 * half * ZOOM
    zc_ = zi[y0_:y0_ + n_, x0_:x0_ + n_]; wc_ = wi[y0_:y0_ + n_, x0_:x0_ + n_]; ic_ = ins[y0_:y0_ + n_, x0_:x0_ + n_]
    im = PF.tint_shade(zc_, wc_, KMPX / ZOOM); im[~ic_] = (232, 232, 232)
    gy_, gx_ = np.gradient(zc_.astype(np.float64), KMPX / ZOOM * 1000.0)
    a_, h_ = np.radians(315.0), np.radians(45.0)
    s_ = np.clip((np.sin(h_) + np.cos(h_) * (gx_ * np.cos(a_) - gy_ * np.sin(a_))) / np.sqrt(1 + gx_ ** 2 + gy_ ** 2), 0, 1)
    g_ = (s_ * 255).astype(np.uint8); g3 = np.stack([g_] * 3, -1); g3[wc_] = (120, 160, 205); g3[~ic_] = (232, 232, 232)
    return Image.fromarray(im), Image.fromarray(g3)


def chart(wd, ht, ttl, xlab, xr, yr, series, xticks=None, note=""):
    im = Image.new("RGB", (wd, ht), (252, 252, 250)); d = ImageDraw.Draw(im)
    L, R, T, B = 60, 12, 28, 40
    d.text((L, 6), ttl, font=F14, fill=(10, 10, 10))
    d.rectangle([L, T, wd - R, ht - B], outline=(90, 90, 90))

    def px(x, y):
        return (L + (x - xr[0]) / (xr[1] - xr[0]) * (wd - L - R), ht - B - (y - yr[0]) / (yr[1] - yr[0]) * (ht - T - B))
    for yv in np.linspace(yr[0], yr[1], 7):
        _, yy_ = px(xr[0], yv); d.line([L, yy_, wd - R, yy_], fill=(228, 228, 228)); d.text((4, yy_ - 7), f"{yv:,.0f}", font=F12, fill=(60, 60, 60))
    for xv, xl in (xticks or [(v, f"{v:g}") for v in np.linspace(xr[0], xr[1], 6)]):
        xx_, _ = px(xv, yr[0]); d.line([xx_, ht - B, xx_, ht - B + 4], fill=(90, 90, 90)); d.text((xx_ - 10, ht - B + 6), xl, font=F12, fill=(60, 60, 60))
    d.text((wd // 2 - 60, ht - 18), xlab, font=F12, fill=(40, 40, 40))
    ly = T + 4
    for lab, xs, ys, col, dashed, wdt in series:
        pts = [px(float(a_), float(b_)) for a_, b_ in zip(xs, ys) if b_ is not None and np.isfinite(b_)]
        for i in range(len(pts) - 1):
            if dashed and i % 2:
                continue
            d.line([pts[i], pts[i + 1]], fill=col, width=wdt)
        if lab:
            d.line([wd - R - 230, ly + 7, wd - R - 208, ly + 7], fill=col, width=3); d.text((wd - R - 204, ly), lab, font=F12, fill=(20, 20, 20)); ly += 14
    if note:
        d.text((L + 4, ht - B - 16), note, font=F12, fill=(120, 30, 30))
    return im


# ---- row A: maps
lines_b = [("row", ty, (220, 30, 30)), ("col", tx, (30, 60, 220))]
maps = [(lab, map_img(zi, wi, ins, zb, lines_b)) for lab, zi, wi, fi_, ins in isos]
maps.append((f"Norway ETOPO 2022 at the build's sampling ({sy:.2f} x {sxm:.2f} km) -> {KMPX:g} km/px",
             map_img(zni, wni, insn, nzb, [("row", nty, (220, 30, 30)), ("row", sogn, (240, 150, 30))])))
# ---- row B: zooms
zooms, greys = [], []
for (lab, z), (_, zi, wi, fi_, ins) in zip(panels, isos):
    a_im, g_im = zoom_img(z, water, sy, sx_r, zb)
    zooms.append((lab, a_im)); greys.append((lab, g_im))
a_im, g_im = zoom_img(zn, ~land, sy, np.full(zn.shape[0], sxm), nzb)
zooms.append((f"Norway {lat_of(nzb[0] + half):.1f}N {lon_of(nzb[1] + half):.1f}E", a_im)); greys.append((f"Norway {lat_of(nzb[0] + half):.1f}N {lon_of(nzb[1] + half):.1f}E", g_im))
# ---- row C: transects (km, one scale)
ser_ew, ser_ns = [], []
for i, (lab, zi, wi, fi_, ins) in enumerate(isos):
    col = PAL[i % len(PAL)]
    pe = np.where(ins[ty], zi[ty], np.nan); pn = np.where(ins[:, tx], zi[:, tx], np.nan)
    ser_ew.append((lab, np.arange(pe.size) * KMPX, pe, col, i == 0, 2 if i else 1))
    ser_ns.append((lab, np.arange(pn.size) * KMPX, pn, col, i == 0, 2 if i else 1))
pnw = np.where(insn[nty], zni[nty], np.nan); psg = np.where(insn[sogn], zni[sogn], np.nan)
ch_ew = chart(760, 280, f"E-W transect through the window's {focus} (red line), row {ty} km", "km", (0, max(Wi, 1) * KMPX), (-100, 3200), ser_ew)
ch_ns = chart(760, 280, f"N-S transect through the window's {focus} (blue line), column {tx} km", "km", (0, Hi * KMPX), (-100, 3200), ser_ns)
ch_n = chart(760, 280, f"Norway E-W at the same sampling: {lat_of(nty):.2f}N ({focus}, red) and Sognefjord 61.1N (orange)", "km", (0, Wn * KMPX), (-100, 3200),
             [(f"{lat_of(nty):.2f}N", np.arange(pnw.size) * KMPX, pnw, (220, 30, 30), False, 2), ("61.1N Sognefjord", np.arange(psg.size) * KMPX, psg, (240, 150, 30), False, 2)])
# ---- row D: relief by scale
rows = mjson["rows"]
xs = np.arange(len(ML.REL_KM)); xt = [(i, f"{v:g} km") for i, v in enumerate(ML.REL_KM)]
ser50, ser90 = [], []
for i, (lab, run, surf) in enumerate(specs, 1):
    key = next((k for k in rows if k.startswith(f"{lab} |") and k.endswith(f"| {focus}")), None)
    if key is None:
        continue
    r = rows[key]
    ser50.append((DISP.get(lab, lab), xs, [r[f"relief_{v:g}km_p50"] for v in ML.REL_KM], PAL[i % len(PAL)], False, 2))
    ser90.append((DISP.get(lab, lab), xs, [r[f"relief_{v:g}km_p90"] for v in ML.REL_KM], PAL[i % len(PAL)], False, 2))
nk = next((k for k in rows if k.startswith("Norway") and k.endswith(f"| {focus}")), None)
if nk:
    r = rows[nk]
    ser50.append(("Norway ETOPO (same sampling)", xs, [r[f"relief_{v:g}km_p50"] for v in ML.REL_KM], (0, 0, 0), False, 3))
    ser90.append(("Norway ETOPO (same sampling)", xs, [r[f"relief_{v:g}km_p90"] for v in ML.REL_KM], (0, 0, 0), False, 3))
cmp_ = json.loads((HERE / "comparator_lp_norway.json").read_text(encoding="utf-8"))["rows"]
for k, col, dsh in (("LP Stage D (lem v2)", (200, 160, 90), False), ("LP final (integrity v2)", (120, 70, 20), False)):
    r = cmp_.get(f"{k} | {focus}")
    if r:
        ser50.append((k + " (whole sheet)", xs, [r[f"relief_{v:g}km_p50"] for v in ML.REL_KM], col, dsh, 2))
        ser90.append((k + " (whole sheet)", xs, [r[f"relief_{v:g}km_p90"] for v in ML.REL_KM], col, dsh, 2))
ym50 = max([max([v for v in s[2] if v is not None] + [0]) for s in ser50] + [100]) * 1.1
ym90 = max([max([v for v in s[2] if v is not None] + [0]) for s in ser90] + [100]) * 1.1
ch50 = chart(760, 330, f"relief by scale, {focus}: MEDIAN (max - min in the window)", "window side", (-0.2, len(xs) - 0.8), (0, ym50), ser50, xt)
ch90 = chart(760, 330, f"relief by scale, {focus}: p90", "window side", (-0.2, len(xs) - 0.8), (0, ym90), ser90, xt)
# ---- compose
gap = 10
rowA_h = max(im.height for _, im in maps) + 22
rowB_h = max(im.height for _, im in zooms) + 22
Wt = max(sum(im.width + gap for _, im in maps), sum(im.width + gap for _, im in zooms), 3 * (760 + gap)) + gap
Ht = 40 + rowA_h + 2 * rowB_h + 290 + 340 + 60
cv = Image.new("RGB", (Wt, Ht), (244, 244, 240)); d = ImageDraw.Draw(cv)
d.text((gap, 8), title, font=F18, fill=(10, 10, 10))
y = 40
x = gap
for lab, im in maps:
    d.text((x, y), lab[:int(im.width / 6.2)], font=F12, fill=(10, 10, 10)); cv.paste(im, (x, y + 16)); x += im.width + gap
y += rowA_h
x = gap
for lab, im in zooms:
    d.text((x, y), ("4x: " + lab)[:int(im.width / 6.2)], font=F12, fill=(10, 10, 10)); cv.paste(im, (x, y + 16)); x += im.width + gap
y += rowB_h
x = gap
for lab, im in greys:
    d.text((x, y), ("4x grey hillshade (no tint): " + lab)[:int(im.width / 6.2)], font=F12, fill=(10, 10, 10)); cv.paste(im, (x, y + 16)); x += im.width + gap
y += rowB_h
for i, im in enumerate((ch_ew, ch_ns, ch_n)):
    cv.paste(im, (gap + i * (760 + gap), y))
y += 290
cv.paste(ch50, (gap, y)); cv.paste(ch90, (gap + 760 + gap, y))
d.text((gap + 2 * (760 + gap), y + 10), "Maps: 1 km/px, physical proportions, north up; tint 0-3,000 m and light (315/45)\n"
       "as plates_fjord_review_v1; black boxes = the 4x zooms (100 km,\n0.25 km/px re-rendered from the native grid, linear);\n"
       "on the tint's white end (2,000-2,600 m) lit slopes clip, so the\nplateau reads flatter than it is: the grey 4x row has no tint.\n"
       "red / blue lines = the transects. Norway: ETOPO 2022 30\" resampled\nto the build's own native steps (anchors' prefilter), sea <= 0 m.\n"
       "Relief by scale: max - min in square windows on a 0.5 km grid\n(the native grid mapped linearly), over the mask cells >= 30 km\nfrom the window edge; LP = the whole sheet's fjord interior.",
       font=F12, fill=(30, 30, 30))
cv.save(out)
print(out, cv.size, "transect row", ty, "col", tx, "zoom box", zb, "norway box", nzb)
