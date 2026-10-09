"""agent_E scratch: where does the lever act? Per run over the window's region cells: the pre-raise (start - record), the
model's change (raw - start: uplift minus carving), the fit (final - raw), and the fields that bound them (peak margin
upl_peak - record, the headroom multiplier). Prints percentiles and writes a diagnostic plate diag_<w>.png:
rows = runs; columns = start - record, raw - start, final - record (common diverging scales per column).
    python diag.py <w> <run> [<run> ...]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import plate_lib as PL
from measure import RF, RUNS, SLUG, WINDOWS, pct

HERE = Path(__file__).resolve().parent
wn = sys.argv[1]; names = sys.argv[2:]
Wd = WINDOWS[wn]
y0, x0, h, w = Wd["y0"], Wd["x0"], Wd["h"], Wd["w"]
s = (slice(y0, y0 + h), slice(x0, x0 + w))
F = np.load(RF / "uplift_field_20260926_v6_lp" / f"{SLUG}_uplift_field.npz")
tm = F["upl_mean"][s].astype(np.float64); tp = F["upl_peak"][s].astype(np.float64); ug = F["upl_group"][s]; ut = F["upl_type"][s]
rm = F["region_m"][s]
zr = np.load(RF / "partition_20260924_v17d_lp" / f"{SLUG}_elev_feathered.npy", mmap_mode="r")[s].astype(np.float64)
dom = np.load(RUNS / names[0] / f"{SLUG}_lem_domain.npy")
reg = dom & (ut == 2) & (ug == Wd["group"])
print("peak margin tp - record p10/50/90:", pct((tp - zr)[reg]), "target rise tm - record:", pct((tm - zr)[reg]), "region_m:", pct(rm[reg], nd=3))
print("headroom mult clip((tp - rec)/1000, .05, 1):", pct(np.clip((tp - zr)[reg] / 1000.0, 0.05, 1.0), nd=3))
rows = []
for nm in names:
    d = RUNS / nm
    st = np.load(d / f"{SLUG}_lem_start.npy").astype(np.float64); raw = np.load(d / f"{SLUG}_lem_raw.npy").astype(np.float64)
    z = np.load(d / f"{SLUG}_lem.npy").astype(np.float64)
    a, b, c = st - zr, raw - st, z - zr
    print(f"{nm}: pre-raise {pct(a[reg])}  model raw-start {pct(b[reg])}  (share carved below start {float((b[reg] < 0).mean()):.3f})  "
          f"raw-record {pct((raw - zr)[reg])}  final-record {pct(c[reg])}")
    rows.append((nm, a, b, c))
lims = [float(np.percentile(np.abs(np.concatenate([r_[k][reg] for r_ in rows])), 98)) for k in (1, 2, 3)]


def div(v, L):
    t = np.clip(v / max(L, 1e-6), -1, 1)
    out = np.zeros(v.shape + (3,))
    out[..., 0] = np.where(t > 0, 255, 255 * (1 + t)); out[..., 1] = 255 * (1 - np.abs(t)); out[..., 2] = np.where(t < 0, 255, 255 * (1 - t))
    return out


G = 10
cv = Image.new("RGB", (3 * w + 4 * G + 150, len(rows) * (h + G) + 60), (245, 245, 245)); dr = ImageDraw.Draw(cv)
dr.text((G, 4), f"{Wd['region']} '{Wd['kind']}' diagnostics: columns = start - record (+-{lims[0]:.0f} m), raw - start (+-{lims[1]:.0f} m), final - record (+-{lims[2]:.0f} m); red +, blue -", fill=(0, 0, 0), font=PL.font(13))
ed = reg & ~(np.pad(reg, 1)[:-2, 1:-1] & np.pad(reg, 1)[2:, 1:-1] & np.pad(reg, 1)[1:-1, :-2] & np.pad(reg, 1)[1:-1, 2:])
for i, (nm, a, b, c) in enumerate(rows):
    Y = 40 + i * (h + G)
    for j, (v, L) in enumerate(((a, lims[0]), (b, lims[1]), (c, lims[2]))):
        rgb = div(v, L); rgb[ed] = (0, 0, 0)
        cv.paste(Image.fromarray(rgb.astype(np.uint8)), (G + j * (w + G), Y))
    dr.text((3 * (w + G) + G, Y + 10), nm, fill=(0, 0, 0), font=PL.font(13))
cv.save(HERE / "plates" / f"diag_{wn}.png")
print(HERE / "plates" / f"diag_{wn}.png")
