"""agent_E scratch: the ADQ-131 calibration plates for the author's pick (PIL; the host has no matplotlib).

    python plates.py <w1|w2|w3> <v24 run> <variant run> [<variant run> ...]

Plate A (plate_<region>_<kind>_variants.png): the record, v24 (== v25 with the default table, bit-exact) and the
variants side by side at 1:1 (one image pixel per model cell), tinted hillshade on a COMMON height scale, a fixed light
(315 deg, 45 deg) and a common vertical exaggeration, the region edge drawn (magenta), the zoom patch boxed (cyan).
Plate B (plate_<region>_<kind>_zoom4x.png): hillshade-only crops of the same 100 x 100-cell patch at 4x.
Needs runs/measures_<w>.json (measure.py) for the per-panel numbers."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import plate_lib as PL

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
OUT = HERE / "plates"
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
SLUG = "lp"
EXAG = 5.0
EXAG_Z = 10.0
GAP, HEAD = 12, 74
NAMES = {"w1": ("lp5", "hill_and_valley"), "w2": ("lp8", "raised_plateau"), "w3": ("lp2", "raised_ridge_and_hill")}


def edge(mask):
    m = np.pad(mask, 1)
    inner = m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
    return mask & ~inner


def best_patch(reg, hills, n=100):
    c = np.zeros((reg.shape[0] + 1, reg.shape[1] + 1)); c[1:, 1:] = np.cumsum(np.cumsum(reg + 0.5 * hills, 0), 1)
    best = (-1, 0, 0)
    for y in range(10, reg.shape[0] - n - 10, 5):
        for x in range(10, reg.shape[1] - n - 10, 5):
            v = c[y + n, x + n] - c[y, x + n] - c[y + n, x] + c[y, x]
            if v > best[0]:
                best = (v, y, x)
    return best[1], best[2]


def label_of(nm, row):
    ks = row.get("kind_setting") or {}
    if nm == "record":
        return "RECORD (partition elev_feathered)"
    if ks and ks.get("px_non_default", 0) > 0:
        return f"v25  q0 {ks['q0']:.2f}  T {ks['T_myr']:.0f} Myr"
    return "v24 = v25 default (q0 0.75, T 25 Myr)"


def stats_line(row):
    c = row["cells"]
    s = f"mean {c['mean_m']:.0f} (target {c['target_mean_m']:.0f})  e99 {c['e99']}  relief5 p50 {c['relief5_p10_p50_p90'][1]:.0f} m"
    s2 = f"smooth<10m {100 * c['smooth_lt10m']:.1f}%  flat-top {100 * c['flat_top']:.1f}%  HI50 {c['hi_p50']:.2f}  dd {row['drainage_density_km_per_km2']:.3f}"
    return s, s2


def main():
    wn = sys.argv[1]; runs = [r_ for r_ in sys.argv[2:] if not r_.startswith('--suffix=')]
    suf = ''.join(r_.split('=', 1)[1] for r_ in sys.argv[2:] if r_.startswith('--suffix='))
    meas = json.loads((RUNS / f"measures_{wn}.json").read_text(encoding="utf-8"))
    y0, x0, h, w = meas["window"]
    dyk, dxk = meas["km_px_y_x"]
    s = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(RF / "uplift_field_20260926_v6_lp" / f"{SLUG}_uplift_field.npz")
    ug = F["upl_group"][s]; ut = F["upl_type"][s]
    P = np.load(RF / "partition_20260924_v17d_lp" / f"{SLUG}_partition.npz")
    cls = P["cls"][s]
    water = np.isin(cls, (0, 1, 2))
    zr = np.load(RF / "partition_20260924_v17d_lp" / f"{SLUG}_elev_feathered.npy", mmap_mode="r")[s].astype(np.float64)
    dom = np.load(RUNS / runs[0] / f"{SLUG}_lem_domain.npy")
    reg = dom & (ut == 2) & (ug == meas["group"])
    hills = reg & (cls == 6)
    panels = [("record", zr)] + [(nm, np.load(RUNS / nm / f"{SLUG}_lem.npy").astype(np.float64)) for nm in runs]
    allv = np.concatenate([z[reg] for _, z in panels])
    lo, hi = float(np.percentile(allv, 1.0)) - 10.0, float(np.percentile(allv, 97.0)) + 10.0   # the region's range (ranges / lones saturate)
    py, px = best_patch(reg, hills)
    ed = edge(reg)
    f13, f12, f16 = PL.font(13), PL.font(12), PL.font(16)
    region, kind = meas["region"], meas["kind"]
    tag, kslug = NAMES[wn]
    # ---- plate A: 1:1 tinted hillshade
    n = len(panels)
    Wc = n * w + (n + 1) * GAP; Hc = h + HEAD + 70 + 40
    cv = Image.new("RGB", (Wc, Hc), (245, 245, 245)); d = ImageDraw.Draw(cv)
    d.text((GAP, 4), f"LP {region} '{kind}' -- window y{y0} x{x0} {h}x{w} cells ({dyk:.2f} km N-S x {dxk:.2f} km E-W per cell), 1:1 in cells", fill=(10, 10, 10), font=f13)
    d.text((GAP, 20), f"tinted hillshade, common height scale {lo:.0f}-{hi:.0f} m (ranges / lones saturate), light 315/45, vertical x{EXAG:.0f}; "
                      "magenta = region edge, cyan = zoom patch", fill=(10, 10, 10), font=f12)
    d.text((GAP, 35), "Stage D only (E/F/integrity not applied). ADQ-131 (R104-3): pre-raise q0 and run time T per region kind. "
                      "dd = model channels km/km2 (acc >= 12 km2); flat-top = HI>=0.8 & relief5<20 m", fill=(60, 60, 60), font=f12)
    for i, (nm, z) in enumerate(panels):
        X = GAP + i * (w + GAP); Y = HEAD
        rgb = PL.tint(z, lo, hi) * (0.35 + 0.65 * PL.hs_aniso(z, dyk, dxk, EXAG)[..., None])
        rgb[water] = (150, 180, 210)
        rgb[ed] = (220, 0, 200)
        im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
        cv.paste(im, (X, Y))
        d.rectangle([X + px, Y + py, X + px + 100, Y + py + 100], outline=(0, 200, 230), width=1)
        row = meas["runs"][nm]
        d.text((X, Y - 18), label_of(nm, row), fill=(0, 0, 0), font=f16 if nm != "record" else f13)
        s1, s2 = stats_line(row)
        d.text((X, Y + h + 4), s1, fill=(20, 20, 20), font=f12)
        d.text((X, Y + h + 20), s2, fill=(20, 20, 20), font=f12)
        if nm != "record":
            c = row["cells"]
            d.text((X, Y + h + 36), f"within 5 m of ceiling {100 * (c.get('within5_ceiling') or 0):.1f}%  rel err {100 * c['mean_rel_err']:.1f}%  "
                                    f"wall {row.get('wall_s')} s", fill=(20, 20, 20), font=f12)
    # colour bar
    cb = np.linspace(lo, hi, 300)[None, :].repeat(10, 0)
    cbi = Image.fromarray(np.clip(PL.tint(cb, lo, hi), 0, 255).astype(np.uint8))
    Yb = HEAD + h + 60
    cv.paste(cbi, (GAP, Yb)); d.text((GAP, Yb + 12), f"{lo:.0f} m", fill=(0, 0, 0), font=f12); d.text((GAP + 270, Yb + 12), f"{hi:.0f} m", fill=(0, 0, 0), font=f12)
    OUT.mkdir(exist_ok=True)
    pa = OUT / f"plate_{tag}_{kslug}_variants{suf}.png"
    cv.save(pa)
    # ---- plate B: hillshade-only 4x crops of the 100 x 100 patch
    Z = 4; ZY = int(round(Z * dyk / dxk)); pw = 100 * Z; ph = 100 * ZY      # 4x E-W, 4 x (dy / dx) N-S: physical proportions
    Wc = n * pw + (n + 1) * GAP; Hc = ph + HEAD + 20
    cv = Image.new("RGB", (Wc, Hc), (245, 245, 245)); d = ImageDraw.Draw(cv)
    d.text((GAP, 4), f"LP {region} '{kind}' -- 100 x 100-cell patch (y{y0 + py} x{x0 + px}, ~{100 * dyk:.0f} km N-S x {100 * dxk:.0f} km E-W) at 4x", fill=(10, 10, 10), font=f13)
    d.text((GAP, 20), f"(4x E-W, {ZY}x N-S = physical proportions); hillshade only, light 315/45, vertical x{EXAG_Z:.0f}; magenta = region edge", fill=(10, 10, 10), font=f12)
    ps = (slice(py, py + 100), slice(px, px + 100))
    for i, (nm, z) in enumerate(panels):
        X = GAP + i * (pw + GAP); Y = HEAD
        hs = PL.hs_aniso(z, dyk, dxk, EXAG_Z)[ps]
        g = (40 + 215 * hs)
        rgb = np.stack([g, g, g], -1)
        rgb[water[ps]] = (150, 180, 210)
        rgb[ed[ps]] = (220, 0, 200)
        rgb = PL.up(rgb, ZY, Z)
        cv.paste(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)), (X, Y))
        d.text((X, Y - 18), label_of(nm, meas["runs"][nm]), fill=(0, 0, 0), font=f16 if nm != "record" else f13)
        c = meas["runs"][nm]["cells"]
        d.text((X, Y + ph + 2), f"relief5 p50 {c['relief5_p10_p50_p90'][1]:.0f} m  smooth {100 * c['smooth_lt10m']:.1f}%  flat-top {100 * c['flat_top']:.1f}%", fill=(20, 20, 20), font=f12)
    pb = OUT / f"plate_{tag}_{kslug}_zoom4x{suf}.png"
    cv.save(pb)
    print(pa); print(pb)


if __name__ == "__main__":
    main()
