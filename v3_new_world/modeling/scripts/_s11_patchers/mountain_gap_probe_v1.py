"""READ-ONLY probe: our mountains vs the three new continent-scale references, at MATCHED km/px.
(1) a plate: reference crops at native px beside our LP / ET mountain windows (v16/v14 base and the v4a C2 carve)
    rendered as plain fixed-light hillshade at the same km/px, plus whole-continent views (LP and ET downsampled
    to the US map's ~3 km/px) beside the US map;
(2) a texture-scale measurement: radial power spectrum of the hillshade brightness (high-passed) for the reference
    mountain crops and for ours, reported as the share of texture power in 4-10 / 10-25 / 25-60 km wavelength bands
    and the dominant wavelength. Hillshade brightness ~ slope, so this compares the SCALE STRUCTURE of the visible
    relief, independent of colour. Writes to the scratchpad only.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_sheet_geom_v2 as SG   # noqa: E402

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
NEW = Path(sys.argv[2])
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13); FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 17)

# reference geometry (approximate map scales, from known extents)
REFS = {
    "US map (Rockies)":   dict(file="new_1.jpg", km_per_px=4500 / 1450, box=(300, 200, 1000, 700)),   # ~3.1 km/px
    "US map (Appalachians)": dict(file="new_1.jpg", km_per_px=4500 / 1450, box=(1000, 380, 1400, 780)),
    "Europe relief (Alps)": dict(file="new_3.jpg", km_per_px=5500 / 3000, box=(1180, 1330, 1880, 1830)),  # ~1.8 km/px
    "Europe relief (Scandes)": dict(file="new_3.jpg", km_per_px=5500 / 3000, box=(700, 200, 1400, 700)),
    "Europe relief (Carpathians/Balkans)": dict(file="new_3.jpg", km_per_px=5500 / 3000, box=(1600, 1250, 2300, 1750)),
}
OURS = {
    "LP mountain window (v16 base)": dict(slug="lp", cy=3300, cx=2600, gen=None),
    "LP mountain window (C2, v4a)": dict(slug="lp", cy=3300, cx=2600, gen=RF / "carve_windows_20260924_v4a/lp_mountain/C2.npy"),
    "ET mountain window (v14 base)": dict(slug="ela_tarem", cy=5200, cx=3890, gen=None),
    "ET mountain window (C2, v4a)": dict(slug="ela_tarem", cy=5200, cx=3890, gen=RF / "carve_windows_20260924_v4a/et_mountain/C2.npy"),
}


def hillshade(z, step_km, az=315.0, alt=45.0, exag=1.0):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0 / exag)
    a, h = np.radians(az), np.radians(alt)
    sx, sy = np.cos(a), -np.sin(a)
    s = (np.sin(h) + np.cos(h) * (gx * sx + gy * sy)) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(s, 0, 1)


def gray(im):
    return np.asarray(im.convert("L"), np.float64) / 255.0


def texture_bands(g, km_per_px, bands=((4, 10), (10, 25), (25, 60))):
    """Radial power spectrum of the high-passed brightness; share per wavelength band + dominant wavelength."""
    g = g - ndimage.gaussian_filter(g, 60.0 / km_per_px / 2.0)           # remove > ~60 km trends
    H, W = g.shape
    win = np.outer(np.hanning(H), np.hanning(W))
    Fk = np.abs(np.fft.fftshift(np.fft.fft2(g * win))) ** 2
    fy = np.fft.fftshift(np.fft.fftfreq(H)); fx = np.fft.fftshift(np.fft.fftfreq(W))
    fr = np.hypot(fy[:, None], fx[None, :])
    lam = np.where(fr > 0, km_per_px / np.maximum(fr, 1e-9), np.inf)
    tot = Fk[(lam >= 3) & (lam <= 80)].sum()
    out = {f"{a}-{b}km": round(float(Fk[(lam >= a) & (lam < b)].sum() / max(tot, 1e-12)), 3) for a, b in bands}
    # dominant wavelength: peak of the radially binned spectrum in 3-80 km
    edges = np.geomspace(3, 80, 25)
    prof = [Fk[(lam >= edges[i]) & (lam < edges[i + 1])].mean() if ((lam >= edges[i]) & (lam < edges[i + 1])).any() else 0 for i in range(len(edges) - 1)]
    out["dominant_km"] = round(float(np.sqrt(edges[int(np.argmax(prof))] * edges[int(np.argmax(prof)) + 1])), 1)
    out["hp_rms"] = round(float(g.std()), 4)
    return out


rep = {}
tiles = []
for name, r in REFS.items():
    im = Image.open(NEW / r["file"]).convert("RGB").crop(r["box"])
    g = gray(im)
    rep[name] = dict(km_per_px=round(r["km_per_px"], 2), **texture_bands(g, r["km_per_px"]))
    tiles.append((im.resize((700, 500)), f"{name}  ~{r['km_per_px']:.1f} km/px (native px)"))
for name, o in OURS.items():
    g = SG.sheet_geom(o["slug"]); dy, dx = g.mean_step_km(); step = float((dy + dx) / 2)
    sl = (slice(o["cy"] - 250, o["cy"] + 250), slice(o["cx"] - 350, o["cx"] + 350))
    if o["gen"] is None:
        z = np.asarray(np.load(SG.elev_path(o["slug"]), mmap_mode="r")[sl], np.float64)
    else:
        zw = np.load(o["gen"]); y0, x0 = o["cy"] - 1024, o["cx"] - 1024
        z = zw[o["cy"] - 250 - y0:o["cy"] + 250 - y0, o["cx"] - 350 - x0:o["cx"] + 350 - x0].astype(np.float64)
    hs = hillshade(z, step, exag=1.0)
    rep[name] = dict(km_per_px=round(step, 2), **texture_bands(hs, step))
    tiles.append((Image.fromarray((hs * 255).astype(np.uint8)).convert("RGB"), f"{name}  {step:.2f} km/px, fixed light, NO exaggeration"))

# whole-continent views at the US map's scale (~3.1 km/px): LP and ET downsampled by block mean
cont = []
for slug, label in (("lp", "LP"), ("ela_tarem", "Ela Tarem")):
    g = SG.sheet_geom(slug); dy, dx = g.mean_step_km(); step = float((dy + dx) / 2)
    z = np.load(SG.elev_path(slug), mmap_mode="r")
    f = max(1, int(round(3.1 / step)))
    H, W = z.shape; Hc, Wc = H // f * f, W // f * f
    zb = np.asarray(z[:Hc, :Wc], np.float32).reshape(Hc // f, f, Wc // f, f).mean(axis=(1, 3))
    hs = hillshade(zb, step * f, exag=1.0)
    pz = np.load(SG.partition_path(slug), allow_pickle=False)["cls"][:Hc, :Wc][::f, ::f]
    img = np.stack([hs * 255] * 3, -1).astype(np.uint8)
    img[np.isin(pz, (0, 1))] = (196, 214, 228); img[pz == 2] = (150, 196, 222)
    im = Image.fromarray(img)
    sc = 1450 / im.size[0]; im = im.resize((1450, int(im.size[1] * sc)))
    cont.append((im, f"{label} at {step * f:.1f} km/px block-mean, shown at the US map's width (1450 px = {step * f * (Wc // f):.0f} km)"))
us = Image.open(NEW / "new_1.jpg").convert("RGB")
cont.insert(0, (us, "US topographic map (freeworldmaps), 1450 px ~ 4,500 km (~3.1 km/px)"))

W_ = 2 * 716; H_ = (len(tiles) + 1) // 2 * 530 + 40
plate = Image.new("RGB", (W_, H_), (248, 246, 240)); d = ImageDraw.Draw(plate)
d.text((8, 8), "Mountain texture at matched km/px: references (native pixels) vs ours (fixed-light hillshade, no exaggeration)", font=FB, fill=(0, 0, 0))
for i, (im, lab) in enumerate(tiles):
    r_, c_ = divmod(i, 2); x, y = 8 + c_ * 716, 40 + r_ * 530
    plate.paste(im.resize((700, 500)), (x, y)); d.text((x, y + 503), lab, font=F, fill=(0, 0, 0))
plate.save(OUT / "mountain_texture_matched_scale.png")
Hc_ = sum(im.size[1] + 30 for im, _ in cont) + 40
cp = Image.new("RGB", (1466, Hc_), (248, 246, 240)); d = ImageDraw.Draw(cp)
d.text((8, 8), "Continent scale: the US map vs LP and Ela Tarem at the same ~3 km/px", font=FB, fill=(0, 0, 0))
y = 40
for im, lab in cont:
    cp.paste(im, (8, y)); d.text((8, y + im.size[1] + 3), lab, font=F, fill=(0, 0, 0)); y += im.size[1] + 30
cp.save(OUT / "continent_scale_comparison.png")
(OUT / "texture_report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
for k, v in rep.items():
    print(f"{k:40s} {v}")
