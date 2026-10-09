"""agent_H2: the W1 / W2 plate (PIL only; after agent_H/plate.py). Every panel is the window in PHYSICAL proportions (the
native cells 0.24 km N-S x 0.63 km E-W drawn at KM_PX km per pixel both ways), a hillshade (light az 315 / alt 45, vertical x
EXAG, the gradient in physical units) tinted by elevation (one ramp for all runs); the profile lines (red E-W, blue N-S).
Row block 1: the whole window per run; block 2: a centre zoom (ZOOM_KM E-W x the full N-S extent) per run side by side;
block 3: the E-W profile through the centre (full width) and a zoom of it, and the N-S profile, every run overlaid.
python plate_w.py OUT.png "TITLE" final|raw RUN=LABEL [RUN=LABEL ...]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

AG = Path(__file__).resolve().parent
sys.path.insert(0, str(AG))
from compare_w import geom_of, load  # noqa: E402

EXAG = 3.0
KM_PX = 0.5          # the overview strips
ZKM_PX = 0.15        # the zooms
ZOOM_KM = 70.0
COLS = [(40, 40, 40), (210, 30, 30), (20, 90, 220), (0, 150, 60)]


def hs(z, dy, dx, exag=EXAG):
    gy, gx = np.gradient(z.astype(np.float64), dy * 1000.0, dx * 1000.0)
    gy, gx = gy * exag, gx * exag
    a, h = np.radians(315.0), np.radians(45.0)
    lx, ly = np.sin(a), np.cos(a)
    nx, ny = -gx, gy
    s = (np.cos(h) * (nx * lx + ny * ly) + np.sin(h)) / np.sqrt(nx * nx + ny * ny + 1.0)
    return np.clip(s, 0, 1)


RAMP = np.array([[0, 70, 140, 80], [600, 150, 170, 100], [1200, 200, 180, 120], [1800, 170, 130, 90], [2600, 140, 110, 100], [3500, 245, 245, 245]], np.float64)


def tint(z):
    out = np.zeros(z.shape + (3,))
    for c in range(3):
        out[..., c] = np.interp(z, RAMP[:, 0], RAMP[:, c + 1])
    return out


def panel(z, dom, dy, dx, km_px, ew_row=None, ns_col=None, x_km=None):
    """the native array -> an RGB image in physical proportions (km_px km per pixel); x_km = (a, b) crops E-W in km."""
    h = hs(z, dy, dx)
    rgb = tint(z) * (0.35 + 0.65 * h[..., None])
    rgb[~dom] = rgb[~dom] * 0.55 + np.array([200, 215, 235]) * 0.45
    if ew_row is not None:
        rgb[max(0, ew_row - 1):ew_row + 1, :] = (230, 20, 20)
    if ns_col is not None:
        rgb[:, max(0, ns_col - 1):ns_col + 1] = (20, 60, 230)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    H, W = z.shape
    if x_km is not None:
        c0, c1 = int(round(x_km[0] / dx)), int(round(x_km[1] / dx))
        im = im.crop((c0, 0, c1, H)); W = c1 - c0
    return im.resize((max(1, int(round(W * dx / km_px))), max(1, int(round(H * dy / km_px)))), Image.BILINEAR)


def plot(profiles, labels, km_step, size, title, x_range=None):
    Wp, Hp = size
    im = Image.new("RGB", (Wp, Hp), (255, 255, 255))
    d = ImageDraw.Draw(im)
    L, R, T, B = 60, 10, 22, 26
    allv = np.concatenate([p[x_range[0]:x_range[1]] if x_range else p for p in profiles])
    lo, hi = float(np.nanmin(allv)), float(np.nanmax(allv))
    lo, hi = lo - 0.05 * (hi - lo + 1), hi + 0.05 * (hi - lo + 1)
    a, b = x_range if x_range else (0, len(profiles[0]))
    d.rectangle([L, T, Wp - R, Hp - B], outline=(0, 0, 0))
    d.text((L, 4), title, fill=(0, 0, 0))
    for v in np.linspace(lo, hi, 5):
        yy = T + (Hp - B - T) * (1 - (v - lo) / (hi - lo))
        d.line([L - 4, yy, L, yy], fill=(0, 0, 0)); d.text((2, yy - 6), f"{v:.0f} m", fill=(0, 0, 0))
    for k in range(6):
        xx = L + (Wp - R - L) * k / 5
        d.text((xx - 10, Hp - B + 4), f"{(a + (b - a) * k / 5) * km_step:.0f} km", fill=(0, 0, 0))
    for i, (p, lab) in enumerate(zip(profiles, labels)):
        seg = p[a:b]
        xs = L + (Wp - R - L) * np.arange(seg.size) / max(1, seg.size - 1)
        ys = T + (Hp - B - T) * (1 - (seg - lo) / (hi - lo))
        d.line(list(zip(xs.tolist(), ys.tolist())), fill=COLS[i % len(COLS)], width=1)
        d.text((Wp - R - 330, T + 4 + 12 * i), lab, fill=COLS[i % len(COLS)])
    return im


def main():
    out, title, kind = sys.argv[1], sys.argv[2], sys.argv[3]
    runs = [a.split("=", 1) for a in sys.argv[4:]]
    Rs = [load(n) for n, _ in runs]
    labels = [lab for _, lab in runs]
    y0, x0, h, w = Rs[0]["win"]
    dy, dx = geom_of(Rs[0]["slug"], y0, x0, h, w)
    key = "z" if kind == "final" else "raw"
    yc, xc = h // 2, w // 2
    Wkm, Hkm = w * dx, h * dy
    cmpf = AG / "logs" / f"{sys.argv[1].split('/')[-1].split(chr(92))[-1].replace('.png', '')}.caption.json"
    strips = [panel(R[key], R["dom"], dy, dx, KM_PX, yc, xc) for R in Rs]
    za, zb = Wkm / 2 - ZOOM_KM / 2, Wkm / 2 + ZOOM_KM / 2
    zooms = [panel(R[key], R["dom"], dy, dx, ZKM_PX, yc, xc, (za, zb)) for R in Rs]
    SW = strips[0].size[0]
    PW = max(SW, sum(z.size[0] for z in zooms) + 20 * len(zooms)) + 20
    prof_ew = plot([R[key][yc, :] for R in Rs], labels, dx, (PW - 20, 240), f"E-W profile, row {y0 + yc} (the red line), {Wkm:.0f} km")
    ix0, ix1 = int(round(za / dx)), int(round(zb / dx))
    prof_ewz = plot([R[key][yc, :] for R in Rs], labels, dx, ((PW - 30) // 2, 240), f"E-W profile, zoom {ZOOM_KM:.0f} km (the zoom panels' width)", (ix0, ix1))
    prof_ns = plot([R[key][:, xc] for R in Rs], labels, dy, ((PW - 30) // 2, 240), f"N-S profile, column {x0 + xc} (the blue line), {Hkm:.0f} km")
    H_ = 40 + sum(s.size[1] + 22 for s in strips) + max(z.size[1] for z in zooms) + 30 + 250 + 250 + 20
    im = Image.new("RGB", (PW, H_), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((10, 6), title, fill=(0, 0, 0))
    d.text((10, 20), f"window [{y0}, {x0}, {h}, {w}] = {Hkm:.0f} km N-S x {Wkm:.0f} km E-W; native cells {dy:.3f} x {dx:.3f} km; surface: {'FINAL Stage D (after the fits)' if kind == 'final' else 'RAW landscape model returned to the native cells (before the fits)'}; hillshade x{EXAG:.0f}, {KM_PX} km/px (zoom {ZKM_PX})", fill=(0, 0, 0))
    yy = 40
    for s, lab in zip(strips, labels):
        d.text((10, yy), lab, fill=(0, 0, 0)); yy += 14
        im.paste(s, (10, yy)); yy += s.size[1] + 8
    xx = 10
    for z_, lab in zip(zooms, labels):
        d.text((xx, yy), lab[:60], fill=(0, 0, 0))
        im.paste(z_, (xx, yy + 14)); xx += z_.size[0] + 20
    yy += max(z.size[1] for z in zooms) + 30
    im.paste(prof_ew, (10, yy)); yy += 250
    im.paste(prof_ewz, (10, yy)); im.paste(prof_ns, (20 + prof_ewz.size[0], yy))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    print("wrote", out, im.size)


if __name__ == "__main__":
    main()
