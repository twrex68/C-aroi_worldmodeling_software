"""READ-ONLY probe for S11 §1 planning: how far is the current terrain (LP v16 / ET v14 heights of
record) from the R28 dendritic reference character, at 1:1 and at 4x?  Renders review crops with
the house renderer (cearoi_render_v1) beside reference crops, and measures band-relief + drainage
density on the same windows.  Writes ONLY to the scratchpad out dir. No generation is produced.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_render_v1 as RD          # noqa: E402
import cearoi_sheet_geom_v2 as SG      # noqa: E402

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFDIR = PROJECT / "Review/3rd party Reference images/topography and bathymetry"
FONT = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
FONTB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)

# windows (row, col centre) chosen from the v14 plate crops: mountain / plain / coast per sheet
WINDOWS = {
    "lp": dict(l8="l8_routing_20260924_v16_p2d_lp/lp_l8.npz",
               sites=dict(mountain=(3300, 2600), plain=(4800, 5200), coast=(5600, 1200),
                          rift_floor=(2900, 5350))),
    "ela_tarem": dict(l8="l8_routing_20260924_v16_p2d_ela_tarem/ela_tarem_l8.npz",
                      sites=dict(mountain=(5200, 3900), plain=(2600, 2000), coast=(1200, 1400))),
}
N = 512      # 1:1 crop size (px)
N4 = 2048    # 4x window


def band_relief(z, step_km, bands_km=((2, 6), (6, 15), (15, 40))):
    """RMS of z in wavelength bands (Gaussian band-pass), metres."""
    out = {}
    z = z.astype(np.float64)
    for lo, hi in bands_km:
        slo, shi = lo / step_km / 2.0, hi / step_km / 2.0
        bp = ndimage.gaussian_filter(z, slo) - ndimage.gaussian_filter(z, shi)
        out[f"{lo}-{hi}km"] = round(float(bp.std()), 1)
    return out


def drainage_density(river_class, area_km2):
    """km of channel (class>=1) per km2, treating each channel px as one step (approx)."""
    return None if river_class is None else float((river_class > 0).sum())


report = {}
WINDOWS = {}  # v2: reference sheet only (probe plates already written)
for slug, spec in WINDOWS.items():
    z = np.load(SG.elev_path(slug), mmap_mode="r")
    pz = np.load(SG.partition_path(slug))
    cls, lake = pz["cls"], pz["lake_id"]
    g = SG.sheet_geom(slug)
    dy, dx = g.mean_step_km(); step = float((dy + dx) / 2)
    l8p = RF / spec["l8"]
    l8 = np.load(l8p, mmap_mode="r") if l8p.exists() else None
    rc = l8["river_class"] if l8 is not None else None
    st = l8["strahler"] if l8 is not None else None
    H, W = z.shape
    report[slug] = dict(shape=[H, W], step_km=[round(dy, 3), round(dx, 3)], sites={})
    for name, (cy, cx) in spec["sites"].items():
        cy = int(np.clip(cy, N4 // 2, H - N4 // 2)); cx = int(np.clip(cx, N4 // 2, W - N4 // 2))
        s4 = (slice(cy - N4 // 2, cy + N4 // 2), slice(cx - N4 // 2, cx + N4 // 2))
        s1 = (slice(cy - N // 2, cy + N // 2), slice(cx - N // 2, cx + N // 2))
        z4 = np.asarray(z[s4], np.float32); z1 = np.asarray(z[s1], np.float32)
        img4 = RD.render(z4, step, cls[s4], lake[s4])[::4, ::4]
        img1 = RD.render(z1, step, cls[s1], lake[s1])
        img1r = img1.copy()
        if rc is not None:
            r1 = np.asarray(rc[s1]); r4 = np.asarray(rc[s4])[::4, ::4]
            img1r[r1 >= 1] = (40, 90, 220); img1r[r1 >= 3] = (10, 40, 160)
            img4r = img4.copy(); img4r[r4 >= 2] = (40, 90, 220)
        else:
            img4r = img4
        # plate: [4x window | 4x + rivers | 1:1 | 1:1 + rivers]
        tiles = [Image.fromarray(a) for a in (img4, img4r, img1, img1r)]
        plate = Image.new("RGB", (4 * (N + 8) + 8, N + 60), (248, 246, 240))
        d = ImageDraw.Draw(plate)
        d.text((8, 6), f"{slug} / {name}  centre ({cy},{cx})  step {step:.2f} km/px  "
               f"z {z1.min():.0f}-{z1.max():.0f} m", font=FONTB, fill=(0, 0, 0))
        labels = ["4x window (2048 px = %.0f km)" % (N4 * step), "4x + L8 class>=2",
                  "1:1 (512 px = %.0f km)" % (N * step), "1:1 + L8 class>=1"]
        for i, (t, lab) in enumerate(zip(tiles, labels)):
            plate.paste(t, (8 + i * (N + 8), 32))
            d.text((8 + i * (N + 8), 34 + N), lab, font=FONT, fill=(0, 0, 0))
        plate.save(OUT / f"probe_{slug}_{name}.png")
        land1 = (cls[s1] >= 2) & (lake[s1] == 0)
        rep = dict(z_min=float(z1.min()), z_max=float(z1.max()),
                   land_frac=round(float(land1.mean()), 3),
                   band_relief_m_1to1=band_relief(z1, step),
                   band_relief_m_4x=band_relief(z4, step))
        if rc is not None:
            r1 = np.asarray(rc[s1]); s1t = np.asarray(st[s1])
            area = float(land1.sum()) * dy * dx
            rep["channel_px_class1plus"] = int((r1 >= 1).sum())
            rep["drainage_density_km_per_km2"] = round(float((r1 >= 1).sum()) * step / max(area, 1), 4)
            rep["strahler_hist"] = {int(k): int(v) for k, v in zip(*np.unique(s1t[s1t > 0], return_counts=True))}
        report[slug]["sites"][name] = rep
        print(slug, name, json.dumps(rep))

# reference crops at comparable "1:1" feel: Alabama, Washington, Alps, Kansas, US relief
refs = {
    "alabama": "comprehensive-alabama-rivers-shaded-relief-indepth-exploration-explore-370982632-2775876907.jpg",
    "washington": "washington-topographic-map-1302098401.jpg",
    "alps": "alps-mountain-range-3d-render-topographic-map-neutral-frank-ramspott-1471623316.jpg",
    "kansas": "kansas-topographic-map-476027560.jpg",
    "us_relief": "united-states-of-america-detailed-3d-rendering-of-a-shaded-relief-map-with-rivers-and-lakes-colored-by-elevation-created-with-satellite-data-2PMPNYK-4090093884.jpg",
    "pennsylvania": "pennsylvania-topographic-map-1035363651.jpg",
}
sheet = Image.new("RGB", (3 * (N + 8) + 8, 2 * (N + 40) + 8), (248, 246, 240))
d = ImageDraw.Draw(sheet)
for i, (k, fn) in enumerate(refs.items()):
    im = Image.open("\\?\\" + str(REFDIR / fn)).convert("RGB")
    w, h = im.size
    # centre crop at native pixels (no resampling) so the reference's own detail scale is shown
    cx, cy = w // 2, h // 2
    crop = im.crop((cx - N // 2, cy - N // 2, cx + N // 2, cy + N // 2))
    r, c = divmod(i, 3)
    sheet.paste(crop, (8 + c * (N + 8), 8 + r * (N + 40)))
    d.text((8 + c * (N + 8), 8 + r * (N + 40) + N + 4), f"{k} (native centre crop {N}px of {w}x{h})",
           font=FONT, fill=(0, 0, 0))
sheet.save(OUT / "probe_reference_crops.png")
(OUT / "probe_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
print("DONE")
