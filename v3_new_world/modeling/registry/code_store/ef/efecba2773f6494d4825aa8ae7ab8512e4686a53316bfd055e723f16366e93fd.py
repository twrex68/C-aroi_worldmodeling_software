"""Scratch (2026-09-26, D27): a 0.25 km/px zoom of the two plateau-hill patches in the D27 window, v14 beside v16 on,
with the Stage D start and the field ceiling profiles along one row through each patch.

    python d27_window_zoom.py <dir> <y0> <x0>
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scratch_2026-09-25"))
sys.path.insert(0, str(HERE.parents[1]))
from render_phys import phys, tint_shade  # noqa: E402

RF = HERE.parents[2] / "intermediates/rf1"
SLUG, FLD, PART = "ela_tarem", "uplift_field_20260926_v4_ela_tarem", "partition_20260925_v17e_ela_tarem"
KMPX = 0.25


def main():
    d = Path(sys.argv[1]); y0, x0 = int(sys.argv[2]), int(sys.argv[3])
    FIX = sys.argv[4] if len(sys.argv) > 4 else "v16on"
    z14 = np.load(d / "v14" / f"{SLUG}_lem.npy").astype(np.float64); z16 = np.load(d / FIX / f"{SLUG}_lem.npy").astype(np.float64)
    zs = np.load(d / "v14" / f"{SLUG}_lem_start.npy").astype(np.float64)
    h, w = z14.shape
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(RF / FLD / f"{SLUG}_uplift_field.npz"); ceil = F["ceiling"][sw].astype(np.float64); upl = F["upl_type"][sw]
    P = np.load(RF / PART / f"{SLUG}_partition.npz"); cls = P["cls"][sw]; lid = P["lake_id"][sw]
    zr = np.load(RF / PART / f"{SLUG}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
    dom = np.load(d / "v14" / f"{SLUG}_lem_domain.npy")
    lab_h, n_h = ndimage.label(cls == 6, np.ones((3, 3), bool))
    near = ndimage.binary_dilation(upl > 0, np.ones((3, 3), bool), 3)
    th = np.zeros(n_h + 1, bool); th[np.unique(lab_h[near & (lab_h > 0)])] = True; th[0] = False
    ph = th[lab_h] & dom & ~(upl > 0) & np.isfinite(ceil)
    lab_p, n_p = ndimage.label(ph, np.ones((3, 3), bool))
    sizes = np.bincount(lab_p.ravel()); sizes[0] = 0
    big = np.argsort(-sizes)[:2]
    wat = np.isin(cls, (0, 1, 2)) | (lid > 0)
    panels = []
    for pi in big:
        ys, xs = np.nonzero(lab_p == pi)
        cy, cx = int(ys.mean()), int(xs.mean())
        r = 45
        ya, yb, xa, xb = max(0, cy - r), min(h, cy + r), max(0, cx - r), min(w, cx + r)
        ims = []
        for z in (z14, z16):
            zp, wp, inside = phys(z[ya:yb, xa:xb], wat[ya:yb, xa:xb], SLUG, y0 + ya, x0 + xa, KMPX)
            im = tint_shade(zp, wp, KMPX); im[~inside] = (230, 230, 230)
            fp, _, _ = phys(ph[ya:yb, xa:xb].astype(np.float64), wat[ya:yb, xa:xb], SLUG, y0 + ya, x0 + xa, KMPX)
            edge = (fp > 0.5) & ~ndimage.binary_erosion(fp > 0.5)
            im[edge] = (220, 30, 30)
            ims.append(Image.fromarray(im))
        # the row profile through the patch centre
        row = cy; xs_ = np.arange(xa, xb)
        prof = dict(record=zr[row, xa:xb], start=zs[row, xa:xb], ceiling=ceil[row, xa:xb], v14=z14[row, xa:xb], v16=z16[row, xa:xb], hill=ph[row, xa:xb])
        W_, H_ = ims[0].size
        PW, PH = 2 * W_ + 12, 220
        cv = Image.new("RGB", (max(PW, 900), H_ + PH + 30), (245, 245, 245))
        cv.paste(ims[0], (0, 30)); cv.paste(ims[1], (W_ + 12, 30))
        dr = ImageDraw.Draw(cv)
        dr.text((4, 4), f"patch {int(sizes[pi])} px at native {y0 + cy},{x0 + cx}; {KMPX} km/px; LEFT v14, RIGHT {FIX}; red = plateau-hill outline", fill=(0, 0, 0))
        # profile plot
        gx0, gy0, gw, gh = 40, H_ + 50, max(PW, 900) - 60, PH - 40
        allv = np.concatenate([prof[k][np.isfinite(prof[k])] for k in ("record", "start", "ceiling", "v14", "v16")])
        lo, hi = float(allv.min()) - 20, float(allv.max()) + 20
        dr.rectangle([gx0, gy0, gx0 + gw, gy0 + gh], outline=(120, 120, 120))
        cols = dict(record=(120, 120, 120), start=(0, 120, 0), ceiling=(200, 120, 0), v14=(30, 60, 200), v16=(220, 30, 30))
        for k, c in cols.items():
            v = prof[k]
            pts = [(gx0 + (i / max(len(v) - 1, 1)) * gw, gy0 + gh - (float(val) - lo) / max(hi - lo, 1) * gh) for i, val in enumerate(v) if np.isfinite(val)]
            if len(pts) > 1:
                dr.line(pts, fill=c, width=2 if k in ("v14", "v16") else 1)
        hv = prof["hill"]
        for i in range(len(hv)):
            if hv[i]:
                dr.line([(gx0 + (i / max(len(hv) - 1, 1)) * gw, gy0 + gh), (gx0 + (i / max(len(hv) - 1, 1)) * gw, gy0 + gh + 4)], fill=(220, 30, 30))
        dr.text((gx0, gy0 + gh + 8), f"row {y0 + row}: grey record, green Stage D start, orange field ceiling (record + 100), blue v14, red {FIX}; ticks = plateau-hill cells; {lo:.0f}..{hi:.0f} m", fill=(0, 0, 0))
        panels.append(cv)
    H_tot = sum(p.height for p in panels) + 10; W_tot = max(p.width for p in panels)
    out = Image.new("RGB", (W_tot, H_tot), (245, 245, 245))
    yy = 0
    for p in panels:
        out.paste(p, (0, yy)); yy += p.height + 10
    out.save(d / f"d27_window_zoom_{FIX}.png")
    print("wrote", d / f"d27_window_zoom_{FIX}.png")


main()
