"""Render the R7/R8 height fields for the author's visual sign-off gate.

The master prompt requires every field be shown and signed off BEFORE anything is built on it.
These fields are deliberately pre-erosion (R8-2), so they will read as sharp and unsmoothed --
crisp range fronts, hard plain/mountain contacts, no valley networks. That is expected here and
is not a defect to report.

Two outputs:
  _R7_HEIGHTS_ALL.png     eleven sheets, shared hypsometric scale, hillshaded
  _R7_HEIGHTS_<slug>.png  one sheet at higher resolution, for reading range structure
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
HEIGHTS = PROJECT / "v3_new_world/modeling/intermediates/rf1/heights_r7_20260918_v11"
SLUGS = ["lp", "karas_guran", "alturasia", "arisca_ulthwain", "ela_tarem", "kethara",
         "kal_ushar", "kal_torith", "sironia", "maris", "polnaria"]

# Shared hypsometric ramp so sheets are comparable at a glance.
STOPS = [(-400, (86, 74, 110)), (0, (120, 152, 186)), (1, (92, 132, 86)), (200, (140, 166, 100)),
         (600, (186, 176, 114)), (1500, (176, 142, 98)), (3000, (150, 122, 104)),
         (5000, (166, 158, 152)), (8424, (250, 250, 252))]


def ramp(h):
    out = np.zeros((*h.shape, 3), np.uint8)
    for i in range(len(STOPS) - 1):
        lo, ca = STOPS[i]; hi, cb = STOPS[i + 1]
        m = (h >= lo) & (h < hi) if i < len(STOPS) - 2 else (h >= lo)
        if not m.any():
            continue
        t = ((h[m] - lo) / max(1e-9, hi - lo))[:, None]
        out[m] = (np.array(ca) * (1 - t) + np.array(cb) * t).astype(np.uint8)
    return out


def shade(h, land, km_px):
    """Hillshade for ridge lines, passes and valleys.

    Gradients are taken on a SMOOTHED copy. Shading the raw field amplified pixel-scale slope
    into salt-and-pepper that read as white peaks on sheets whose maximum is nowhere near the
    white band -- Sironia tops out at 4,731 m yet rendered white specks. The underlying fields
    are smooth (high-pass std 22-39 m, spike fraction under 0.25%), so that was purely a
    rendering artifact. Gain is also reduced so shading cannot push a colour out of its band.
    """
    hs = ndimage.gaussian_filter(h.astype(np.float32), 1.2)
    gy, gx = np.gradient(hs, max(km_px * 1000.0, 1.0))
    slope = np.arctan(np.hypot(gy, gx))
    aspect = np.arctan2(-gx, gy)
    az, alt = np.deg2rad(315.0), np.deg2rad(45.0)
    s = (np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect))
    return np.clip(0.72 + 0.45 * (s - 0.7), 0.55, 1.12)


FRESH = (96, 138, 170)      # freshwater, distinct from the paler ocean

def tile(slug, target):
    h = np.load(HEIGHTS / f"{slug}_elev_r7.npy")
    aux = HEIGHTS / f"{slug}_elev_r7_aux.npz"
    lakes = None
    if aux.exists():
        with np.load(aux, allow_pickle=False) as z:
            if "lakes" in z:
                lakes = z["lakes"]
    meta = json.loads((HEIGHTS / f"{slug}_elev_r7.json").read_text(encoding="utf-8"))
    km_px = meta["stats"]["km_per_px"]
    f = max(1, int(round(max(h.shape) / target)))
    hs = h[::f, ::f]
    land = hs != 0
    rgb = ramp(hs).astype(np.float32)
    rgb *= shade(hs, land, km_px * f)[..., None]
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    rgb[~land] = (222, 228, 234)
    # Lakes sit only 25 m below their shore, so colouring by elevation alone makes them
    # invisible -- they render as the same green as the plain. Draw them as water.
    if lakes is not None:
        lk = lakes[::f, ::f]
        if lk.shape == rgb.shape[:2]:
            rgb[lk] = FRESH
    return Image.fromarray(rgb), meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--detail", default="lp")
    ap.add_argument("--target", type=int, default=460)
    a = ap.parse_args()

    tiles = []
    for s in SLUGS:
        im, meta = tile(s, a.target)
        st = meta["stats"]
        c = Image.new("RGB", (a.target + 12, a.target + 46), (244, 242, 236))
        c.paste(im, (6, 30))
        d = ImageDraw.Draw(c)
        fl = st["polar_flattening_pct"]["mean_over_land"]
        d.text((6, 4), f"{s}   mean {st['mean_m']:.0f} m   max {st['max_m']:.0f} m", fill=(20, 20, 20))
        d.text((6, 16), f"<500 {st['bands_pct']['<500']:.0f}%  >3k {st['bands_pct']['>3000']:.1f}%"
                        f"   flatten {fl:.1f}%   saddles {st['saddle_passes']}", fill=(70, 70, 70))
        tiles.append(c)

    cols, tw, th = 4, a.target + 12, a.target + 46
    rows = (len(tiles) + cols - 1) // cols
    cv = Image.new("RGB", (cols * tw, rows * th + 40), (244, 242, 236))
    d = ImageDraw.Draw(cv)
    d.text((8, 6), "Cearoi L3 heights, R7 ranges + R8 polar flattening. PRE-EROSION - sharp by "
                   "design (R8-2). PROPOSAL, pending sign-off.", fill=(20, 20, 20))
    d.text((8, 20), "Shared hypsometric scale: blue sea, green lowland, tan hills, brown uplands, "
                    "grey rock, white above 5 km. Steel blue = freshwater lakes. Purple = Riftlands. Hillshaded.",
           fill=(70, 70, 70))
    for i, t in enumerate(tiles):
        cv.paste(t, ((i % cols) * tw, 40 + (i // cols) * th))
    cv.save(HEIGHTS / "_R7_HEIGHTS_ALL.png")
    print(f"wrote {HEIGHTS / '_R7_HEIGHTS_ALL.png'} {cv.size}")

    im, meta = tile(a.detail, 1500)
    c = Image.new("RGB", (im.width, im.height + 34), (244, 242, 236))
    c.paste(im, (0, 34))
    d = ImageDraw.Draw(c)
    st = meta["stats"]
    d.text((8, 5), f"{a.detail} detail - R7 range crests, saddle passes, enclosed valleys, "
                   f"lone peaks. mean {st['mean_m']:.0f} m, max {st['max_m']:.0f} m.", fill=(20, 20, 20))
    d.text((8, 19), "Pre-erosion: no fluvial valleys, no dissection texture. Expected at this stage.",
           fill=(70, 70, 70))
    c.save(HEIGHTS / f"_R7_HEIGHTS_{a.detail}.png")
    print(f"wrote {HEIGHTS / f'_R7_HEIGHTS_{a.detail}.png'} {c.size}")


if __name__ == "__main__":
    main()
