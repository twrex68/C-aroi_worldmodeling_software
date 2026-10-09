"""agent_J: the Polnaria window plate -- panels of heights at NATIVE cells (tinted, fixed light), the hillshade gradient on
each cell's own physical step lengths from the azeq frame (cearoi_s12_sheet_geom_v1), km scale bars / ticks per axis from the
azeq frame (the cumulative native step lengths along the window's centre column and row).

usage: python plate_polnaria.py --window Y X H W --panel LABEL=PATH[@Y0,X0] ... --out PNG [--crop Y X S] [--title T]
  PATH = a full-sheet .npy (sliced to the window) or a window .npy (@Y0,X0 = its sheet origin; default the window's)
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import cearoi_s12_sheet_geom_v1 as SGEO  # noqa: E402

RF = S.parent / "intermediates/rf1"


def font(n):
    for f in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            pass
    return ImageFont.load_default()


def tint_shade_cells(z, water, ly, lx):
    """The review tint (render_phys.tint_shade's) with the hillshade on per-cell step lengths ly, lx (km)."""
    zz = z.astype(np.float64)
    gy = np.zeros_like(zz); gx = np.zeros_like(zz)
    gy[1:-1] = (zz[2:] - zz[:-2]) / (2.0 * ly[1:-1] * 1000.0); gy[0] = (zz[1] - zz[0]) / (ly[0] * 1000.0); gy[-1] = (zz[-1] - zz[-2]) / (ly[-1] * 1000.0)
    gx[:, 1:-1] = (zz[:, 2:] - zz[:, :-2]) / (2.0 * lx[:, 1:-1] * 1000.0); gx[:, 0] = (zz[:, 1] - zz[:, 0]) / (lx[:, 0] * 1000.0)
    gx[:, -1] = (zz[:, -1] - zz[:, -2]) / (lx[:, -1] * 1000.0)
    a, h = np.radians(315.0), np.radians(45.0)
    s = np.clip((np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1)
    x = np.clip(zz / 3000.0, 0, 1)
    r = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [70, 110, 160, 200, 185, 235, 255])
    g = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [130, 160, 180, 180, 150, 225, 255])
    b = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [80, 90, 110, 120, 125, 220, 255])
    rgb = np.stack([r, g, b], -1) * (0.45 + 0.75 * s[..., None])
    rgb[water] = (120, 160, 205)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--window", nargs=4, type=int, required=True)
    ap.add_argument("--panel", action="append", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--scale", type=int, default=1, help="show every n-th cell (1 = native)")
    ap.add_argument("--part", default="partition_20260925_v17e_polnaria")
    a = ap.parse_args()
    Y0, X0, H, W = a.window
    g = SGEO.sheet_geom("polnaria")
    geom = g.geom_grid(np.arange(Y0, Y0 + H, dtype=np.float64), np.arange(X0, X0 + W, dtype=np.float64))
    ly, lx = SGEO.lengths(geom)
    P = np.load(RF / a.part / "polnaria_partition.npz")
    cls = P["cls"][Y0:Y0 + H, X0:X0 + W]; lid = P["lake_id"][Y0:Y0 + H, X0:X0 + W]
    water = np.isin(cls, (0, 1, 2)) | (lid > 0)
    # physical axes: cumulative step lengths along the centre column / row
    ykm = np.concatenate([[0.0], np.cumsum(ly[:-1, W // 2])])
    xkm = np.concatenate([[0.0], np.cumsum(lx[H // 2, :-1])])
    lat, lon = g.latlon(np.array([Y0 + H / 2.0]), np.array([X0 + W / 2.0]))
    panels = []
    for spec in a.panel:
        lab, path = spec.split("=", 1)
        org = None
        if "@" in path:
            path, o_ = path.rsplit("@", 1); org = tuple(int(v) for v in o_.split(","))
        z = np.load(path, mmap_mode="r")
        if z.shape == (8192, 8192):
            zw = np.asarray(z[Y0:Y0 + H, X0:X0 + W], np.float64)
        else:
            oy, ox = org if org else (Y0, X0)
            zw = np.asarray(z[Y0 - oy:Y0 - oy + H, X0 - ox:X0 + W - ox], np.float64)
        assert zw.shape == (H, W), (lab, zw.shape)
        im = tint_shade_cells(zw, water, ly, lx)[::a.scale, ::a.scale]
        land = ~water
        stats = (f"land p50 {np.median(zw[land]):.0f} m, p99 {np.percentile(zw[land], 99):.0f} m, max {zw[land].max():.0f} m" if land.any() else "")
        panels.append((lab, im, stats))
    F16, F13 = font(16), font(13)
    ph, pw = panels[0][1].shape[:2]
    ml, mt, gap = 60, 70, 20
    cv = Image.new("RGB", (ml + len(panels) * (pw + gap) + 10, mt + ph + 60), (245, 245, 245))
    d = ImageDraw.Draw(cv)
    d.text((10, 8), a.title or f"Polnaria window y{Y0} x{X0} {H}x{W}", font=F16, fill=(10, 10, 10))
    d.text((10, 30), (f"native cells (1 px = 1 cell{'' if a.scale == 1 else ' / ' + str(a.scale)}), fixed light NW 45 deg, no exaggeration; "
                      f"azeq frame: cell {np.median(ly):.4f} x {np.median(lx):.4f} km (y x x, median), aspect {float((ly / lx).min()):.4f}-{float((ly / lx).max()):.4f}; "
                      f"window {ykm[-1] + ly[-1, W // 2]:.0f} km (y, centre column) x {xkm[-1] + lx[H // 2, -1]:.0f} km (x, centre row); "
                      f"centre {float(lat[0]):.2f} lat {float(lon[0]):.1f} lon"), font=F13, fill=(40, 40, 40))
    for i, (lab, im, stats) in enumerate(panels):
        x0 = ml + i * (pw + gap)
        cv.paste(Image.fromarray(im), (x0, mt))
        d.text((x0, mt - 18), lab, font=F13, fill=(10, 10, 10))
        d.text((x0, mt + ph + 26), stats, font=F13, fill=(40, 40, 40))
        for km in range(0, int(xkm[-1]) + 1, 100):         # x ticks every 100 km (physical, centre row)
            px_ = int(np.searchsorted(xkm, km)) // a.scale
            d.line([x0 + px_, mt + ph, x0 + px_, mt + ph + 6], fill=(0, 0, 0))
            d.text((x0 + px_ - 8, mt + ph + 8), f"{km}", font=F13, fill=(0, 0, 0))
        if i == 0:
            for km in range(0, int(ykm[-1]) + 1, 100):     # y ticks every 100 km (physical, centre column)
                py_ = int(np.searchsorted(ykm, km)) // a.scale
                d.line([ml - 6, mt + py_, ml, mt + py_], fill=(0, 0, 0))
                d.text((ml - 40, mt + py_ - 7), f"{km}", font=F13, fill=(0, 0, 0))
    d.text((ml, mt + ph + 44), "km (x, along the window's centre row)", font=F13, fill=(60, 60, 60))
    d.text((4, mt - 34), "km (y)", font=F13, fill=(60, 60, 60))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    cv.save(a.out)
    print("wrote", a.out, cv.size)


if __name__ == "__main__":
    main()
