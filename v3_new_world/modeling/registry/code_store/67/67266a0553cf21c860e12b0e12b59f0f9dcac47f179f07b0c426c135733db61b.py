"""agent_A2 scratch (untracked evidence): the window plate -- record | v20 | v20c hillshades (the driver's fixed light,
azimuth 315, altitude 45, no exaggeration; water blue), 1:1 pixels, then a 60x60-px zoom (x4, nearest) on each lone
either driver acted on, with its footprint outlined and its final check row (the smoothness numbers: smooth_probe.py).
usage: python plate.py <window folder> <out.png>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
S8 = np.ones((3, 3), bool)
Z = 60      # zoom crop (px)
K = 4       # zoom magnification
EXZ = 4.0   # zoom hillshade vertical exaggeration (the same on all three zoom panels)


def hs(z, step_km):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return (np.clip(s, 0, 1) * 255).astype(np.uint8)


def rgb(im, wat):
    o = np.stack([im] * 3, -1)
    o[wat] = (150, 180, 210)
    return o


def main(win, outp):
    win = Path(win)
    r20 = json.loads((win / "v20_lp/report.json").read_text(encoding="utf-8"))
    r2c = json.loads((win / "v20c_lp/report.json").read_text(encoding="utf-8"))
    slug = r20["slug"]
    y0, x0, h, w = r20["window"]
    step = r20["step_km"]
    part = r20["partition"]
    cls = np.load(RF / part / f"{slug}_partition.npz")["cls"][y0:y0 + h, x0:x0 + w]
    zr = np.load(RF / part / f"{slug}_elev_feathered.npy")[y0:y0 + h, x0:x0 + w].astype(np.float32)
    z20 = np.load(win / "v20_lp" / f"{slug}_lem.npy")
    z2c = np.load(win / "v20c_lp" / f"{slug}_lem.npy")
    wat = np.isin(cls, (0, 1, 2))
    lab = ndimage.label(cls == 5, S8)[0]
    shl = ndimage.label(np.load(RF / part / f"{slug}_partition.npz")["cls"] == 5, S8)[0]
    ims = [rgb(hs(a, step), wat) for a in (zr, z20, z2c)]
    rows20 = {c["lone"]: c for c in r20["lone_prominence_v19"]["all_rows"]}
    rows2c = {c["lone"]: c for c in r2c["lone_prominence_v19"]["all_rows"]}
    acted = sorted({c["lone"] for c in r20["lone_prominence_v19"]["acted"]} | {c["lone"] for c in r2c["lone_prominence_v19"]["acted"]})
    gap, head = 10, 44
    zw = Z * K
    row_h = zw + 76
    Wc = max(3 * w + 4 * gap, 3 * zw + 4 * gap)
    Hc = head + h + gap + len(acted) * row_h + gap
    cv = Image.new("RGB", (Wc, Hc), (240, 240, 240))
    d = ImageDraw.Draw(cv)
    g20 = {k: v for k, v in r20["gates"].items() if not v}
    g2c = {k: v for k, v in r2c["gates"].items() if not v}
    d.text((gap, 4), f"{slug} window y0 {y0} x0 {x0} {h}x{w} (1:1, fixed light 315/45, step {step} km). Panels: record | v20 | v20c (v22 patch), P4 flags", fill=(0, 0, 0))
    d.text((gap, 18), f"red gates v20: {list(g20) or 'none'}   |   red gates v20c: {list(g2c) or 'none'}", fill=(150, 0, 0))
    for k, (im, nm) in enumerate(zip(ims, ("record (feathered)", "v20 --lone-prominence", "v20c --lone-prominence"))):
        xo = gap + k * (w + gap)
        cv.paste(Image.fromarray(im), (xo, head))
        d.text((xo, head - 12), nm, fill=(0, 0, 0))
        for li in acted:
            ys, xs = np.nonzero(lab == li)
            cy, cx = int(ys.mean()), int(xs.mean())
            d.rectangle((xo + cx - Z // 2, head + cy - Z // 2, xo + cx + Z // 2, head + cy + Z // 2), outline=(220, 30, 30))
    yb = head + h + gap
    for li in acted:
        ys, xs = np.nonzero(lab == li)
        cy, cx = int(round(ys.mean())), int(round(xs.mean()))
        ya, xa = max(0, min(h - Z, cy - Z // 2)), max(0, min(w - Z, cx - Z // 2))
        sl = (slice(ya, ya + Z), slice(xa, xa + Z))
        m = lab[sl] == li
        edge = m & ~ndimage.binary_erosion(m, S8, border_value=0)
        sid = int(shl[y0 + ys[0], x0 + xs[0]])
        a20, a2c = rows20.get(li, {}), rows2c.get(li, {})
        for k, (a, nm, row) in enumerate(((zr, "record", None), (z20, "v20", a20), (z2c, "v20c", a2c))):
            im = rgb(hs(a, step / EXZ), wat)[sl].copy()
            big = Image.fromarray(im).resize((zw, zw), Image.NEAREST)
            bd = ImageDraw.Draw(big)
            for (yy, xx) in zip(*np.nonzero(m)):        # the footprint's boundary as thin lines between cells
                for dy, dx, seg in ((-1, 0, (0, 0, K, 0)), (1, 0, (0, K, K, K)), (0, -1, (0, 0, 0, K)), (0, 1, (K, 0, K, K))):
                    y2, x2 = yy + dy, xx + dx
                    if not (0 <= y2 < Z and 0 <= x2 < Z and m[y2, x2]):
                        bd.line((xx * K + seg[0], yy * K + seg[1], xx * K + seg[2], yy * K + seg[3]), fill=(230, 40, 40))
            xo = gap + k * (zw + gap)
            cv.paste(big, (xo, yb + 40))
            d.text((xo, yb + 12), nm, fill=(0, 0, 0))
            if row:
                d.text((xo, yb + 24), f"top {row['top']} base {row['base']} P {row['prominence']}", fill=(0, 0, 0))
                d.text((xo, yb + 40 + zw + 2), f"spike {row['spike_m']} crater {row['crater_m']} moat {row['moat_m']}", fill=(0, 0, 0))
                ok = f"prom_ok {row['prom_ok']}  shape_ok {row['shape_ok']}"
                d.text((xo, yb + 40 + zw + 14), ok, fill=(0, 110, 0) if row["prom_ok"] and row["shape_ok"] else (170, 0, 0))
        d.text((gap, yb), f"lone win#{li} = sheet #{sid}, {int((lab == li).sum())} px, zoom {Z}x{Z} px x{K} (nearest) at window ({ya},{xa}) = sheet ({y0 + ya},{x0 + xa}); footprint outlined red; zoom shading x{EXZ:g} vertical exaggeration",
               fill=(0, 0, 150))
        yb += row_h
    cv.save(outp)
    print("wrote", outp, cv.size)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
