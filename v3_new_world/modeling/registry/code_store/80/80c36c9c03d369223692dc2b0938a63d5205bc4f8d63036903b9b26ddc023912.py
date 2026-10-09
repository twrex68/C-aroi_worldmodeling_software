"""Scratch (2026-09-26): a sine-generated entrenched-meander course between two points (Langbein & Leopold 1966:
direction theta(s) = omega * sin(2 pi s / lambda)), with a drifting wavelength and a slow large bend, then rotated and
scaled so it runs exactly from P0 to P1. Plots candidate courses for the R99 canyon trunk."""
import numpy as np
from PIL import Image, ImageDraw


def meander_course(p0, p1, rng, lam_km=(35.0, 70.0), omega=(0.85, 1.25), km_per_unit=1.0, n=4000):
    """p0, p1 in km (y, x). Returns an (n, 2) array of points in km from p0 to p1."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    L = float(np.hypot(*(p1 - p0)))
    # arc length of the course ~ sinuosity x chord; generate on a unit chord first
    s = np.linspace(0.0, 1.0, n)
    # direction = band-passed noise (irregular bends of varying amplitude and length) + a slow large bend
    f0 = L / rng.uniform(*lam_km)                         # the dominant bend frequency (cycles per chord)
    wn = rng.standard_normal(n)
    F = np.fft.rfft(wn); f = np.fft.rfftfreq(n, d=1.0 / n)
    g = np.exp(-0.5 * (np.log(np.maximum(f, 1e-9) / f0) / 0.45) ** 2); g[0] = 0.0
    th_b = np.fft.irfft(F * g, n)
    th_b = th_b / max(float(th_b.std()), 1e-9) * rng.uniform(*omega) * 0.80
    big = 0.55 * np.sin(2 * np.pi * rng.uniform(0.5, 1.0) * s + rng.uniform(0, 2 * np.pi)) + 0.30 * np.sin(2 * np.pi * rng.uniform(1.2, 2.0) * s + rng.uniform(0, 2 * np.pi))   # slow bends (rad)
    th = th_b + big
    ds = s[1] - s[0]
    pts = np.zeros((n, 2)); pts[1:, 0] = np.cumsum(np.sin(th[1:]) * ds); pts[1:, 1] = np.cumsum(np.cos(th[1:]) * ds)
    # rotate + scale the generated chord onto p0 -> p1
    chord = pts[-1] - pts[0]
    a_gen = np.arctan2(chord[0], chord[1]); a_tgt = np.arctan2(*(p1 - p0))
    sc = L / max(float(np.hypot(*chord)), 1e-9)
    c, s_ = np.cos(a_tgt - a_gen), np.sin(a_tgt - a_gen)
    R = np.array([[c, s_], [-s_, c]])   # rotates (y, x) by (a_tgt - a_gen) in the y-up-is-positive sense
    q = (pts - pts[0]) @ R.T * sc
    # fix orientation numerically (the (y, x) rotation convention): pick the rotation that lands on p1
    if np.hypot(*(q[-1] - (p1 - p0))) > 1e-6 * L:
        R = np.array([[c, -s_], [s_, c]])
        q = (pts - pts[0]) @ R.T * sc
    return p0[None, :] + q


if __name__ == "__main__":
    rng = np.random.default_rng(5)
    W = H = 700
    im = Image.new("RGB", (W, H), (245, 245, 240)); d = ImageDraw.Draw(im)
    for k in range(4):
        p0 = (60 + 150 * k, 40); p1 = (60 + 150 * k + 60, 600)       # km, 1 px = 1 km (a 560 km chord, the large canyon's)
        c = meander_course(p0, p1, rng)
        sin_ = float(np.sum(np.hypot(*np.diff(c, axis=0).T))) / float(np.hypot(*(np.array(p1) - np.array(p0))))
        d.line([(float(x), float(y)) for y, x in c], fill=(40, 60, 140), width=2)
        d.text((10, 60 + 150 * k - 20), f"sinuosity {sin_:.2f}; end error {np.hypot(*(c[-1] - np.array(p1))):.3f} km", fill=(0, 0, 0))
    im.save(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\31d7423c-c4ff-481c-9b79-35b6f854226e\scratchpad\meander_test.png")
    print("ok")
