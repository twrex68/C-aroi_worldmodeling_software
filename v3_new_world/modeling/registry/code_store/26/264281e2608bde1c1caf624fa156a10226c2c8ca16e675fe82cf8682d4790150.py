"""agent_E scratch: the v26 plate on W1 (LP-5 hill and valley): v24 | v25 0.35/50 | v26 0.35/50.
Row 1: 1:1 tinted hillshade (common scale, light 315/45, vertical x5; magenta = region edge, cyan = the two zoom patches).
Row 2: hillshade-only 4x zoom (4x E-W, 7x N-S = physical proportions, vertical x10) on a 100 x 100-cell patch on the largest
lone massif. Row 3: the same on the hill-country patch of plate_lp5_hill_and_valley_zoom4x.png.
    python plate26.py <v24 run> <v25 run> <v26 run>"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import plate_lib as PL
from plates import OUT, best_patch, edge
from measure import RF, RUNS, SLUG, WINDOWS

runs = sys.argv[1:4]
labels = ["v24 = v25 / v26 default (q0 0.75, T 25)", "v25  hill and valley q0 0.35  T 50", "v26  hill and valley q0 0.35  T 50 (lones: type clock)"]
Wd = WINDOWS["w1"]
y0, x0, h, w = Wd["y0"], Wd["x0"], Wd["h"], Wd["w"]
s = (slice(y0, y0 + h), slice(x0, x0 + w))
meas = json.loads((RUNS / "measures_w1.json").read_text(encoding="utf-8"))
lon = json.loads((RUNS / "lones26_w1.json").read_text(encoding="utf-8"))
dyk, dxk = meas["km_px_y_x"]
F = np.load(RF / "uplift_field_20260926_v6_lp" / f"{SLUG}_uplift_field.npz")
ug = F["upl_group"][s]; ut = F["upl_type"][s]
cls = np.load(RF / "partition_20260924_v17d_lp" / f"{SLUG}_partition.npz")["cls"][s]
water = np.isin(cls, (0, 1, 2))
dom = np.load(RUNS / runs[0] / f"{SLUG}_lem_domain.npy")
reg = dom & (ut == 2) & (ug == Wd["group"])
ed = edge(reg)
lone = dom & (cls == 5)
lab, n = ndimage.label(lone, np.ones((3, 3), bool))
big = int(np.argmax(np.bincount(lab.ravel())[1:])) + 1
cy, cx = [int(round(v)) for v in ndimage.center_of_mass(lab == big)]
ly, lx = int(np.clip(cy - 50, 0, h - 100)), int(np.clip(cx - 50, 0, w - 100))
hy, hx = best_patch(reg, reg & (cls == 6))
Z = [np.load(RUNS / r / f"{SLUG}_lem.npy").astype(np.float64) for r in runs]
allv = np.concatenate([z[reg] for z in Z])
lo, hi = float(np.percentile(allv, 1.0)) - 10.0, float(np.percentile(allv, 97.0)) + 10.0
G, HEAD = 12, 64
ZX = 4; ZY = int(round(ZX * dyk / dxk)); PW, PH = 100 * ZX, 100 * ZY
Wc = 3 * max(w, PW) + 4 * G
Hc = HEAD + h + 60 + (PH + 40) * 2 + 20
cv = Image.new("RGB", (Wc, Hc), (245, 245, 245)); d = ImageDraw.Draw(cv)
f12, f13, f15 = PL.font(12), PL.font(13), PL.font(15)
d.text((G, 4), f"LP-5 'hill and valley' W1 (y{y0} x{x0}, 400 x 400 cells, {dyk:.2f} km N-S x {dxk:.2f} km E-W): v26 keeps the lone massifs on v24's type clock and background", fill=(0, 0, 0), font=f13)
d.text((G, 20), f"row 1: 1:1 tinted hillshade, common scale {lo:.0f}-{hi:.0f} m, light 315/45, vertical x5; magenta = region edge; cyan = zoom patches (L = lone, H = hill country)", fill=(40, 40, 40), font=f12)
d.text((G, 35), f"rows 2-3: hillshade only, 100 x 100-cell patches at 4x E-W / {ZY}x N-S (physical proportions), vertical x10. Stage D only.", fill=(40, 40, 40), font=f12)
for i, (r, z) in enumerate(zip(runs, Z)):
    X = G + i * (max(w, PW) + G); Y = HEAD
    rgb = PL.tint(z, lo, hi) * (0.35 + 0.65 * PL.hs_aniso(z, dyk, dxk, 5.0)[..., None])
    rgb[water] = (150, 180, 210); rgb[ed] = (220, 0, 200)
    cv.paste(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)), (X, Y))
    for (py, px, t) in ((ly, lx, "L"), (hy, hx, "H")):
        d.rectangle([X + px, Y + py, X + px + 100, Y + py + 100], outline=(0, 200, 230), width=1); d.text((X + px + 3, Y + py + 2), t, fill=(0, 200, 230), font=f12)
    d.text((X, Y - 17), labels[i], fill=(0, 0, 0), font=f15)
    c = meas["runs"][r]["cells"]; L = lon[r]
    d.text((X, Y + h + 3), f"region: mean {c['mean_m']:.0f} (target {c['target_mean_m']:.0f})  relief5 p50 {c['relief5_p10_p50_p90'][1]:.0f} m  dd {meas['runs'][r]['drainage_density_km_per_km2']:.3f}", fill=(20, 20, 20), font=f12)
    d.text((X, Y + h + 18), f"ceiling 5 m {100 * c.get('within5_ceiling', 0):.1f}%  coh {meas['runs'][r]['texture_region_150'].get('coh_p50')}  "
                            f"lones: mean {L['mean']:.0f} m, carved p50 {L['carved_p50_p90'][0]:.0f} m", fill=(20, 20, 20), font=f12)
    hs = PL.hs_aniso(z, dyk, dxk, 10.0)
    for k, (py, px, t) in enumerate(((ly, lx, "lone massif"), (hy, hx, "hill country"))):
        Yz = HEAD + h + 60 + k * (PH + 40)
        g = 40 + 215 * hs[py:py + 100, px:px + 100]
        rgb = np.stack([g, g, g], -1); rgb[water[py:py + 100, px:px + 100]] = (150, 180, 210); rgb[ed[py:py + 100, px:px + 100]] = (220, 0, 200)
        cv.paste(Image.fromarray(np.clip(PL.up(rgb, ZY, ZX), 0, 255).astype(np.uint8)), (X, Yz))
        d.text((X, Yz - 16), f"4x: {t} (y{y0 + py} x{x0 + px})", fill=(0, 0, 0), font=f12)
p = OUT / "plate_lp5_v25_vs_v26_lones_q35_t50.png"
cv.save(p)
print(p)
