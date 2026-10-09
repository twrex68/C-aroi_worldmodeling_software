"""builder_RET -- small plate-rendering helpers for the confirmation plates (STEP 5). Reimplemented from reading
(read-only) builder_W2/plate_lib.py's approach, not imported/copied (only extract_strokes.py was authorized to be
copied verbatim); the general ideas (hillshade base, depth-wash overlay, deepened-cluster zoom picker) are the
same, the code is new."""
from __future__ import annotations

import textwrap

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

try:
    FONT = ImageFont.truetype("arial.ttf", 14)
    FONT_B = ImageFont.truetype("arialbd.ttf", 18)
except Exception:
    FONT = ImageFont.load_default(); FONT_B = FONT

LINE_H = 18
COL_DEPTH_TINT = (30, 80, 200)


def hillshade(z, step_km, az_deg=315.0, alt_deg=45.0):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0)
    a_ = np.radians(az_deg); h_ = np.radians(alt_deg)
    v = (np.sin(h_) + np.cos(h_) * (gx * np.cos(a_) - gy * np.sin(a_))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(v, 0, 1)


def base_hillshade_rgb(z, land, step_km, sea=(120, 160, 195)):
    hs = hillshade(z, step_km)
    base = 0.35 + 0.65 * hs
    rgb = np.zeros(z.shape + (3,), np.float64)
    land_tint = np.array([0.80, 0.74, 0.58])
    for c in range(3):
        rgb[..., c] = np.where(land, base * land_tint[c] * 255.0, 0.0)
    img = rgb.astype(np.uint8)
    img[~land] = sea
    return img


def depth_tint(img_rgb, depth_m, sat_m=400.0, max_alpha=0.75, color=COL_DEPTH_TINT):
    a = np.clip(depth_m / sat_m, 0.0, 1.0) * max_alpha
    out = img_rgb.astype(np.float64).copy()
    col = np.array(color, np.float64)
    for c in range(3):
        out[..., c] = out[..., c] * (1 - a) + col[c] * a
    return np.clip(out, 0, 255).astype(np.uint8)


def largest_deepened_clusters(before_z, after_z, min_depth_m=1.0, n=2, min_sep_px=100):
    diff = before_z.astype(np.float64) - after_z.astype(np.float64)
    deepened = diff > min_depth_m
    lab, nlab = ndimage.label(deepened, structure=np.ones((3, 3), bool))
    if not nlab:
        return []
    sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, nlab + 1))
    order = np.argsort(sizes)[::-1]
    picks = []
    for i0 in order:
        i = int(i0) + 1
        ys, xs = np.nonzero(lab == i)
        cy, cx = float(ys.mean()), float(xs.mean())
        if any((cy - p["y"]) ** 2 + (cx - p["x"]) ** 2 < min_sep_px ** 2 for p in picks):
            continue
        picks.append(dict(y=cy, x=cx, size_px=int(sizes[i0]), max_depth_m=round(float(diff[lab == i].max()), 1)))
        if len(picks) >= n:
            break
    return picks


def wrap_text(text, width_chars):
    return "\n".join(textwrap.wrap(text, width_chars))


def draw_legend(draw, x0, y0, items, line_h=20):
    for i, (color, label, kind) in enumerate(items):
        y = y0 + i * line_h
        if kind == "line":
            draw.line([(x0, y + 7), (x0 + 24, y + 7)], fill=color, width=3)
        elif kind == "fill":
            draw.rectangle([x0, y, x0 + 24, y + 14], fill=color, outline=(0, 0, 0))
        elif kind == "outline":
            draw.rectangle([x0, y, x0 + 24, y + 14], outline=color, width=2)
        draw.text((x0 + 32, y), label, fill=(0, 0, 0), font=FONT)
