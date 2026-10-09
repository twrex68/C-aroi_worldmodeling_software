"""agent_D: small PIL plate helpers (no matplotlib on the host): anisotropic hillshade, tint, cell outlines, line plots."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

_FONT_PATHS = [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"]


def font(size=13):
    for p in _FONT_PATHS:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def hs_aniso(z, dyk, dxk, exag=1.0):
    gy, gx = np.gradient(np.asarray(z, np.float64), dyk * 1000.0 / exag, dxk * 1000.0 / exag)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(s, 0, 1)


_STOPS = [(0.0, (70, 120, 70)), (0.25, (150, 170, 100)), (0.5, (205, 190, 130)), (0.75, (170, 130, 95)), (1.0, (245, 245, 245))]


def tint(z, lo, hi):
    t = np.clip((np.asarray(z, np.float64) - lo) / max(hi - lo, 1e-6), 0, 1)
    out = np.zeros(t.shape + (3,))
    for (t0, c0), (t1, c1) in zip(_STOPS[:-1], _STOPS[1:]):
        m = (t >= t0) & (t <= t1)
        w = ((t - t0) / (t1 - t0))[m][:, None]
        out[m] = (1 - w) * np.array(c0) + w * np.array(c1)
    return out


def shaded(z, dyk, dxk, lo, hi, water=None):
    s = hs_aniso(z, dyk, dxk)
    rgb = tint(z, lo, hi) * (0.35 + 0.65 * s[..., None])
    if water is not None:
        rgb[water] = (150, 180, 210)
    return rgb


def up(rgb, fy, fx):
    return np.repeat(np.repeat(rgb, fy, 0), fx, 1)


def wash(rgb_up, mask, fy, fx, color, alpha):
    m = up(mask[..., None], fy, fx)[..., 0]
    rgb_up[m] = (1 - alpha) * rgb_up[m] + alpha * np.array(color, np.float64)
    return rgb_up


def outline(draw, mask, fy, fx, color, width=1, ox=0, oy=0):
    H, W = mask.shape
    m = np.pad(mask, 1)
    ys, xs = np.nonzero(mask)
    for y, x in zip(ys, xs):
        X0, Y0 = ox + x * fx, oy + y * fy
        if not m[y, x + 1]:
            draw.line([(X0, Y0), (X0 + fx, Y0)], fill=color, width=width)
        if not m[y + 2, x + 1]:
            draw.line([(X0, Y0 + fy), (X0 + fx, Y0 + fy)], fill=color, width=width)
        if not m[y + 1, x]:
            draw.line([(X0, Y0), (X0, Y0 + fy)], fill=color, width=width)
        if not m[y + 1, x + 2]:
            draw.line([(X0 + fx, Y0), (X0 + fx, Y0 + fy)], fill=color, width=width)


class Plot:
    """a line plot in a box of the canvas."""

    def __init__(self, draw, box, xr, yr, title="", xlabel="", ylabel="", f=None):
        self.d = draw; self.box = box; self.xr = xr; self.yr = yr
        self.f = f or font(12)
        x0, y0, x1, y1 = box
        draw.rectangle(box, outline=(60, 60, 60), fill=(255, 255, 255))
        for k_, ln_ in enumerate(title.split(chr(10))[::-1]):
            draw.text((x0, y0 - 18 - 16 * k_), ln_, fill=(10, 10, 10), font=font(13))
        for v in np.linspace(yr[0], yr[1], 6):
            Y = self.Y(v)
            draw.line([(x0, Y), (x1, Y)], fill=(225, 225, 225))
            draw.text((x0 - 44, Y - 7), f"{v:.0f}", fill=(40, 40, 40), font=self.f)
        for v in np.linspace(xr[0], xr[1], 6):
            X = self.X(v)
            draw.line([(X, y0), (X, y1)], fill=(235, 235, 235))
            draw.text((X - 10, y1 + 4), f"{v:.1f}", fill=(40, 40, 40), font=self.f)
        draw.text(((x0 + x1) // 2 - 40, y1 + 20), xlabel, fill=(10, 10, 10), font=self.f)
        draw.text((x0 - 30, y0 + 2), ylabel, fill=(10, 10, 10), font=self.f)

    def X(self, v):
        x0, _, x1, _ = self.box
        return x0 + (v - self.xr[0]) / (self.xr[1] - self.xr[0]) * (x1 - x0)

    def Y(self, v):
        _, y0, _, y1 = self.box
        return y1 - (v - self.yr[0]) / (self.yr[1] - self.yr[0]) * (y1 - y0)

    def line(self, xs, ys, color, width=2, dash=False):
        ys = np.clip(np.asarray(ys, np.float64), self.yr[0], self.yr[1])
        pts = [(self.X(a), self.Y(b)) for a, b in zip(xs, ys)]
        if dash:
            for i in range(0, len(pts) - 1):
                p, q = pts[i], pts[i + 1]
                n = max(1, int(np.hypot(q[0] - p[0], q[1] - p[1]) / 6))
                for k in range(0, n, 2):
                    a = (p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n)
                    b = (p[0] + (q[0] - p[0]) * min(k + 1, n) / n, p[1] + (q[1] - p[1]) * min(k + 1, n) / n)
                    self.d.line([a, b], fill=color, width=width)
        else:
            self.d.line(pts, fill=color, width=width)

    def dots(self, xs, ys, color, r=3):
        ys = np.clip(np.asarray(ys, np.float64), self.yr[0], self.yr[1])
        for a, b in zip(xs, ys):
            X, Y = self.X(a), self.Y(b)
            self.d.ellipse([X - r, Y - r, X + r, Y + r], fill=color)

    def hline(self, v, color, label=""):
        x0, _, x1, _ = self.box
        Y = self.Y(v)
        self.d.line([(x0, Y), (x1, Y)], fill=color, width=1)
        if label:
            self.d.text((x1 - 170, Y - 15), label, fill=color, font=self.f)


def legend(draw, xy, items, f=None):
    f = f or font(12)
    x, y = xy
    for color, text in items:
        draw.rectangle([x, y + 2, x + 14, y + 12], fill=color, outline=(40, 40, 40))
        draw.text((x + 20, y), text, fill=(10, 10, 10), font=f)
        y += 17
    return y
