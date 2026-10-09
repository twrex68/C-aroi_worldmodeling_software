"""Review plate for winds v8/v9 vs v7 (R82-5); v2 adds --npz (the generation's npz name), PIL only (no matplotlib on this host; installs need approval).
    python c1_l5_winds_plate_v1.py <v8 gen dir> [--v7 <v7 gen dir>] --out <png>
Panels (world grid 1024x481, arrows every 24 cells, 2 px per m/s):
  1 v8 annual mean speed + mean wind arrows        2 v7 same (if given)
  3 v8 - v7 annual mean speed (diverging)          4 v8 surface pressure anomaly + wind, N-summer phase (Ls~90)
  5 v8 pressure anomaly + wind, N-winter (Ls~270)  6 v8 turning angle (deg)
  7 v8 blocked fraction (annual max) on land       8 v8 thermal pressure swing (max-min over phases, hPa)
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
F13 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
F18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)


def seq(x, lo, hi, c0=(250, 250, 250), c1=(20, 60, 160)):
    t = np.clip((x - lo) / max(hi - lo, 1e-9), 0, 1)[..., None]
    return (np.array(c0) * (1 - t) + np.array(c1) * t).astype(np.uint8)


def div(x, amp, cn=(30, 80, 200), cz=(248, 248, 248), cp=(200, 40, 30)):
    t = np.clip(x / max(amp, 1e-9), -1, 1)
    out = np.empty(x.shape + (3,), np.float64)
    neg = t < 0
    tt = np.abs(t)[..., None]
    out[neg] = (np.array(cz) * (1 - tt) + np.array(cn) * tt)[neg]
    out[~neg] = (np.array(cz) * (1 - tt) + np.array(cp) * tt)[~neg]
    return out.astype(np.uint8)


def coast(img, land):
    edge = land & ~ndimage.binary_erosion(land)
    img[edge] = (20, 20, 20)
    return img


def arrows(im, u, v, step=24, scale=2.0, color=(0, 0, 0)):
    d = ImageDraw.Draw(im)
    H, W = u.shape
    for y in range(step // 2, H, step):
        for x in range(step // 2, W, step):
            uu, vv = float(u[y, x]) * scale, -float(v[y, x]) * scale
            x2, y2 = x + uu, y + vv
            d.line([(x, y), (x2, y2)], fill=color, width=1)
            L = max((uu * uu + vv * vv) ** 0.5, 1e-6)
            hx, hy = uu / L, vv / L
            for s in (1, -1):
                d.line([(x2, y2), (x2 - 4 * hx + 3 * s * hy, y2 - 4 * hy - 3 * s * hx)], fill=color, width=1)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("v8")
    ap.add_argument("--v7", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--npz", default="l5_winds_v8.npz")
    a = ap.parse_args()
    z8 = np.load(Path(a.v8) / a.npz, allow_pickle=False)
    rep = json.loads((Path(a.v8) / "report.json").read_text(encoding="utf-8"))
    land = np.load(RF / "world_stitch_20260921_v1/world_stitch_v1.npz", allow_pickle=False)["land"]
    U8, V8 = z8["u_phases"].astype(float), z8["v_phases"].astype(float)
    S8 = np.hypot(U8, V8).mean(0)
    lam = z8["solar_longitudes_rad"]
    kN = int(np.argmin(np.abs(((lam - np.pi / 2) + np.pi) % (2 * np.pi) - np.pi)))
    kS = int(np.argmin(np.abs(((lam - 3 * np.pi / 2) + np.pi) % (2 * np.pi) - np.pi)))
    H, W = land.shape
    panels = []
    im = Image.fromarray(coast(seq(S8, 0, 14), land)); arrows(im, U8.mean(0), V8.mean(0))
    panels.append((im, f"v8 {rep['tag']}: annual mean speed (0-14 m/s) + mean wind"))
    if a.v7:
        z7 = np.load(Path(a.v7) / "l5_winds_v7.npz", allow_pickle=False)
        U7, V7 = z7["u_phases"].astype(float), z7["v_phases"].astype(float)
        S7 = np.hypot(U7, V7).mean(0)
        im = Image.fromarray(coast(seq(S7, 0, 14), land)); arrows(im, U7.mean(0), V7.mean(0))
        panels.append((im, "v7 (reference): annual mean speed + mean wind"))
        im = Image.fromarray(coast(div(S8 - S7, 4.0), land))
        panels.append((im, "v8 - v7 annual mean speed (blue -4 .. red +4 m/s)"))
    if "p_anom_phases" in z8.files:
        PA = z8["p_anom_phases"].astype(float) / 100.0
        for k, lab in ((kN, "N-summer (Ls~90)"), (kS, "N-winter (Ls~270)")):
            im = Image.fromarray(coast(div(PA[k], 15.0), land)); arrows(im, U8[k], V8[k])
            panels.append((im, f"v8 surface pressure anomaly {lab}, blue -15 .. red +15 hPa, + wind"))
        im = Image.fromarray(coast(seq(z8["turn_angle_deg"].astype(float), 0, 60, (250, 250, 250), (120, 30, 120)), land))
        panels.append((im, "v8 cross-isobar turning angle (0-60 deg; sea 15 / land 35 at 45 deg lat)"))
        B = z8["blocked_frac_annual_max"].astype(float)
        im = Image.fromarray(coast(seq(np.where(land, B, 0), 0, 1, (250, 250, 250), (150, 60, 10)), land))
        panels.append((im, "v8 blocked fraction, annual max (0-1) on the 100-km terrain"))
        PT = z8["p_thermal_phases"].astype(float) / 100.0
        im = Image.fromarray(coast(seq(PT.max(0) - PT.min(0), 0, 30, (250, 250, 250), (10, 110, 60)), land))
        panels.append((im, "v8 thermal pressure swing max-min over phases (0-30 hPa; Earth interior ~30)"))
    cols = 2
    rows = (len(panels) + cols - 1) // cols
    plate = Image.new("RGB", (cols * (W + 12) + 12, 40 + rows * (H + 30)), (248, 246, 240))
    d = ImageDraw.Draw(plate)
    d.text((10, 8), f"L5 winds v8 review plate  |  record {rep['field_of_record']}  |  {rep['date']}", font=F18, fill=(0, 0, 0))
    for i, (im, lab) in enumerate(panels):
        r, c = divmod(i, cols)
        x, y = 12 + c * (W + 12), 40 + r * (H + 30)
        plate.paste(im, (x, y))
        d.text((x, y + H + 4), lab, font=F13, fill=(0, 0, 0))
    plate.save(a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
