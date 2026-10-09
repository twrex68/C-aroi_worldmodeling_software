"""Schematic cross-sections + height legend for the B.3 calibration proposal (R18 anchors).

PIL-drawn (no matplotlib on this host). Profiles are SCHEMATIC — shapes illustrate the
proposed vertical scale per anchor class; the real v12 profiles come from the height pass
and are re-shown at the same sites for visual sign-off (ADQ-3) before adoption.
Output: calibration_20260919_v1/calibration_cross_sections_v2.png (+ published copy).
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[3]
OUT = PROJECT / "v3_new_world/modeling/intermediates/rf1/calibration_20260919_v1"
PUB = PROJECT / "Review/overlays and ai output"

W, PH, PAD, AXL = 1860, 330, 26, 90
PANELS = 3
CEIL = 8424.0
YMAX = 9000.0
KM_WIN = 700.0


def font(sz, bold=True):
    return ImageFont.truetype(f"C:/Windows/Fonts/{'arialbd' if bold else 'arial'}.ttf", sz)


def bump(x, c, w, h, sharp=2.0):
    return h * np.exp(-np.abs((x - c) / w) ** sharp)


def draw_panel(d, oy, title, curves, notes):
    x0, x1 = AXL, W - PAD
    y0, y1 = oy, oy + PH
    d.rectangle([x0, y0, x1, y1], outline=(0, 0, 0), width=2, fill=(252, 250, 244))
    for m in range(0, int(YMAX) + 1, 2000):
        yy = y1 - (m / YMAX) * PH
        d.line([x0, yy, x1, yy], fill=(210, 205, 195), width=1)
        d.text((x0 - 84, yy - 9), f"{m:>5,} m", font=font(15, False), fill=(60, 60, 60))
    yy = y1 - (CEIL / YMAX) * PH
    d.line([x0, yy, x1, yy], fill=(200, 30, 30), width=2)
    d.text((x1 - 250, yy - 22), "ceiling 8,424 m (locked)", font=font(15),
           fill=(200, 30, 30))
    xs = np.linspace(0, KM_WIN, 900)
    for li, (prof, color, label, lx) in enumerate(curves):
        pts = [(x0 + (x / KM_WIN) * (x1 - x0), y1 - (min(h, YMAX) / YMAX) * PH)
               for x, h in zip(xs, prof(xs))]
        d.line(pts, fill=color, width=3)
        d.text((x0 + 10, y0 + 8 + 24 * li), label, font=font(17), fill=color)
    d.text((x0 + 6, y1 - 26), f"{KM_WIN:.0f} km window — schematic profiles",
           font=font(14, False), fill=(120, 120, 120))
    d.text((x0, y0 - 26), title, font=font(21), fill=(0, 0, 0))
    for i, n in enumerate(notes):
        d.text((x0 + 900, y0 + 8 + 20 * i), n, font=font(14, False), fill=(70, 70, 70))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    PUB.mkdir(parents=True, exist_ok=True)
    H = PANELS * (PH + 76) + 150
    img = Image.new("RGB", (W, H), (245, 240, 230))
    d = ImageDraw.Draw(img)
    d.text((PAD, 10), "Calibration proposal — schematic cross-sections at proposed scale "
                      "(R18 anchor ladder \u2192 authorized relief bands)", font=font(24),
           fill=(0, 0, 0))
    d.text((PAD, 44), "Monotone piecewise mapping; author reviews these magnitudes, not "
                      "coefficients. Real v12 profiles at the anchor sites follow for "
                      "visual sign-off before adoption.", font=font(16, False),
           fill=(60, 60, 60))

    plain = lambda x: 200 + 0 * x
    oy = 110
    draw_panel(
        d, oy, "Circled ranges (R7): crest envelope from width-in-stamps, "
               "anchored A > B > C",
        [(lambda x: plain(x) + bump(x, 350, 150, 8250, 1.7), (60, 60, 65),
          "A  largest (4.5 stamps) \u2192 8,424 m", 250),
         (lambda x: plain(x) + bump(x, 350, 120, 6560, 1.8)
          - bump(x, 415, 14, 2600, 2.2), (110, 90, 160),
          "B  ordinary major (3.7) \u2192 6,740 m  (with a pass saddle)", 20),
         (lambda x: plain(x) + bump(x, 350, 90, 4450, 1.9), (30, 120, 60),
          "C  smaller circled (0.9) \u2192 4,640 m", 540)],
        ["density \u2192 ridge spacing only (R7-3)",
         "tiny circled ranges floor at ~3,300 m",
         "saddles: approach_p40 + 0.35\u00b7(flank_p90\u2212approach)"])
    oy += PH + 76
    draw_panel(
        d, oy, "Micro-ranges (R18-2) and lone mountains (R7-2): prominence-forward",
        [(lambda x: plain(x) + bump(x, 180, 70, 2750, 1.6), (160, 110, 60),
          "C2  uncircled cluster \u2192 ~2,950 m (dissected-upland band)", 30),
         (lambda x: plain(x) + bump(x, 430, 26, 6000, 1.3), (150, 40, 150),
          "D  dramatic far lone \u2192 ~6,200 m summit (cap 6,740)", 330),
         (lambda x: plain(x) + bump(x, 600, 18, 2050, 1.4), (90, 90, 200),
          "E  modest lone \u2192 ~2,250 m", 560)],
        ["lone summits NEVER reach the 8,424 ceiling",
         "(v7\u2013v11 defect: every sheet max was a lone peak)",
         "Titha's 6,500 m peak: authored exception (R15-5)"])
    oy += PH + 76

    # R19: roughness = variance on the LOCAL MEAN. Author's example: plains rise to
    # ~1,500 m; foothills there are 1,400-1,600 m abutting a 5,000 m-ridge range.
    rng = np.random.default_rng(20260919)
    noise = rng.standard_normal(900)
    noise = np.convolve(noise, np.ones(9) / 9.0, mode="same")
    noise /= max(1e-9, np.abs(noise).max())

    def base(x):
        ramp = 200 + 1300 * np.clip(x / 470.0, 0, 1) ** 1.4
        front = bump(x, 585, 46, 3450, 1.6) + bump(x, 596, 12, 1080, 1.6)
        return ramp + front

    def rough_profile(x):
        i = (x / KM_WIN * 899).astype(int)
        amp = np.where(x < 200, 0, np.where(x < 340, 100, np.where(x < 470, 150, 0)))
        return base(x) + amp * noise[i]

    draw_panel(
        d, oy, "Hills / rough country / badlands (R19): VARIANCE on the local mean "
               "\u2014 author's worked example",
        [(base, (150, 150, 140), "local mean: plains \u2192 ~1,500 m at the mountain foot; "
          "ridge ~5,000, peak ~6,000", 30),
         (rough_profile, (160, 110, 60),
          "hills \u00b1100 m \u00b7 rough \u00b1150 m (badlands \u00b1200 m) on that mean", 120)],
        ["variance is random, varied off the local mean (R19-1)",
         "old \u22641,680 m band and plain+800 apron clip: superseded (R19-2)",
         "foothills here: 1,400\u20131,600 m abutting 5,000+ m mountains"])
    img.save(OUT / "calibration_cross_sections_v2.png")
    shutil.copy2(OUT / "calibration_cross_sections_v2.png",
                 PUB / "calibration_cross_sections_v2.png")
    print("FIGURE_OK", OUT)


if __name__ == "__main__":
    main()
