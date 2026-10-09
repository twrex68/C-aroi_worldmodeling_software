"""ADQ-9 / R16-2: re-extract the Riftlands mask to the DRAWN FULL BASIN (R25-3 order).

The extraction's rift mask (162,636 px) covers only the dark inner core; the author
drew a much larger circular basin as a gray shading that fades into the green plain
(R16-2: the corruption = full basin + ~1 mile seep). Method, reading the drawing:

  greenness m = G - R of the art. Background plain: m ~= +60..75; the gray basin
  overlay suppresses it toward 0 in proportion to its opacity. The basin extent is
  the smoothed contour where the gray influence exceeds EDGE_FRAC (10%) of its core
  amplitude — i.e. where the drawn shading is still visibly present — as the
  connected component containing the old core, holes filled (the volcano stamps).

Outputs (new files, nothing overwritten): `lp_rift_fullbasin_20260920_v1.npz`
(mask + meta) and a confirm plate (old boundary red, new boundary orange) published
to Review/overlays and ai output/ per ADQ-9 "confirm on plate".
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path(__file__).resolve().parents[3]
ART = PROJECT / "Review/Cearoi reference images/Lishan and Palantine V2 flat no grid.png"
RFIELDS = (PROJECT / "ChatGPT/physical_model/outputs/inner_foothills_v4_20260918_01/"
           "lp/resolved_fields.npz")
OUTDIR = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB = PROJECT / "Review/overlays and ai output"
OUT_NPZ = OUTDIR / "lp_rift_fullbasin_20260920_v1.npz"
EDGE_FRAC = 0.10
S8 = np.ones((3, 3), bool)


def main():
    if OUT_NPZ.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists — version a new file")
    rf = np.load(RFIELDS, allow_pickle=False)
    old = rf["rift"]
    land = rf["land"]
    im = np.asarray(Image.open(ART).convert("RGB")).astype(np.int16)
    m = im[..., 1] - im[..., 0]                    # greenness

    ys, xs = np.nonzero(old)
    cy, cx = float(ys.mean()), float(xs.mean())
    pad = 900
    y0, y1 = int(max(0, ys.min() - pad)), int(min(m.shape[0], ys.max() + pad))
    x0, x1 = int(max(0, xs.min() - pad)), int(min(m.shape[1], xs.max() + pad))
    sub = m[y0:y1, x0:x1].astype(np.float32)

    # background greenness from the crop's border ring; core suppression amplitude
    border = np.zeros(sub.shape, bool)
    border[:40] = border[-40:] = True
    border[:, :40] = border[:, -40:] = True
    bg = float(np.median(sub[border]))
    core = float(np.median(sub[old[y0:y1, x0:x1]]))
    thr = bg - EDGE_FRAC * (bg - core)             # gray influence >= 10% of core amp
    grayish = ndimage.gaussian_filter(sub, 6.0) < thr

    lab, n = ndimage.label(grayish, S8)
    core_ids = np.unique(lab[old[y0:y1, x0:x1]])
    core_ids = core_ids[core_ids > 0]
    basin = np.isin(lab, core_ids)
    basin = ndimage.binary_fill_holes(basin)
    basin = ndimage.binary_closing(basin, S8, 8)
    basin = ndimage.binary_fill_holes(basin)

    full = np.zeros(m.shape, bool)
    full[y0:y1, x0:x1] = basin
    full &= land

    ys2, xs2 = np.nonzero(full)
    r_old = float(np.sqrt(old.sum() / np.pi))
    r_new = float(np.sqrt(full.sum() / np.pi))
    if not (old & full).sum() == old.sum():
        missing = int(old.sum() - (old & full).sum())
        if missing > 200:
            raise SystemExit(f"REFUSED: new basin drops {missing} old-core px")
        full |= old                                # keep every old-core pixel
    meta = {"producer": Path(__file__).name, "date": str(date.today()),
            "authority": "R16-2 full basin; ADQ-9 (R25-3 pre-pilot order); "
                         "method: greenness suppression contour at "
                         f"{EDGE_FRAC:.0%} of core amplitude",
            "art": str(ART), "old_px": int(old.sum()), "new_px": int(full.sum()),
            "old_equiv_radius_px": round(r_old, 1),
            "new_equiv_radius_px": round(r_new, 1),
            "bg_greenness": bg, "core_greenness": core, "threshold": thr,
            "bbox_yxyx": [int(ys2.min()), int(xs2.min()),
                          int(ys2.max()), int(xs2.max())]}
    np.savez_compressed(OUT_NPZ, rift=full, _meta=np.array(json.dumps(meta)))

    # confirm plate
    crop = np.asarray(Image.open(ART).convert("RGB"))[y0:y1, x0:x1].copy()
    for mask, col in ((old[y0:y1, x0:x1], (255, 40, 40)),
                      (full[y0:y1, x0:x1], (255, 150, 0))):
        edge = ndimage.binary_dilation(mask, S8, 4) & ~mask
        crop[edge] = col
    pl = Image.fromarray(crop)
    sc = 1000 / pl.width
    pl = pl.resize((1000, int(pl.height * sc)), Image.LANCZOS)
    pl.save(OUTDIR / "lp_rift_fullbasin_confirm_plate.png")
    pl.save(PUB / "lp_rift_fullbasin_confirm_plate.png")
    print(json.dumps(meta, indent=1))
    print("RIFT_FULLBASIN_OK", OUT_NPZ)


if __name__ == "__main__":
    main()
